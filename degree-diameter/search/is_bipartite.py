#!/usr/bin/env python3
"""Is a graph bipartite? Prints the two side sizes, or the length of an odd closed walk found.

Usage: is_bipartite.py FILE.edges [...]     (one edge per line)
"""
import sys
from collections import deque
for path in sys.argv[1:]:
    adj = {}
    for l in open(path):
        p = l.split()
        if len(p) < 2: continue
        a, b = int(p[0]), int(p[1])
        if a == b: continue
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    side = {}; odd = None
    for s in adj:
        if s in side: continue
        side[s] = 0; q = deque([s])
        while q and odd is None:
            u = q.popleft()
            for w in adj[u]:
                if w not in side: side[w] = 1 - side[u]; q.append(w)
                elif side[w] == side[u]: odd = (u, w); break
    n0 = sum(1 for v in side.values() if v == 0)
    print(f"{path}: {len(adj)} vertices: " + (f"BIPARTITE, sides {n0} and {len(adj) - n0}" if odd is None else f"not bipartite (edge {odd[0]}-{odd[1]} joins two vertices on the same side)"))
