#!/usr/bin/env python3
"""Is each claim matrix isomorphic (row/column permutation, plus transposition not needed: shapes fixed) to the
matrix for the same cell in joaoamaro70/zarankiewicz (Oct 2026), dfield (Jul 2026) or Tan (2022)?"""
import sys, os, re
sys.path.append('/home/agent/.local/lib/python3.14/site-packages')
import networkx as nx
from networkx.algorithms import isomorphism as iso
def graph(rows):
    G = nx.Graph()
    for i, r in enumerate(rows):
        G.add_node(('r', i), side=0)
    for j in range(len(rows[0])):
        G.add_node(('c', j), side=1)
    for i, r in enumerate(rows):
        for j, ch in enumerate(r):
            if ch == '1': G.add_edge(('r', i), ('c', j))
    return G
def load(p): return [l for l in open(p).read().split() if l and not l.startswith('#')]
claimdir = sys.argv[1]
others = sys.argv[2:]
for f in sorted(os.listdir(claimdir), key=lambda s: tuple(map(int, re.findall(r'\d+', s)))):
    m, n, v = map(int, re.match(r'z33_(\d+)x(\d+)_(\d+)', f).groups())
    A = graph(load(os.path.join(claimdir, f)))
    res = []
    for d in others:
        for g in os.listdir(d):
            mm = re.search(r'z33_(\d+)x(\d+)_(\d+)', g)
            if mm and (int(mm.group(1)), int(mm.group(2))) == (m, n):
                if int(mm.group(3)) != v:
                    res.append('%s: other has %s ones' % (os.path.basename(d), mm.group(3))); continue
                B = graph(load(os.path.join(d, g)))
                GM = iso.GraphMatcher(A, B, node_match=lambda a, b: a['side'] == b['side'])
                res.append('%s: %s' % (os.path.basename(d), 'ISOMORPHIC' if GM.is_isomorphic() else 'not isomorphic'))
    print('%2dx%2d %3d  %s' % (m, n, v, ' ; '.join(res)))
