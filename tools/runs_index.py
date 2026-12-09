#!/usr/bin/env python3
"""Rebuild runs/index.tsv: every item ever claimed in runs/, one line each, newest first.

Usage: python3 tools/runs_index.py
Reads runs/DATE/RUN/verdicts.csv, and runs/DATE/runs.tsv for the model once it's posted.
Columns: date, run, model, item, claim, valid, new, person.
"""
import csv, pathlib

root = pathlib.Path(__file__).resolve().parent.parent / "runs"
rows = []
models = {}
for m in root.glob("*/runs.tsv"):
    for r in csv.DictReader(open(m), delimiter="\t"):
        models[(m.parent.name, r["run"])] = r["model"]
for v in sorted(root.glob("*/*/verdicts.csv"), reverse=True):
    date, run = v.parent.parent.name, v.parent.name
    for r in csv.DictReader(open(v)):
        rows.append([date, run, models.get((date, run), "not posted yet"), r["item"], r["claim"], r["valid"], r["new"], r["person"]])
with open(root / "index.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["date", "run", "model", "item", "claim", "valid", "new", "person"])
    w.writerows(rows)
print(f"{len(rows)} items in {root / 'index.tsv'}")
