#!/usr/bin/env python3
"""Run my_checker on every item in PACK.md (25 items) plus the 11 'match only' files."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_checker import check
claim = sys.argv[1]
items = []
for line in open(os.path.join(claim, "PACK.md")):
    mm = re.match(r"\|\s*(\d+)\s*\|\s*z\((\d+),(\d+);3,3\)\s*>=\s*(\d+).*\|\s*`(results/[^`]+)`", line)
    if mm:
        items.append(tuple(int(x) for x in mm.groups()[:4]) + (mm.group(5),))
assert len(items) == 25, len(items)
allok = True
seen = set()
for it, m, n, ones, f in items:
    ok, msg = check(m, n, ones, os.path.join(claim, f))
    seen.add(f)
    allok &= ok
    print(f"item {it:2d}  z({m},{n};3,3)>={ones}  {f}  {'PASS' if ok else 'FAIL'}  {msg}")
print("--- non-item (match-only) files ---")
for fn in sorted(os.listdir(os.path.join(claim, "results"))):
    f = "results/" + fn
    if f in seen: continue
    mm = re.match(r"z33_(\d+)x(\d+)_(\d+)\.txt$", fn)
    m, n, ones = map(int, mm.groups())
    ok, msg = check(m, n, ones, os.path.join(claim, f))
    print(f"non-item z({m},{n};3,3)>={ones}  {f}  {'PASS' if ok else 'FAIL'}  {msg}")
print("ALL 25 ITEMS PASS" if allok else "SOME ITEM FAILED")
