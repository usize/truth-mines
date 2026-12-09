#!/usr/bin/env python3
"""Are the claim's matrices literally the same as (or row/column permutations of) the earlier repo's?
Cheap invariants only: identical text; sorted row sums; sorted column sums; multiset of pairwise row overlaps."""
import sys, os, re
from itertools import combinations
claim, prior = sys.argv[1], sys.argv[2]
def rd(p): return [l.strip() for l in open(p) if l.strip() and not l.startswith("#")]
def inv(rows):
    m, n = len(rows), len(rows[0])
    rs = sorted(r.count("1") for r in rows)
    cs = sorted(sum(r[j] == "1" for r in rows) for j in range(n))
    masks = [int(r, 2) for r in rows]
    po = sorted(bin(a & b).count("1") for a, b in combinations(masks, 2))
    return rs, cs, po
for fn in sorted(os.listdir(os.path.join(claim, "results"))):
    g = re.match(r"z33_(\d+)x(\d+)_(\d+)\.txt", fn)
    m, n, k = map(int, g.groups())
    a = rd(os.path.join(claim, "results", fn)); b = rd(os.path.join(prior, f"Z_{m}_{n}.txt"))
    kb = sum(r.count("1") for r in b)
    same = (a == b)
    ia, ib = inv(a), inv(b)
    print(f"({m},{n}) claim {k} prior {kb}: identical={same} same_row_sums={ia[0]==ib[0]} same_col_sums={ia[1]==ib[1]} same_pair_overlaps={ia[2]==ib[2]}")
