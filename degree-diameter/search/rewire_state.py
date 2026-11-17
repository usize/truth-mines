#!/usr/bin/env python3
"""Keep the wiring of a saved state, forget its labels, and set a new group order.
Used to ask the exact tool: "does THIS wiring work over a different cycle length or group?"
Usage: rewire_state.py IN.state NEW_ORDER OUT.state      (semi-edges, if any, are kept as semi-edges)"""
import sys
lines = open(sys.argv[1]).read().split("\n"); g2 = int(sys.argv[2])
d, b, g = map(int, lines[0].split()); D = d * b
out = [f"{d} {b} {g2}"]
for a in range(D):
    m, v = map(int, lines[1 + a].split())
    out.append(f"{m} {g2 // 2 if m == a else 0}")
open(sys.argv[3], "w").write("\n".join(out) + "\n")
print(f"wiring of {sys.argv[1]} with all labels reset, group order {g2}")
