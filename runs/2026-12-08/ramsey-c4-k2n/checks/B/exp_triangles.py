# Experiment A/B: for odd prime powers q, enumerate ALL triangles T of ER_q (small q) and test
# whether ER_q - T is a witness for R(C4,K_{2,q^2-q-1}) >= q^2+q-1; compare with PROOF.md's criterion
# ("T non-absolute, at most one polar line secant").
import sys
from er import *
for q in [int(a) for a in sys.argv[1:]]:
    F, pts, adj, absolute = ER(q)
    n = q*q - q - 1
    mc, mn = stats(adj)
    tri = triangles(adj)
    res = {}
    mismatch = 0
    for T in tri:
        keep = [v for v in range(len(adj)) if v not in T]
        g = induced(adj, keep)
        mc2, mn2 = stats(g)
        works = (mc2 <= 1 and mn2 <= n - 1)
        ns = n_secant(adj, absolute, T)
        nabs = sum(absolute[t] for t in T)
        res.setdefault((nabs, ns), [0, 0])
        res[(nabs, ns)][0 if works else 1] += 1
        if works != (nabs == 0 and ns <= 1):
            mismatch += 1
    print(f"q={q} |V|={len(adj)} ER_q: maxcommon={mc} maxcommon-non={mn} (q^2-q={q*q-q}); triangles={len(tri)}; "
          f"(n_abs,n_secant)->[works,fails]: {dict(sorted(res.items()))}; criterion mismatches={mismatch}", flush=True)
