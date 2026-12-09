// covls.c -- focused local search for q-ary covering codes K_q(n,R).
// Usage: covls q n R M seed timelimit_sec outprefix [initfile]
// State: M codewords; cnt[w] = #codewords within distance R of w.
// Step: pick random uncovered word u; candidate moves = codewords c with d(u,c)=R+1,
// change one coordinate p (where c_p != u_p) to u_p.  Score = gain - loss exactly.
// When all covered: write code, delete codeword with fewest uniquely-covered words, M--.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static int q, n, R, M;
static int64_t N;
static int64_t pw[32];
static uint16_t *cnt; static uint32_t *wt;
static int32_t *upos;      // position in U or -1
static int64_t *U; static int64_t nU;
static uint8_t *code;      // M x n digits
static int64_t *cidx;      // codeword index
static uint64_t rs;
static inline uint64_t rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }

static inline void uadd(int64_t w){ upos[w]=(int32_t)nU; U[nU++]=w; }
static inline void udel(int64_t w){ int32_t p=upos[w]; int64_t l=U[--nU]; U[p]=l; upos[l]=p; upos[w]=-1; }

static void todig(int64_t w, uint8_t *d){ for(int i=0;i<n;i++){ d[i]=w%q; w/=q; } }
static int64_t fromdig(const uint8_t *d){ int64_t w=0; for(int i=n-1;i>=0;i--) w=w*q+d[i]; return w; }

// enumerate all words at distance exactly r from digits d, restricted to positions in mask (bitmask), calling f
// iterative combination enumeration
typedef void (*cbf)(int64_t w, void *ctx);
static int pos_list[32];
static void enum_exact(const uint8_t *d, int64_t base, int r, uint32_t mask, void (*f)(int64_t,const int*,int,void*), void *ctx){
  int np=0; for(int i=0;i<n;i++) if(mask>>i&1) pos_list[np++]=i;
  if(r>np) return;
  int comb[32]; for(int i=0;i<r;i++) comb[i]=i;
  int sh[32];
  while(1){
    // for this combination enumerate shifts 1..q-1
    int ps[32]; for(int i=0;i<r;i++) ps[i]=pos_list[comb[i]];
    for(int i=0;i<r;i++) sh[i]=1;
    while(1){
      int64_t w=base;
      for(int i=0;i<r;i++){ int p=ps[i]; int a=d[p]; int b=a+sh[i]; if(b>=q) b-=q; w += (int64_t)(b-a)*pw[p]; }
      f(w,ps,r,ctx);
      int k=r-1; while(k>=0){ sh[k]++; if(sh[k]<q) break; sh[k]=1; k--; }
      if(k<0) break;
    }
    int k=r-1; while(k>=0 && comb[k]==np-r+k) k--;
    if(k<0) break;
    comb[k]++; for(int j=k+1;j<r;j++) comb[j]=comb[j-1]+1;
    if(r==0) break;
  }
}

// ball add/remove
static void cb_inc(int64_t w,const int*ps,int r,void*ctx){ (void)ps;(void)r;(void)ctx; if(cnt[w]++==0) udel(w); }
static void cb_dec(int64_t w,const int*ps,int r,void*ctx){ (void)ps;(void)r;(void)ctx; if(--cnt[w]==0) uadd(w); }
static void ball_apply(int64_t c, int inc){
  uint8_t d[32]; todig(c,d);
  for(int r=0;r<=R;r++) enum_exact(d,c,r,(1u<<n)-1, inc?cb_inc:cb_dec, NULL);
}
// loss evaluation: for words at distance exactly R from c with cnt==1, T and H_p
static int64_t T_; static int64_t H_[32];
static void cb_loss(int64_t w,const int*ps,int r,void*ctx){ (void)ctx; if(cnt[w]==1){ uint32_t x=wt[w]; T_+=x; for(int i=0;i<r;i++) H_[ps[i]]+=x; } }
static int64_t gacc_; static int64_t Sp1;
static void cb_gain(int64_t w,const int*ps,int r,void*ctx){ (void)ps;(void)r;(void)ctx; if(cnt[w]==0) gacc_+=wt[w]; }
// unique coverage count of a codeword (cnt==1 within ball)
static int64_t uniq_;
static void cb_uniq(int64_t w,const int*ps,int r,void*ctx){ (void)ps;(void)r;(void)ctx; if(cnt[w]==1) uniq_++; }

// move codeword i: coordinate p to value v. Update counts incrementally.
static void cb_leave(int64_t w,const int*ps,int r,void*ctx){ (void)ps;(void)r;(void)ctx; if(--cnt[w]==0) uadd(w); }
static void cb_enter(int64_t w,const int*ps,int r,void*ctx){ (void)ps;(void)r;(void)ctx; if(cnt[w]++==0) udel(w); }
static void do_move(int i, int p, int v){
  uint8_t *d=code+(size_t)i*n; int64_t c=cidx[i];
  uint32_t mask=((1u<<n)-1) & ~(1u<<p);
  // leaving: words at distance exactly R from c on coords != p, with w_p=c_p
  enum_exact(d,c,R,mask,cb_leave,NULL);
  int a=d[p]; d[p]=v; int64_t c2=c+(int64_t)(v-a)*pw[p]; cidx[i]=c2;
  enum_exact(d,c2,R,mask,cb_enter,NULL);
}

static void write_code(const char *prefix, int m){
  char fn[512]; sprintf(fn,"%s_K%d_%d_%d_M%d.txt",prefix,q,n,R,m);
  FILE *f=fopen(fn,"w");
  for(int i=0;i<m;i++){ uint8_t *d=code+(size_t)i*n; for(int j=0;j<n;j++) fputc(d[j]<10?'0'+d[j]:'a'+d[j]-10,f); fputc('\n',f); }
  fclose(f);
  fprintf(stderr,"WROTE %s\n",fn); fflush(stderr);
}

int main(int argc,char**argv){
  if(argc<8){ fprintf(stderr,"usage\n"); return 1; }
  q=atoi(argv[1]); n=atoi(argv[2]); R=atoi(argv[3]); M=atoi(argv[4]);
  rs=strtoull(argv[5],0,10)*2654435761ULL+12345; double tl=atof(argv[6]); const char*prefix=argv[7];
  double noise = getenv("NOISE")?atof(getenv("NOISE")):0.0;
  int tabu = getenv("TABU")?atoi(getenv("TABU")):10;
  int target = getenv("TARGET")?atoi(getenv("TARGET")):1;
  pw[0]=1; for(int i=1;i<=n;i++) pw[i]=pw[i-1]*q; N=pw[n];
  { int64_t b=1; for(int i=0;i<R;i++) b=b*(n-1-i)/(i+1); for(int i=0;i<R;i++) b*=(q-1); Sp1=b; }
  cnt=calloc(N,2); wt=malloc(N*4); for(int64_t w=0;w<N;w++) wt[w]=1; upos=malloc(N*4); U=malloc(N*8);
  for(int64_t w=0;w<N;w++){ upos[w]=(int32_t)w; U[w]=w; } nU=N;
  int Mcap=M+16;
  code=malloc((size_t)Mcap*n); cidx=malloc(Mcap*8);
  int m0=0;
  if(argc>8){
    FILE*f=fopen(argv[8],"r"); char line[256];
    while(fgets(line,256,f) && m0<Mcap){ int L=strlen(line); while(L&&(line[L-1]=='\n'||line[L-1]=='\r'||line[L-1]==' ')) L--; if(L<n) continue;
      uint8_t *d=code+(size_t)m0*n; for(int j=0;j<n;j++){ char ch=line[j]; d[j]= ch<='9'?ch-'0':ch-'a'+10; }
      cidx[m0]=fromdig(d); m0++; }
    fclose(f);
    fprintf(stderr,"read %d codewords\n",m0);
  }
  for(int i=0;i<m0;i++) ball_apply(cidx[i],1);
  int gsamp = getenv("GSAMP")?atoi(getenv("GSAMP")):64;
  if(getenv("GREEDY")){
    // greedy: add codewords until covered; candidate = random words in ball of a random uncovered word
    while(nU>0){
      if(m0>=Mcap){ Mcap*=2; code=realloc(code,(size_t)Mcap*n); cidx=realloc(cidx,Mcap*8); }
      int64_t u=U[rnd()%nU]; uint8_t ud0[32]; todig(u,ud0);
      int64_t bw=-1,bg=-1;
      for(int s=0;s<gsamp;s++){
        uint8_t cd[32]; memcpy(cd,ud0,n);
        int r=rnd()%(R+1); // random word at distance <= R
        for(int k=0;k<r;k++){ int p=rnd()%n; cd[p]=rnd()%q; }
        int64_t c=fromdig(cd);
        gacc_=0; for(int rr=0;rr<=R;rr++) enum_exact(cd,c,rr,(1u<<n)-1,cb_gain,NULL);
        if(gacc_>bg){bg=gacc_;bw=c;}
      }
      uint8_t*d=code+(size_t)m0*n; todig(bw,d); cidx[m0]=bw; m0++; ball_apply(bw,1);
    }
    fprintf(stderr,"greedy gave %d\n",m0);
    write_code(prefix,m0);
    // trim down to M by deleting min-unique codewords
    while(m0>M){
      int bi=-1; int64_t bu=1LL<<60;
      for(int i=0;i<m0;i++){ uint8_t*d=code+(size_t)i*n; uniq_=0; for(int r=0;r<=R;r++) enum_exact(d,cidx[i],r,(1u<<n)-1,cb_uniq,NULL); if(uniq_<bu){bu=uniq_;bi=i;} }
      ball_apply(cidx[bi],0); memcpy(code+(size_t)bi*n, code+(size_t)(m0-1)*n, n); cidx[bi]=cidx[m0-1]; m0--;
    }
  }
  while(m0<M){ int64_t w=rnd()%N; uint8_t*d=code+(size_t)m0*n; todig(w,d); cidx[m0]=w; m0++; ball_apply(w,1); }
  M=m0;
  // if more than requested? (init file bigger) -> just proceed, deletion phase will handle
  fprintf(stderr,"start M=%d uncovered=%lld\n",M,(long long)nU);
  int64_t *tabu_until = calloc((size_t)Mcap*n*q,8);
  double t0=now(); int64_t it=0; int64_t best=nU; double lastrep=t0;
  int64_t lastimp=0;
  int *cand=malloc(sizeof(int)*Mcap);
  uint8_t ud[32];
  while(1){
    if(nU==0){
      write_code(prefix,M);
      if(M<=target) break;
      // delete codeword with fewest uniquely covered words
      int bi=-1; int64_t bu=1LL<<60;
      for(int i=0;i<M;i++){ uint8_t*d=code+(size_t)i*n; uniq_=0; for(int r=0;r<=R;r++) enum_exact(d,cidx[i],r,(1u<<n)-1,cb_uniq,NULL); if(uniq_<bu||(uniq_==bu&&(rnd()&1))){bu=uniq_;bi=i;} }
      ball_apply(cidx[bi],0);
      memcpy(code+(size_t)bi*n, code+(size_t)(M-1)*n, n); cidx[bi]=cidx[M-1]; M--;
      fprintf(stderr,"[%.0fs] deleted -> M=%d uncovered=%lld\n",now()-t0,M,(long long)nU);
      best=nU; lastimp=it;
      continue;
    }
    it++;
    if((it&255)==0){ double t=now(); if(t-t0>tl) break; if(t-lastrep>30){ fprintf(stderr,"[%.0fs] it=%lld M=%d unc=%lld best=%lld\n",t-t0,(long long)it,M,(long long)nU,(long long)best); lastrep=t; } }
    int64_t u=U[rnd()%nU]; todig(u,ud);
    // candidates at distance R+1
    int nc=0; int mind=99;
    for(int i=0;i<M;i++){ uint8_t*d=code+(size_t)i*n; int dist=0; for(int j=0;j<n;j++) dist+=(d[j]!=ud[j]); if(dist<mind){mind=dist; nc=0;} if(dist==mind) cand[nc++]=i; }
    // mind >= R+1 since u uncovered
    int bi=-1,bp=-1; int64_t bs=-(1LL<<60); int nties=0;
    int userand = (noise>0 && (rnd()%1000000) < noise*1e6);
    if(userand){ bi=cand[rnd()%nc]; uint8_t*d=code+(size_t)bi*n; int ps[32],k=0; for(int j=0;j<n;j++) if(d[j]!=ud[j]) ps[k++]=j; bp=ps[rnd()%k]; }
    else for(int ci=0;ci<nc;ci++){
      int i=cand[ci]; uint8_t*d=code+(size_t)i*n; int64_t c=cidx[i];
      T_=0; memset(H_,0,sizeof(H_));
      enum_exact(d,c,R,(1u<<n)-1,cb_loss,NULL);
      // gains: for words in U with d(w,c)==mind (only those can become covered when mind==R+1)
      int64_t G[32]; memset(G,0,sizeof(G));
      if(mind==R+1 && (int64_t)nU*n > (int64_t)(R+1)*Sp1){
        // enumerate: for each move p (c_p != u_p), words at distance exactly R from c' on coords != p with w_p=u_p, uncovered
        for(int j=0;j<n;j++) if(d[j]!=ud[j]){
          int a=d[j]; d[j]=ud[j]; int64_t c2=c+(int64_t)(ud[j]-a)*pw[j];
          gacc_=0; enum_exact(d,c2,R,((1u<<n)-1)&~(1u<<j),cb_gain,NULL); G[j]=gacc_;
          d[j]=a;
        }
      } else if(mind==R+1){
        for(int64_t k=0;k<nU;k++){ int64_t w=U[k]; int64_t x=w; int dist=0; int dp[32]; int nd=0;
          for(int j=0;j<n;j++){ int a=x%q; x/=q; if(a!=d[j]){ dist++; if(dist>R+1) break; dp[nd++]=j*256+a; } }
          if(dist!=R+1) continue;
          for(int t=0;t<nd;t++){ int j=dp[t]>>8, a=dp[t]&255; if(a==ud[j]) G[j]+=wt[w]; }
        }
      }
      for(int j=0;j<n;j++) if(d[j]!=ud[j]){
        if(tabu_until[((size_t)i*n+j)*q+ud[j]]>it) continue;
        int64_t loss=T_-H_[j]; int64_t s=G[j]-loss;
        if(s>bs){bs=s;bi=i;bp=j;nties=1;} else if(s==bs){ nties++; if(rnd()%nties==0){bi=i;bp=j;} }
      }
    }
    if(bi<0){ continue; }
    {
      uint8_t*d=code+(size_t)bi*n; int old=d[bp];
      int64_t W0=0; if(getenv("DBG")) for(int64_t k=0;k<nU;k++) W0+=wt[U[k]];
      do_move(bi,bp,ud[bp]);
      if(getenv("DBG")){ int64_t W1=0; for(int64_t k=0;k<nU;k++) W1+=wt[U[k]]; if(!userand && W0-W1!=bs) fprintf(stderr,"MISMATCH it=%lld pred=%lld actual=%lld nU=%lld mind=%d\n",(long long)it,(long long)bs,(long long)(W0-W1),(long long)nU,mind); }
      tabu_until[((size_t)bi*n+bp)*q+old]=it+tabu;
    }
    if(bs<=0){ for(int64_t k=0;k<nU;k++) wt[U[k]]++; }
    if(nU<best){best=nU; lastimp=it;}
  }
  fprintf(stderr,"end M=%d unc=%lld it=%lld\n",M,(long long)nU,(long long)it);
  return 0;
}
