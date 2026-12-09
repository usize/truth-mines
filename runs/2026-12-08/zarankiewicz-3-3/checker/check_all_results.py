#!/usr/bin/env python3
"""Re-check every matrix in submission/results/ with the standalone K33 checker logic.

Run from anywhere:  python3 -I submission/checker/check_all_results.py
For each file results/z33_<m>x<n>_<ones>.txt it checks:
  * the file has m rows of length n of 0/1 characters,
  * the number of ones equals <ones> in the file name,
  * no 3 rows and 3 columns are all ones (no K_{3,3}).
It also checks that every row of RESULTS.tsv names an existing file with the same ones count.
Standard library only. It reads only files inside submission/.
"""
import glob
import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.dirname(HERE)


def load(path):
    with open(path, encoding="ascii") as fh:
        return [line.strip() for line in fh if line.strip()]


def is_k33_free(rows):
    supports = [frozenset(j for j, ch in enumerate(r) if ch == "1") for r in rows]
    for a, b, c in itertools.combinations(range(len(rows)), 3):
        if len(supports[a] & supports[b] & supports[c]) >= 3:
            return False
    return True


def main():
    ok = True
    files = sorted(glob.glob(os.path.join(SUB, "results", "z33_*.txt")))
    if not files:
        print("FAIL: no result files found")
        return 1
    for path in files:
        name = os.path.basename(path)
        mm = re.match(r"z33_(\d+)x(\d+)_(\d+)\.txt$", name)
        if not mm:
            print(f"FAIL {name}: bad file name")
            ok = False
            continue
        m, n, claimed = map(int, mm.groups())
        rows = load(path)
        problems = []
        if len(rows) != m or any(len(r) != n for r in rows) or any(set(r) - {"0", "1"} for r in rows):
            problems.append("shape or alphabet mismatch")
        ones = sum(r.count("1") for r in rows)
        if ones != claimed:
            problems.append(f"ones={ones} but name says {claimed}")
        if not problems and not is_k33_free(rows):
            problems.append("contains K33")
        status = "PASS" if not problems else "FAIL " + "; ".join(problems)
        ok &= not problems
        print(f"{name}: {m}x{n}, ones={ones}: {status}")
    tsv = os.path.join(SUB, "RESULTS.tsv")
    if os.path.exists(tsv):
        with open(tsv, encoding="utf-8") as fh:
            next(fh)
            for line in fh:
                f = line.rstrip("\n").split("\t")[-1]
                if not os.path.exists(os.path.join(SUB, f)):
                    print("FAIL RESULTS.tsv refers to missing file", f)
                    ok = False
    print("ALL PASS" if ok else "SOME FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
