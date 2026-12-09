# all triangles for q = 17, 19, 23, 25, 27: works  <=>  (no absolute vertex and at most one secant polar)?
import sys
from er import *
for q in [int(a) for a in sys.argv[1:]]:
    F, pts, adj, absolute = ER(q)
    Nv = len(adj); n = q*q - q - 1
    need = (Nv - 3) - 2 - (n - 1)
    pairs = [(u, v, (adj[u] | adj[v]) & ~(1 << u) & ~(1 << v)) for u in range(Nv) for v in range(u+1, Nv)]
    # only pairs whose U0 is small enough to possibly fail after deleting 3 vertices matter
    crit = [(u, v, U0) for (u, v, U0) in pairs if bin(U0).count('1') - 3 < need]
    tri = triangles(adj)
    res = {}; mism = 0
    for T in tri:
        m = (1 << T[0]) | (1 << T[1]) | (1 << T[2])
        ok = True
        for u, v, U0 in crit:
            if (m >> u) & 1 or (m >> v) & 1: continue
            if bin(U0 & ~m).count('1') < need:
                ok = False; break
        ns = n_secant(adj, absolute, T); na = sum(absolute[t] for t in T)
        res.setdefault((na, ns), [0, 0])[0 if ok else 1] += 1
        if ok != (na == 0 and ns <= 1): mism += 1
    print(f"q={q}: triangles={len(tri)}; (n_abs,n_secant)->[works,fails]: {dict(sorted(res.items()))}; criterion mismatches={mism}", flush=True)
