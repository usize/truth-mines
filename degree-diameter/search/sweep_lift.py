#!/usr/bin/env python3
"""Run many lift searches in parallel and keep an honest log.

One job = one shape (degree, base size, cycle length, target diameter) and one seed.
Every job, found or not, gets a line in logs/sweep_lift.tsv with the commit of the
code and the exact command, so it can be re-run. A job that reports FOUND goes
straight to the independent checker; only a PASS is copied into results/.

Usage: sweep_lift.py JOBFILE [-j PARALLEL]
  JOBFILE lines:  tag | degree | base | cycle | diameter | seconds | moves_per_run | seed [| extra args]
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BIN = os.path.join(HERE, "bin", os.environ.get("LIFT_BIN", "lift"))
VERIFY = os.path.join(ROOT, "verify", "verify")
LOG = os.path.join(ROOT, "logs", "sweep_lift.tsv")
RESULTS = os.path.join(ROOT, "results")
TMP = os.path.join(ROOT, "logs", "tmp")


def commit():
    try:
        h = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "search", "verify"], capture_output=True, text=True).stdout.strip()
        return h + ("+dirty" if dirty else "")
    except Exception:
        return "unknown"


def group_order(spec):
    """Order of a group description understood by the -DGEN build of lift.c."""
    total = 1
    for part in spec.split("*"):
        kind, args = part.split(":")
        a = [int(x) for x in args.split(",")]
        fact = lambda n: 1 if n < 2 else n * fact(n - 1)
        total *= {"cyc": lambda: a[0], "dih": lambda: 2 * a[0], "meta": lambda: a[0] * a[1],
                  "dic": lambda: 4 * a[0], "sl2": lambda: a[0] * (a[0] * a[0] - 1),
                  "gl2": lambda: (a[0] ** 2 - 1) * (a[0] ** 2 - a[0]), "aff": lambda: a[0] * a[1],
                  "he": lambda: a[0] ** 3, "sym": lambda: fact(a[0]), "alt": lambda: fact(a[0]) // 2}[kind]()
    return total


def run(job, code):
    tag, d, b, g, k, seconds, moves, seed = job[:8]
    extra = job[8].split() if len(job) > 8 and job[8] else []
    safe = f"{tag}_d{d}_b{b}_g{g}_k{k}_s{seed}"
    out = os.path.join(TMP, safe + ".edges")
    group = None
    if ":" in g:                                      # a group description instead of a cycle length
        group, g = g, str(group_order(g))
        safe = f"{tag}_d{d}_b{b}_{group.replace(':', '').replace(',', '.').replace('*', 'x')}_k{k}_s{seed}"
        out = os.path.join(TMP, safe + ".edges")
        binary = os.path.join(HERE, "bin", "liftg" + ("w" if int(g) > 64 else ""))
        cmd = ["nice", "-n", "10", binary, "-G", group, "-d", d, "-b", b, "-k", k, "-S", seconds, "-m", moves, "-s", seed, "-q", "-o", out] + extra
    else:
        binary = BIN + ("w" if int(g) > 64 else "")      # cycles above 64 need the 128-bit build
        cmd = ["nice", "-n", "10", binary, "-d", d, "-b", b, "-g", g, "-k", k, "-S", seconds, "-m", moves, "-s", seed, "-q", "-o", out] + extra
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    last = [l for l in p.stdout.splitlines() if l.startswith(("FOUND", "NOTFOUND"))]
    summary = last[-1] if last else ("ERROR " + (p.stderr.strip()[:200] or "no output"))
    status, verified, n, deg = "notfound", "", str(int(b) * int(g)), ""
    if summary.startswith("FOUND"):
        status = "found"
        v = subprocess.run([VERIFY, "-f", "edges", out, "-d", d, "-k", k, "-n", n], capture_output=True, text=True).stdout
        for l in v.splitlines():
            if l.startswith("degrees:"):
                deg = l.split("max")[1].split()[0]
            if l.startswith("RESULT:"):
                verified = l.split()[1]
        if verified == "PASS":
            dest = os.path.join(RESULTS, f"d{d}_k{k}_n{n}_{safe}.edges")
            os.replace(out, dest)
            with open(dest + ".how", "w") as f:
                f.write(f"commit {code}\ncommand {' '.join(cmd)}\n{p.stdout}\n--- independent check ---\n{v}")
    elif summary.startswith("ERROR"):
        status = "error"
    best = ""
    if "best score" in summary:
        best = summary.split("best score")[1].split(":")[0].strip()
    evals = summary.split("evals")[-1].strip() if "evals" in summary else ""
    line = "\t".join([time.strftime("%Y-%m-%d %H:%M:%S"), code, tag, d, b, group or g, k, n, seed, status, best, verified, f"{time.time() - t0:.1f}", evals, " ".join(cmd[3:])])
    with open(LOG, "a") as f:
        f.write(line + "\n")
    shown = f"{status:8s} best={best or '0':>4s}" if status != "found" else f"FOUND  verify={verified}"
    print(f"[{tag}] deg {d} diam {k}: base {b} x {'group ' + group if group else 'cycle ' + g} = {n} vertices, seed {seed}: {shown}", flush=True)


def main():
    jobfile = sys.argv[1]
    par = 8
    if "-j" in sys.argv:
        par = int(sys.argv[sys.argv.index("-j") + 1])
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)
    jobs = []
    for line in open(jobfile):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        jobs.append([x.strip() for x in line.split("|")])
    code = commit()
    if not os.path.exists(LOG):
        with open(LOG, "w") as f:
            f.write("when\tcommit\ttag\tdegree\tbase\tcycle\tdiameter\tn\tseed\tstatus\tbest_score\tverified\tseconds\tevals\tcommand\n")
    print(f"{len(jobs)} jobs, {par} at a time, code at commit {code}", flush=True)
    with ThreadPoolExecutor(max_workers=par) as ex:
        list(ex.map(lambda j: run(j, code), jobs))


if __name__ == "__main__":
    main()
