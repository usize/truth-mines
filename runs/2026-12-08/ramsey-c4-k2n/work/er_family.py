import er_gf, numpy as np, sys, time, random
# for odd prime power q: delete a triangle of ER_q (found by trial) and verify the K_{2,n}-free complement for n=q^2-q-1
gfq=lambda q: q
def viol(M,keep,B):
    S=M[np.ix_(keep,keep)].astype(np.float32); n=len(keep)
    C=1-S; np.fill_diagonal(C,0)
    cn=C@C
    iu=np.triu_indices(n,1)
    return int(np.maximum(cn[iu]-(B-1),0).sum())
qs=[int(x) for x in sys.argv[1].split(',')]
rng=random.Random(5)
for q in qs:
    t=time.time(); M=er_gf.er_graph(q); V=M.shape[0]; n=q*q-q-1; deg=M.sum(1)
    found=None
    for trial in range(60):
        a=rng.randrange(V)
        na=np.nonzero(M[a])[0]; b=int(rng.choice(list(na)))
        common=[int(c) for c in np.nonzero(M[a]&M[b])[0]]
        if not common: continue
        c=rng.choice(common)
        D=(a,b,c)
        keep=[v for v in range(V) if v not in D]
        v=viol(M,keep,n)
        print(q,D,[int(deg[x]) for x in D],'viol',v,flush=True)
        if v==0: found=D;break
    print(f'q={q} n={n} N={V-3} found={found} time={time.time()-t:.1f}',flush=True)
    if found:
        keep=[v for v in range(V) if v not in found]
        S=M[np.ix_(keep,keep)]
        open(f'out/ertri_q{q}_n{n}_N{V-3}.txt','w').write('\n'.join(''.join(map(str,r)) for r in S)+'\n')
