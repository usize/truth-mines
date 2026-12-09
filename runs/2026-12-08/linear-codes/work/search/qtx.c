// qtsearch.c -- heuristic search for 1-generator quasi-twisted codes (optionally with
// appended evaluation coordinates = Construction X with repetition codes)
// whose minimum distance beats a table of lower bounds.
// usage: qtsearch q k nmax lbfile secs_per_instance seed [mmin mmax] [maxR]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>

static int q, p, e_;
static unsigned char ADD[16][16], MUL[16][16], NEG[16], INV[16];
static void init_field(int qq){
  q=qq; int red[4]={0,0,0,0};
  if(q==4){p=2;e_=2;red[0]=1;red[1]=1;}
  else if(q==8){p=2;e_=3;red[0]=1;red[1]=1;red[2]=0;}
  else if(q==9){p=3;e_=2;red[0]=1;red[1]=1;}   // w^2 = w+1  (i.e. w^2+2w+2=0)
  else {p=q;e_=1;}
  for(int a=0;a<q;a++)for(int b=0;b<q;b++){
    int da[4],db[4],x=a,y=b; for(int i=0;i<e_;i++){da[i]=x%p;x/=p;db[i]=y%p;y/=p;}
    int s=0,pw=1; for(int i=0;i<e_;i++){s+=((da[i]+db[i])%p)*pw;pw*=p;}
    ADD[a][b]=s;
    int pr[8]={0}; for(int i=0;i<e_;i++)for(int j=0;j<e_;j++)pr[i+j]=(pr[i+j]+da[i]*db[j])%p;
    for(int d=2*e_-2;d>=e_;d--){int c=pr[d];pr[d]=0;for(int i=0;i<e_;i++)pr[d-e_+i]=(pr[d-e_+i]+c*red[i])%p;}
    s=0;pw=1;for(int i=0;i<e_;i++){s+=pr[i]*pw;pw*=p;}
    MUL[a][b]=s;
  }
  for(int a=0;a<q;a++){for(int b=0;b<q;b++){if(ADD[a][b]==0)NEG[a]=b; if(MUL[a][b]==1)INV[a]=b;}}
}
static uint64_t rs[2];
static inline uint64_t rnd(void){uint64_t s1=rs[0],s0=rs[1];rs[0]=s0;s1^=s1<<23;rs[1]=s1^s0^(s1>>17)^(s0>>26);return rs[1]+s0;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}

#define KMAX 10
#define MMAXL 140
static int k, K; // K=q^k
static int lb[300];
static int hpoly[KMAX+1]; // monic degree k
static int m, lam;
static int *orb; static int R; static int *rep; static unsigned char *Worb;
static int gpoly[MMAXL+1];

static inline void todig(int idx,int*d){for(int i=0;i<k;i++){d[i]=idx%q;idx/=q;}}
static inline int toidx(const int*d){int s=0;for(int i=k-1;i>=0;i--)s=s*q+d[i];return s;}
static inline void mulx(int*d){int top=d[k-1];for(int i=k-1;i>0;i--)d[i]=d[i-1];d[0]=0;if(top){int nt=NEG[top];for(int i=0;i<k;i++)d[i]=ADD[d[i]][MUL[nt][hpoly[i]]];}}

static void build_orbits(void){
  for(int i=0;i<K;i++)orb[i]=-1;
  R=0; int d[KMAX],t[KMAX];
  for(int a=1;a<K;a++){ if(orb[a]>=0)continue;
    rep[R]=a; todig(a,d);
    while(1){ int id=toidx(d); if(orb[id]>=0)break;
      for(int mu=1;mu<q;mu++){for(int i=0;i<k;i++)t[i]=MUL[mu][d[i]]; orb[toidx(t)]=R;}
      mulx(d);
    }
    R++;
  }
  orb[0]=R; // zero
}
static int compute_g(void){ // g=(x^m-lam)/h ; returns 1 if exact
  int num[MMAXL+1]; memset(num,0,sizeof(num)); num[m]=1; num[0]=NEG[lam];
  for(int i=0;i<=m;i++)gpoly[i]=0;
  for(int dg=m;dg>=k;dg--){int c=num[dg]; if(!c)continue; gpoly[dg-k]=c; int nc=NEG[c]; for(int i=0;i<=k;i++)num[dg-k+i]=ADD[num[dg-k+i]][MUL[nc][hpoly[i]]];}
  for(int i=0;i<k;i++)if(num[i])return 0; return 1;
}
static void blockword(const int*f,int*out){ // f (k digits) times g, degree<m
  for(int i=0;i<m;i++)out[i]=0;
  for(int i=0;i<k;i++)if(f[i])for(int j=0;j<=m-k;j++)if(gpoly[j])out[i+j]=ADD[out[i+j]][MUL[f[i]][gpoly[j]]];
}
static unsigned char *V; static int C; static int *colrep; // column c -> orbit index
static void build_V(int Cmax){
  if(R<=Cmax){C=R;for(int i=0;i<R;i++)colrep[i]=i;}
  else {C=Cmax; // random subset
    int *perm=malloc(sizeof(int)*R); for(int i=0;i<R;i++)perm[i]=i; for(int i=0;i<C;i++){int j=i+rnd()%(R-i);int t=perm[i];perm[i]=perm[j];perm[j]=t;colrep[i]=perm[i];} free(perm);}
  V=realloc(V,(size_t)C*R);
  int *rd=malloc(sizeof(int)*R*k); for(int r=0;r<R;r++)todig(rep[r],rd+r*k);
  int P[KMAX][KMAX]; static int PT[KMAX][16]; // PT[i][s]= idx of s*(f x^i) -- as index contributions? not additive; use digits
  static unsigned char PD[KMAX][16][KMAX];
  for(int c=0;c<C;c++){ int f[KMAX]; todig(rep[colrep[c]],f);
    for(int i=0;i<k;i++){ for(int j=0;j<k;j++)P[i][j]=f[j]; for(int s=0;s<q;s++)for(int j=0;j<k;j++)PD[i][s][j]=MUL[s][f[j]]; mulx(f);} (void)PT;
    unsigned char *vc=V+(size_t)c*R;
    for(int r=0;r<R;r++){ const int*a=rd+r*k; int idx=0;
      for(int j=k-1;j>=0;j--){ int s=0; for(int i=0;i<k;i++) s=ADD[s][PD[i][a[i]][j]]; idx=idx*q+s; }
      vc[r]=Worb[orb[idx]];
    }
  }
  free(rd);
}
// ---- search ----
static int16_t *S,*T; static int ell; static int cols[64];
static long cost_of(void){long c=0;for(int r=0;r<R;r++){int d=T[r]-S[r];if(d>0)c+=d;}return c;}
static inline int cost_move(const unsigned char*vn,const unsigned char*vo){int c=0;for(int r=0;r<R;r++){int d=T[r]-S[r]-vn[r]+vo[r];c+=d>0?d:0;}return c;}
static int bestcols[64];
static long run_sa(double secs,double T0,double T1,long iters_per_run){
  double t0=now(); long best=1L<<40;
  while(1){
    for(int r=0;r<R;r++)S[r]=0;
    for(int j=0;j<ell;j++){cols[j]=rnd()%C;const unsigned char*v=V+(size_t)cols[j]*R;for(int r=0;r<R;r++)S[r]+=v[r];}
    long cur=cost_of(); if(cur<best){best=cur;memcpy(bestcols,cols,sizeof(cols));}
    double alpha=pow(T1/T0,1.0/iters_per_run),temp=T0;
    for(long it=0;it<iters_per_run&&best>0;it++,temp*=alpha){
      int j=rnd()%ell,c=rnd()%C; if(c==cols[j])continue;
      const unsigned char*vn=V+(size_t)c*R,*vo=V+(size_t)cols[j]*R;
      int nc=cost_move(vn,vo); long dl=nc-cur;
      if(dl<=0||(double)(rnd()>>11)*(1.0/9007199254740992.0)<exp(-dl/temp)){
        for(int r=0;r<R;r++)S[r]+=(int16_t)vn[r]-(int16_t)vo[r]; cols[j]=c;cur=nc;
        if(cur<best){best=cur;memcpy(bestcols,cols,sizeof(cols));}
      }
      if((it&1023)==0&&now()-t0>secs)return best;
    }
    if(best==0||now()-t0>secs)return best;
  }
}

// ---------- exact pair completion / LNS (requires C==R, V symmetric) ----------
static int16_t *need,*na; static int *Lr; static int maxWv; static int oneorb;
static long pair_calls=0;
// find pair (a<=b) with cost < bound; returns best cost found (or bound). first_improve: return at first strict improvement
static long pair_search(long bound,int*pa,int*pb,int first_improve,int a0,double deadline){
  long best=bound; int cntb[1024];
  for(int ai=0;ai<C;ai++){ int a=(a0+ai)%C; if(best<=0)break;
    if((ai&63)==0&&deadline>0&&now()>deadline)break;
    const unsigned char*va=V+(size_t)a*R; int nl=0; long lbc=0; int mx=0;
    for(int r=0;r<R;r++){int v=need[r]-va[r]; na[r]=v; if(v>0){nl++; if(v>mx)mx=v; if(v>maxWv)lbc+=v-maxWv;}}
    if(lbc>=best)continue;
    if(mx>=1024)continue;
    memset(cntb,0,sizeof(int)*(mx+2));
    for(int r=0;r<R;r++){int v=na[r]; if(v>0)cntb[v]++;}
    {int pos=0; for(int v=mx;v>=1;v--){int c=cntb[v];cntb[v]=pos;pos+=c;}}
    for(int r=0;r<R;r++){int v=na[r]; if(v>0)Lr[cntb[v]++]=r;}
    if(nl==0){*pa=a;*pb=a;return 0;}
    int r0=Lr[0]; const unsigned char*row0=V+(size_t)r0*R; int n0=na[r0];
    int r1=nl>1?Lr[1]:r0; const unsigned char*row1=V+(size_t)r1*R; int n1=nl>1?na[r1]:0;
    for(int b=a;b<C;b++){
      int d0=n0-row0[b]; long c=d0>0?d0:0; if(c>=best)continue;
      if(nl>1){int d1=n1-row1[b]; if(d1>0){c+=d1; if(c>=best)continue;}}
      const unsigned char*vb=V+(size_t)b*R;
      int t; for(t=2;t<nl;t++){int r=Lr[t]; int d=na[r]-vb[r]; if(d>0){c+=d; if(c>=best)break;}}
      if(t>=nl&&c<best){best=c;*pa=a;*pb=b; if(first_improve||best==0)return best;}
    }
  }
  return best;
}
static long run_lns(double secs){
  double t0=now(),dl=t0+secs; long best=1L<<40;
  for(int r=0;r<R;r++)S[r]=0;
  for(int j=0;j<ell;j++){cols[j]=(j==0)?oneorb:(int)(rnd()%C);const unsigned char*v=V+(size_t)cols[j]*R;for(int r=0;r<R;r++)S[r]+=v[r];}
  long cur=cost_of(); best=cur; memcpy(bestcols,cols,sizeof(cols));
  int stuck=0; int npairs=ell*(ell-1)/2; int lim=npairs<6?npairs:6;
  while(now()<dl&&best>0){
    int i=rnd()%ell,j=rnd()%ell; if(i==j)continue;
    const unsigned char*vi=V+(size_t)cols[i]*R,*vj=V+(size_t)cols[j]*R;
    for(int r=0;r<R;r++)need[r]=T[r]-S[r]+vi[r]+vj[r];
    int a=-1,b=-1; long res=pair_search(cur,&a,&b,cur>12,(int)(rnd()%C),dl);
    if(res<cur){
      const unsigned char*va=V+(size_t)a*R,*vb=V+(size_t)b*R;
      for(int r=0;r<R;r++)S[r]+=(int16_t)va[r]+(int16_t)vb[r]-(int16_t)vi[r]-(int16_t)vj[r];
      cols[i]=a;cols[j]=b;cur=res;stuck=0;
      if(cur<best){best=cur;memcpy(bestcols,cols,sizeof(cols));}
    } else { stuck++;
      if(stuck>=lim){ // perturb: replace one or two random columns
        int np=1+(rnd()%2);
        for(int t=0;t<np;t++){int jj=rnd()%ell,c=rnd()%C; const unsigned char*vn=V+(size_t)c*R,*vo=V+(size_t)cols[jj]*R; for(int r=0;r<R;r++)S[r]+=(int16_t)vn[r]-(int16_t)vo[r]; cols[jj]=c;}
        cur=cost_of(); stuck=0;
        if(cur<best){best=cur;memcpy(bestcols,cols,sizeof(cols));}
      }
    }
  }
  return best;
}
// exact search assuming one column is the unit 1. ell in {2,3,4}
static long run_exact(double maxsecs,int*complete){
  long best=1; int a=-1,b=-1; *complete=1;
  if(ell==2){ for(int r=0;r<R;r++)need[r]=T[r]; best=pair_search(best,&a,&b,0,0,0); if(a>=0){bestcols[0]=a;bestcols[1]=b;} }
  else if(ell==3){ const unsigned char*v1=V+(size_t)oneorb*R; for(int r=0;r<R;r++)need[r]=T[r]-v1[r]; best=pair_search(best,&a,&b,0,0,0); if(a>=0){bestcols[0]=oneorb;bestcols[1]=a;bestcols[2]=b;} }
  else { double t0=now(); const unsigned char*v1=V+(size_t)oneorb*R;
    int off=rnd()%C;
    for(int ci=0;ci<C&&best>0;ci++){ int c=(ci+off)%C; const unsigned char*v2=V+(size_t)c*R; for(int r=0;r<R;r++)need[r]=T[r]-v1[r]-v2[r];
      a=-1; long res=pair_search(best,&a,&b,0,c,0); if(res<best&&a>=0){best=res;bestcols[0]=oneorb;bestcols[1]=c;bestcols[2]=a;bestcols[3]=b;}
      if(now()-t0>maxsecs){*complete=0;break;} } }
  return best;
}
static int rootsE[16]; static int nroots;
static unsigned char *Ev[16]; // Ev[i][r]=1 if a_r(alpha_i)!=0
static int evalpoly(const int*d,int a){int s=0;for(int i=k-1;i>=0;i--)s=ADD[MUL[s][a]][d[i]];return s;}


#define MAXF 400
static int nfac; static int fdeg[MAXF]; static int fco[MAXF][4]; static unsigned char *FE[MAXF];
// reduce polynomial given by digits d[0..len-1] modulo monic factor fi; result in r[0..deg-1]
static void modfac(const int*d,int len,int fi,int*r){ int t[KMAX+2]; for(int i=0;i<len;i++)t[i]=d[i]; int e=fdeg[fi];
  for(int i=len-1;i>=e;i--){int c=t[i]; if(!c)continue; int nc=NEG[c]; for(int j=0;j<e;j++)t[i-e+j]=ADD[t[i-e+j]][MUL[nc][fco[fi][j]]]; t[i]=0;}
  for(int j=0;j<e;j++)r[j]=j<len?t[j]:0; }
static void auxpoint(int e,int idx,int*P){ // idx-th point of an arc in PG(e-1,q)
  if(e==1){P[0]=1;return;}
  if(e==2){ if(idx==0){P[0]=1;P[1]=0;} else if(idx==1){P[0]=0;P[1]=1;} else {P[0]=1;P[1]=idx-1;} return; }
  if(idx==0){P[0]=1;P[1]=0;P[2]=0;} else if(idx==1){P[0]=0;P[1]=0;P[2]=1;} else {int t=idx-1;P[0]=1;P[1]=t;P[2]=MUL[t][t];}
}
static void report(int n,int dstar,int f1,int d1,int f2,int d2,const char*tag){
  char fn[256]; sprintf(fn,"found/q%d_n%d_k%d_d%d_%s_m%d_%ld.txt",q,n,k,dstar,tag,m,(long)(rnd()%1000000));
  FILE*f=fopen(fn,"w"); if(!f){perror(fn);return;}
  fprintf(f,"# q=%d n=%d k=%d target_d=%d lb=%d m=%d lambda=%d ell=%d h=",q,n,k,dstar,lb[n],m,lam,ell);
  for(int i=0;i<=k;i++)fprintf(f,"%d ",hpoly[i]);
  int fs[2]={f1,f2},ds[2]={d1,d2};
  for(int t=0;t<2;t++) if(fs[t]>=0){fprintf(f," auxfactor%d=[",t+1);for(int j=0;j<fdeg[fs[t]];j++)fprintf(f,"%d ",fco[fs[t]][j]);fprintf(f,"1] delta=%d len=%d",ds[t],ds[t]+fdeg[fs[t]]-1);}
  fprintf(f,"\n# f polys (digits low->high):"); for(int j=0;j<ell;j++){int d[KMAX];todig(rep[colrep[bestcols[j]]],d);fprintf(f," [");for(int i=0;i<k;i++)fprintf(f,"%d",d[i]);fprintf(f,"]");} fprintf(f,"\n");
  fprintf(f,"%d %d %d %d\n",q,n,k,dstar);
  static int blk[64][MMAXL];
  for(int j=0;j<ell;j++){int d[KMAX];todig(rep[colrep[bestcols[j]]],d);blockword(d,blk[j]);}
  for(int i=0;i<k;i++){
    for(int j=0;j<ell;j++){ for(int t=0;t<m;t++)fprintf(f,"%d ",blk[j][t]);
      int top=blk[j][m-1]; for(int t=m-1;t>0;t--)blk[j][t]=blk[j][t-1]; blk[j][0]=MUL[lam][top]; }
    int xi[KMAX+1]; for(int j=0;j<=k;j++)xi[j]=0; xi[i]=1;
    for(int t=0;t<2;t++) if(fs[t]>=0){ int e=fdeg[fs[t]],r[4],P[4]; modfac(xi,i+1,fs[t],r); int sl=ds[t]+e-1;
      for(int c=0;c<sl;c++){ auxpoint(e,c,P); int v=0; for(int j=0;j<e;j++)v=ADD[v][MUL[r[j]][P[j]]]; fprintf(f,"%d ",v); } }
    fprintf(f,"\n");
  }
  fclose(f);
  printf("FOUND %s\n",fn); fflush(stdout);
}

int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage\n");return 1;}
  init_field(atoi(argv[1])); k=atoi(argv[2]); int nmax=atoi(argv[3]); const char*lbfile=argv[4]; double secs=atof(argv[5]); uint64_t seed=atoll(argv[6]);
  int mmin=argc>7?atoi(argv[7]):k, mmaxarg=argc>8?atoi(argv[8]):nmax/2; int maxR=argc>9?atoi(argv[9]):20000; int Cmax=argc>10?atoi(argv[10]):6000;
  int maxdelta=argc>11?atoi(argv[11]):3; int slack=argc>12?atoi(argv[12]):0; int uselns=argc>13?atoi(argv[13]):1; double exact4mult=argc>14?atof(argv[14]):10; int ellmax=argc>15?atoi(argv[15]):60; int exact4C=argc>16?atoi(argv[16]):2000; int ellmin=argc>17?atoi(argv[17]):2; int verbose=argc>18?atoi(argv[18]):0; // slack: target = lb+1-slack (for testing)
  rs[0]=seed*0x9E3779B97F4A7C15ULL+1; rs[1]=seed^0xDEADBEEFCAFEBABEULL; for(int i=0;i<20;i++)rnd();
  for(int i=0;i<300;i++)lb[i]=-1;
  FILE*f=fopen(lbfile,"r"); if(!f){perror(lbfile);return 1;} char line[4096];
  while(fgets(line,sizeof line,f)){int a,b,c,d; if(sscanf(line,"%d %d %d %d",&a,&b,&c,&d)==4&&a==q&&c==k&&b<300)lb[b]=d;} fclose(f);
  K=1;for(int i=0;i<k;i++)K*=q;
  orb=malloc(sizeof(int)*(size_t)K); rep=malloc(sizeof(int)*(size_t)K/2+16); Worb=malloc((size_t)K/2+16); colrep=malloc(sizeof(int)*(size_t)(K/2+16));
  int mmax=mmaxarg; 
  // enumerate monic h of degree k with h(0)!=0, find minimal m with x^m = const mod h
  // dedupe by signature
  int nsig=0; uint64_t *sigs=malloc(sizeof(uint64_t)*1000000);
  long ninst=0;
  // random order over h to diversify: iterate hi with a stride permutation
  long stride=1; { long cand=(long)(0.6180339887*K); while(1){ long a=cand,b=K; while(b){long t=a%b;a=b;b=t;} if(a==1)break; cand++; } stride=cand; }
  long hi=seed%K;
  for(long cnt=0;cnt<K;cnt++){ hi=(hi+stride)%K;
    todig((int)hi,hpoly); hpoly[k]=1; if(hpoly[0]==0)continue;
    int d[KMAX]; for(int i=0;i<k;i++)d[i]=0; d[0]=1; int m0=-1,l0=0;
    for(int i=1;i<=mmax;i++){ mulx(d); int cst=1; for(int j=1;j<k;j++)if(d[j]){cst=0;break;} if(cst){m0=i;l0=d[0];break;} }
    if(m0<0||m0<mmin)continue;
    m=m0;lam=l0; if(2*m>nmax+0)continue;
    if(!compute_g()){fprintf(stderr,"division not exact?!\n");continue;}
    // quick signature before heavy work: weight distribution of the constacyclic code is expensive; use orbits
    build_orbits();
    if(R>maxR)continue;
    int hist[MMAXL+1]; memset(hist,0,sizeof hist);
    {int dd[KMAX],bw[MMAXL]; for(int r=0;r<R;r++){todig(rep[r],dd);blockword(dd,bw);int w=0;for(int t=0;t<m;t++)w+=bw[t]!=0;Worb[r]=w;hist[w]++;} Worb[R]=0;}
    nroots=0; for(int a=1;a<q;a++){int s_=0;for(int i=k;i>=0;i--)s_=ADD[MUL[s_][a]][hpoly[i]]; if(s_==0) rootsE[nroots++]=a; }
    uint64_t sig=1469598103934665603ULL; sig=(sig^m)*1099511628211ULL; sig=(sig^nroots)*1099511628211ULL; sig=(sig^R)*1099511628211ULL; for(int w=0;w<=m;w++){sig=(sig^hist[w])*1099511628211ULL;}
    int seen=0; for(int i=0;i<nsig;i++)if(sigs[i]==sig){seen=1;break;} if(seen)continue; sigs[nsig++]=sig;
    int minw=m; for(int w=1;w<=m;w++)if(hist[w]){minw=w;break;}
    printf("INSTANCE q=%d k=%d m=%d lam=%d R=%d nroots=%d dmin_block=%d h=",q,k,m,lam,R,nroots,minw); for(int i=0;i<=k;i++)printf("%d",hpoly[i]); printf("\n"); fflush(stdout);
    build_V(Cmax);
    S=realloc(S,sizeof(int16_t)*R); T=realloc(T,sizeof(int16_t)*R); need=realloc(need,sizeof(int16_t)*R); na=realloc(na,sizeof(int16_t)*R); Lr=realloc(Lr,sizeof(int)*R); maxWv=0; for(int r=0;r<R;r++)if(Worb[r]>maxWv)maxWv=Worb[r]; oneorb=orb[1];
    // factors of h of degree 1..3
    nfac=0;
    { int Q2=q*q,Q3=q*q*q;
      for(int e=1;e<=3&&e<k;e++){ int cntp=(e==1?q:(e==2?Q2:Q3));
        for(int ci=0;ci<cntp&&nfac<MAXF;ci++){ int co[4]; int t=ci; for(int j=0;j<e;j++){co[j]=t%q;t/=q;} if(co[0]==0)continue;
          fdeg[nfac]=e; for(int j=0;j<e;j++)fco[nfac][j]=co[j]; int r[4]; modfac(hpoly,k+1,nfac,r); int z=1; for(int j=0;j<e;j++)if(r[j])z=0; if(!z)continue;
          FE[nfac]=realloc(FE[nfac],R); int dd[KMAX]; for(int rr=0;rr<R;rr++){todig(rep[rr],dd); modfac(dd,k,nfac,r); int nz=0; for(int j=0;j<e;j++)if(r[j])nz=1; FE[nfac][rr]=nz;}
          nfac++; } } }
    printf("  factors=%d\n",nfac);
    int pick1=nfac?(int)(rnd()%nfac):-1, pick2=nfac?(int)(rnd()%nfac):-1;
    for(ell=ellmin; m*ell<=nmax; ell++){ if(ell>ellmax)break;
      int isexact=(C==R&&(ell<=3||(ell==4&&C<=exact4C)));
      // variant list: (f1,d1,f2,d2)
      for(int f1=-1; f1<nfac; f1++){
       for(int f2=-1; f2<nfac; f2++){
        if(f1<0&&f2>=0)continue; if(f2>=0&&(f2<=f1||!isexact||fdeg[f1]>1||fdeg[f2]>2))continue;
        if(!isexact&&f1>=0&&f1!=pick1&&f1!=pick2)continue;
        int d1max=f1<0?0:maxdelta, d2max=f2<0?0:2; if(!isexact&&d1max>2)d1max=2; if(f2>=0&&d1max>2)d1max=2;
        for(int d1=(f1<0?0:1); d1<=d1max; d1++) for(int d2=(f2<0?0:1); d2<=d2max; d2++){
          int s1=f1<0?0:d1+fdeg[f1]-1, s2=f2<0?0:d2+fdeg[f2]-1; if(s1>q+1||s2>q+1)continue;
          int n=m*ell+s1+s2; if(n>nmax||lb[n]<0)continue;
          int dstar=lb[n]+1-slack;
          for(int r=0;r<R;r++)T[r]=dstar-(f1>=0&&FE[f1][r]?d1:0)-(f2>=0&&FE[f2][r]?d2:0);
          long iters=200000; double T0=3.0,T1=0.3;
          long best; int complete=0; const char*mode="sa";
          if(isexact){ best=run_exact(ell==4?secs*exact4mult:1e9,&complete); mode=complete?"exact":"exact-partial"; }
          else if(C==R&&uselns){ best=run_lns(secs*0.5); mode="lns";
            if(best>0&&best<=6){long b2=run_lns(secs*3); if(b2<best)best=b2;}
            if(best>0&&best<=2){long b2=run_lns(secs*10); if(b2<best)best=b2;} }
          else { best=run_sa(secs*0.1,T0,T1,iters);
            if(best>0&&best<=8){long b2=run_sa(secs,T0,T1,iters); if(b2<best)best=b2;}
            if(best>0&&best<=3){long b2=run_sa(secs*5,T0,T1,iters); if(b2<best)best=b2;} }
          ninst++;
          if(!isexact||best==0||verbose){printf("  n=%d ell=%d f1=%d(deg%d) d1=%d f2=%d d2=%d target=%d mode=%s best_cost=%ld\n",n,ell,f1,f1<0?0:fdeg[f1],d1,f2,d2,dstar,mode,best); fflush(stdout);}
          if(best==0){ report(n,dstar,f1,d1,f2,d2,f1<0?"qt":"qtx"); }
        }
       }
      }
    }
  }
  printf("DONE instances=%ld\n",ninst);
  return 0;
}
