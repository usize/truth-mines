#!/usr/bin/env python3
"""Which pairs are still too far apart in a saved state over a group meta:n,m,a?

Usage: inspect_meta_state.py STATE n m a K
Elements are numbered u*n + v, with (u,v)(u',v') = (u+u' mod m, v*a^u' + v' mod n), as in groups.h.
Prints each far pair as  base i -> base j, element (u,v), distance  and a note if the element is central.
"""
import sys
from collections import deque
path, n, m, a, K = sys.argv[1], *map(int, sys.argv[2:6])
g = n * m
def mul(x, y):
    u, v, u2, v2 = x // n, x % n, y // n, y % n
    return ((u + u2) % m) * n + (v * pow(a, u2, n) + v2) % n
lines = open(path).read().split("\n")
d, b, g_ = map(int, lines[0].split()[:3])
assert g_ == g
darts = [tuple(map(int, l.split())) for l in lines[1:1 + d * b]]
adj = {}
for i in range(b):
    for x in range(g):
        adj[(i, x)] = []
for t, (mate, s) in enumerate(darts):
    i, j = t // d, mate // d
    for x in range(g):
        y = mul(x, s)
        if (i, x) != (j, y):
            adj[(i, x)].append((j, y))
central = [x for x in range(g) if all(mul(x, y) == mul(y, x) for y in range(g))]
links = {}
for t, (mate, s) in enumerate(darts):
    key = tuple(sorted((t // d, mate // d))) if mate != t else ("semi", t // d)
    links[key] = links.get(key, 0) + (1 if mate == t else 0.5)
print("wiring (base pair: links):", {k: int(v) for k, v in links.items()}, " centre:", [(x // n, x % n) for x in central])
for i in range(b):
    dist = {(i, 0): 0}; q = deque([(i, 0)])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1; q.append(w)
    prof = {}
    for w, dd in dist.items(): prof[dd] = prof.get(dd, 0) + 1
    far = [(w, dd) for w, dd in dist.items() if dd > K]
    print(f"from base {i}: distance profile {sorted(prof.items())}")
    for (j, x), dd in far:
        print(f"   far: base {i} -> base {j}, element ({x // n},{x % n}), distance {dd}" + ("  [central]" if x in central else ""))
