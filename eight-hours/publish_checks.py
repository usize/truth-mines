#!/usr/bin/env python3
"""Copy a settled blind check into the public tree: runs/DATE/SLUG/checks/{A,B}, PACK.md, verdicts.csv.
Usage: publish_checks.py PUBLIC_ROOT DATE SLUG LABEL SESSION_A SESSION_B"""
import sys, csv, re, shutil, pathlib, subprocess
pub, date, slug, label, A, B = sys.argv[1:]
RUNS = pathlib.Path.home() / "Workspace/truth-mines/eight-hours/runs"
dest = pathlib.Path(pub) / "runs" / date / slug
SKIP_DIRS = {"web", "sources", "theirs", "prior"}            # downloads and copies of other people's work
SKIP_FILES = re.compile(r"(codetables_live|external_codes|manual_external|_search_\d+\.txt)")
for name, sid in (("A", A), ("B", B)):
    src = RUNS / sid / "stage-1/check"
    out = dest / "checks" / name
    shutil.rmtree(out, ignore_errors=True)
    left = []
    for f in sorted(src.rglob("*")):
        rel = f.relative_to(src)
        if not f.is_file() or f.is_symlink():
            continue
        if rel.parts[0] in SKIP_DIRS or SKIP_FILES.search(f.name) or f.read_bytes()[:4] == b"\x7fELF":
            left.append(str(rel)); continue
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out / rel)
    tops = sorted({p.split("/")[0] + ("/" if "/" in p else "") for p in left})
    (out / "LEFT-OUT.md").write_text("Left out of this folder: downloaded pages, papers and other people's data, copies of the claim's own checker, and compiled programs. "
                                     f"{len(left)} files, in: " + ", ".join(f"`{t}`" for t in tops) + ".\n")
shutil.copy2(RUNS / "packs" / label / "PACK.md", dest / "checks/PACK.md")
# settled verdicts: the two agree (checked before calling this), so take A's, with the claim text from PACK.md
items = {m[1]: m[2].strip() for m in re.finditer(r"^\| (\d+) \| ([^|]+)\|", (RUNS / "packs" / label / "PACK.md").read_text(), re.M)}
va = {r["item"].strip(): r for r in csv.DictReader(open(RUNS / A / "stage-1/check/verdicts.csv"))}
vb = {r["item"].strip(): r for r in csv.DictReader(open(RUNS / B / "stage-1/check/verdicts.csv"))}
assert set(va) == set(vb) == set(items), (len(va), len(vb), len(items))
with open(dest / "verdicts.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["item", "claim", "valid", "new", "checker A's note", "checker B's note"])
    for k in sorted(items, key=int):
        a, b = va[k], vb[k]
        assert (a["valid"].strip(), a["new"].strip()) == (b["valid"].strip(), b["new"].strip()), k
        w.writerow([k, items[k], a["valid"].strip(), a["new"].strip(), a["note"].strip(), b["note"].strip()])
print(dest, len(items), "items")
