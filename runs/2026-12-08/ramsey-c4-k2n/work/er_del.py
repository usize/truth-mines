import numpy as np, itertools, random, sys
def er_graph(q):
    pts=[]
    for a in range(q):
        for b in range(q):
            for c in range(q):
                v=(a,b,c)
                if v==(0,0,0): continue
                # normalize: first nonzero =1
                f=next(x for x in v if x)
                inv=pow(f,-1,q)
                w=tuple((x*inv)%q for x in v)
                if w==v: pts.append(v)
    n=len(pts); P=np.array(pts)
    M=(P@P.T)%q==0
    np.fill_diagonal(M,False)
    return M.astype(np.int32)
def viol(M,keep,B):
    S=M[np.ix_(keep,keep)]
    n=len(keep)
    common_non=(1-S)@(1-S)  # includes self-non-adjacency terms; correct below
    # common non-neighbours excluding x,y themselves: (1-S) has diagonal 1 -> counts u itself if y nonadj? fix by using complement with zero diag
    C=1-S; np.fill_diagonal(C,0)
    cn=C@C
    iu=np.triu_indices(n,1)
    v=cn[iu]-(B-1)
    return int(np.maximum(v,0).sum())
def search(q,N,B,iters=20000,seed=0):
    M=er_graph(q); V=M.shape[0]
    rng=random.Random(seed)
    allv=list(range(V))
    D=set(rng.sample(allv,V-N)) if False else None
    keep=set(rng.sample(allv,N))
    def cost(keep): return viol(M,sorted(keep),B)
    c=cost(keep); best=c
    for it in range(iters):
        out=rng.choice(sorted(keep)); inn=rng.choice([v for v in allv if v not in keep])
        k2=set(keep); k2.remove(out); k2.add(inn)
        c2=cost(k2)
        if c2<=c or rng.random()<0.02:
            keep,c=k2,c2
            if c<best: best=c
        if c==0: return sorted(keep),M
    return None,M
if __name__=='__main__':
    q,N,B=map(int,sys.argv[1:4])
    k,M=search(q,N,B,iters=int(sys.argv[4]) if len(sys.argv)>4 else 5000)
    print('found' if k else 'none')
    if k:
        S=M[np.ix_(k,k)]
        open(f'out/erdel_{q}_{N}_{B}.txt','w').write('\n'.join(''.join(map(str,r)) for r in S)+'\n')
