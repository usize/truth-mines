#!/usr/bin/env python3
"""Isomorphism test between 0/1 adjacency-matrix files; prints an explicit vertex map
and re-verifies it edge by edge (so the answer does not rest on trusting networkx)."""
import sys
import networkx as nx
def read(p):
    rows = [l.strip() for l in open(p) if l.strip() and not l.startswith('#')]
    return [[int(c) for c in r] for r in rows]
A, B = read(sys.argv[1]), read(sys.argv[2])
GA, GB = nx.Graph(), nx.Graph()
for M, G in ((A, GA), (B, GB)):
    G.add_nodes_from(range(len(M)))
    G.add_edges_from((i, j) for i in range(len(M)) for j in range(i + 1, len(M)) if M[i][j])
gm = nx.algorithms.isomorphism.GraphMatcher(GA, GB)
if len(A) == len(B) and gm.is_isomorphic():
    m = gm.mapping
    ok = all(A[i][j] == B[m[i]][m[j]] for i in range(len(A)) for j in range(len(A)))
    assert ok and sorted(m.values()) == list(range(len(A)))
    print('ISOMORPHIC: %s ~ %s' % (sys.argv[1], sys.argv[2]))
    print('  verified vertex map (0-based) i -> m[i]:', [m[i] for i in range(len(A))])
    na = sum(1 for _ in zip(range(1), [0]))
else:
    print('NOT isomorphic: %s vs %s' % (sys.argv[1], sys.argv[2]))
