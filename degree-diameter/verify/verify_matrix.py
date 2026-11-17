#!/usr/bin/env python3
"""A third check, by a different method: no search queue at all.

Each vertex gets one big integer whose bits say which vertices it can reach so far.
One step: "what I can reach" becomes "what I or my neighbours could reach". After k
steps every integer must be all ones; after k-1 steps at least one must not be (so the
diameter is exactly k, not smaller).

Usage: verify_matrix.py FILE.edges
"""
import sys
edges = set()
for line in open(sys.argv[1]):
    p = line.split()
    if len(p) == 2:
        a, b = int(p[0]), int(p[1])
        assert a != b, "loop"
        edges.add((min(a, b), max(a, b)))
labels = sorted({v for e in edges for v in e})
idx = {v: i for i, v in enumerate(labels)}
n = len(labels)
nb = [[] for _ in range(n)]
for a, b in edges:
    nb[idx[a]].append(idx[b]); nb[idx[b]].append(idx[a])
full = (1 << n) - 1
reach = [1 << i for i in range(n)]
steps = 0
while any(r != full for r in reach):
    new = []
    for i in range(n):
        r = reach[i]
        for j in nb[i]:
            r |= reach[j]
        new.append(r)
    if new == reach:
        print(f"vertices {n}  edges {len(edges)}  max degree {max(map(len, nb))}  NOT CONNECTED"); sys.exit(1)
    reach = new; steps += 1
print(f"vertices {n}  edges {len(edges)}  min degree {min(map(len, nb))}  max degree {max(map(len, nb))}  diameter {steps}")
