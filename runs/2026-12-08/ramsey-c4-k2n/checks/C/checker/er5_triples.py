#!/usr/bin/env python3
"""Which 3-vertex deletions of the Erdos-Renyi polarity graph ER_5 give a witness for
R(C4,K_{2,19}) >= 29?  Classifies all C(31,3) triples by the subgraph they induce and by the
number of absolute points among them, and tests whether the claim's file is isomorphic to
ER_5 minus a triangle.  Usage: er5_triples.py CLAIMFILE"""
import sys, itertools, collections
sys.path.insert(0, __import__('os').path.dirname(__file__))
import mycheck
p = 5
pts = []
for v in itertools.product(range(p), repeat=3):
    if v == (0, 0, 0): continue
    f = next(c for c in v if c); inv = pow(f, p - 2, p)
    if tuple(c * inv % p for c in v) == v: pts.append(v)
dot = lambda u, v: sum(a * b for a, b in zip(u, v)) % p
N = len(pts)
A = [[1 if (i != j and dot(pts[i], pts[j]) == 0) else 0 for j in range(N)] for i in range(N)]
absolute = [dot(v, v) == 0 for v in pts]
def witness(M, n):
    return mycheck.find_c4_literal(M) is None and mycheck.max_common_complement_neighbours_matrix(M) < n
stats = collections.Counter(); good = collections.Counter(); example = {}
for T in itertools.combinations(range(N), 3):
    e = A[T[0]][T[1]] + A[T[0]][T[2]] + A[T[1]][T[2]]
    kind = ('triangle', 'path', 'one edge', 'independent')[3 - e] if e != 2 else 'path'
    kind = {3: 'triangle', 2: 'path', 1: 'one edge', 0: 'independent'}[e]
    key = (kind, sum(absolute[t] for t in T))
    keep = [i for i in range(N) if i not in T]
    M = [[A[i][j] for j in keep] for i in keep]
    ok = witness(M, 19)
    stats[key] += 1
    if ok:
        good[key] += 1; example.setdefault(key, (T, M))
print('ER_5: %d vertices, %d absolute points' % (N, sum(absolute)))
print('deleted triple: (induced subgraph, #absolute points) -> witnesses / total')
for key in sorted(stats):
    print('  %-12s abs=%d : %4d / %4d' % (key[0], key[1], good[key], stats[key]))
if len(sys.argv) > 1:
    import networkx as nx
    C = mycheck.read_matrix(sys.argv[1])
    def G(M):
        g = nx.Graph(); g.add_nodes_from(range(len(M)))
        g.add_edges_from((i, j) for i in range(len(M)) for j in range(i + 1, len(M)) if M[i][j]); return g
    gc = G(C)
    for key, (T, M) in sorted(example.items()):
        print('  claim file isomorphic to ER_5 minus %s (abs=%d) example %s: %s' % (
            key[0], key[1], [pts[t] for t in T], nx.is_isomorphic(gc, G(M))))
    classes = []
    for key in good:
        pass
