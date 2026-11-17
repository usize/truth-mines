#!/usr/bin/env python3
"""A small catalogue of non-commuting groups that lift.c (-DGEN build) can construct.

groups_of_order(n) returns descriptions of groups of order n in which elements do not all
commute, strongest first by a simple rule of thumb: semidirect products Z_p x| Z_q whose
action has high order come first (they performed best in sweep G1), dihedral-like ones last.
It is not a complete list of groups of that order and does not try to be.
"""
from math import gcd


def mult_order(a, n):
    if gcd(a, n) != 1:
        return 0
    k, x = 1, a % n
    while x != 1:
        x = x * a % n
        k += 1
    return k


def meta_groups(order):
    """Z_n x| Z_m with n*m = order, one representative action for each possible action order."""
    out = []
    for n in range(3, order):
        if order % n:
            continue
        m = order // n
        if m < 2:
            continue
        seen = set()
        for a in range(2, n):
            o = mult_order(a, n)
            if o < 2 or m % o:
                continue
            if o in seen:
                continue
            seen.add(o)
            out.append((o, f"meta:{n},{m},{a}"))
    return out


def base_groups(order):
    """(strength, description) for single-factor groups of this order."""
    out = []
    for o, spec in meta_groups(order):
        out.append((o if o > 2 else 1, spec))        # action of order 2 is dihedral-like: weak
    if order % 4 == 0 and order >= 8:
        out.append((1.5, f"dic:{order // 4}"))
    named = {24: ["sl2:3", "sym:4"], 120: ["sl2:5", "sym:5"], 60: ["alt:5"], 12: ["alt:4"], 48: ["gl2:3"],
             27: ["he:3"], 125: ["he:5"], 6: ["sym:3"]}
    for spec in named.get(order, []):
        out.append((6, spec))
    for q in (4, 8, 9, 16, 25, 27, 32, 49):          # F_q x| Z_m inside the affine group of a non-prime field
        if order % q == 0:
            m = order // q
            if m >= 2 and (q - 1) % m == 0:
                out.append((m if m > 2 else 1, f"aff:{q},{m}"))
    return out


def groups_of_order(n, limit=6):
    cand = {}
    for s, spec in base_groups(n):
        cand[spec] = max(cand.get(spec, 0), s)
    for c in range(2, n // 6 + 1):                    # direct product with a cyclic group
        if n % c:
            continue
        for s, spec in base_groups(n // c):
            if s >= 3:
                cand[f"{spec}*cyc:{c}"] = max(cand.get(f"{spec}*cyc:{c}", 0), s - 0.5)
    # the family that gave the 624-vertex graph: a cyclic 2-group inverting (part of) an odd cyclic group
    k, m = 0, n
    while m % 2 == 0:
        m //= 2; k += 1
    if k >= 2:
        if m == 1:
            cand[f"dic:{n // 4}"] = 7
        for kk in range(2, k + 1):
            M = n // (2 ** kk)
            for a in range(2, M):
                if gcd(a, M) == 1 and a * a % M == 1:
                    cand[f"meta:{M},{2 ** kk},{a}"] = 7
    ranked = sorted(cand.items(), key=lambda kv: (-kv[1], kv[0]))
    return [spec for spec, s in ranked[:limit]]


if __name__ == "__main__":
    import sys
    for n in map(int, sys.argv[1:]):
        print(n, groups_of_order(n, 12))
