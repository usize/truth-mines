#!/usr/bin/env python3
"""Run my_checker on the matrices of a prior-art repository (files Z_m_n.txt, one 0/1 row per line)
and compare the number of ones with the claim's value for the same cell."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_checker import check, load
claim, prior = sys.argv[1], sys.argv[2]
items = []
for line in open(os.path.join(claim, "PACK.md")):
    mm = re.match(r"\|\s*(\d+)\s*\|\s*z\((\d+),(\d+);3,3\)\s*>=\s*(\d+)", line)
    if mm: items.append(tuple(int(x) for x in mm.groups()))
for it, m, n, ones in items:
    p = os.path.join(prior, f"Z_{m}_{n}.txt")
    rows, err = load(p)
    if err: print(it, m, n, "LOAD ERROR", err); continue
    cnt = sum(r.count("1") for r in rows)
    ok, msg = check(m, n, cnt, p)
    rel = "prior > claim" if cnt > ones else ("prior = claim" if cnt == ones else "prior < claim")
    print(f"item {it:2d} ({m},{n}) claim {ones}  prior-repo matrix: {cnt} ones, K33-free={'YES' if ok else 'NO '+msg}  -> {rel}")
