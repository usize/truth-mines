import er_gf, numpy as np, itertools, sys, time
qs=[int(x) for x in sys.argv[1].split(',')]
for q in qs:
    t=time.time()
    M=er_gf.er_graph(q); V=M.shape[0]; n=q*q-q-1; deg=M.sum(1)
    # enumerate triangles
    tris=[]
    A=M
    for a in range(V):
        na=np.nonzero(A[a])[0]; na=na[na>a]
        for b in na:
            nb=np.nonzero(A[b])[0]; nb=nb[nb>b]
            for c in nb:
                if A[a,c]: tris.append((a,b,c))
    good=[];tested=0
    import random
    random.seed(1); random.shuffle(tris)
    lim=len(tris) if V<=100 else 12
    for D in tris[:lim]:
        keep=[v for v in range(V) if v not in D]
        tested+=1
        if er_gf.viol(M,keep,n)==0: good.append(D)
    print(f'q={q} n={n} N={V-3} triangles={len(tris)} tested={tested} good={len(good)} degs_good={sorted(set(tuple(sorted(int(deg[v]) for v in D)) for D in good))} time={time.time()-t:.1f}',flush=True)
    if good:
        D=good[0]; keep=[v for v in range(V) if v not in D]
        S=M[np.ix_(keep,keep)]
        open(f'out/ertri_q{q}_n{n}_N{V-3}.txt','w').write('\n'.join(''.join(map(str,r)) for r in S)+'\n')
