// SA search: graph on N vertices, every pair has <=A-1 common nbrs in G (no K_{2,A}), and <=B-1 common nonnbrs in complement (no K_{2,B}).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MAXN 64
int N,A,B; int adj[MAXN][MAXN]; int c1[MAXN][MAXN], c2[MAXN][MAXN]; // c1 common nbrs in G, c2 common nbrs in complement(excluding self)
static unsigned long long s[2];
static inline unsigned long long rnd(){unsigned long long s1=s[0],s0=s[1];s[0]=s0;s1^=s1<<23;s[1]=s1^s0^(s1>>18)^(s0>>5);return s[1]+s0;}
static inline double ur(){return (rnd()>>11)*(1.0/9007199254740992.0);}
int pen1(int c){return c>=A? c-A+1:0;} int pen2(int c){return c>=B? c-B+1:0;}
long cost(){long t=0;for(int u=0;u<N;u++)for(int v=u+1;v<N;v++){t+=pen1(c1[u][v])+pen2(c2[u][v]);}return t;}
void recompute(){for(int u=0;u<N;u++)for(int v=0;v<N;v++){c1[u][v]=c2[u][v]=0;if(u==v)continue;for(int w=0;w<N;w++){if(w==u||w==v)continue;if(adj[u][w]&&adj[v][w])c1[u][v]++;if(!adj[u][w]&&!adj[v][w])c2[u][v]++;}}}
// delta of flipping edge (x,y)
long flipdelta(int x,int y){
  long d=0; int e=adj[x][y];
  // pairs affected: (x,w) and (y,w) for w != x,y. For pair (x,w): common nbr y changes if adj[y][w]. For nonnbr: y is common non-nbr if !adj[y][w] && !adj[x][y]...
  for(int w=0;w<N;w++){ if(w==x||w==y)continue;
    // pair (x,w): vertex y is a common neighbor iff adj[x][y]&&adj[w][y]; common non-nbr iff !adj[x][y]&&!adj[w][y]
    int a=adj[w][y];
    if(e){ // removing edge: if a, c1[x][w]--, ; if !a: c2[x][w]++
      if(a){d+=pen1(c1[x][w]-1)-pen1(c1[x][w]);} else {d+=pen2(c2[x][w]+1)-pen2(c2[x][w]);}
    } else {
      if(a){d+=pen1(c1[x][w]+1)-pen1(c1[x][w]);} else {d+=pen2(c2[x][w]-1)-pen2(c2[x][w]);}
    }
    int b=adj[w][x];
    if(e){ if(b){d+=pen1(c1[y][w]-1)-pen1(c1[y][w]);} else {d+=pen2(c2[y][w]+1)-pen2(c2[y][w]);}}
    else { if(b){d+=pen1(c1[y][w]+1)-pen1(c1[y][w]);} else {d+=pen2(c2[y][w]-1)-pen2(c2[y][w]);}}
  }
  return d;
}
void doflip(int x,int y){ int e=adj[x][y];
  for(int w=0;w<N;w++){ if(w==x||w==y)continue;
    int a=adj[w][y]; int b=adj[w][x];
    if(e){ if(a){c1[x][w]--;c1[w][x]--;} else {c2[x][w]++;c2[w][x]++;}
           if(b){c1[y][w]--;c1[w][y]--;} else {c2[y][w]++;c2[w][y]++;} }
    else { if(a){c1[x][w]++;c1[w][x]++;} else {c2[x][w]--;c2[w][x]--;}
           if(b){c1[y][w]++;c1[w][y]++;} else {c2[y][w]--;c2[w][y]--;} }
  }
  adj[x][y]=adj[y][x]=!e;
}
int main(int argc,char**argv){
  N=atoi(argv[1]);A=atoi(argv[2]);B=atoi(argv[3]);long iters=atol(argv[4]);double T0=atof(argv[5]);unsigned long long seed=argc>6?atoll(argv[6]):time(0);
  s[0]=seed*2654435761ULL+1;s[1]=seed^0x9E3779B97F4A7C15ULL;for(int i=0;i<20;i++)rnd();
  for(int restart=0;;restart++){
    if(argc>7){FILE*fi=fopen(argv[7],"r");char buf[256];for(int u=0;u<N;u++){fscanf(fi,"%255s",buf);for(int v=0;v<N;v++)adj[u][v]=buf[v]-48;}fclose(fi);}else for(int u=0;u<N;u++)for(int v=u+1;v<N;v++){adj[u][v]=adj[v][u]=(ur()<0.5);}
    recompute(); long c=cost(); long best=c; double T=T0;
    for(long it=0;it<iters;it++){
      int x=rnd()%N,y=rnd()%N; if(x==y)continue;
      long d=flipdelta(x,y);
      if(d<=0||ur()<exp(-d/T)){doflip(x,y);c+=d; if(c<best)best=c; if(c==0){
          printf("FOUND N=%d A=%d B=%d\n",N,A,B);
          for(int u=0;u<N;u++){for(int v=0;v<N;v++)putchar('0'+adj[u][v]);putchar('\n');}
          return 0;}}
      if((it&0xFFFF)==0)T=T0*(1.0-0.5*(double)it/iters)+0.05;
    }
    fprintf(stderr,"restart %d best %ld final %ld\n",restart,best,c);
  }
}
