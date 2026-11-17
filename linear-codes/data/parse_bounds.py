#!/usr/bin/env python3
"""Turn the saved codetables.de bound tables (data/raw/tab_q<q>.html) into data/bounds_q<q>.tsv.

Each line: n k lower upper  (lower = minimum distance of the best known linear [n,k] code over GF(q),
upper = the best proven upper bound). The tables are Markus Grassl's (codetables.de); they are
fetched, not committed. Usage: parse_bounds.py [q ...]
"""
import os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
for q in [int(x) for x in sys.argv[1:]] or [2, 3, 4, 5, 7, 8, 9]:
    path = os.path.join(here, "raw", f"tab_q{q}.html")
    if not os.path.exists(path):
        continue
    t = open(path, errors="replace").read()
    rows = []
    for n, k, val in re.findall(r'title="n=(\d+), k=(\d+)"[^>]*>([0-9\-]+)</A>', t):
        lo, _, hi = val.partition("-")
        rows.append((int(n), int(k), int(lo), int(hi or lo)))
    rows.sort()
    with open(os.path.join(here, f"bounds_q{q}.tsv"), "w") as f:
        for r in rows:
            f.write("%d\t%d\t%d\t%d\n" % r)
    open_cells = sum(1 for r in rows if r[2] < r[3])
    print(f"q={q}: {len(rows)} cells, {open_cells} open, n up to {max(r[0] for r in rows)}")
