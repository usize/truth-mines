#!/usr/bin/env python3
"""Isomorphism of each claim file with my own ER_q minus a self-polar triangle having the
required number of secant polars (0 for q=3 mod 4 -> this is the Li-Lin-Peng graph; 1 for q=1 mod 4).
Uses colour refinement (iterated, with distance-2 information) to cut down VF2's search."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
import mycheck as mc
from er_theorem_test import GF, build_ER, induced
G = sys.argv[1]
def refine(adj, rounds=6):
    N = len(adj)
    nb = [[j for j in range(N) if adj[i] >> j & 1] for i in range(N)]
    col = [len(nb[i]) for i in range(N)]
    for _ in range(rounds):
        sig = [(col[i], tuple(sorted(col[j] for j in nb[i])),
                tuple(sorted(tuple(sorted(col[k] for k in nb[j])) for j in nb[i]))) for i in range(N)]
        col = [hash(s) for s in sig]          # same process on both graphs -> comparable hashes
    return col
def nxg(adj, col):
    g = nx.Graph()
    for i in range(len(adj)): g.add_node(i, c=col[i])
    for i, a in enumerate(adj):
        for j in range(i+1, len(adj)):
            if a >> j & 1: g.add_edge(i, j)
    return g
for q, fn in [(5, "q5_n19_N28.txt"), (5, "sa_n19_N28.txt"), (7, "q7_n41_N54.txt"), (9, "q9_n71_N88.txt"), (11, "q11_n109_N130.txt"),
              (13, "q13_n155_N180.txt"), (17, "q17_n271_N304.txt"), (19, "q19_n341_N378.txt"), (23, "q23_n505_N550.txt"),
              (25, "q25_n599_N648.txt"), (27, "q27_n701_N754.txt"), (29, "q29_n811_N868.txt"), (31, "q31_n929_N990.txt")]:
    t0 = time.time()
    F = GF(q); pts, adj, absolute = build_ER(F); N0 = len(pts)
    absmask = sum(1 << i for i in range(N0) if absolute[i])
    want = 0 if q % 4 == 3 else 1
    T = None
    for a in range(N0):
        if absolute[a]: continue
        for b in range(a+1, N0):
            if absolute[b] or not adj[a] >> b & 1: continue
            c = (adj[a] & adj[b]).bit_length() - 1
            if absolute[c]: continue
            if sum(1 for v in (a, b, c) if adj[v] & absmask) == want: T = (a, b, c); break
        if T: break
    a1 = induced(adj, [v for v in range(N0) if v not in T])
    a2 = mc.to_bitsets(mc.read_matrix(os.path.join(G, fn)))
    c1, c2 = refine(a1), refine(a2)
    same_cols = sorted(c1) == sorted(c2)
    iso = None
    if same_cols:
        gm = GraphMatcher(nxg(a1, c1), nxg(a2, c2), node_match=lambda x, y: x["c"] == y["c"])
        iso = gm.is_isomorphic()
    print(f"q={q} {fn}: refined colour classes: {len(set(c1))} (multisets equal: {same_cols}); "
          f"isomorphic to my ER_{q} minus a triangle with {want} secant polar(s): {iso}   [{time.time()-t0:.0f}s]", flush=True)
