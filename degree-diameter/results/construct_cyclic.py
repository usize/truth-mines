#!/usr/bin/env python3
"""Build a graph from a rules file (cyclic lift) and print its edge list. No dependencies.

Rules file: comment lines start with #; then "b g"; then one rule per line "i j s":
join vertex (i, x) to vertex (j, x + s mod g) for every x in 0..g-1. Vertex (i, x) is numbered g*i + x.

Usage: construct_cyclic.py RULES > graph.edges
"""
import sys
rows = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
b, g = map(int, rows[0])
edges = set()
for i, j, s in (map(int, r) for r in rows[1:]):
    for x in range(g):
        u, v = g * i + x, g * j + (x + s) % g
        if u != v:
            edges.add((min(u, v), max(u, v)))
for u, v in sorted(edges):
    print(u, v)
