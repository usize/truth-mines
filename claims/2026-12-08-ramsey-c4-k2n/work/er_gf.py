import numpy as np, random, sys, itertools
PW=0.02
IRRED={4:(2,[1,1,1]),8:(2,[1,1,0,1]),16:(2,[1,1,0,0,1]),9:(3,[1,0,1]),25:(5,[2,1,1]),27:(3,[1,2,0,1]),49:(7,[1,0,1])}  # coeffs low->high, monic; 49: x^2+1 irreducible mod 7 (-1 nonresidue)
def primepower(q):
    for p in range(2,q+1):
        if q%p==0:
            k=0;t=q
            while t%p==0: t//=p;k+=1
            return (p,k) if t==1 else None
def gf_tables(q):
    pk=primepower(q); p,k=pk
    if k==1:
        add=[[ (a+b)%p for b in range(q)] for a in range(q)]
        mul=[[ (a*b)%p for b in range(q)] for a in range(q)]
        return add,mul
    pp,poly=IRRED[q]; assert pp==p
    def tovec(a): return [(a//p**i)%p for i in range(k)]
    def toint(v): return sum(c*p**i for i,c in enumerate(v))
    def vadd(u,v): return [(x+y)%p for x,y in zip(u,v)]
    def vmul(u,v):
        r=[0]*(2*k-1)
        for i,x in enumerate(u):
            for j,y in enumerate(v): r[i+j]=(r[i+j]+x*y)%p
        for d in range(2*k-2,k-1,-1):
            c=r[d]
            if c:
                for i in range(k+1): r[d-k+i]=(r[d-k+i]-c*poly[i])%p
        return r[:k]
    add=[[toint(vadd(tovec(a),tovec(b))) for b in range(q)] for a in range(q)]
    mul=[[toint(vmul(tovec(a),tovec(b))) for b in range(q)] for a in range(q)]
    return add,mul
def er_graph(q):
    add,mul=gf_tables(q)
    inv=[None]*q
    for a in range(1,q):
        for b in range(1,q):
            if mul[a][b]==1: inv[a]=b
    pts=[]
    for v in itertools.product(range(q),repeat=3):
        if v==(0,0,0): continue
        f=next(x for x in v if x)
        w=tuple(mul[inv[f]][x] for x in v)
        if w==v: pts.append(v)
    n=len(pts); M=np.zeros((n,n),dtype=np.int32)
    for i,u in enumerate(pts):
        for j,v in enumerate(pts):
            if i==j: continue
            s=0
            for a,b in zip(u,v): s=add[s][mul[a][b]]
            if s==0: M[i,j]=1
    return M
def viol(M,keep,B):
    S=M[np.ix_(keep,keep)]; n=len(keep)
    C=1-S; np.fill_diagonal(C,0)
    cn=C@C
    iu=np.triu_indices(n,1)
    return int(np.maximum(cn[iu]-(B-1),0).sum())
def search(M,N,B,iters,rng,T=0.3):
    V=M.shape[0]; allv=list(range(V))
    keep=set(rng.sample(allv,N)); c=viol(M,sorted(keep),B)
    for it in range(iters):
        out=rng.choice(sorted(keep)); inn=rng.choice([v for v in allv if v not in keep])
        k2=set(keep); k2.remove(out); k2.add(inn)
        c2=viol(M,sorted(k2),B)
        if c2<=c or rng.random()<PW:
            keep,c=k2,c2
        if c==0: return sorted(keep)
    return None
if __name__=='__main__':
    qs=[int(x) for x in sys.argv[1].split(',')]; iters=int(sys.argv[2])
    rng=random.Random(1)
    for q in qs:
        M=er_graph(q)
        for s in range(2,q-1):
            n=(q-1)**2+s; N=n+2*q-1
            ok=None
            for rep in range(3):
                ok=search(M,N,n,iters,rng)
                if ok: break
            print(f'q={q} n={n} s={s} N={N}:', 'FOUND' if ok else 'none',flush=True)
            if ok:
                S=M[np.ix_(ok,ok)]
                open(f'out/erdel_q{q}_n{n}_N{N}.txt','w').write('\n'.join(''.join(map(str,r)) for r in S)+'\n')
