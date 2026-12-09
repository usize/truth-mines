// matcov4.c -- matrix method with weighted focused local search.
// usage: matcov4 q n R r K seed maxH secsPerH out
// Code C = { x in Z_q^n : H x in D }, D subset of Z_q^r, |D|=K, D+S = Z_q^r, S={He: wt(e)<=R}.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static int q,n,R,r,K,G;
static int H[16][16];
static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }
static int *dig;
static int L_,Hh_; static int *aLo,*aHi,*sLo,*sHi,*S,nS; static char *inS;
static inline int add2(int a,int b){ const int*da=dig+(size_t)a*r,*db=dig+(size_t)b*r; int s=0; for(int i=r-1;i>=0;i--){ int x=da[i]+db[i]; if(x>=q) x-=q; s=s*q+x; } return s; }
static inline int sub2(int a,int b){ const int*da=dig+(size_t)a*r,*db=dig+(size_t)b*r; int s=0; for(int i=r-1;i>=0;i--){ int x=da[i]-db[i]; if(x<0) x+=q; s=s*q+x; } return s; }
static inline int addS(int g,int si){ int gl=g%L_, gh=g/L_; return aLo[gl*L_+sLo[si]] + L_*aHi[gh*Hh_+sHi[si]]; }
static void buildS(void){
  memset(inS,0,G); nS=0; int idx[16], val[16];
  for(int k=0;k<=R;k++){
    for(int i=0;i<k;i++) idx[i]=i;
    while(1){
      for(int i=0;i<k;i++) val[i]=1;
      while(1){
        int s[16]={0};
        for(int i=0;i<k;i++) for(int j=0;j<r;j++) s[j]=(s[j]+val[i]*H[idx[i]][j])%q;
        int g=0; for(int j=r-1;j>=0;j--) g=g*q+s[j];
        if(!inS[g]){ inS[g]=1; sLo[nS]=g%L_; sHi[nS]=g/L_; S[nS++]=g; }
        int t=k-1; while(t>=0){ val[t]++; if(val[t]<q) break; val[t]=1; t--; } if(t<0) break;
      }
      if(k==0) break;
      int t=k-1; while(t>=0 && idx[t]==n-k+t) t--; if(t<0) break; idx[t]++; for(int j=t+1;j<k;j++) idx[j]=idx[j-1]+1;
    }
  }
}
static int rank_full(void){
  char *seen=calloc(G,1); int *qu=malloc(sizeof(int)*G); int h=0,t=0; seen[0]=1; qu[t++]=0; int cols[16];
  for(int c=0;c<n;c++){ int g=0; for(int j=r-1;j>=0;j--) g=g*q+H[c][j]; cols[c]=g; }
  while(h<t){ int a=qu[h++]; for(int c=0;c<n;c++){ int b=add2(a,cols[c]); if(!seen[b]){seen[b]=1; qu[t++]=b;} } }
  free(seen); free(qu); return t==G;
}
static int *cnt,*U,*upos,nU; static uint32_t *w;
static inline void inc(int g){ if(cnt[g]++==0){ int p=upos[g]; int l=U[--nU]; U[p]=l; upos[l]=p; upos[g]=-1; } }
static inline void dec(int g){ if(--cnt[g]==0){ upos[g]=nU; U[nU++]=g; } }
int main(int argc,char**argv){
  q=atoi(argv[1]); n=atoi(argv[2]); R=atoi(argv[3]); r=atoi(argv[4]); K=atoi(argv[5]);
  rs=strtoull(argv[6],0,10)*0x9E3779B97F4A7C15ULL+7; int maxH=atoi(argv[7]); double secs=atof(argv[8]); const char*out=argv[9];
  int hbest=getenv("HBEST")?atoi(getenv("HBEST")):20; int T=getenv("TCAND")?atoi(getenv("TCAND")):64;
  G=1; for(int i=0;i<r;i++) G*=q;
  dig=malloc(sizeof(int)*(size_t)G*r); for(int g=0;g<G;g++){ int x=g; for(int i=0;i<r;i++){ dig[(size_t)g*r+i]=x%q; x/=q; } }
  S=malloc(sizeof(int)*G); inS=malloc(G); sLo=malloc(sizeof(int)*G); sHi=malloc(sizeof(int)*G);
  { int a=(r+1)/2; L_=1; for(int i=0;i<a;i++) L_*=q; Hh_=G/L_;
    aLo=malloc(sizeof(int)*(size_t)L_*L_); aHi=malloc(sizeof(int)*(size_t)Hh_*Hh_);
    for(int x=0;x<L_;x++) for(int y=0;y<L_;y++) aLo[x*L_+y]=add2(x,y);
    for(int x=0;x<Hh_;x++) for(int y=0;y<Hh_;y++) aHi[x*Hh_+y]=add2(x,y); }
  cnt=malloc(sizeof(int)*G); U=malloc(sizeof(int)*G); upos=malloc(sizeof(int)*G); w=malloc(4*(size_t)G);
  int *D=malloc(sizeof(int)*K); int64_t *loss=malloc(8*K), *ov=malloc(8*K);
  int *tc=malloc(sizeof(int)*T); int64_t *tg=malloc(8*T);
  int globalbest=1<<30;
  for(int hh=0; hh<maxH; hh++){
    { int bh[16][16]; int bn=-1;
      for(int hb=0;hb<hbest;hb++){
        for(int c=0;c<n;c++) for(int j=0;j<r;j++) H[c][j]=rnd()%q;
        if(!rank_full()){ hb--; continue; }
        buildS(); if(nS>bn){ bn=nS; memcpy(bh,H,sizeof(H)); }
      }
      memcpy(H,bh,sizeof(H)); buildS(); }
    memset(cnt,0,sizeof(int)*G); for(int g=0;g<G;g++){ upos[g]=g; U[g]=g; w[g]=1; } nU=G;
    for(int i=0;i<K;i++){ D[i]=rnd()%G; for(int s=0;s<nS;s++) inc(addS(D[i],s)); }
    double t0=now(); int best=nU; long it=0;
    while(nU>0 && now()-t0<secs){
      it++;
      int u=U[rnd()%nU];
      // candidate t's covering u
      int nt = T<nS?T:nS;
      int bt=-1; int64_t bg=-1;
      for(int c=0;c<nt;c++){
        int t=sub2(u,S[rnd()%nS]); int64_t g=0;
        for(int s=0;s<nS;s++){ int x=addS(t,s); if(cnt[x]==0) g+=w[x]; }
        if(g>bg){bg=g;bt=t;}
      }
      // best i to remove given bt: loss_i - overlap(i,bt)
      int bi=-1; int64_t bd=INT64_MAX; int nties=0;
      for(int i=0;i<K;i++){
        int o=D[i]; int64_t l=0;
        for(int s=0;s<nS;s++){ int x=addS(o,s); if(cnt[x]==1){ // lost unless also in bt+S
            if(!inS[sub2(x,bt)]) l+=w[x]; } }
        if(l<bd){bd=l;bi=i;nties=1;} else if(l==bd){ nties++; if(rnd()%nties==0) bi=i; }
      }
      int64_t score=bg-bd;
      int o=D[bi];
      for(int s=0;s<nS;s++) dec(addS(o,s));
      D[bi]=bt;
      for(int s=0;s<nS;s++) inc(addS(bt,s));
      if(score<=0){ for(int k=0;k<nU;k++) w[U[k]]++; }
      if(nU<best) best=nU;
    }
    if(best<globalbest) globalbest=best;
    fprintf(stderr,"H %d: |S|=%d G=%d it=%ld best_unc=%d final=%d\n",hh,nS,G,it,best,nU); fflush(stderr);
    if(nU==0){
      char *inD=calloc(G,1); for(int i=0;i<K;i++) inD[D[i]]=1;
      int distinct=0; for(int g=0;g<G;g++) distinct+=inD[g];
      FILE*f=fopen(out,"w"); long cc=0; int x[16]; long N=1; for(int i=0;i<n;i++) N*=q;
      for(long ww=0;ww<N;ww++){
        long y=ww; for(int i=0;i<n;i++){ x[i]=y%q; y/=q; }
        int s[16]={0}; for(int c=0;c<n;c++) if(x[c]) for(int j=0;j<r;j++) s[j]=(s[j]+x[c]*H[c][j])%q;
        int g=0; for(int j=r-1;j>=0;j--) g=g*q+s[j];
        if(inD[g]){ for(int i=0;i<n;i++) fputc(x[i]<10?'0'+x[i]:'a'+x[i]-10,f); fputc('\n',f); cc++; }
      }
      fclose(f);
      printf("FOUND q=%d n=%d R=%d r=%d |D|=%d distinct=%d codesize=%ld file=%s\n",q,n,R,r,K,distinct,cc,out); fflush(stdout);
      return 0;
    }
  }
  printf("notfound best=%d\n",globalbest);
  return 1;
}
