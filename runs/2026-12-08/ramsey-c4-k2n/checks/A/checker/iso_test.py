#!/usr/bin/env python3
"""Optional: are the claim's graph files isomorphic to ER_q minus a triangle built by my own code?
(For q = 3 mod 4: ER_q - {e1,e2,e3}, which is the Li-Lin-Peng / Zhang-Chen-Cheng graph.)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import networkx as nx
import mycheck as mc
from er_theorem_test import GF, build_ER, induced
G = sys.argv[1]
def nxg(adj):
    g = nx.Graph(); g.add_nodes_from(range(len(adj)))
    for i, a in enumerate(adj):
        for j in range(i+1, len(adj)):
            if a >> j & 1: g.add_edge(i, j)
    return g
for q, fn in [(5, "q5_n19_N28.txt"), (5, "sa_n19_N28.txt"), (7, "q7_n41_N54.txt"), (9, "q9_n71_N88.txt"), (11, "q11_n109_N130.txt"), (13, "q13_n155_N180.txt"), (19, "q19_n341_N378.txt")]:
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
    mine = nxg(induced(adj, [v for v in range(N0) if v not in T]))
    theirs = nxg(mc.to_bitsets(mc.read_matrix(os.path.join(G, fn))))
    same_deg = sorted(d for _, d in mine.degree()) == sorted(d for _, d in theirs.degree())
    iso = nx.is_isomorphic(mine, theirs) if same_deg else False
    print(f"q={q} {fn}: degree sequences equal: {same_deg}; isomorphic to my ER_{q} minus a triangle with {want} secant polar(s): {iso}", flush=True)
