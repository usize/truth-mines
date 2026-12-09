#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_checker import check
T = sys.argv[1]
cases = [  # file, m, n, ones, expected
 ("pub_bhan_8x23_94.txt", 8, 23, 94, True),
 ("pub_saurabh_13x19_118.txt", 13, 19, 118, True),
 ("pub_saurabh_14x19_126.txt", 14, 19, 126, True),
 ("pub_saurabh_16x18_136.txt", 16, 18, 136, True),
 ("pub_3x3_8.txt", 3, 3, 8, True),
 ("bad_10x20_103_flip0to1_K33.txt", 10, 20, 103, False),
 ("bad_10x20_102_plantedK33_samecount.txt", 10, 20, 102, False),
 ("bad_10x20_101_flip1to0.txt", 10, 20, 102, False),
 ("bad_10x20_rowdropped.txt", 10, 20, 102, False),
 ("bad_10x20_badchar.txt", 10, 20, 102, False),
 ("bad_10x20_shortrow.txt", 10, 20, 102, False),
 ("bad_3x3_9_allones.txt", 3, 3, 9, False),
 ("bad_5x5_9_J33_scattered.txt", 5, 5, 9, False),
 ("bad_bhan_8x23_95_flip0to1_K33.txt", 8, 23, 95, False),
]
allok = True
for f, m, n, k, exp in cases:
    ok, msg = check(m, n, k, os.path.join(T, f))
    good = (ok == exp)
    allok &= good
    print(f"{'ok ' if good else 'XX '} expected {'PASS' if exp else 'FAIL'} got {'PASS' if ok else 'FAIL'}  {f}  [{msg}]")
print("CHECKER TESTS ALL AS EXPECTED" if allok else "CHECKER TEST MISMATCH")
