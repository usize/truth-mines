#!/usr/bin/env python3
"""Rebuild runs/index.tsv: every item ever claimed in runs/, one line each, newest first.

Usage: python3 tools/runs_index.py
Reads runs/DATE/RUN/verdicts.csv. Columns: date, run, item, claim, valid, new, person.
"""
import csv, pathlib

root = pathlib.Path(__file__).resolve().parent.parent / "runs"
rows = []
for v in sorted(root.glob("*/*/verdicts.csv"), reverse=True):
    date, run = v.parent.parent.name, v.parent.name
    for r in csv.DictReader(open(v)):
        rows.append([date, run, r["item"], r["claim"], r["valid"], r["new"], r["person"]])
with open(root / "index.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["date", "run", "item", "claim", "valid", "new", "person"])
    w.writerows(rows)
print(f"{len(rows)} items in {root / 'index.tsv'}")
