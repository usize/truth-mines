#!/usr/bin/env python3
"""
Independent checker for lower-bound witnesses of R(C4, K_{2,n}).

Definition used (Radziszowski DS1, Sec. 1 and 3.3; Harborth-Mengersen 1996):
  R(G,H) = least N such that every red/blue colouring of the edges of K_N has a
  red copy of G or a blue copy of H (as a subgraph, not necessarily induced).
  Hence R(C4,K_{2,n}) >= N+1  iff there is a graph Gr on N vertices (red = Gr,
  blue = complement of Gr) such that
     (a) Gr contains no 4-cycle,   and
     (b) the complement of Gr contains no K_{2,n}, i.e. there are no two
         distinct vertices u,v and n further distinct vertices w_1..w_n
         (all different from u,v) with u w_i and v w_i all NON-edges of Gr.
         (the pair u,v itself may be an edge or a non-edge.)

Two independent methods are implemented:
  fast : bitset test.  (a) <=> every pair of distinct vertices has <=1 common
         neighbour.  (b) <=> every pair of distinct vertices u,v has <= n-1
         vertices w not in {u,v} that are adjacent to neither.
  slow : literal enumeration (only for small N): (a) enumerate all 4-tuples
         a,b,c,d of distinct vertices and test the cycle a-b-c-d-a;
         (b) for each pair u<v build the explicit list of w and compare with n.

Usage: mycheck.py FILE n [--slow]
Exit code 0 iff witness is accepted.
Written without looking at the claim's check.py.
"""
import sys
from itertools import combinations


def read_matrix(path):
    with open(path, 'r') as f:
        raw = f.read()
    lines = raw.split('\n')
    # allow exactly one trailing newline / trailing empty lines, nothing else
    while lines and lines[-1] == '':
        lines.pop()
    N = len(lines)
    problems = []
    rows = []
    for i, ln in enumerate(lines):
        if ln.endswith('\r'):
            ln = ln[:-1]
        if len(ln) != N:
            problems.append(f"row {i} has length {len(ln)} != {N}")
        if set(ln) - {'0', '1'}:
            problems.append(f"row {i} has characters other than 0/1")
        rows.append(ln)
    return N, rows, problems


def check(path, n, slow=False, verbose=True):
    N, rows, problems = read_matrix(path)
    if problems:
        return False, {"N": N, "problems": problems[:5]}
    # structural checks
    for i in range(N):
        if rows[i][i] != '0':
            return False, {"N": N, "problems": [f"loop at {i}"]}
    for i in range(N):
        ri = rows[i]
        for j in range(i + 1, N):
            if ri[j] != rows[j][i]:
                return False, {"N": N, "problems": [f"asymmetric at {i},{j}"]}
    # bitsets: bit j of adj[i] set iff i~j
    adj = [0] * N
    for i in range(N):
        b = 0
        ri = rows[i]
        for j in range(N):
            if ri[j] == '1':
                b |= 1 << j
        adj[i] = b
    full = (1 << N) - 1
    deg = [bin(a).count('1') for a in adj]
    edges = sum(deg) // 2
    max_common_nb = 0
    max_common_non = 0
    worst_c4 = None
    worst_k2n = None
    for u in range(N):
        au = adj[u]
        nu = full & ~au
        for v in range(u + 1, N):
            av = adj[v]
            c = bin(au & av).count('1')
            if c > max_common_nb:
                max_common_nb = c
                worst_c4 = (u, v)
            # common non-neighbours other than u,v
            non = nu & ~av & ~(1 << u) & ~(1 << v)
            k = bin(non).count('1')
            if k > max_common_non:
                max_common_non = k
                worst_k2n = (u, v)
    c4_free = max_common_nb <= 1
    k2n_free = max_common_non <= n - 1
    info = {"N": N, "n": n, "edges": edges, "mindeg": min(deg), "maxdeg": max(deg),
            "max_common_neighbours": max_common_nb, "max_common_nonneighbours": max_common_non,
            "c4_free": c4_free, "complement_K2n_free": k2n_free,
            "worst_pair_c4": worst_c4, "worst_pair_k2n": worst_k2n}
    ok = c4_free and k2n_free
    if slow:
        A = [[1 if ch == '1' else 0 for ch in r] for r in rows]
        # literal C4 search: a-b-c-d-a with a the smallest label, b<d
        found_c4 = None
        for a in range(N):
            nba = [x for x in range(N) if A[a][x]]
            for b, d in combinations(nba, 2):
                for c in range(N):
                    if c != a and c != b and c != d and A[b][c] and A[c][d]:
                        found_c4 = (a, b, c, d)
                        break
                if found_c4:
                    break
            if found_c4:
                break
        found_k = None
        for u, v in combinations(range(N), 2):
            ws = [w for w in range(N) if w != u and w != v and not A[u][w] and not A[v][w]]
            if len(ws) >= n:
                found_k = (u, v, len(ws))
                break
        info["slow_c4"] = found_c4
        info["slow_k2n"] = found_k
        slow_ok = (found_c4 is None) and (found_k is None)
        if slow_ok != ok:
            info["DISAGREEMENT_fast_vs_slow"] = True
            ok = False
    return ok, info


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    slow = '--slow' in sys.argv
    path, n = args[0], int(args[1])
    ok, info = check(path, n, slow)
    print(("ACCEPT" if ok else "REJECT"), path, info)
    if ok:
        print(f"  => R(C4,K_2,{n}) >= {info['N'] + 1}")
    sys.exit(0 if ok else 1)
