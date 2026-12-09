#!/usr/bin/env python3
"""Commit runs to the private repo in runs/, which is copied to a private backup. run.py does this by itself.

Usage: python3 backup.py ID...

Git keeps every version forever, so a run is limited to TOTAL bytes, and to BIG bytes for any file outside
`submission`. The records and submissions go first, then the smallest files. Whatever is left out stays on the
laptop and is listed in the run's not-backed-up.txt.
"""
import fcntl, json, os, pathlib, stat, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
TOKEN = pathlib.Path.home() / ".config/eight-hours/token.env"
BIG, TOTAL = 50_000_000, 2_000_000_000


def keep(rid, root=HERE / "runs", token=TOKEN):
    """Returns a line that says what happened"""
    run = root / rid
    rec = json.loads((run / "run.json").read_text())
    git = lambda *c, **k: subprocess.run(["git", "-C", str(root), *c], check=True, capture_output=True, **k).stdout
    secret = token.read_text().strip().partition("=")[2] if token.exists() else ""
    if secret:                                          # -D skip: a named pipe would make grep wait forever
        r = subprocess.run(["/usr/bin/grep", "-rlF", "-D", "skip", "-f", "/dev/stdin", str(run)], input=secret.encode() + b"\n", capture_output=True)
        if r.returncode != 1:                           # 1 means it looked everywhere and found nothing
            raise RuntimeError("the sign-in token may be in these files, so nothing was backed up: " + (r.stdout + r.stderr).decode(errors="replace")[:500])

    for d, dirs, names in os.walk(run):                 # git won't look inside another repo, so give its .git a plain name
        if ".git" in dirs + names:
            os.rename(f"{d}/.git", f"{d}/.git-saved")
            if ".git" in dirs:
                dirs[dirs.index(".git")] = ".git-saved"
    files = []
    for d, dirs, names in os.walk(run):
        for f in names + [x for x in dirs if os.path.islink(f"{d}/{x}")]:
            p = pathlib.Path(d, f)
            parts, st = p.relative_to(run).parts, p.lstat()
            if not (stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode)) or parts in ((".lock",), ("run.tmp",), ("not-backed-up.txt",)):
                continue
            first = len(parts) == 1 or parts[1] == "submission"
            files.append((not first, st.st_size, str(p.relative_to(root))))
    take, leave, total = [], [], 0
    for later, size, p in sorted(files):
        if total + size > TOTAL or (later and size > BIG):
            leave.append(f"{size:>14,}  {p}\n")
        else:
            take.append(p)
            total += size
    (run / "not-backed-up.txt").write_text("".join(leave))
    take.append(f"{rid}/not-backed-up.txt")

    with (root / ".git/backup.lock").open("w") as lock:  # runs that started together may end together
        fcntl.flock(lock, fcntl.LOCK_EX)
        # store the bytes as they are, whatever the model's own .gitattributes say
        (root / ".git/info").mkdir(exist_ok=True)
        (root / ".git/info/attributes").write_text("* -text -filter -ident -working-tree-encoding\n")
        git("--literal-pathspecs", "add", "-f", "--pathspec-from-file=-", "--pathspec-file-nul", input=b"\0".join(map(os.fsencode, take)))
        if not git("diff", "--cached", "--name-only"):
            return "already backed up"
        s = rec["stages"][-1]
        git("commit", "-q", "-m", f"{rid} {rec['model']}, stage {len(rec['stages'])}: {s.get('ended')}, {s.get('claim')}")
    return f"committed {len(take)} files, {total / 1e6:.0f} MB" + (f". {len(leave)} left out, see not-backed-up.txt" if leave else "")


if __name__ == "__main__":
    for rid in sys.argv[1:] or sys.exit(__doc__):
        print(rid, keep(rid))
