// Simulated annealing for K33-free 0/1 matrices (max ones), penalty formulation.
// rows = m (<=32), cols = n (<=32). Cost = -E + lam*V, V = sum over row triples of C(|AND|,3).
// Usage: sa m n iters seed lam T0 T1 outfile [initfile]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

static uint64_t rs;
static inline uint64_t rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static inline double urand(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }

static long long C3[64];
static int m,n;
static uint32_t r[32];

static inline long long c3(int k){ return C3[k]; }

// delta of V when flipping bit j of row i
static long long deltaV(int i, int j){
    uint32_t b = 1u<<j;
    uint32_t ri = r[i], rin = r[i]^b;
    long long d=0;
    for(int a=0;a<m;a++){ if(a==i) continue;
        for(int c=a+1;c<m;c++){ if(c==i) continue;
            uint32_t x = r[a]&r[c];
            if(!x) continue;
            int ko = __builtin_popcount(ri & x);
            int kn = __builtin_popcount(rin & x);
            d += c3(kn)-c3(ko);
        }
    }
    return d;
}

static long long totalV(void){
    long long v=0;
    for(int a=0;a<m;a++) for(int c=a+1;c<m;c++){ uint32_t x=r[a]&r[c];
        for(int e=c+1;e<m;e++){ v += c3(__builtin_popcount(x&r[e])); } }
    return v;
}

int main(int argc, char**argv){
    if(argc<9){ fprintf(stderr,"usage: sa m n iters seed lam T0 T1 outfile [init]\n"); return 1; }
    m=atoi(argv[1]); n=atoi(argv[2]);
    long long iters=atoll(argv[3]);
    rs = strtoull(argv[4],0,10)*2654435761ULL + 88172645463325252ULL;
    double lam=atof(argv[5]), T0=atof(argv[6]), T1=atof(argv[7]);
    const char* outf=argv[8];
    for(int k=0;k<64;k++) C3[k]= (k<3)?0: (long long)k*(k-1)*(k-2)/6;
    memset(r,0,sizeof r);
    if(argc>9){
        FILE*f=fopen(argv[9],"r"); char line[256]; int i=0;
        while(f && i<m && fgets(line,sizeof line,f)){
            if(line[0]!='0' && line[0]!='1') continue;
            for(int j=0;j<n && line[j];j++) if(line[j]=='1') r[i]|=1u<<j;
            i++;
        }
        if(f) fclose(f);
    }
    long long E=0; for(int i=0;i<m;i++) E+=__builtin_popcount(r[i]);
    long long V=totalV();
    long long bestE=-1;
    uint32_t best[32]; memset(best,0,sizeof best);
    if(V==0){ bestE=E; memcpy(best,r,sizeof r); }
    for(long long it=0; it<iters; it++){
        double T = T0*pow(T1/T0,(double)it/iters);
        int i = rnd()%m, j = rnd()%n;
        uint32_t b=1u<<j;
        int adding = !(r[i]&b);
        long long dV = deltaV(i,j);
        double dE = adding? +1.0 : -1.0;
        double dcost = -dE + lam*(double)dV;
        if(dcost<=0 || urand()<exp(-dcost/T)){
            r[i]^=b; E += adding?1:-1; V += dV;
            if(V==0 && E>bestE){ bestE=E; memcpy(best,r,sizeof r);
                FILE*f=fopen(outf,"w");
                for(int a=0;a<m;a++){ for(int c=0;c<n;c++) fputc((best[a]>>c)&1?'1':'0',f); fputc('\n',f);} fclose(f);
            }
        }
    }
    printf("m=%d n=%d best_ones=%lld (final E=%lld V=%lld check V=%lld)\n", m,n,bestE,E,V,totalV());
    return 0;
}
