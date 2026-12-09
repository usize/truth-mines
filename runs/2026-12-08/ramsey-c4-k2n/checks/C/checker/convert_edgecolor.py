#!/usr/bin/env python3
"""Convert an 'i j c' edge-colouring file (vertices 1..N, colours 1/2) into a 0/1
adjacency matrix of the colour-1 graph.  Usage: convert_edgecolor.py IN OUT"""
import sys
edges = {}
N = 0
for line in open(sys.argv[1]):
    s = line.split('#')[0].split()
    if not s:
        continue
    i, j, c = map(int, s)
    assert i != j and c in (1, 2)
    key = (min(i, j), max(i, j))
    assert key not in edges, 'duplicate edge'
    edges[key] = c
    N = max(N, i, j)
assert len(edges) == N * (N - 1) // 2, 'colouring is not complete: %d edges for N=%d' % (len(edges), N)
A = [[0] * N for _ in range(N)]
for (i, j), c in edges.items():
    if c == 1:
        A[i - 1][j - 1] = A[j - 1][i - 1] = 1
with open(sys.argv[2], 'w') as f:
    for r in A:
        f.write(''.join(map(str, r)) + '\n')
print('N=%d, colour-1 edges=%d, colour-2 edges=%d' % (N, sum(map(sum, A)) // 2, len(edges) - sum(map(sum, A)) // 2))
