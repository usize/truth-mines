# Experiment: ALL 3-subsets (and, for tiny q, all 2- and 4-subsets are not needed) of V(ER_q): which deletions give
# an N=q^2+q-2 vertex witness for n=q^2-q-1?  (q=4,8: expect none -- R(C4,K_{2,11})=18.)
import sys, itertools
from er import *
for q in [int(a) for a in sys.argv[1:]]:
    F, pts, adj, absolute = ER(q)
    Nv = len(adj); n = q*q - q - 1
    full = (1 << Nv) - 1
    # precompute for every pair u<v: bitset U0 of vertices adjacent to u or v (excluding u,v)
    pairs = []
    for u in range(Nv):
        for v in range(u+1, Nv):
            pairs.append((u, v, (adj[u] | adj[v]) & ~(1 << u) & ~(1 << v)))
    need = (Nv - 3) - 2 - (n - 1)     # |U| must be >= need
    cnt = {}
    for S in itertools.combinations(range(Nv), 3):
        m = (1 << S[0]) | (1 << S[1]) | (1 << S[2])
        ok = True
        for u, v, U0 in pairs:
            if (m >> u) & 1 or (m >> v) & 1:
                continue
            if bin(U0 & ~m).count('1') < need:
                ok = False; break
        e = sum(1 for a, b in itertools.combinations(S, 2) if (adj[a] >> b) & 1)
        key = (e, sum(absolute[s] for s in S))
        cnt.setdefault(key, [0, 0])[0 if ok else 1] += 1
    print(f"q={q}: 3-subsets by (#edges inside, #absolute) -> [works, fails]: {dict(sorted(cnt.items()))}", flush=True)
