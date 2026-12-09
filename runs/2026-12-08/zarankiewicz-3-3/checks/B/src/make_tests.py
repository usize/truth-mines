#!/usr/bin/env python3
"""Build checker test files.
PASS cases (published examples):
  * Bhan et al. arXiv:2605.01120v3 Algorithm 5: 8x23 matrix with 94 ones (z(8,23;3,3)=94).
  * Saurabh arXiv:2608.26603 Appendix A: 13x19 (118), 14x19 (126), 16x18 (136).
FAIL cases (damaged files), derived from claim file z33_10x20_102.txt and from the published 8x23 matrix:
  * one 0 flipped to 1 at a place that creates a K33 (searched for);
  * a planted K33 with ones-count preserved (3x3 block set to 1 and the same number of other ones removed);
  * one 1 flipped to 0 (count wrong);  a row dropped;  a char replaced by '2';  a short row;
  * the all-ones 3x3 matrix; J_{3,3} inside zeros.
"""
import sys, os, re, itertools
lit, claim, out = sys.argv[1], sys.argv[2], sys.argv[3]
def w(name, rows):
    open(os.path.join(out, name), "w").write("\n".join(rows) + "\n")
# --- published: Bhan Algorithm 5
txt = open(os.path.join(lit, "2605.01120.txt"), encoding="latin-1").read().replace("\x00", "")
i = txt.index("# Verified 94-one K_{3,3}-free matrix")
blk = txt[i: txt.index("dtype=int)", i)]
rows = ["".join(re.findall(r"[01]", r)) for r in re.findall(r"\[([01,\s]+)\]", blk)]
rows = [r for r in rows if len(r) == 23]
assert len(rows) == 8, len(rows)
w("pub_bhan_8x23_94.txt", rows)
pub = rows
# --- published: Saurabh Appendix A
txt = open(os.path.join(lit, "2608.26603.txt"), encoding="latin-1").read().replace("\x00", "")
for (m, n, k) in [(13, 19, 118), (14, 19, 126), (16, 18, 136)]:
    rr = [l for l in txt.split("\n") if re.fullmatch(r"[01]{%d}" % n, l.strip())]
    rr = [l.strip() for l in rr]
    # 13x19 and 14x19 have the same width: take in order
    if (m, n) == (13, 19): rr = rr[:13]
    if (m, n) == (14, 19): rr = rr[13:27]
    assert len(rr) == m, (m, n, len(rr))
    w(f"pub_saurabh_{m}x{n}_{k}.txt", rr)
# --- damaged files
base = [l.strip() for l in open(os.path.join(claim, "results", "z33_10x20_102.txt")) if l.strip()]
def k33(rows):
    masks = [int(r, 2) for r in rows]
    return any(bin(masks[a] & masks[b] & masks[c]).count("1") >= 3 for a, b, c in itertools.combinations(range(len(rows)), 3))
# (a) flip one 0->1 creating K33
done = False
for i in range(10):
    for j in range(20):
        if base[i][j] == "0":
            t = list(base); t[i] = t[i][:j] + "1" + t[i][j+1:]
            if k33(t):
                w("bad_10x20_103_flip0to1_K33.txt", t); done = True; break
    if done: break
assert done
# (b) plant K33 at rows 0-2, cols 0-2, then remove other ones to keep count 102
t = [list(r) for r in base]
added = 0
for i in range(3):
    for j in range(3):
        if t[i][j] == "0": t[i][j] = "1"; added += 1
for i in range(9, 2, -1):
    for j in range(19, 2, -1):
        if added and t[i][j] == "1": t[i][j] = "0"; added -= 1
t = ["".join(r) for r in t]
assert sum(r.count("1") for r in t) == 102 and k33(t)
w("bad_10x20_102_plantedK33_samecount.txt", t)
# (c) one 1->0 : count wrong (101) but claimed 102
j = base[0].index("1"); t = list(base); t[0] = t[0][:j] + "0" + t[0][j+1:]
w("bad_10x20_101_flip1to0.txt", t)
# (d) dropped row
w("bad_10x20_rowdropped.txt", base[:-1])
# (e) bad char
t = list(base); t[4] = t[4][:7] + "2" + t[4][8:]
w("bad_10x20_badchar.txt", t)
# (f) short row
t = list(base); t[5] = t[5][:-1]
w("bad_10x20_shortrow.txt", t)
# (g) J33 and J33 inside zeros
w("bad_3x3_9_allones.txt", ["111"] * 3)
w("bad_5x5_9_J33_scattered.txt", ["10101", "00000", "10101", "00000", "10101"])
# (h) damaged published: 8x23 with one extra one creating K33
done = False
for i in range(8):
    for j in range(23):
        if pub[i][j] == "0":
            t = list(pub); t[i] = t[i][:j] + "1" + t[i][j+1:]
            if k33(t): w("bad_bhan_8x23_95_flip0to1_K33.txt", t); done = True; break
    if done: break
assert done   # must exist: z(8,23;3,3)=94 means EVERY added one creates a K33
# small positive: K33 minus one edge (z(3,3;3,3)=8)
w("pub_3x3_8.txt", ["111", "111", "110"])
print("tests written")
