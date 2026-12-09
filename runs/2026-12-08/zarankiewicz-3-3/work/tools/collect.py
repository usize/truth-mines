# Collect best verified K33-free matrices per cell from runs/ and copy into submission/results.
import glob, os, re, subprocess, shutil, json
ROOT = "/Users/Shared/eight-hours/1208-5a1794"
CHECK = os.path.join(ROOT, "submission/checker/check_k33_matrix.py")
RUNS = glob.glob(os.path.join(ROOT, "work/zar/runs/*.txt")) + glob.glob(os.path.join(ROOT, "work/zar/extra/*.txt"))
REC = json.load(open(os.path.join(ROOT, "work/tools/records.json")))
RUNS = sorted(set(RUNS))
best = {}
for path in RUNS:
    mm = re.search(r"best_(\d+)_(\d+)", os.path.basename(path))
    if not mm:
        continue
    m, n = int(mm.group(1)), int(mm.group(2))
    out = subprocess.run(["python3", "-I", CHECK, path], capture_output=True, text=True)
    if out.returncode != 0 or "PASS" not in out.stdout:
        continue
    ones = int(re.search(r"ones: (\d+)", out.stdout).group(1))
    if (m, n) not in best or ones > best[(m, n)][0]:
        best[(m, n)] = (ones, path)
rows = []
resdir = os.path.join(ROOT, "submission/results")
shutil.rmtree(resdir, ignore_errors=True)
os.makedirs(resdir, exist_ok=True)
for (m, n), (ones, path) in sorted(best.items()):
    if f"{m},{n}" not in REC:
        continue
    lo, src, up = REC.get(f"{m},{n}", [0, "none", None])
    dst = os.path.join(resdir, f"z33_{m}x{n}_{ones}.txt")
    shutil.copy(path, dst)
    rows.append([m, n, ones, lo, src, up, os.path.relpath(dst, os.path.join(ROOT, "submission"))])
    print(m, n, "best", ones, "previous record", lo, "gain", ones - lo, "upper", up, "|", src)
json.dump(rows, open(os.path.join(ROOT, "work/tools/collected.json"), "w"), indent=1)
with open(os.path.join(ROOT, "submission/RESULTS.tsv"), "w") as fh:
    fh.write("rows_m\tcols_n\tverified_ones\tprevious_published_lower\tsource_of_previous\tpublished_upper\tgain\tfile\n")
    for m, n, ones, lo, s, up, f in rows:
        fh.write(f"{m}\t{n}\t{ones}\t{lo}\t{s}\t{up}\t{ones-lo}\t{f}\n")
