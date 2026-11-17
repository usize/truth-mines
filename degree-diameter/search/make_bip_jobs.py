#!/usr/bin/env python3
"""Job file for the table of largest known BIPARTITE graphs (Combinatorics Wiki; values read 2026-11-17).

  make_bip_jobs.py TAG SEED MAXPCT NGROUPS d,k[:seconds] ... > jobs/file.txt

For each cell: every (even base size 2..20, group) whose vertex count is above the table value and at
most MAXPCT percent above it: the cyclic group plus the NGROUPS strongest catalogued groups of that
order. All jobs run lift with -A (bipartite: base vertices alternate sides).
"""
import sys
from groups import groups_of_order

BIP = {(3, 7): 168, (3, 8): 256, (3, 9): 506, (3, 10): 800,
       (4, 5): 160, (4, 7): 840, (4, 8): 2184,
       (5, 5): 336, (5, 7): 3110, (6, 5): 684, (7, 4): 346, (7, 5): 1134, (8, 5): 1710}
tag, seed, maxpct, ngroups = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
print("# tag | degree | base | group | diameter | seconds | moves_per_run | seed | extra")
for spec in sys.argv[5:]:
    cell, _, secs = spec.partition(":")
    d, k = map(int, cell.split(","))
    rec = BIP[(d, k)]
    jobs = []
    for n in range(rec + 1, int(rec * (1 + maxpct / 100)) + 1):
        for b in range(2, 21, 2):
            if n % b:
                continue
            g = n // b
            if g < 3 or g > 128:
                continue
            for grp in [f"cyc:{g}"] + list(groups_of_order(g, ngroups)):
                jobs.append((n, b, grp))
    for n, b, grp in sorted(set(jobs)):
        nm = grp.replace(":", "").replace(",", ".").replace("*", "x")
        extra = (f"-A -T 1.5 -E 1.5 -H 400 -h 1.5 -n 3000000 -J 2 -B 2 -L logs/climbs_{tag}.log "
                 f"-O states/{tag}_d{d}k{k}_b{b}_{nm}_s{seed}.state")
        g = grp.split(":")[1] if grp.startswith("cyc:") else grp
        print(f"{tag}{d}.{k} | {d} | {b} | {g} | {k} | {secs or 90} | 30000000 | {seed} | {extra}")
    print(f"# ({d},{k}): table {rec}, {len(set(jobs))} jobs", file=sys.stderr)
