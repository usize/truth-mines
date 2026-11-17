#!/usr/bin/env python3
"""Turn a saved search state over a CYCLIC group into a short, human-readable construction.

A state file has "d b g" on its first line and one line per link end: "partner label".
Output: one rule per link, "i j s", meaning: join (i, x) to (j, x + s mod g) for every x.
A link end paired with itself (a semi-edge) is printed as "i i g/2".

Usage: state_to_rules.py STATE > rules.txt
"""
import sys
lines = [l.split() for l in open(sys.argv[1]) if l.strip()]
d, b, g = map(int, lines[0][:3])
ends = [(int(m), int(s)) for m, s in lines[1:1 + d * b]]
print(f"# {b} classes of {g} vertices; vertex (i, x) has number {g}*i + x; rule i j s joins (i, x) to (j, x + s mod {g})")
print(b, g)
for t, (m, s) in enumerate(ends):
    if m > t or m == t:
        print(t // d, m // d, s % g)
