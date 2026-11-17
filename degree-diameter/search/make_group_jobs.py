#!/usr/bin/env python3
"""Job file for sweep_lift.py: small bases over non-commuting groups, just above each record.

  make_group_jobs.py SECONDS PER_CELL SEED [d,k ...] > jobs/file.txt
For each cell: every (base size 4..12, group from groups.py) whose vertex count is 1 to 6 %
above the record; the PER_CELL combinations with the strongest groups and smallest orders are kept.
Records are the live table values on 2026-11-17.
"""
import sys
from groups import groups_of_order, base_groups

from make_group_jobs_records import RECORDS
seconds, per_cell, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cells = [tuple(map(int, c.split(","))) for c in sys.argv[4:]] or sorted(RECORDS)
print("# tag | degree | base | group | diameter | seconds | moves_per_run | seed | extra")
for (d, k) in cells:
    rec = RECORDS[(d, k)]
    cand = []
    for b in range(3, 13):
        for g in range(max(6, (rec // b) + 1), min(128, int(rec * 1.07) // b) + 1):
            n = b * g
            if n <= rec:
                continue
            strength = dict((spec, s) for s, spec in base_groups(g))
            for rank, spec in enumerate(groups_of_order(g, 3)):
                if (d * b) % 2 and g % 2:
                    continue                           # odd number of half-edges needs an element of order 2
                s = strength.get(spec.split("*")[0], 1)
                cand.append((-(s >= 3), n, rank, b, spec))
    cand.sort()
    seen = set()
    picked = []
    for _, n, rank, b, spec in cand:
        if (b, spec) in seen:
            continue
        seen.add((b, spec))
        picked.append((n, b, spec))
        if len(picked) >= per_cell:
            break
    for n, b, spec in picked:
        nm = spec.replace(":", "").replace(",", ".").replace("*", "x")
        extra = f"-T 1.5 -E 1.5 -H 400 -h 1.5 -n 3000000 -J 2 -B 2 -L logs/climbs_groups.log -O states/GA_d{d}k{k}_b{b}_{nm}_s{seed}.state"
        print(f"GA{d}.{k} | {d} | {b} | {spec} | {k} | {seconds} | 30000000 | {seed} | {extra}")
