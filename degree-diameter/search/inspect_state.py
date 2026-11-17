#!/usr/bin/env python3
"""Describe a saved state: degrees, the pairs that are too far apart, and how far.
Usage: inspect_state.py STATE K"""
import sys
from collections import deque
lines = open(sys.argv[1]).read().split("\n"); k = int(sys.argv[2])
d, b, g = map(int, lines[0].split()); D = d * b
mate = []; volt = []
for a in range(D):
    x, y = map(int, lines[1 + a].split()); mate.append(x); volt.append(y)
n = b * g
adj = [set() for _ in range(n)]
for a in range(D):
    i, j, s = a // d, mate[a] // d, volt[a]
    for x in range(g):
        u, v = i * g + x, j * g + (x + s) % g
        if u != v:
            adj[u].add(v); adj[v].add(u)
degs = sorted(len(a) for a in adj)
print(f"shape: degree {d}, base {b}, cycle {g}, vertices {n}; degrees min {degs[0]} max {degs[-1]}; semi-edges at base vertices {[a//d for a in range(D) if mate[a]==a]}")
base_edges = sorted(set((min(a // d, mate[a] // d), max(a // d, mate[a] // d)) for a in range(D)))
loops = [e for e in base_edges if e[0] == e[1]]
print("base graph loops at:", [e[0] for e in loops])
far = []
ecc = []
for i in range(b):
    s = i * g
    dist = [-1] * n; dist[s] = 0; q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] < 0:
                dist[v] = dist[u] + 1; q.append(v)
    ecc.append(max(dist))
    hist = {}
    for v in range(n):
        hist[dist[v]] = hist.get(dist[v], 0) + 1
        if dist[v] > k or dist[v] < 0:
            far.append((i, v // g, v % g, dist[v]))
    if i < 3:
        print(f"  from base {i}: vertices at each distance {[hist.get(t, 0) for t in range(max(hist) + 1)]}")
print("eccentricity of each base vertex:", ecc)
print(f"far pairs (source base, target base, target position, distance): {len(far)}")
for f in far:
    print("  ", f)
