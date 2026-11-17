#!/usr/bin/env python3
"""Job file for a broad first pass: for every small cell of the table, a few lift shapes just
above the current record. Shapes use 6 to 16 base vertices (the range that climbed best at
degree 3, diameter 9) and a cycle of at most 128.
  make_allcells.py SECONDS SHAPES_PER_CELL SEED > jobs/file.txt
Records are the live table values on 2026-11-17."""
import sys
seconds, per_cell, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3]
RECORDS = {
    (3, 6): 132, (3, 7): 208, (3, 8): 360, (3, 9): 600, (3, 10): 1250,
    (4, 3): 41, (4, 4): 104, (4, 5): 364, (4, 6): 760, (4, 7): 1344,
    (5, 3): 72, (5, 4): 252, (5, 5): 660,
    (6, 3): 126, (6, 4): 441, (6, 5): 1518,
    (7, 3): 176, (7, 4): 684,
    (8, 2): 57, (8, 3): 253, (8, 4): 1100,
    (9, 2): 74, (9, 3): 585, (9, 4): 1775,
    (10, 2): 91, (10, 3): 650,
    (11, 2): 106, (11, 3): 715,
    (12, 2): 133, (12, 3): 810,
    (13, 2): 162, (13, 3): 975,
    (14, 2): 183, (14, 3): 1214,
    (15, 2): 190, (15, 3): 1620,
    (16, 2): 216, (16, 3): 1920,
}
print("# tag | degree | base | cycle | diameter | seconds | moves_per_run | seed | extra")
for (d, k), rec in sorted(RECORDS.items()):
    shapes = []
    for n in range(rec + 1, int(rec * 1.06) + 3):
        for b in range(6, 17):
            if n % b:
                continue
            g = n // b
            if g < 3 or g > 128:
                continue
            if (d * b) % 2 and g % 2:
                continue
            shapes.append((n, abs(b - 10), b, g))
    shapes.sort()
    seen_n = {}
    picked = []
    for n, _, b, g in shapes:                     # smallest orders first, at most two shapes per order
        if seen_n.get(n, 0) >= 2:
            continue
        seen_n[n] = seen_n.get(n, 0) + 1
        picked.append((n, b, g))
        if len(picked) >= per_cell:
            break
    for n, b, g in picked:
        print(f"A{d}.{k} | {d} | {b} | {g} | {k} | {seconds} | 30000000 | {seed} | -T 1.5 -E 1.5 -H 400 -h 1.5 -n 3000000 -J 2 -B 2 -O states/A_d{d}k{k}_b{b}g{g}_s{seed}.state -L logs/climbs_all.log")
