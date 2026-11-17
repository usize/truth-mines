#!/usr/bin/env python3
"""Run many cover2 searches in parallel and keep an honest log.

Each job is one configuration (group, type, size matrix K, seed, time budget).
Every job, found or not, gets one line in logs/sweep.tsv with the commit of the
code that ran it and its exact command line, so any line can be re-run.
A job that reports FOUND is immediately handed to the independent checker
(verify/verify); only if that passes is the graph copied into results/.

Usage: sweep.py JOBFILE [-j PARALLEL]
  JOBFILE lines:  tag | group | type | K | seconds | moves_per_run | seed
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BIN = os.path.join(HERE, "bin", "cover2")
VERIFY = os.path.join(ROOT, "verify", "verify")
LOG = os.path.join(ROOT, "logs", "sweep.tsv")
RESULTS = os.path.join(ROOT, "results")
TMP = os.path.join(ROOT, "logs", "tmp")


def commit():
    try:
        h = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "search", "verify"], capture_output=True, text=True).stdout.strip()
        return h + ("+dirty" if dirty else "")
    except Exception:
        return "unknown"


def run(job, code):
    tag, group, typ, K, seconds, moves, seed = job
    safe = f"{tag}_{group}_{typ}_{K}_s{seed}".replace(":", "-").replace(",", ".").replace(";", "_")
    out = os.path.join(TMP, safe + ".edges")
    cmd = ["nice", "-n", "10", BIN, "-G", group, "-t", typ, "-K", K, "-S", str(seconds), "-m", str(moves), "-s", str(seed), "-q", "-o", out]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    last = [l for l in p.stdout.splitlines() if l.startswith(("FOUND", "NOTFOUND"))]
    summary = last[-1] if last else ("ERROR " + (p.stderr.strip()[:200] or "no output"))
    status, verified, n, d = "notfound", "", "", ""
    if summary.startswith("FOUND"):
        status = "found"
        v = subprocess.run([VERIFY, "-f", "edges", out, "-k", "2"], capture_output=True, text=True).stdout
        info = {}
        for l in v.splitlines():
            if l.startswith("vertices:"):
                n = l.split()[1]
            if l.startswith("degrees:"):
                d = l.split("max")[1].split()[0]
            if l.startswith("RESULT:"):
                verified = l.split()[1]
        if verified == "PASS":
            dest = os.path.join(RESULTS, f"d{d}_k2_n{n}_{safe}.edges")
            os.replace(out, dest)
            with open(dest + ".how", "w") as f:
                f.write(f"commit {code}\ncommand {' '.join(cmd)}\n{p.stdout}\n--- independent check ---\n{v}")
    elif summary.startswith("ERROR"):
        status = "error"
    best = ""
    if "best score" in summary:
        best = summary.split("best score")[1].split(":")[0].strip()
    line = "\t".join([time.strftime("%Y-%m-%d %H:%M:%S"), code, tag, group, typ, K, str(seed), status, best, n, d, verified, f"{time.time() - t0:.1f}", " ".join(cmd[3:])])
    with open(LOG, "a") as f:
        f.write(line + "\n")
    shown = f"{status:8s} best={best or '0':>3s}" if status != "found" else f"FOUND n={n} deg={d} verify={verified}"
    print(f"[{tag}] {group} {typ} K={K} seed={seed}: {shown}", flush=True)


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
            f.write("when\tcommit\ttag\tgroup\ttype\tK\tseed\tstatus\tbest_score\tn\tmax_degree\tverified\tseconds\tcommand\n")
    print(f"{len(jobs)} jobs, {par} at a time, code at commit {code}", flush=True)
    with ThreadPoolExecutor(max_workers=par) as ex:
        list(ex.map(lambda j: run(j, code), jobs))


if __name__ == "__main__":
    main()
