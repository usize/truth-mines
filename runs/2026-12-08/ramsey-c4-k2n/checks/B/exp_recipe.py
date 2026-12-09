# Experiment: for each odd prime power q in argv, build ER_q myself, pick a triangle T by the recipe of PROOF.md
# (non-absolute, at most one secant polar), delete it, and test from the definition.
# Also test the Li-Lin-Peng (arXiv 2108.11201, Thm 3, t=q-1) graph: ER_q - {<0,0,1>, w_q, w_{q+1}}.
import sys, random
from er import *
random.seed(2026)
for q in [int(a) for a in sys.argv[1:]]:
    F, pts, adj, absolute = ER(q)
    Nv = len(adj)
    n = q*q - q - 1
    tri = triangles(adj)
    good = [T for T in tri if n_secant(adj, absolute, T) <= 1 and not any(absolute[t] for t in T)]
    bad = [T for T in tri if T not in set(good)] if len(tri) < 5000 else [T for T in tri[:2000] if n_secant(adj, absolute, T) > 1]
    out = []
    for label, pool in (("good", good), ("bad", bad)):
        for T in random.sample(pool, min(3, len(pool))):
            keep = [v for v in range(Nv) if v not in T]
            g = induced(adj, keep)
            mc, ma, mnon = stats_split(g)
            works = mc <= 1 and max(ma, mnon) <= n - 1
            out.append((label, n_secant(adj, absolute, T), works, mc, ma, mnon))
            if label == "good" and works and q > 31:
                write_matrix(g, f"mine/myq{q}_n{n}_N{len(g)}.txt")
    # Li-Lin-Peng graph
    z = pts.index((0, 0, 1))
    nb = [j for j in range(Nv) if (adj[z] >> j) & 1]
    if q % 4 == 1:
        dele = [z] + [j for j in nb if absolute[j]]          # two absolute neighbours of <0,0,1>
    else:
        # an adjacent pair w_q,w_{q+1} of neighbours of <0,0,1> not adjacent to any absolute point
        ext = [j for j in nb if not any(absolute[k] for k in range(Nv) if (adj[j] >> k) & 1)]
        a = ext[0]; b = next(j for j in ext if (adj[a] >> j) & 1)
        dele = [z, a, b]
    keep = [v for v in range(Nv) if v not in dele]
    g = induced(adj, keep)
    mc, ma, mnon = stats_split(g)
    print(f"q={q} (q mod 4 = {q%4}) n={n} N={Nv-3} #triangles={len(tri)} #good={len(good)}; samples (kind,#secant,works,maxcommon,maxnon_adjpairs,maxnon_nonadjpairs)={out}; "
          f"LLP graph: deleted={[pts[d] for d in dele]} triangle={all((adj[x]>>y)&1 for x in dele for y in dele if x!=y)} maxcommon={mc} maxnon_adjpairs={ma} maxnon_nonadjpairs={mnon} "
          f"-> K_2,n-free complement: {max(ma,mnon) <= n-1}; book B_(n-1)-free complement: {mnon <= n-2}", flush=True)
