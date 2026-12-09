#!/usr/bin/env python3
"""Standalone checker (python3 only, no third-party packages, no code shared with the search).

usage:  python3 check.py                # checks every line of MANIFEST.txt
        python3 check.py FILE n         # checks one graph file

A file is an N x N 0/1 adjacency matrix, one row per line.  For "FILE n" we verify
  (1) symmetric, zero diagonal;
  (2) G has no C4:  no two distinct vertices have >= 2 common neighbours;
  (3) the complement of G has no K_{2,n}: no two distinct vertices u,v have >= n common
      non-neighbours (vertices w != u,v adjacent to neither u nor v in G).
Then the 2-colouring (G red, complement blue) of K_N shows R(C4, K_{2,n}) >= N+1.
For information we also print the Harborth-Mengersen upper bound
  U(n) = n+2q-1 (s=1, n not in {2,5,37,3137}),  n+2q (2<=s<=q-1 or n in that set),  n+2q+1 (otherwise)
with q = ceil(sqrt(n)), s = n-(q-1)^2   [Australas. J. Combin. 13 (1996) 119-128, Theorem 1].
"""
import sys, math

def popcount(x): return bin(x).count("1")

def check(fn, n):
    rows = [l.strip() for l in open(fn) if l.strip()]
    N = len(rows)
    assert all(len(r) == N and set(r) <= {"0", "1"} for r in rows), "not a square 0/1 matrix"
    adj = [int(r[::-1], 2) for r in rows]          # bit j of adj[i] == entry (i,j)
    for i in range(N):
        assert not (adj[i] >> i) & 1, "loop at %d" % i
        for j in range(i + 1, N):
            assert ((adj[i] >> j) & 1) == ((adj[j] >> i) & 1), "asymmetric at %d,%d" % (i, j)
    full = (1 << N) - 1
    max1 = max2 = 0
    for u in range(N):
        au = adj[u]; cu = full & ~au
        for v in range(u + 1, N):
            m = ~((1 << u) | (1 << v)) & full
            c1 = popcount(au & adj[v] & m)
            c2 = popcount(cu & (full & ~adj[v]) & m)
            if c1 > max1: max1 = c1
            if c2 > max2: max2 = c2
    ok = max1 <= 1 and max2 <= n - 1
    return N, sum(popcount(a) for a in adj) // 2, max1, max2, ok

def hm_upper(n):
    q = math.isqrt(n - 1) + 1 if n > 1 else 1      # ceil(sqrt(n))
    while (q - 1) ** 2 >= n: q -= 1
    while q * q < n: q += 1
    s = n - (q - 1) ** 2
    if s == 1 and n not in (2, 5, 37, 3137): return n + 2 * q - 1
    if (2 <= s <= q - 1) or n in (2, 5, 37, 3137): return n + 2 * q
    return n + 2 * q + 1

def main():
    jobs = []
    if len(sys.argv) == 3:
        jobs = [(sys.argv[1], int(sys.argv[2]))]
    else:
        import os
        base = os.path.dirname(os.path.abspath(__file__))
        for l in open(os.path.join(base, "MANIFEST.txt")):
            l = l.strip()
            if l and not l.startswith("#"):
                f, n = l.split(); jobs.append((os.path.join(base, f), int(n)))
    allok = True
    for fn, n in jobs:
        N, E, m1, m2, ok = check(fn, n)
        print(f"{os.path.basename(fn) if 'os' in globals() else fn}: N={N} edges={E} maxcommon(G)={m1}(<=1) maxcommon(compl)={m2}(<={n-1}) "
              f"=> {'VALID' if ok else 'INVALID'}: R(C4,K_(2,{n})) >= {N+1}   [HM upper bound {hm_upper(n)}]")
        allok &= ok
    print("ALL VALID" if allok else "SOME INVALID")
    sys.exit(0 if allok else 1)
main()
