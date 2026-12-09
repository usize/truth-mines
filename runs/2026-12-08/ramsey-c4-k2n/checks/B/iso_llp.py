# Is the claim's file for q = 3 mod 4 isomorphic to the Li-Lin-Peng graph ER_q - {<0,0,1>,<1,0,0>,<0,1,0>} ?
# and for q = 1 mod 4 to my ER_q - (good triangle)?
import sys, signal, networkx as nx
from er import *
def load(p):
    rows=[l.strip() for l in open(p) if l.strip()]
    G=nx.Graph(); G.add_nodes_from(range(len(rows)))
    for i,r in enumerate(rows):
        for j,ch in enumerate(r):
            if ch=='1' and i<j: G.add_edge(i,j)
    return G
def tonx(adj):
    G=nx.Graph(); G.add_nodes_from(range(len(adj)))
    for i,a in enumerate(adj):
        for j in range(i+1,len(adj)):
            if (a>>j)&1: G.add_edge(i,j)
    return G
class TO(Exception): pass
def handler(s,f): raise TO()
signal.signal(signal.SIGALRM, handler)
for q, path in [(5,'q5_n19_N28'),(7,'q7_n41_N54'),(9,'q9_n71_N88'),(11,'q11_n109_N130'),(13,'q13_n155_N180'),(17,'q17_n271_N304'),(19,'q19_n341_N378')]:
    F, pts, adj, absolute = ER(q)
    if q % 4 == 3:
        T = [pts.index((0,0,1)), pts.index((1,0,0)), pts.index((0,1,0))]; kind = "LLP graph ER_q-{e1,e2,e3}"
    else:
        T = next(t for t in triangles(adj) if n_secant(adj, absolute, t) <= 1); kind = "my ER_q-(triangle with one secant polar)"
    g = tonx(induced(adj, [v for v in range(len(adj)) if v not in T]))
    h = load(f'../claim/graphs/{path}.txt')
    signal.alarm(300)
    try:
        r = nx.vf2pp_is_isomorphic(g, h)
    except TO:
        r = "timeout(300s)"
    signal.alarm(0)
    print(f"q={q}: claim file {path} vs {kind}: isomorphic = {r}", flush=True)
