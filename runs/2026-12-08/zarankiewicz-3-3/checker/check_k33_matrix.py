#!/usr/bin/env python3
"""Standalone checker for K_{3,3}-free 0/1 matrices.

Usage:  python3 check_k33_matrix.py path/to/matrix.txt
  The file holds one row per line, each row a string of 0s and 1s of equal length.
  Prints the matrix size, the number of ones, and PASS only if no 3 rows and
  3 columns are all ones. Uses only the Python standard library and reads only
  the file named on the command line.
"""
import itertools
import sys


def read_matrix(path):
    with open(path, "r", encoding="ascii") as fh:
        rows = [line.strip() for line in fh if line.strip() != ""]
    if not rows:
        raise SystemExit("FAIL: empty file")
    width = len(rows[0])
    for idx, row in enumerate(rows):
        if len(row) != width:
            raise SystemExit(f"FAIL: row {idx + 1} has length {len(row)}, expected {width}")
        if any(ch not in "01" for ch in row):
            raise SystemExit(f"FAIL: row {idx + 1} contains a character other than 0 or 1")
    return rows


def count_k33(rows):
    """Count row triples whose common ones-columns number at least 3 (each such triple is a K33)."""
    supports = [{j for j, ch in enumerate(row) if ch == "1"} for row in rows]
    bad = []
    for a, b, c in itertools.combinations(range(len(rows)), 3):
        common = supports[a] & supports[b] & supports[c]
        if len(common) >= 3:
            bad.append((a + 1, b + 1, c + 1, sorted(common)[:3]))
    return bad


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    rows = read_matrix(sys.argv[1])
    m, n = len(rows), len(rows[0])
    ones = sum(row.count("1") for row in rows)
    bad = count_k33(rows)
    print(f"size: {m} rows x {n} columns; ones: {ones}")
    if bad:
        for r1, r2, r3, cols in bad[:5]:
            print(f"K33 found on rows {r1},{r2},{r3} and columns {cols}")
        print("FAIL")
        raise SystemExit(1)
    print("PASS: no K_{3,3} (no 3 rows and 3 columns all ones)")


if __name__ == "__main__":
    main()
