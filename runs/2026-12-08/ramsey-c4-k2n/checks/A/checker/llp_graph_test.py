#!/usr/bin/env python3
"""
Is the lower-bound graph of Li-Lin-Peng (arXiv:2108.11201, Thm 3 with t=q-1, i.e. the graph behind
r(C4,B_{q^2-q-2}) = q^2+q-1) ALREADY a witness for R(C4,K_{2,q^2-q-1}) >= q^2+q-1 ?
Their graph: G* = ER_q \ {<0,0,1>, w_q, w_{q+1}}, where N(<0,0,1>) = {w_1..w_{q+1}} and
  q = 3 mod 4: w_q w_{q+1} is an edge of the perfect matching induced on N(<0,0,1>)  (=> a triangle is deleted)
  q = 1 mod 4: w_q, w_{q+1} are the two degree-q (absolute) vertices of N(<0,0,1>)   (=> a path is deleted)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from er_theorem_test import GF, build_ER, induced, witness_ok   # note: importing runs nothing (main guarded below)
for q in [int(a) for a in sys.argv[1].split(",")]:
    F = GF(q); pts, adj, absolute = build_ER(F); N0 = len(pts)
    n = q*q - q - 1
    e3 = pts.index((0, 0, 1))
    nb = [v for v in range(N0) if adj[e3] >> v & 1]
    if q % 4 == 3:
        assert not any(absolute[v] for v in nb)
        pairs = [(a, b) for a in nb for b in nb if a < b and adj[a] >> b & 1]      # matching edges
        kind = "triangle {e3, w, w'} (w~w')"
    else:
        ab = [v for v in nb if absolute[v]]
        assert len(ab) == 2 and not (adj[ab[0]] >> ab[1] & 1)
        pairs = [tuple(ab)]
        kind = "path: e3 + its two absolute neighbours"
    res = []
    for a, b in pairs:
        keep = [v for v in range(N0) if v not in (e3, a, b)]
        g = induced(adj, keep)
        degmin = min(x.bit_count() for x in g)
        c4free, nok2n, mcn, mcc = witness_ok(g, n)
        # book property B_{q^2-q-2}: NON-adjacent pairs have <= q^2-q-3 common non-neighbours
        N = len(g); full = (1 << N) - 1
        cadj = [(~g[i]) & full & ~(1 << i) for i in range(N)]
        mb = max((cadj[x] & cadj[y]).bit_count() for x in range(N) for y in range(x+1, N) if not (g[x] >> y & 1))
        res.append((c4free, nok2n, mcc, degmin, mb <= q*q-q-3))
    wit = sum(1 for r in res if r[0] and r[1])
    print(f"q={q} (mod 4 = {q%4}): LLP deletion = {kind}; {len(res)} choice(s); N={N0-3}, n={n}; "
          f"witness for K_(2,n): {wit}/{len(res)}; max common non-nbrs={sorted(set(r[2] for r in res))} (need <= {n-1}); "
          f"min degree={sorted(set(r[3] for r in res))}; no B_(q^2-q-2) in complement (their claim): {all(r[4] for r in res)}", flush=True)
