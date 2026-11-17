#!/usr/bin/env python3
"""Describe the base graph (the wiring) of saved states: is it simple, its girth, how many
cycles of each length, and a fingerprint so equal wirings can be recognised.
Usage: base_info.py STATE [STATE ...]"""
import sys, itertools
from collections import Counter

def info(path):
    lines = open(path).read().split("\n")
    d, b, g = map(int, lines[0].split()); D = d * b
    mate = []; volt = []
    for a in range(D):
        x, y = map(int, lines[1 + a].split()); mate.append(x); volt.append(y)
    edges = Counter(); semis = []; loops = 0
    for a in range(D):
        i, j = a // d, mate[a] // d
        if mate[a] == a: semis.append(i)
        elif mate[a] > a:
            if i == j: loops += 1
            else: edges[(min(i, j), max(i, j))] += 1
    multi = sum(1 for e, c in edges.items() if c > 1)
    adj = [[0] * b for _ in range(b)]
    for (i, j), c in edges.items(): adj[i][j] += c; adj[j][i] += c
    # closed walk counts tr(A^k) as an isomorphism-invariant fingerprint
    def matmul(X, Y): return [[sum(X[i][t] * Y[t][j] for t in range(b)) for j in range(b)] for i in range(b)]
    P = [row[:] for row in adj]; traces = []
    for k in range(2, 11):
        P = matmul(P, adj); traces.append(sum(P[i][i] for i in range(b)))
    # girth of the simple part by BFS
    girth = 99
    nb = [[j for j in range(b) if adj[i][j]] for i in range(b)]
    for s in range(b):
        dist = {s: 0}; par = {s: -1}; q = [s]
        for u in q:
            for v in nb[u]:
                if v not in dist: dist[v] = dist[u] + 1; par[v] = u; q.append(v)
                elif par[u] != v: girth = min(girth, dist[u] + dist[v] + 1)
    if multi: girth = 2
    if loops: girth = 1
    # distance of each vertex from the semi-edge vertex
    fp = hash(tuple(traces)) & 0xffffff
    return dict(path=path.split("/")[-1], b=b, g=g, semis=semis, loops=loops, multi=multi, girth=girth, fp=f"{fp:06x}", tr=traces[:5])

for p in sys.argv[1:]:
    try:
        r = info(p)
        print(f"{r['path']:34s} semi@{r['semis']} loops {r['loops']} double-edges {r['multi']} base girth {r['girth']} fingerprint {r['fp']} closed walks {r['tr']}")
    except Exception as e:
        print(p, "error", e)
