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
static int rootsE[16]; static int nroots;
static unsigned char *Ev[16]; // Ev[i][r]=1 if a_r(alpha_i)!=0
static int evalpoly(const int*d,int a){int s=0;for(int i=k-1;i>=0;i--)s=ADD[MUL[s][a]][d[i]];return s;}

static void report(int n,int dstar,int ri,int delta,int ri2,int delta2,const char*tag){
  char fn[256]; sprintf(fn,"found/q%d_n%d_k%d_d%d_%s_m%d_%ld.txt",q,n,k,dstar,tag,m,(long)(rnd()%1000000));
  FILE*f=fopen(fn,"w"); if(!f){perror(fn);return;}
  fprintf(f,"# q=%d n=%d k=%d target_d=%d lb=%d m=%d lambda=%d ell=%d h=",q,n,k,dstar,lb[n],m,lam,ell);
  for(int i=0;i<=k;i++)fprintf(f,"%d ",hpoly[i]);
  fprintf(f," evalroot=%d delta=%d evalroot2=%d delta2=%d\n",ri>=0?rootsE[ri]:-1,delta,ri2>=0?rootsE[ri2]:-1,delta2);
  fprintf(f,"# f polys (digits low->high):"); for(int j=0;j<ell;j++){int d[KMAX];todig(rep[colrep[bestcols[j]]],d);fprintf(f," [");for(int i=0;i<k;i++)fprintf(f,"%d",d[i]);fprintf(f,"]");} fprintf(f,"\n");
  fprintf(f,"%d %d %d %d\n",q,n,k,dstar);
  // generator matrix rows: a=x^i
  static int blk[64][MMAXL];
  for(int j=0;j<ell;j++){int d[KMAX];todig(rep[colrep[bestcols[j]]],d);blockword(d,blk[j]);}
  int apow=1,apow2=1;
  for(int i=0;i<k;i++){
    for(int j=0;j<ell;j++){ for(int t=0;t<m;t++)fprintf(f,"%d ",blk[j][t]);
      // constacyclic shift: multiply by x mod x^m-lam
      int top=blk[j][m-1]; for(int t=m-1;t>0;t--)blk[j][t]=blk[j][t-1]; blk[j][0]=MUL[lam][top]; }
    for(int t=0;t<delta;t++)fprintf(f,"%d ",apow);
    for(int t=0;t<delta2;t++)fprintf(f,"%d ",apow2);
    if(ri>=0)apow=MUL[apow][rootsE[ri]];
    if(ri2>=0)apow2=MUL[apow2][rootsE[ri2]];
    fprintf(f,"\n");
  }
  fclose(f);
  printf("FOUND %s\n",fn); fflush(stdout);
}

int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage\n");return 1;}
  init_field(atoi(argv[1])); k=atoi(argv[2]); int nmax=atoi(argv[3]); const char*lbfile=argv[4]; double secs=atof(argv[5]); uint64_t seed=atoll(argv[6]);
  int mmin=argc>7?atoi(argv[7]):k, mmaxarg=argc>8?atoi(argv[8]):nmax/2; int maxR=argc>9?atoi(argv[9]):20000; int Cmax=argc>10?atoi(argv[10]):6000;
  int maxdelta=argc>11?atoi(argv[11]):3; int slack=argc>12?atoi(argv[12]):0; // slack: target = lb+1-slack (for testing)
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
    S=realloc(S,sizeof(int16_t)*R); T=realloc(T,sizeof(int16_t)*R);
    for(int i=0;i<nroots;i++){Ev[i]=realloc(Ev[i],R); int dd[KMAX]; for(int r=0;r<R;r++){todig(rep[r],dd);Ev[i][r]=evalpoly(dd,rootsE[i])!=0;}}
    for(ell=2; m*ell<=nmax; ell++){ if(ell>60)break;
      // variants: plain; root i with delta 1..maxdelta
      for(int var=-1; var<nroots; var++){
        for(int delta=(var<0?0:1); delta<=(var<0?0:maxdelta); delta++){
          int n=m*ell+delta; if(n>nmax||lb[n]<0)continue;
          int dstar=lb[n]+1-slack;
          for(int r=0;r<R;r++)T[r]=dstar-(var>=0&&Ev[var][r]?delta:0);
          long iters=200000; double T0=3.0,T1=0.3;
          long best=run_sa(secs*0.1,T0,T1,iters);
          if(best>0&&best<=8){long b2=run_sa(secs,T0,T1,iters); if(b2<best)best=b2;}
          if(best>0&&best<=3){long b2=run_sa(secs*5,T0,T1,iters); if(b2<best)best=b2;}
          ninst++;
          printf("  n=%d ell=%d var=%d delta=%d target=%d best_cost=%ld\n",n,ell,var<0?-1:rootsE[var],delta,dstar,best); fflush(stdout);
          if(best==0){ report(n,dstar,var,delta,-1,0,var<0?"qt":"qtx"); }
        }
      }
    }
  }
  printf("DONE instances=%ld\n",ninst);
  return 0;
}
