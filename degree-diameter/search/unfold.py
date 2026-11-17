#!/usr/bin/env python3
"""Loosen the symmetry of a saved state.

A state for (base b, cycle g) describes a graph that is symmetric under rotation by 1.
The same graph is also symmetric under rotation by m (for any m dividing g), so it can
be rewritten as a state with m times as many base vertices and a cycle of g/m. Nothing
about the graph changes, but the climber gets m times as many knobs: each old pair of
half-edges becomes m separate pairs that can now move independently.

Usage: unfold.py IN.state M OUT.state
"""
import sys

src, m, dst = sys.argv[1], int(sys.argv[2]), sys.argv[3]
lines = open(src).read().split("\n")
d, b, g = map(int, lines[0].split())
D = d * b
mate, volt = [], []
for a in range(D):
    x, y = map(int, lines[1 + a].split())
    mate.append(x)
    volt.append(y)
assert g % m == 0, "m must divide the cycle length"
g2, b2 = g // m, b * m
out_mate = [0] * (d * b2)
out_volt = [0] * (d * b2)
for a in range(D):
    i, q = divmod(a, d)
    j, q2 = divmod(mate[a], d)
    s = volt[a]
    for r in range(m):
        r2 = (r + s) % m
        shift = ((r + s) // m) % g2
        na = (i * m + r) * d + q
        nb = (j * m + r2) * d + q2
        out_mate[na] = nb
        out_volt[na] = shift
# sanity: pairing is an involution and shifts are opposite
for a in range(d * b2):
    c = out_mate[a]
    assert out_mate[c] == a and (out_volt[a] + out_volt[c]) % g2 == 0, f"inconsistent at dart {a}"
with open(dst, "w") as f:
    f.write(f"{d} {b2} {g2}\n")
    for a in range(d * b2):
        f.write(f"{out_mate[a]} {out_volt[a]}\n")
print(f"unfolded base {b} x cycle {g}  ->  base {b2} x cycle {g2}")
