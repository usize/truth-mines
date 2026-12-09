/* Exhaustive cross-check of the checker's convention against published small values.
 * Reads graph6 (N <= 32) from stdin (output of `nauty-geng -f N`, i.e. all C4-free graphs on N
 * vertices up to isomorphism), and for each graph computes
 *    c4  = max over pairs of #common neighbours          (C4-free  <=>  c4 <= 1; re-checked here)
 *    cn  = max over pairs {x,y} of #vertices z notin {x,y} adjacent to neither x nor y.
 * A graph is a witness for R(C4,K_{2,n}) >= N+1 iff c4<=1 and cn <= n-1.
 * Prints m(N) = min cn over all C4-free graphs, and how many graphs attain it.
 * Hence R(C4,K_{2,n}) > N  <=>  m(N) <= n-1.
 */
#include <stdio.h>
#include <string.h>
int main(void){
    char line[256]; unsigned adj[32]; long total=0, bad=0, cnt[64]; int best=1000; memset(cnt,0,sizeof cnt);
    int N=0;
    while (fgets(line,sizeof line,stdin)){
        if (line[0]=='>') continue;
        int n=line[0]-63; N=n; const char*p=line+1; int k=0,bits=0,cur=0;
        for(int i=0;i<n;i++) adj[i]=0;
        for(int j=1;j<n;j++) for(int i=0;i<j;i++){
            if(bits==0){cur=*p++-63;bits=6;}
            if(cur&(1<<(bits-1))){adj[i]|=1u<<j;adj[j]|=1u<<i;}
            bits--; k++;
        }
        unsigned full=(n==32)?0xffffffffu:((1u<<n)-1); int c4=0,cn=0;
        for(int x=0;x<n;x++) for(int y=x+1;y<n;y++){
            int a=__builtin_popcount(adj[x]&adj[y]);
            unsigned non=full&~adj[x]&~adj[y]&~(1u<<x)&~(1u<<y);
            int b=__builtin_popcount(non);
            if(a>c4)c4=a; if(b>cn)cn=b;
        }
        total++;
        if(c4>1){bad++;continue;}
        cnt[cn]++; if(cn<best)best=cn;
    }
    printf("N=%d graphs=%ld notC4free=%ld m(N)=%d attained_by=%ld\n",N,total,bad,best,best<1000?cnt[best]:0);
    return 0;
}
