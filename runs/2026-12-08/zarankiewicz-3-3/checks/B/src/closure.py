#!/usr/bin/env python3
"""What do the sources that the CLAIM ITSELF cites already imply, by one-line arguments?

Published lower bounds L(m,n) for z(m,n;3,3), 8<=m<=16, 16<=n<=23, taken ONLY from the papers the
claim cites (so excluding the GitHub repositories that I found):
  * Bhan et al. arXiv:2605.01120v3 Figure 2 (bottom numbers; single numbers = established values),
  * Tan arXiv:2203.02283v2 Table 3 exact (bold) values,
  * Hou arXiv:2608.08549, Afrasyab arXiv:2608.08154, Saurabh arXiv:2608.26603, Collins et al. (12,17)=103.
Elementary rules (each is a one-line argument):
  R1  z(m,n+1) >= z(m,n)+2, z(m+1,n) >= z(m,n)+2   (a new line with two ones cannot lie in a 3x3 all-ones block)
  R2  z(m,n-1) >= z(m,n) - floor(z(m,n)/n)  and same for rows   (delete a lightest line)
"""
import re, os, sys
fig2 = {  # Bhan et al. v3 Fig. 2, lower (bottom) numbers, transcribed by eye from the rendered page 6
 8: [70,74,77,81,84,87,90,94],
 9: [77,81,85,89,93,96,100,103],
 10:[85,90,94,98,99,106,110,112],
 11:[92,96,97,102,111,116,121,118],
 12:[99,102,108,110,113,116,132,125],
 13:[107,106,115,114,119,127,137,135],
 14:[115,118,124,121,125,131,137,138],
 15:[123,125,132,132,138,139,143,149],
 16:[128,128,130,132,146,147,149,158],
}
L = {(m, 16+j): v for m, r in fig2.items() for j, v in enumerate(r)}
src = {k: "Bhan Fig.2" for k in L}
def upd(m, n, v, s):
    if v > L.get((m, n), 0): L[(m, n)] = v; src[(m, n)] = s
# Tan exact values inside the grid that exceed Fig. 2
upd(10,20,102,"Tan 2022 (exact)"); upd(11,18,101,"Tan 2022 (exact)")
upd(12,17,103,"Collins 2016 (exact)")
for (m,n,v) in [(12,18,108),(13,17,110),(13,18,116),(14,17,118),(14,18,124),(15,17,126),(15,18,132)]: upd(m,n,v,"Hou")
for (m,n,v) in [(12,19,114),(12,20,120),(12,21,126),(12,22,132),(13,22,137),(16,17,132)]: upd(m,n,v,"Afrasyab")
for (m,n,v) in [(13,19,118),(14,19,126),(16,18,136),(14,20,126),(16,19,136)]: upd(m,n,v,"Saurabh")
base = dict(L)
changed = True
while changed:
    changed = False
    for (m, n), v in list(L.items()):
        for (mm, nn, vv, why) in [
            (m, n+1, v+2, f"R1 from ({m},{n})>={v}"), (m+1, n, v+2, f"R1 from ({m},{n})>={v}"),
            (m, n-1, v - v//n, f"R2 from ({m},{n})>={v}"), (m-1, n, v - v//m, f"R2 from ({m},{n})>={v}")]:
            if (mm, nn) in L and vv > L[(mm, nn)]:
                L[(mm, nn)] = vv; src[(mm, nn)] = why; changed = True
claim = sys.argv[1]
print("item  cell     claim  cited-papers-LB  closure-LB  how                               verdict")
for line in open(os.path.join(claim, "PACK.md")):
    g = re.match(r"\|\s*(\d+)\s*\|\s*z\((\d+),(\d+);3,3\)\s*>=\s*(\d+)", line)
    if not g: continue
    it, m, n, c = map(int, g.groups())
    v = "IMPLIED by cited papers" if L[(m,n)] >= c else ""
    print(f"{it:4d}  ({m},{n})  {c:5d}  {base[(m,n)]:15d}  {L[(m,n)]:10d}  {src[(m,n)]:32s}  {v}")
