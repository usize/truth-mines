#!/usr/bin/env python3
"""Tests for mycheck.py: internal consistency, published examples, damaged files."""
import sys, os, random, itertools, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mycheck as mc

random.seed(12345)
def rows_from_edges(N, edges):
    M = [["0"]*N for _ in range(N)]
    for a, b in edges:
        M[a][b] = M[b][a] = "1"
    return ["".join(r) for r in M]

def verdict_fast(rows, n):
    A = mc.route_A(rows)
    return A["max_cn"] <= 1, A["max_cc"] <= n-1

def verdict_B(rows, n):
    c4, mcc, _ = mc.route_B(rows)
    return c4 is None, mcc <= n-1

# 1. routes A, B, C agree on random small graphs -------------------------
cnt = 0
for N in range(4, 9):
    for trial in range(300):
        p = random.random()
        edges = [(a, b) for a in range(N) for b in range(a+1, N) if random.random() < p]
        rows = rows_from_edges(N, edges)
        for n in range(1, N-1):
            fa = verdict_fast(rows, n)
            fb = verdict_B(rows, n)
            fc = (not mc.brute_has_C4(rows), not mc.brute_complement_has_K2n(rows, n))
            assert fa == fb == fc, (N, edges, n, fa, fb, fc)
            cnt += 1
print(f"[1] routes A/B/C agree on {cnt} (random graph, n) instances")

# 2. exhaustive: published small values R(C4,K_{2,2})=6, R(C4,K_{2,3})=8 (DS1 Table IVb)
def any_witness(N, n):
    pairs = list(itertools.combinations(range(N), 2))
    found = 0
    for mask in range(1 << len(pairs)):
        edges = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
        rows = rows_from_edges(N, edges)
        a, b = verdict_fast(rows, n)
        if a and b:
            found += 1
    return found
w5 = any_witness(5, 2); w6 = any_witness(6, 2)
print(f"[2] labelled witnesses for (C4,K_2,2): N=5: {w5}, N=6: {w6}   (published R=6: expect >0 and 0)")
assert w5 > 0 and w6 == 0
w6 = any_witness(6, 3)
print(f"    labelled witnesses for (C4,K_2,3): N=6: {w6}   (published R=8, so N=6 must have some)")
assert w6 > 0

# 3. published examples that should pass ---------------------------------
# 3a. C5: R(C4,C4)=6
c5 = rows_from_edges(5, [(i, (i+1) % 5) for i in range(5)])
assert verdict_fast(c5, 2) == (True, True); assert verdict_B(c5, 2) == (True, True)
print("[3a] C5 passes for n=2 (R(C4,K_2,2)=6)")
# 3b. Petersen graph for n=5: Harborth-Mengersen Thm 2: R(C4,K_{2,5}) = 11 via Petersen on 10 vertices
pet = [(i, (i+1) % 5) for i in range(5)] + [(i, i+5) for i in range(5)] + [(5+i, 5+(i+2) % 5) for i in range(5)]
pet = rows_from_edges(10, pet)
assert verdict_fast(pet, 5) == (True, True); assert verdict_B(pet, 5) == (True, True)
assert verdict_fast(pet, 4)[1] is False
print("[3b] Petersen graph passes for n=5 (R(C4,K_2,5)=11 [HaMe4]) and fails for n=4")
# 3c. Erdos-Renyi polarity graph ER(q), q prime: H-M Thm 2 third case:
#     ER(q) has no C4 and complement has no K_{2,q^2-q+1}  => R(C4,K_{2,q^2-q+1}) >= q^2+q+2
def ER_prime(q):
    pts = []
    for x in range(q):
        for y in range(q):
            for z in range(q):
                v = (x, y, z)
                if v == (0, 0, 0): continue
                # normalise: first non-zero coordinate = 1
                f = next(c for c in v if c)
                if f == 1: pts.append(v)
    assert len(pts) == q*q+q+1
    edges = [(i, j) for i in range(len(pts)) for j in range(i+1, len(pts))
             if sum(a*b for a, b in zip(pts[i], pts[j])) % q == 0]
    return pts, edges
for q in (2, 3, 5, 7, 11):
    pts, edges = ER_prime(q)
    rows = rows_from_edges(len(pts), edges)
    n = q*q-q+1
    assert verdict_fast(rows, n) == (True, True), q
    assert verdict_fast(rows, n-1) == (True, False), q     # tight
    if q <= 7: assert verdict_B(rows, n) == (True, True)
    print(f"[3c] ER({q}) on {len(pts)} vertices passes for n={n} (published R(C4,K_2,{n})={n+2*q+1}), fails for n={n-1}")
# 3d. H-M Thm 2 second case s=q-1: ER(q) minus an absolute vertex u and one neighbour v: n=q^2-q, N=q^2+q-1
for q in (3, 5, 7):
    pts, edges = ER_prime(q)
    N0 = len(pts)
    deg = [0]*N0
    for a, b in edges: deg[a] += 1; deg[b] += 1
    u = next(i for i in range(N0) if deg[i] == q)
    v = next(b if a == u else a for a, b in edges if u in (a, b))
    keep = [i for i in range(N0) if i not in (u, v)]
    idx = {k: i for i, k in enumerate(keep)}
    rows = rows_from_edges(len(keep), [(idx[a], idx[b]) for a, b in edges if a in idx and b in idx])
    n = q*q-q
    assert verdict_fast(rows, n) == (True, True), q
    print(f"[3d] ER({q}) minus (absolute vertex + neighbour), {len(keep)} vertices, passes for n={n} (published R(C4,K_2,{n})={n+2*q})")
# 3e. the published value R(C4,K_{2,20}) = 30: q=5, n=20 instance of 3d above (N=29).  Covered by 3d.

# 4. damaged files must fail ---------------------------------------------
def write(rows):
    fd, p = tempfile.mkstemp(suffix=".txt"); os.close(fd)
    open(p, "w").write("\n".join(rows) + "\n"); return p
pts, edges = ER_prime(5)
good = rows_from_edges(31, edges)
p = write(good); ok, info = mc.check(p, 21, direct=True); assert ok, info
ok, info = mc.check(p, 20, direct=True); assert not ok
# 4a add one edge (creates a C4)
i, j = next((i, j) for i in range(31) for j in range(i+1, 31) if good[i][j] == "0")
bad = [list(r) for r in good]; bad[i][j] = bad[j][i] = "1"; bad = ["".join(r) for r in bad]
ok, info = mc.check(write(bad), 21, direct=True); assert not ok and not info["no_C4"]
print("[4a] ER(5) + one extra edge: FAIL (C4 found:", info["routeB_C4"], ")")
# 4b remove one edge (creates K_{2,21} in complement)
i, j = edges[7]
bad = [list(r) for r in good]; bad[i][j] = bad[j][i] = "0"; bad = ["".join(r) for r in bad]
ok, info = mc.check(write(bad), 21, direct=True); assert not ok and not info["no_K2n_in_complement"]
print("[4b] ER(5) - one edge: FAIL (pair with", info["max_cc"], "common non-neighbours)")
# 4c asymmetric
bad = [list(r) for r in good]; bad[0][5] = "1" if bad[0][5] == "0" else "0"; bad = ["".join(r) for r in bad]
ok, info = mc.check(write(bad), 21); assert not ok and "asymmetric" in info["error"]
print("[4c] asymmetric matrix: FAIL (", info["error"], ")")
# 4d loop
bad = [list(r) for r in good]; bad[3][3] = "1"; bad = ["".join(r) for r in bad]
ok, info = mc.check(write(bad), 21); assert not ok and "loop" in info["error"]
print("[4d] loop on diagonal: FAIL")
# 4e ragged / truncated
bad = good[:-1]
ok, info = mc.check(write(bad), 21); assert not ok
print("[4e] truncated file: FAIL (", info["error"], ")")
bad = list(good); bad[2] = bad[2][:-1] + "2"
ok, info = mc.check(write(bad), 21); assert not ok
print("[4f] non 0/1 character: FAIL (", info["error"], ")")
print("ALL TESTS PASSED")
