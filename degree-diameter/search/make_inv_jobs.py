#!/usr/bin/env python3
"""Job file: the family that produced the 624-vertex graph, applied to other cells.

The group there is Z_3 extended by Z_16 acting by inversion. Its relatives are Z_m x| Z_(2^k)
where the cyclic 2-group inverts part (or all) of Z_m, and the generalized quaternion groups.
For each cell, list every (base size, such group) whose vertex count is just above the record.

  make_inv_jobs.py TAG SECONDS SEED LO HI d,k:record [d,k:record ...]
LO, HI: allowed range of vertices as a fraction of the record (e.g. 1.0 1.08).
"""
import sys
from math import gcd

tag, seconds, seed, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])


def inv_groups(order):
    """Descriptions of Z_m x| Z_(2^k) (order m * 2^k = order, k >= 2) with a an involution mod m."""
    out = []
    k = 0; m = order
    while m % 2 == 0:
        m //= 2; k += 1
    if k < 2:
        return out
    if m == 1:
        out.append(f"dic:{order // 4}")
        return out
    for kk in range(2, k + 1):                     # split off 2^kk as the acting cyclic group; the rest stays in Z_M
        M = order // (2 ** kk)
        for a in range(2, M):
            if gcd(a, M) == 1 and a * a % M == 1:
                out.append(f"meta:{M},{2 ** kk},{a}")
    return out


print("# tag | degree | base | group | diameter | seconds | moves_per_run | seed | extra")
for cell in sys.argv[6:]:
    dk, rec = cell.split(":"); d, k = map(int, dk.split(",")); rec = int(rec)
    rows = []
    for n in range(int(rec * lo) + 1, int(rec * hi) + 1):
        for b in range(3, 28):
            if n % b:
                continue
            o = n // b
            if o > 128 or o < 8:
                continue
            for spec in inv_groups(o):
                rows.append((n, abs(b - 12), b, spec))
    rows.sort()
    for n, _, b, spec in rows:
        nm = spec.replace(":", "").replace(",", ".").replace("*", "x")
        extra = f"-T 1.5 -E 1.5 -H 400 -h 1.5 -n 3000000 -J 2 -B 2 -L logs/climbs_inv.log -O states/{tag}_d{d}k{k}_b{b}_{nm}.state"
        print(f"{tag}{d}.{k} | {d} | {b} | {spec} | {k} | {seconds} | 30000000 | {seed} | {extra}")
