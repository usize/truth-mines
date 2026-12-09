// SA: graph on N vertices, no K_{s,A} in G (s in {2,3}) and no K_{t,B} in complement (t in {2,3}).
// K_{s,A} subgraph exists iff some s-set S has >=A common neighbours (outside S).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MAXN 40
int N,S1,A,S2,B; int adj[MAXN][MAXN];
static unsigned char c1[MAXN][MAXN][MAXN], c2[MAXN][MAXN][MAXN]; // key sorted a<b<c ; for s=2 use c=MAXN-1 dummy? use pairs (a,b,0) with c index = 0 flag (store at [a][b][b])
static unsigned long long st[2];
static inline unsigned long long rnd(){unsigned long long s1=st[0],s0=st[1];st[0]=s0;s1^=s1<<23;st[1]=s1^s0^(s1>>18)^(s0>>5);return st[1]+s0;}
static inline double ur(){return (rnd()>>11)*(1.0/9007199254740992.0);}
static inline int p1(int c){return c>=A? c-A+1:0;} static inline int p2(int c){return c>=B? c-B+1:0;}
static inline void sort3(int*a,int*b,int*c){int t;if(*a>*b){t=*a;*a=*b;*b=t;}if(*b>*c){t=*b;*b=*c;*c=t;}if(*a>*b){t=*a;*a=*b;*b=t;}}
// subset key access: for s=2: (a,b) a<b -> [a][b][b]  ; s=3: [a][b][c]
#define K2(arr,a,b) arr[a<b?a:b][a<b?b:a][a<b?b:a]
static inline unsigned char* ref(unsigned char (*arr)[MAXN][MAXN],int s,int a,int b,int c){
  if(s==2){int lo=a<b?a:b,hi=a<b?b:a;return &arr[lo][hi][hi];}
  sort3(&a,&b,&c);return &arr[a][b][c];}
void recompute(){
  memset(c1,0,sizeof c1);memset(c2,0,sizeof c2);
  for(int w=0;w<N;w++){
    if(S1==2){for(int a=0;a<N;a++)for(int b=a+1;b<N;b++){if(a==w||b==w)continue;if(adj[w][a]&&adj[w][b])c1[a][b][b]++;}}
    else for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++){if(a==w||b==w||c==w)continue;if(adj[w][a]&&adj[w][b]&&adj[w][c])c1[a][b][c]++;}
    if(S2==2){for(int a=0;a<N;a++)for(int b=a+1;b<N;b++){if(a==w||b==w)continue;if(!adj[w][a]&&!adj[w][b])c2[a][b][b]++;}}
    else for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++){if(a==w||b==w||c==w)continue;if(!adj[w][a]&&!adj[w][b]&&!adj[w][c])c2[a][b][c]++;}
  }
}
long cost(){long t=0;
  if(S1==2){for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)t+=p1(c1[a][b][b]);} else for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++)t+=p1(c1[a][b][c]);
  if(S2==2){for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)t+=p2(c2[a][b][b]);} else for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++)t+=p2(c2[a][b][c]);
  return t;}
// apply flip of (x,y) computing delta; if commit, update counts
long flip(int x,int y,int commit){
  long d=0; int e=adj[x][y];
  // two roles: (u,v)=(x,y) then (y,x): subsets S'=S+u (S subset of V\{x,y}, |S|=s-1), vertex v changes membership as common nbr.
  for(int role=0;role<2;role++){
    int u=role?y:x, v=role?x:y;
    // G side
    if(S1==2){
      for(int w=0;w<N;w++){ if(w==x||w==y)continue;
        if(adj[v][w]){ unsigned char*p=ref(c1,2,u,w,0); if(e){d+=p1(*p-1)-p1(*p); if(commit)(*p)--;} else {d+=p1(*p+1)-p1(*p); if(commit)(*p)++;} } }
    } else {
      for(int w=0;w<N;w++){ if(w==x||w==y||!adj[v][w])continue; for(int z=w+1;z<N;z++){ if(z==x||z==y||!adj[v][z])continue;
        unsigned char*p=ref(c1,3,u,w,z); if(e){d+=p1(*p-1)-p1(*p); if(commit)(*p)--;} else {d+=p1(*p+1)-p1(*p); if(commit)(*p)++;} } }
    }
    // complement side: v common non-nbr of S+u iff !adj[u][v] and v non-adj to S
    // after flip nonadj status toggles: if e (edge present, becomes absent): +1 for those S; else -1
    if(S2==2){
      for(int w=0;w<N;w++){ if(w==x||w==y)continue;
        if(!adj[v][w]){ unsigned char*p=ref(c2,2,u,w,0); if(e){d+=p2(*p+1)-p2(*p); if(commit)(*p)++;} else {d+=p2(*p-1)-p2(*p); if(commit)(*p)--;} } }
    } else {
      for(int w=0;w<N;w++){ if(w==x||w==y||adj[v][w])continue; for(int z=w+1;z<N;z++){ if(z==x||z==y||adj[v][z])continue;
        unsigned char*p=ref(c2,3,u,w,z); if(e){d+=p2(*p+1)-p2(*p); if(commit)(*p)++;} else {d+=p2(*p-1)-p2(*p); if(commit)(*p)--;} } }
    }
  }
  if(commit)adj[x][y]=adj[y][x]=!e;
  return d;
}
int main(int argc,char**argv){
  if(argc<8){fprintf(stderr,"usage: N s A t B iters T0 [seed]\n");return 1;}
  N=atoi(argv[1]);S1=atoi(argv[2]);A=atoi(argv[3]);S2=atoi(argv[4]);B=atoi(argv[5]);long iters=atol(argv[6]);double T0=atof(argv[7]);unsigned long long seed=argc>8?atoll(argv[8]):time(0);
  st[0]=seed*2654435761ULL+1;st[1]=seed^0x9E3779B97F4A7C15ULL;for(int i=0;i<20;i++)rnd();
  for(int restart=0;;restart++){
    for(int u=0;u<N;u++)for(int v=u+1;v<N;v++){adj[u][v]=adj[v][u]=(ur()<0.5);}
    recompute(); long c=cost(),best=c; double T=T0;
    for(long it=0;it<iters;it++){
      int x=rnd()%N,y=rnd()%N; if(x==y)continue;
      long d=flip(x,y,0);
      if(d<=0||ur()<exp(-d/T)){flip(x,y,1);c+=d; if(c<best)best=c; if(c==0){
          printf("FOUND N=%d K%d,%d / K%d,%d\n",N,S1,A,S2,B);
          for(int u=0;u<N;u++){for(int v=0;v<N;v++)putchar('0'+adj[u][v]);putchar('\n');}
          return 0;}}
      if((it&0xFFFF)==0)T=T0*(1.0-0.5*(double)it/iters)+0.05;
    }
    {long cc=c; recompute(); fprintf(stderr,"restart %d best %ld final %ld recomputed %ld\n",restart,best,cc,cost());}
  }
}
