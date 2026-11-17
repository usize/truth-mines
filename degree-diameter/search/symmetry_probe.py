#!/usr/bin/env python3
"""Estimate the symmetry classes of a graph without any group-theory library.

Colour every vertex by how many vertices sit at each distance from it, then refine:
two vertices keep the same colour only if their neighbours' colours match. Vertices
that can be swapped by a symmetry always end with the same colour, so the number of
colours is a lower bound on the number of symmetry classes (and usually equal to it).

Usage: symmetry_probe.py FORMAT FILE     (formats as in verify.py)
"""
import sys
from collections import deque, Counter
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/verify")
from verify import read_graph

g = read_graph(sys.argv[1], sys.argv[2])
verts = sorted(g)
n = len(verts)
color = {}
girths = Counter()
for s in verts:
    dist = {s: 0}; par = {s: None}; q = deque([s]); girth = 10**9
    while q:
        u = q.popleft()
        for v in g[u]:
            if v not in dist:
                dist[v] = dist[u] + 1; par[v] = u; q.append(v)
            elif par[u] != v:
                girth = min(girth, dist[u] + dist[v] + 1)
    hist = Counter(dist.values())
    color[s] = (tuple(hist[t] for t in range(max(hist) + 1)), girth)
    girths[girth] += 1
ids = {c: i for i, c in enumerate(sorted(set(color.values())))}
col = {v: ids[color[v]] for v in verts}
while True:
    sig = {v: (col[v], tuple(sorted(col[u] for u in g[v]))) for v in verts}
    ids = {c: i for i, c in enumerate(sorted(set(sig.values())))}
    new = {v: ids[sig[v]] for v in verts}
    if len(set(new.values())) == len(set(col.values())):
        col = new
        break
    col = new
classes = Counter(col.values())
print(f"vertices {n}; shortest cycle through a vertex: {dict(girths)}")
print(f"colour classes: {len(classes)}; sizes: {sorted(classes.values())}")
dd = Counter(color[v][0] for v in verts)
print("distance profiles (count of vertices: vertices at distance 0,1,2,...):")
for prof, c in sorted(dd.items(), key=lambda kv: -kv[1])[:8]:
    print(f"   {c:4d} x {list(prof)}")
