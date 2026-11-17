#!/usr/bin/env python3
"""Build the 624-vertex graph of degree 3 and diameter 9 from its description.

This script uses nothing from the search code. It is the whole construction:

  The group G has 48 elements (u, v), u in Z_16, v in Z_3, multiplied by
        (u, v) * (u', v') = (u + u' mod 16,  v * 2^u' + v' mod 3).
  (Z_16 acts on Z_3 by inversion: 2^u' is 1 or 2 = -1 mod 3. G is Z_3 x| Z_16.)

  The graph has 13 * 48 = 624 vertices (i, x): i in 0..12, x in G.
  Each row (i, j, (u, v)) of LINKS joins (i, x) to (j, x * (u, v)) for every x in G.
  The last row joins (10, x) to (10, x * (8, 0)); (8, 0) is the only element of order 2.

Run:  python3 construct.py > graph_d3_k9_n624.edges
Vertex (i, (u, v)) is written as the number 48*i + 3*u + v.
"""
LINKS = [
    (0, 10, (6, 1)), (0, 1, (4, 2)), (0, 5, (9, 0)), (1, 11, (10, 1)), (1, 9, (2, 0)),
    (2, 3, (15, 0)), (2, 12, (6, 0)), (2, 8, (14, 1)), (3, 9, (11, 2)), (3, 12, (3, 1)),
    (4, 7, (15, 2)), (4, 11, (15, 1)), (4, 7, (4, 0)), (5, 6, (3, 0)), (5, 8, (7, 2)),
    (6, 10, (1, 2)), (6, 7, (6, 1)), (8, 11, (7, 1)), (9, 12, (11, 2)),
    (10, 10, (8, 0)),
]


def mul(x, y):
    (u, v), (u2, v2) = x, y
    return ((u + u2) % 16, (v * pow(2, u2, 3) + v2) % 3)


def number(i, x):
    return 48 * i + 3 * x[0] + x[1]


G = [(u, v) for u in range(16) for v in range(3)]
edges = set()
for i, j, s in LINKS:
    for x in G:
        a, b = number(i, x), number(j, mul(x, s))
        if a != b:
            edges.add((min(a, b), max(a, b)))
for a, b in sorted(edges):
    print(a, b)
