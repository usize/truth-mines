#!/usr/bin/env python3
"""
Item 13: test the explicit triangle recipe of PROOF.md for every odd prime power q in a range.
  q = 3 mod 4: T = {e1,e2,e3}.
  q = 1 mod 4: a with a.a = nu (non-square), b in a^perp with b.b = nu, c = a x b.
For each q: check hypotheses (non-absolute, mutually orthogonal, <=1 secant polar) and then run the
generic witness test (no C4; complement has no K_{2,q^2-q-1}) on ER_q - T.  Own GF(q) code.
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from er_theorem_test import GF, build_ER, induced, witness_ok, prime_power

def normalize(F, v):
    # scale so that first non-zero coordinate is 1
    f = next(c for c in v if c)
    inv = next(x for x in range(1, F.q) if F.mul[f][x] == 1)
    return tuple(F.mul[inv][c] for c in v)

lo, hi = int(sys.argv[1]), int(sys.argv[2])
for q in range(lo, hi+1):
    if q % 2 == 0 or prime_power(q) is None: continue
    t0 = time.time()
    F = GF(q); pts, adj, absolute = build_ER(F); N0 = len(pts)
    index = {p: i for i, p in enumerate(pts)}
    n = q*q - q - 1
    absmask = sum(1 << i for i in range(N0) if absolute[i])
    if q % 4 == 3:
        T = [index[(1, 0, 0)], index[(0, 1, 0)], index[(0, 0, 1)]]
    else:
        nonsq = [x for x in range(1, q) if x not in F.squares]
        cand = [i for i in range(N0) if F.dot(pts[i], pts[i]) in nonsq]          # square class is projectively well defined
        a = cand[0]
        nb = [j for j in range(N0) if adj[a] >> j & 1 and F.dot(pts[j], pts[j]) in nonsq]
        assert nb, "no b with non-square norm on a^perp"
        b = nb[0]
        common = adj[a] & adj[b]; c = common.bit_length() - 1
        assert common == 1 << c
        T = [a, b, c]
    a, b, c = T
    assert not any(absolute[v] for v in T)
    assert adj[a] >> b & 1 and adj[b] >> c & 1 and adj[a] >> c & 1
    nsec = sum(1 for v in T if adj[v] & absmask)
    assert nsec <= 1, "recipe triangle violates the hypothesis"
    keep = [v for v in range(N0) if v not in T]
    g = induced(adj, keep)
    c4free, nok2n, mcn, mcc = witness_ok(g, n)
    print(f"q={q:4d} mod4={q%4} p^k={prime_power(q)} N={len(keep)} n={n} secant polars in T={nsec} "
          f"max common nbrs={mcn} max common non-nbrs={mcc} (need <= {n-1}) -> "
          f"{'WITNESS: R(C4,K_(2,%d)) >= %d = n+2q' % (n, len(keep)+1) if c4free and nok2n else 'FAIL'}  [{time.time()-t0:.0f}s]", flush=True)
    assert c4free and nok2n
