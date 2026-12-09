#!/usr/bin/env python3
"""Run mycheck on every item of PACK.md (file, n, claimed value), plus damaged copies."""
import sys, os, random, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mycheck as mc
G = sys.argv[1]            # path to claim/graphs
direct_limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
ITEMS = [  # item, q, n, claimed R, file      (typed in from PACK.md, not from MANIFEST)
 (1, 5, 19, 29, "q5_n19_N28.txt"), ("1b", 5, 19, 29, "sa_n19_N28.txt"),
 (2, 7, 41, 55, "q7_n41_N54.txt"), (3, 9, 71, 89, "q9_n71_N88.txt"),
 (4, 11, 109, 131, "q11_n109_N130.txt"), (5, 13, 155, 181, "q13_n155_N180.txt"),
 (6, 17, 271, 305, "q17_n271_N304.txt"), (7, 19, 341, 379, "q19_n341_N378.txt"),
 (8, 23, 505, 551, "q23_n505_N550.txt"), (9, 25, 599, 649, "q25_n599_N648.txt"),
 (10, 27, 701, 755, "q27_n701_N754.txt"), (11, 29, 811, 869, "q29_n811_N868.txt"),
 (12, 31, 929, 991, "q31_n929_N990.txt")]
import math
random.seed(2026)
print("item q n claimedR file | N edges degmin degmax maxCommonNbrs maxCommonNonNbrs | lowerbound upperHM | verdict | n-1 test | +edge test | -edge test | routeB")
allok = True
for item, q, n, R, fn in ITEMS:
    assert n == q*q - q - 1 and R == n + 2*q
    # Harborth-Mengersen Thm 1 conditions, recomputed here
    qq = math.isqrt(n - 1) + 1          # ceil(sqrt(n)) for non-square n ; fix below if square
    if math.isqrt(n)**2 == n: qq = math.isqrt(n)
    s = n - (qq - 1)**2
    assert qq == q and 2 <= s <= qq - 1, (n, qq, s)
    upper = n + 2*qq
    path = os.path.join(G, fn)
    t = time.time()
    ok, info = mc.check(path, n, direct=(info_direct := (direct_limit and q <= direct_limit)))
    lb = info.get("lower_bound")
    verdict = "PASS" if (ok and lb == R == upper and info["N"] == R - 1) else "FAIL"
    allok &= verdict == "PASS"
    # tightness: must fail for n-1
    ok2, _ = mc.check(path, n - 1)
    # damaged copies
    rows = mc.read_matrix(path); N = len(rows)
    def damaged(flip_to):
        while True:
            i, j = random.sample(range(N), 2)
            if rows[i][j] != flip_to: break
        b = [list(r) for r in rows]; b[i][j] = b[j][i] = flip_to
        fd, p = tempfile.mkstemp(); os.close(fd)
        open(p, "w").write("\n".join("".join(r) for r in b) + "\n")
        okd, infod = mc.check(p, n); os.unlink(p)
        return "rejected" if not okd else "ACCEPTED"
    print(item, q, n, R, fn, "|", info.get("N"), info.get("edges"), info.get("degmin"), info.get("degmax"),
          info.get("max_cn"), info.get("max_cc"), "|", lb, upper, "|", verdict, "|",
          "rejected" if not ok2 else "ACCEPTED", "|", damaged("1"), "|", damaged("0"), "|",
          ("agree" if info.get("routes_agree") else "DISAGREE") if info_direct else "-",
          f"| {time.time()-t:.1f}s", flush=True)
print("ALL 13 FILES PASS" if allok else "SOME FILE FAILED")
