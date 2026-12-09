#!/usr/bin/env python3
"""Independent checker for K_{3,3}-free 0/1 matrices (Zarankiewicz z(m,n;3,3)).

Definition used (Zarankiewicz 1951; Guy 1969; Collins et al. arXiv:1604.01257):
z(m,n;3,3) = max number of ones in an m x n 0/1 matrix that contains no
3 x 3 submatrix (any 3 rows, any 3 columns, not necessarily contiguous)
consisting entirely of ones.

A file passes iff
  * it has exactly m non-empty lines, each of exactly n characters from {0,1}
    (m, n given by caller), no other characters at all;
  * the number of ones equals the claimed number;
  * for every 3 rows, the number of columns where all three rows are 1 is <= 2
    (checked by row triples), AND independently for every 3 columns the
    number of rows where all three columns are 1 is <= 2 (checked by column
    triples; logically equivalent, done as a self-cross-check with different
    code path: explicit set intersection rather than bit masks).

Usage: my_checker.py m n ones file
Exit code 0 on pass, 1 on fail. Prints a one-line verdict.
"""
import sys
from itertools import combinations


def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    try:
        txt = raw.decode("ascii")
    except UnicodeDecodeError:
        return None, "non-ascii bytes"
    lines = txt.split("\n")
    # allow exactly one trailing newline (or none)
    if lines and lines[-1] == "":
        lines = lines[:-1]
    for i, l in enumerate(lines):
        if l == "":
            return None, f"empty line {i+1}"
        for ch in l:
            if ch not in "01":
                return None, f"bad char {ch!r} on line {i+1}"
    return lines, None


def check(m, n, ones, path):
    rows, err = load(path)
    if err:
        return False, err
    if len(rows) != m:
        return False, f"row count {len(rows)} != {m}"
    for i, r in enumerate(rows):
        if len(r) != n:
            return False, f"row {i+1} has length {len(r)} != {n}"
    cnt = sum(r.count("1") for r in rows)
    if cnt != ones:
        return False, f"ones {cnt} != claimed {ones}"
    # method A: row triples via bitmasks
    masks = [int(r, 2) for r in rows]
    for a, b, c in combinations(range(m), 3):
        x = masks[a] & masks[b] & masks[c]
        if bin(x).count("1") >= 3:
            cols = [j for j in range(n) if rows[a][j] == rows[b][j] == rows[c][j] == "1"]
            return False, f"K33 on rows {(a,b,c)} cols {cols[:3]}"
    # method B: column triples via sets
    colsets = [frozenset(i for i in range(m) if rows[i][j] == "1") for j in range(n)]
    for a, b, c in combinations(range(n), 3):
        if len(colsets[a] & colsets[b] & colsets[c]) >= 3:
            return False, f"K33 on cols {(a,b,c)} (method B only!)"
    return True, f"ones={cnt}"


if __name__ == "__main__":
    m, n, ones, path = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    ok, msg = check(m, n, ones, path)
    print(("PASS" if ok else "FAIL"), m, n, ones, path, msg)
    sys.exit(0 if ok else 1)
