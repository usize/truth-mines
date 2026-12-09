#!/usr/bin/env python3
"""
Independent checker for lower-bound witnesses of R(C4, K_{2,n}).

Definition used (Radziszowski, Small Ramsey Numbers, DS1, Section 1):
  R(G,H) is the least N such that every red/blue colouring of the edges of K_N
  has a red copy of G or a blue copy of H (as subgraphs, not necessarily induced).
So a graph F on N vertices such that
  (a) F has no subgraph C4, and
  (b) the complement of F has no subgraph K_{2,n}
shows R(C4, K_{2,n}) >= N + 1.

Written from that definition only; the claim's own check.py was not opened
before this file produced its results.

Three independent test routes are implemented:
  route A  (bitsets)    : pair-by-pair common-neighbour counts with Python ints.
  route B  (direct)     : literal search working on the 0/1 strings.
                          C4: for each vertex b and each two neighbours a,c of b,
                          record the unordered pair {a,c}; a C4 a-b-c-d-a exists
                          iff some pair {a,c} is recorded from two different
                          middle vertices b,d.
                          K_{2,n} in the complement: for each unordered pair {x,y}
                          list the vertices z not in {x,y} with xz and yz both
                          NON-edges; a K_{2,n} with 2-side {x,y} exists iff there
                          are >= n such z.
  route C  (brute force): only for tiny graphs - enumerate every ordered 4-tuple
                          for C4 and every (pair, n-subset) for K_{2,n}; used to
                          validate routes A and B on small graphs.

Usage:  mycheck.py FILE n [--direct]   -> prints a report, exit status 0 iff OK
"""
import sys
from itertools import combinations, permutations


def read_matrix(path):
    """Read an N x N 0/1 matrix, one row per line. Strict: anything else is an error."""
    rows = []
    with open(path, "r") as f:
        for ln, line in enumerate(f, 1):
            s = line.strip()
            if s == "":
                continue
            s = s.replace(" ", "").replace(",", "")
            if set(s) - {"0", "1"}:
                raise ValueError(f"{path}: line {ln}: characters other than 0/1")
            rows.append(s)
    N = len(rows)
    if N == 0:
        raise ValueError("empty file")
    for i, r in enumerate(rows):
        if len(r) != N:
            raise ValueError(f"{path}: row {i} has length {len(r)}, expected {N}")
    return rows


def structural_problems(rows):
    """Symmetric, zero diagonal.  Returns list of problems (empty = fine)."""
    N = len(rows)
    probs = []
    for i in range(N):
        if rows[i][i] != "0":
            probs.append(f"loop at vertex {i}")
    for i in range(N):
        ri = rows[i]
        for j in range(i + 1, N):
            if ri[j] != rows[j][i]:
                probs.append(f"asymmetric at ({i},{j})")
                if len(probs) > 10:
                    return probs
    return probs


def to_bitsets(rows):
    return [int(r[::-1], 2) for r in rows]   # bit j of adj[i] <=> rows[i][j]=='1'


# ---------------------------------------------------------------- route A
def route_A(rows):
    """max #common neighbours in F and max #common neighbours in complement(F)."""
    N = len(rows)
    adj = to_bitsets(rows)
    full = (1 << N) - 1
    cadj = [(~adj[i]) & full & ~(1 << i) for i in range(N)]   # complement, no loops
    max_cn, cn_pair = -1, None
    max_cc, cc_pair = -1, None
    for x in range(N):
        ax, cx = adj[x], cadj[x]
        for y in range(x + 1, N):
            c = (ax & adj[y]).bit_count()
            if c > max_cn:
                max_cn, cn_pair = c, (x, y)
            # cadj[x] has bit x clear and cadj[y] has bit y clear, so the AND
            # never contains x or y: it is exactly the set of z outside {x,y}
            # non-adjacent (in F) to both.
            d = (cx & cadj[y]).bit_count()
            if d > max_cc:
                max_cc, cc_pair = d, (x, y)
    return dict(max_cn=max_cn, cn_pair=cn_pair, max_cc=max_cc, cc_pair=cc_pair)


# ---------------------------------------------------------------- route B
def route_B(rows):
    """Literal search on the strings; returns (a C4 or None, max_cc, pair)."""
    N = len(rows)
    nb = [[j for j in range(N) if rows[i][j] == "1"] for i in range(N)]
    seen = {}
    c4 = None
    for b in range(N):
        for a, c in combinations(nb[b], 2):
            key = (a, c)
            if key in seen and seen[key] != b:
                c4 = (a, seen[key], c, b)
                break
            seen[key] = b
        if c4:
            break
    if c4:
        a, b, c, d = c4
        assert len({a, b, c, d}) == 4
        assert rows[a][b] == rows[b][c] == rows[c][d] == rows[d][a] == "1"
    max_cc, cc_pair = -1, None
    for x in range(N):
        rx = rows[x]
        for y in range(x + 1, N):
            ry = rows[y]
            cnt = 0
            for z in range(N):
                if z != x and z != y and rx[z] == "0" and ry[z] == "0":
                    cnt += 1
            if cnt > max_cc:
                max_cc, cc_pair = cnt, (x, y)
    return c4, max_cc, cc_pair


# ---------------------------------------------------------------- route C
def brute_has_C4(rows):
    N = len(rows)
    for a, b, c, d in permutations(range(N), 4):
        if rows[a][b] == "1" and rows[b][c] == "1" and rows[c][d] == "1" and rows[d][a] == "1":
            return True
    return False


def brute_complement_has_K2n(rows, n):
    N = len(rows)
    for x, y in combinations(range(N), 2):
        others = [z for z in range(N) if z not in (x, y)]
        for S in combinations(others, n):
            if all(rows[x][z] == "0" and rows[y][z] == "0" for z in S):
                return True
    return False


# ---------------------------------------------------------------- driver
def check(path, n, direct=False, quiet=False):
    """Returns (ok, info dict)."""
    info = {"file": path, "n": n}
    try:
        rows = read_matrix(path)
    except Exception as e:
        info["error"] = str(e)
        return False, info
    N = len(rows)
    info["N"] = N
    probs = structural_problems(rows)
    if probs:
        info["error"] = "; ".join(probs[:5])
        return False, info
    degs = [r.count("1") for r in rows]
    info["edges"] = sum(degs) // 2
    info["degmin"], info["degmax"] = min(degs), max(degs)
    A = route_A(rows)
    info.update(A)
    no_c4 = A["max_cn"] <= 1
    no_k2n = A["max_cc"] <= n - 1
    info["no_C4"] = no_c4
    info["no_K2n_in_complement"] = no_k2n
    if direct:
        c4, mcc, pair = route_B(rows)
        info["routeB_C4"] = c4
        info["routeB_max_cc"] = mcc
        agree = ((c4 is None) == no_c4) and (mcc == A["max_cc"])
        info["routes_agree"] = agree
        if not agree:
            info["error"] = "ROUTES A AND B DISAGREE"
            return False, info
    ok = no_c4 and no_k2n
    info["lower_bound"] = N + 1 if ok else None
    return ok, info


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    direct = "--direct" in sys.argv
    if len(args) != 2:
        print(__doc__)
        sys.exit(2)
    path, n = args[0], int(args[1])
    ok, info = check(path, n, direct=direct)
    for k, v in info.items():
        print(f"  {k}: {v}")
    if ok:
        print(f"PASS: {path}: {info['N']} vertices, no C4, complement has no K_(2,{n})"
              f"  =>  R(C4,K_(2,{n})) >= {info['N']+1}")
    else:
        print(f"FAIL: {path} is NOT a witness for n={n}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
