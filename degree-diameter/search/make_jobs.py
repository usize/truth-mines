#!/usr/bin/env python3
"""Write a job file for sweep_lift.py: every (base, cycle) shape whose product is one of the
requested orders.   make_jobs.py TAG DEGREE DIAMETER SECONDS MOVES SEEDS BMIN BMAX N1 N2 ...
SEEDS is a comma list. A shape needs cycle <= 64, and an even cycle if degree*base is odd."""
import sys
tag, d, k, seconds, moves, seeds, bmin, bmax = sys.argv[1:9]
d, bmin, bmax = int(d), int(bmin), int(bmax)
print("# tag | degree | base | cycle | diameter | seconds | moves_per_run | seed")
for n in map(int, sys.argv[9:]):
    for g in range(3, 65):
        if n % g:
            continue
        b = n // g
        if b < bmin or b > bmax:
            continue
        if (d * b) % 2 and g % 2:
            continue
        for s in seeds.split(","):
            print(f"{tag} | {d} | {b} | {g} | {k} | {seconds} | {moves} | {s}")
