#!/usr/bin/env python3
"""Check the 624-vertex graph with libraries this project did not write: NetworkX and igraph.

Everything is recomputed from the files: sizes, degrees, connectedness, diameter (twice, once per
library), radius, girth, mean distance, whether it is bipartite, the number of automorphisms (igraph's
BLISS), and whether the three 624-vertex graphs found by three seeds are the same graph in disguise.
The same measurements are taken on the published 600-vertex record, as a control: if the outside
libraries agree with the table about the old record, their verdict on the new graph means something.

Setup (once):  python3 -m venv ../.venv && ../.venv/bin/pip install networkx igraph
Usage:         ../.venv/bin/python verify/outside_check.py
"""
import os
import subprocess
import sys

import igraph
import networkx as nx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results", "d3_k9_n624")


def read_edges(path):
    edges = set()
    for line in open(path):
        p = line.split()
        if len(p) >= 2 and p[0] != p[1]:
            a, b = int(p[0]), int(p[1])
            edges.add((min(a, b), max(a, b)))
    return sorted(edges)


def read_neighbour_rows(path):
    """One line per vertex listing its neighbours (the format of the published 600-vertex file)."""
    rows = [[int(x) for x in l.split()] for l in open(path) if l.strip()]
    base = min(min(r) for r in rows)
    edges = set()
    for i, r in enumerate(rows):
        for j in r:
            j -= base
            if i != j:
                edges.add((min(i, j), max(i, j)))
    return sorted(edges)


def measure(name, edges):
    n = 1 + max(max(e) for e in edges)
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    g = igraph.Graph(n=n, edges=edges)
    degs = sorted(set(dict(G.degree()).values()))
    out = {
        "vertices": G.number_of_nodes(), "edges": G.number_of_edges(), "degrees": degs,
        "connected": nx.is_connected(G),
        "diameter (NetworkX)": nx.diameter(G), "diameter (igraph)": g.diameter(directed=False),
        "radius (igraph)": int(g.radius()), "girth (igraph)": g.girth(),
        "mean distance (igraph)": round(g.average_path_length(directed=False), 6),
        "bipartite (NetworkX)": nx.is_bipartite(G),
        "automorphisms (igraph/BLISS)": g.count_automorphisms(),
        "simple (igraph)": g.is_simple(),
    }
    print(f"\n{name}")
    for k, v in out.items():
        print(f"  {k:30s} {v}")
    return g, out


def main():
    print(f"NetworkX {nx.__version__}, igraph {igraph.__version__}, Python {sys.version.split()[0]}")
    main_edges = read_edges(os.path.join(R, "graph_d3_k9_n624.edges"))
    g1, m1 = measure("The 624-vertex graph (results/d3_k9_n624/graph_d3_k9_n624.edges)", main_edges)
    ok = (m1["vertices"] == 624 and m1["edges"] == 936 and m1["degrees"] == [3] and m1["connected"]
          and m1["diameter (NetworkX)"] == 9 and m1["diameter (igraph)"] == 9 and m1["simple (igraph)"])
    # the same graph rebuilt from its printed construction
    rebuilt = subprocess.run([sys.executable, os.path.join(R, "construct.py")], capture_output=True, text=True).stdout
    tmp = os.path.join(R, ".rebuilt.edges"); open(tmp, "w").write(rebuilt)
    same = read_edges(tmp) == main_edges; os.remove(tmp)
    print(f"\n  rebuilt from construct.py: {'identical edge set' if same else 'DIFFERENT'}")
    others = {}
    for label, f in (("as written by the search", "as_found_by_search.edges"), ("second solution (seed 43)", "second_solution_seed43.edges"),
                     ("third solution (seed 48)", "third_solution_seed48.edges")):
        e = read_edges(os.path.join(R, f))
        h = igraph.Graph(n=1 + max(max(x) for x in e), edges=e)
        others[label] = h
        print(f"  {label}: {h.vcount()} vertices, degrees {sorted(set(h.degree()))}, diameter {h.diameter(directed=False)}, "
              f"girth {h.girth()}, automorphisms {h.count_automorphisms()}, isomorphic to the main graph: {h.isomorphic(g1)}")
    a, b = others["second solution (seed 43)"], others["third solution (seed 48)"]
    print(f"  second and third solutions isomorphic to each other: {a.isomorphic(b)}")
    base = os.path.join(ROOT, "data", "baselines", "d3_k9_n600_exoo.clean.implicit")
    if os.path.exists(base):
        _, m0 = measure("Control: the published 600-vertex record (Exoo, 2008), as downloaded", read_neighbour_rows(base))
        ok = ok and m0["vertices"] == 600 and m0["degrees"] == [3] and m0["diameter (igraph)"] == 9
    else:
        print("\n(control skipped: run data/fetch_baselines.sh to download the 600-vertex record)")
    print("\nRESULT:", "PASS: 624 vertices, every degree 3, diameter 9, by two outside libraries" if ok and same else "FAIL")


main()
