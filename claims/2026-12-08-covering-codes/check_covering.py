#!/usr/bin/env python3
"""Independent checker for q-ary covering codes.

Usage:  python3 check_covering.py q n R codefile [claimed_size]

codefile: one codeword per line, n symbols, digits 0-9 then a-z for symbols >= 10.
Checks: every line is a valid word of Z_q^n; counts DISTINCT codewords;
then computes the set of words within Hamming distance R of the code by
R rounds of radius-1 dilation of the indicator array (shape (q,)*n):
    S_{r+1} = S_r  OR  (for some axis j: some word differing from x only in
              coordinate j lies in S_r)
and reports whether every one of the q^n words is covered.
Also computes the exact covering radius (smallest R' with full coverage).
Needs numpy. Shares no code with the search program.
"""
import sys
import numpy as np


def sym(ch):
    if '0' <= ch <= '9':
        return ord(ch) - 48
    if 'a' <= ch <= 'z':
        return ord(ch) - 87
    raise ValueError("bad symbol %r" % ch)


def main():
    q, n, R = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    path = sys.argv[4]
    claimed = int(sys.argv[5]) if len(sys.argv) > 5 else None
    words = set()
    nlines = 0
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            nlines += 1
            if len(s) != n:
                sys.exit("FAIL: line %d has length %d != n" % (nlines, len(s)))
            t = tuple(sym(c) for c in s)
            if max(t) >= q:
                sys.exit("FAIL: symbol out of range on line %d" % nlines)
            words.add(t)
    M = len(words)
    print("lines=%d distinct codewords=%d" % (nlines, M))
    S = np.zeros((q,) * n, dtype=bool)
    for t in words:
        S[t] = True
    radius = None
    for r in range(0, n + 1):
        cov = int(S.sum())
        if cov == q ** n:
            radius = r
            break
        if r == R and radius is None:
            pass
        # radius-1 dilation
        new = S.copy()
        for ax in range(n):
            new |= S.any(axis=ax, keepdims=True)
        S = new
    print("q=%d n=%d: exact covering radius of the code = %s" % (q, n, radius))
    ok = radius is not None and radius <= R
    if claimed is not None and claimed != M:
        print("FAIL: claimed size %d but file has %d distinct codewords" % (claimed, M))
        ok = False
    print(("PASS: K_%d(%d,%d) <= %d" % (q, n, R, M)) if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
