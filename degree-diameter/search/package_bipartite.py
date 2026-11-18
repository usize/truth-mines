#!/usr/bin/env python3
"""Collect the best verified bipartite graph for each cell into results/bipartite/, re-checking everything.

For every verified graph in results/ that came from a bipartite run (its .how file shows "-A"), keep the
largest per (degree, diameter). Each kept graph is checked again from its file alone by the two
breadth-first checkers and the bipartite test, copied to results/bipartite/d<D>_k<K>_n<N>.edges, and,
when the group is cyclic, given a short construction file (rules) that results/construct_cyclic.py can
rebuild it from; the rebuilt graph must have exactly the same edges. Writes results/bipartite/README.md.

Usage: package_bipartite.py
"""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "bipartite")
# the Combinatorics Wiki table as read on 2026-11-17: (degree, diameter) -> (largest known, proved upper limit)
TABLE = {(3, 7): (168, 248), (3, 8): (256, 504), (3, 9): (506, 1016), (3, 10): (800, 2040),
         (4, 5): (160, 236), (4, 7): (840, 2180), (4, 8): (2184, 6554),
         (5, 5): (336, 676), (5, 7): (3110, 10916), (6, 5): (684, 1556),
         (7, 4): (346, 518), (7, 5): (1134, 3106), (8, 5): (1710, 5596)}


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT).stdout


def edge_set(path):
    s = set()
    for l in open(path):
        p = l.split()
        if len(p) >= 2 and p[0] != p[1]:
            a, b = int(p[0]), int(p[1])
            s.add((min(a, b), max(a, b)))
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    best = {}
    for name in os.listdir(RES):
        m = re.match(r"d(\d+)_k(\d+)_n(\d+)_.*\.edges$", name)
        how = os.path.join(RES, name + ".how")
        if not m or not os.path.exists(how):
            continue
        text = open(how).read()
        if " -A " not in text:
            continue
        d, k, n = map(int, m.groups())
        if (d, k) not in best or n > best[(d, k)][0]:
            best[(d, k)] = (n, name, text)
    rows = []
    for (d, k), (n, name, how) in sorted(best.items()):
        src = os.path.join(RES, name)
        v1 = run("./verify/verify", "-f", "edges", src, "-d", str(d), "-k", str(k), "-n", str(n))
        v2 = run("python3", "verify/verify.py", "edges", src)
        bp = run("python3", "search/is_bipartite.py", src)
        last = v2.strip().splitlines()[-1] if v2.strip() else ""
        ok = ("RESULT: PASS" in v1 and f"vertices {n} " in last and f"max degree {d} " in last
              and last.endswith(f"diameter {k}") and "BIPARTITE" in bp)
        regular = f"min {d}, max {d}" in v1
        dst = os.path.join(OUT, f"d{d}_k{k}_n{n}.edges")
        shutil.copyfile(src, dst)
        shutil.copyfile(src + ".how", dst + ".how")
        cmd = next((l for l in how.splitlines() if l.startswith("command ")), "")
        shape = re.search(r"-b (\d+) -g (\d+)", cmd) or re.search(r"-G (\S+) -d \d+ -b (\d+)", cmd)
        state = re.search(r"-O (\S+)", cmd)
        desc, rebuilt = "", ""
        if " -G " in cmd:
            desc = f"{shape.group(2)} classes over the group `{shape.group(1)}`"
        else:
            desc = f"{shape.group(1)} classes over the cyclic group Z_{shape.group(2)}"
            if state and os.path.exists(os.path.join(ROOT, state.group(1))):
                rules = os.path.join(OUT, f"d{d}_k{k}_n{n}.rules")
                open(rules, "w").write(run("python3", "search/state_to_rules.py", state.group(1)))
                tmp = os.path.join(OUT, ".rebuilt.edges")
                open(tmp, "w").write(run("python3", "results/construct_cyclic.py", rules))
                rebuilt = "yes" if edge_set(tmp) == edge_set(dst) else "NO"
                os.remove(tmp)
        tab, ub = TABLE.get((d, k), (None, None))
        secs = re.search(r"time ([0-9.]+)s evals (\d+)", how)
        rows.append((d, k, tab, ub, n, desc, "PASS" if ok else "CHECK", "yes" if regular else "no", rebuilt or "n/a",
                     f"{secs.group(1)} s, {int(secs.group(2)):,} candidates" if secs else ""))
        print(f"({d},{k}): {n} (table {tab}) {desc}: checks {'PASS' if ok else 'CHECK'}, rebuilt from rules: {rebuilt or 'n/a'}")
    with open(os.path.join(OUT, "README.md"), "w") as f:
        f.write("# Bipartite graphs above the table of largest known bipartite graphs\n\n"
                "Table values and upper limits are those of the Combinatorics Wiki page \"The Degree Diameter Problem for\n"
                "Bipartite Graphs\" as read on 2026-11-17 (its table is dated January 2012). Every graph here was found by\n"
                "`search/lift.c -A` and re-checked by `search/package_bipartite.py`: two independent breadth-first\n"
                "checkers and a bipartite test, from the edge file alone. **Status: verified here; whether each is new\n"
                "depends on the literature since 2012, which is being checked. Nothing has been submitted.**\n\n"
                "| degree | diameter | table | upper limit | here | shape | checks | regular | rebuilt from its rules | found after |\n"
                "|---|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| " + " | ".join(str(x) for x in r) + " |\n")
        f.write("\nFiles: `d<D>_k<K>_n<N>.edges` (the graph), `.edges.how` (command, seed, code version, checker output),\n"
                "`.rules` (for cyclic groups: the whole construction; `python3 ../construct_cyclic.py FILE.rules` rebuilds the graph).\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
