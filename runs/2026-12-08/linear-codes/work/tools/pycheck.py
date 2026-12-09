# Slow, independent re-check in pure Python for small-dimension files (different code and method from check.c):
# builds all codewords by dynamic expansion over message digits.
import sys, itertools
def field(q):
    if q in (2,3,5,7):
        return [[(a+b)%q for b in range(q)] for a in range(q)], [[(a*b)%q for b in range(q)] for a in range(q)]
    if q==4:
        add=[[a^b for b in range(4)] for a in range(4)]
        mul=[[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]
        return add,mul
    raise SystemExit('unsupported q')
for fn in sys.argv[1:]:
    L=[l for l in open(fn).read().split('\n') if l.strip() and not l.startswith('#')]
    q,n,k,d=map(int,L[0].split()); G=[list(map(int,l.split())) for l in L[1:1+k]]
    assert all(len(r)==n for r in G) and len(G)==k
    add,mul=field(q)
    best=n+1; cnt=0
    # words with leading message symbol 1 at position lead
    for lead in range(k):
        words=[tuple(G[lead])]
        for i in range(lead+1,k):
            new=[]
            rows=[[mul[a][x] for x in G[i]] for a in range(q)]
            for w in words:
                for a in range(q):
                    r=rows[a]; new.append(tuple(add[x][y] for x,y in zip(w,r)))
            words=new
        for w in words:
            wt=n-w.count(0); cnt+=1
            if wt<best: best=wt
    print(fn.split('/')[-1],'q',q,'n',n,'k',k,'words',cnt,'expected',(q**k-1)//(q-1),'min weight',best,'claimed',d,'OK' if best==d and best>0 and cnt==(q**k-1)//(q-1) else 'MISMATCH')
