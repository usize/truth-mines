#!/usr/bin/env python3
"""Job file for sweep_lift.py: very small bases over every catalogued group, just above each record.

  make_small_base_jobs.py TAG SECONDS SEED MAXPCT [d,k ...] > jobs/file.txt

Why: the 2-short result at (7,3) came from only 3 base vertices over a group of order 60. At small
diameters the group has to do the work, the base graph is tiny, and one evaluation costs a few
hundred word operations, so a short run already says a lot. This scans, for each cell, every
(base size 2..6, group) whose vertex count is above the record and at most MAXPCT percent above it:
all catalogued non-commuting groups of that order (search/groups.py) plus the cyclic group.
Records are the live table values on 2026-11-17 (same table as make_group_jobs.py).
"""
import sys
from groups import groups_of_order
from make_group_jobs_records import RECORDS

tag, seconds, seed, maxpct = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
cells = [tuple(map(int, c.split(","))) for c in sys.argv[5:]] or sorted(RECORDS)
print("# tag | degree | base | group | diameter | seconds | moves_per_run | seed | extra")
for (d, k) in cells:
    rec = RECORDS[(d, k)]
    n_jobs = 0
    for b in range(2, 7):
        for g in range(rec // b + 1, min(128, int(rec * (1 + maxpct / 100)) // b) + 1):
            if (d * b) % 2 and g % 2:
                continue                               # odd number of half-edges needs an element of order 2
            specs = list(groups_of_order(g, 8))
            if f"cyc:{g}" not in specs:
                specs.append(f"cyc:{g}")
            for spec in specs:
                nm = spec.replace(":", "").replace(",", ".").replace("*", "x")
                extra = (f"-T 1.5 -E 1.5 -H 400 -h 1.5 -n 3000000 -J 2 -B 2 -L logs/climbs_{tag}.log "
                         f"-O states/{tag}_d{d}k{k}_b{b}_{nm}_s{seed}.state")
                print(f"{tag}{d}.{k} | {d} | {b} | {spec} | {k} | {seconds} | 30000000 | {seed} | {extra}")
                n_jobs += 1
    print(f"# ({d},{k}): record {rec}, {n_jobs} jobs", file=sys.stderr)
