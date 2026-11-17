#!/usr/bin/env python3
"""Find the symmetries of a graph that move one chosen vertex around, and describe the group.

Method: give vertex v a private colour and refine colours until nothing changes (two vertices
keep the same colour only if their neighbours' colours match). If every vertex ends with its own
colour, that numbering is a fingerprint of "the graph as seen from v". Doing the same from w and
matching fingerprints gives a candidate map v -> w; if it preserves every edge, it is a symmetry.

Usage: find_group.py FORMAT FILE
"""
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/verify")
from verify import read_graph

g = read_graph(sys.argv[1], sys.argv[2])
verts = sorted(g); n = len(verts)
idx = {v: i for i, v in enumerate(verts)}
adj = [sorted(idx[u] for u in g[v]) for v in verts]

def refine(col):
    while True:
        sig = [(col[v], tuple(sorted(col[u] for u in adj[v]))) for v in range(n)]
        ids = {c: i for i, c in enumerate(sorted(set(sig)))}
        new = [ids[s] for s in sig]
        if len(ids) == len(set(col)):
            return new
        col = new

base = refine([0] * n)
def seen_from(v):
    col = [c + 1 for c in base]; col[v] = 0
    return refine(col)

v0 = 0
lab0 = seen_from(v0)
if len(set(lab0)) != n:
    print(f"refinement from one vertex leaves {n - len(set(lab0))} ties; this simple method cannot finish"); sys.exit(1)
inv0 = [0] * n
for v in range(n): inv0[lab0[v]] = v
cls = [w for w in range(n) if base[w] == base[v0]]
autos = []
for w in cls:
    lab = seen_from(w)
    if len(set(lab)) != n: continue
    inv = [0] * n
    for v in range(n): inv[lab[v]] = v
    perm = [inv[lab0[v]] for v in range(n)]          # v0 -> w
    if all(sorted(perm[u] for u in adj[v]) == adj[perm[v]] for v in range(n)):
        autos.append(perm)
print(f"class of vertex 0 has {len(cls)} vertices; symmetries found moving vertex 0 within it: {len(autos)}")
def order(p):
    k, q = 1, p[:]
    while any(q[i] != i for i in range(n)):
        q = [p[x] for x in q]; k += 1
    return k
orders = Counter(order(p) for p in autos)
print("element orders (order: how many):", dict(sorted(orders.items())))
# is it abelian? how many commuting pairs
S = autos
comm = sum(1 for a in S for b in S if [a[x] for x in b] == [b[x] for x in a])
print(f"commuting ordered pairs: {comm} of {len(S) ** 2}  ({'abelian' if comm == len(S) ** 2 else 'not abelian'})")
fixed = Counter(sum(1 for i in range(n) if p[i] == i) for p in autos)
print("fixed points per symmetry (count: how many symmetries):", dict(sorted(fixed.items())))
