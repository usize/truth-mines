#!/usr/bin/env python3
"""Sanity check of the definition used by my checker: exhaustive maximum number of ones of an
m x n 0/1 matrix with no all-ones 3x3 submatrix, for tiny m,n; compare with Tan's Table 3
(arXiv:2203.02283): z3(3,3)=8, z3(3,4)=10, z3(3,5)=12, z3(3,6)=14, z3(4,4)=13, z3(4,5)=16."""
from itertools import combinations, product
def zmax(m, n):
    best = 0
    for rows in product(range(1 << n), repeat=m):
        if any(bin(rows[a] & rows[b] & rows[c]).count("1") >= 3 for a, b, c in combinations(range(m), 3)):
            continue
        best = max(best, sum(bin(r).count("1") for r in rows))
    return best
exp = {(3,3):8,(3,4):10,(3,5):12,(3,6):14,(4,4):13,(4,5):16}
ok = True
for (m, n), e in exp.items():
    v = zmax(m, n); ok &= (v == e)
    print(f"z({m},{n};3,3) exhaustive = {v}, Tan table = {e}  {'ok' if v==e else 'MISMATCH'}")
print("SMALL EXHAUSTIVE ALL MATCH" if ok else "MISMATCH")
