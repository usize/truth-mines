#!/usr/bin/env python3
"""Best lower/upper bounds on z(m,n;3,3) that were public before 2026-12-08, and what follows from them by the
two elementary lemmas everyone in this literature uses:

  PAD   z(m,n+1) >= z(m,n) + 2   and  z(m+1,n) >= z(m,n) + 2     (a new line with two ones cannot lie in a K33)
  DEL   z(m,n-1) >= e - floor(e/n) if z(m,n) >= e  (delete a lightest column); same for rows
        equivalently  z(m,n) <= floor(n/(n-1) * z(m,n-1))  for upper bounds; same for rows
  and for upper bounds also  z(m,n-1) <= z(m,n) - 2  (contrapositive of PAD).

Sources of the base data are tagged per entry.  Output: per-cell table and, for each of the 25 items,
(base lower bound, source) / (lower bound implied by PAD+DEL from the base data, with derivation chain) / claimed.
"""
import sys
from math import comb
from fractions import Fraction as F

L = {}   # (m,n) -> (value, source)
U = {}
def setL(m, n, v, src):
    for a, b in ((m, n), (n, m)):
        if (a, b) not in L or L[(a, b)][0] < v:
            L[(a, b)] = (v, src)
def setU(m, n, v, src):
    for a, b in ((m, n), (n, m)):
        if (a, b) not in U or U[(a, b)][0] > v:
            U[(a, b)] = (v, src)

# --- Tan arXiv:2203.02283v2 Table 3 (bold = exact; others = Roman upper bound). From out/tan_table3_fonts.txt
tan = {
 3: (3, "8 10 12 14 16 18 20 22 24 26 28 30 32 34 36 38 40 42 44 46 48", 21),
 4: (4, "13 16 18 21 24 26 28 30 32 34 36 38 40 42 44 46 48 50 52 54", 20),
 5: (5, "20 22 25 28 30 33 36 38 41 44 46 49 52 54 57 60 62 64 66", 19),
 6: (6, "26 29 32 36 39 42 45 48 50 53 56 58 61 64 66 69 72 74", 18),
 7: (7, "33 37 40 44 47 50 53 56 60 63 66 69 72 75 78 81 84", 17),
 8: (8, "42 45 50 53 57 60 64 67 70 74 77 81 84 87 90 94", 16),
 9: (9, "49 54 59 64 67 70 73 77 81 85 89 93 96 100 104", 14),
 10: (10, "60 64 68 73 77 81 85 90 94 98 102 108 112 116", 11),
 11: (11, "69 74 80 84 88 92 96 101 109 113 117 121 125", 8),
 12: (12, "80 86 91 96 99 108 113 118 122 127 132 136", 5),
 13: (13, "92 98 104 107 117 122 126 131 136 140 145", 4),
 14: (14, "105 112 115 125 130 136 141 146 151 155", 3),
 15: (15, "120 123 134 139 144 150 155 160 166", 2),
 16: (16, "128 142 148 154 160 165 170 176", 1),
}
for m, (n0, s, nbold) in tan.items():
    for i, v in enumerate(map(int, s.split())):
        n = n0 + i
        if i < nbold:
            setL(m, n, v, 'Tan2022 exact'); setU(m, n, v, 'Tan2022 exact')
        else:
            setU(m, n, v, 'Tan2022 (Roman bound)')
# --- Collins et al. arXiv:1604.01257 Table 4, columns 17 and 18 (upper bounds)
for m, v in {12: 103, 13: 110, 14: 118, 15: 126, 16: 133, 17: 141}.items():
    setU(m, 17, v, 'Collins2016 T4')
setL(12, 17, 103, 'Collins2016 T4 exact')
for m, v in {6: 61, 7: 69, 8: 78, 9: 85, 10: 94, 11: 101, 12: 109, 13: 116, 14: 124, 15: 132, 16: 140, 17: 148, 18: 156}.items():
    setU(m, 18, v, 'Collins2016 T4')
# --- Davies, Gill, Horsley arXiv:2411.18842 Table 2 (upper bounds)
dav = {10: {22: 111, 23: 115}, 11: {19: 108, 20: 112, 21: 116},
       13: {17: 116, 18: 121, 19: 125, 20: 130, 21: 135},
       14: {17: 124, 18: 129, 19: 135, 20: 140, 21: 145, 22: 150},
       15: {17: 132, 18: 138, 19: 143, 20: 149, 21: 154, 23: 165},
       16: {17: 141, 18: 146, 19: 152, 20: 158, 21: 164, 22: 169, 23: 175}}
for m in dav:
    for n, v in dav[m].items():
        setU(m, n, v, 'Davies2024 T2')
# --- Bhan et al. arXiv:2605.01120v3 Figure 2 lower bounds (bottom numbers)
fig2 = {8: {23: 94}, 9: {22: 100, 23: 103}, 10: {20: 99, 21: 106, 22: 110, 23: 112},
        11: {18: 97, 19: 102, 20: 111, 21: 116, 22: 121, 23: 118},
        12: {17: 102, 18: 108, 19: 110, 20: 113, 21: 116, 22: 132, 23: 125},
        13: {17: 106, 18: 115, 19: 114, 20: 119, 21: 127, 22: 137, 23: 135},
        14: {17: 118, 18: 124, 19: 121, 20: 125, 21: 131, 22: 137, 23: 138},
        15: {16: 123, 17: 125, 18: 132, 19: 132, 20: 138, 21: 139, 22: 143, 23: 149},
        16: {16: 128, 17: 128, 18: 130, 19: 132, 20: 146, 21: 147, 22: 149, 23: 158}}
for m in fig2:
    for n, v in fig2[m].items():
        setL(m, n, v, 'Bhan2026 Fig2')
# --- Hou arXiv:2608.08549 (exact)
for (m, n), v in {(12, 18): 108, (13, 17): 110, (13, 18): 116, (14, 17): 118, (14, 18): 124, (15, 17): 126, (15, 18): 132}.items():
    setL(m, n, v, 'Hou2026'); setU(m, n, v, 'Hou2026')
# --- Afrasyab arXiv:2608.08154
for n in range(18, 23):
    setL(12, n, 6 * n, 'Afrasyab2026'); setU(12, n, 6 * n, 'Afrasyab2026')
setL(13, 22, 137, 'Afrasyab2026/Bhan2026'); setU(13, 22, 137, 'Afrasyab2026')
setL(16, 17, 132, 'Afrasyab2026')
# --- Saurabh arXiv:2608.26603
for (m, n), v in {(13, 19): 118, (14, 19): 126, (16, 18): 136, (14, 20): 126, (16, 19): 136}.items():
    setL(m, n, v, 'Saurabh2026')
# extra entries supplied on the command line as m,n,v,src (for sources found later)
EXTRA = [a for a in sys.argv[1:] if a.count(',') >= 3]
for a in EXTRA:
    kind, m, n, v, src = a.split(',', 4)
    (setL if kind == 'L' else setU)(int(m), int(n), int(v), src)

baseL = dict(L); baseU = dict(U)
MAX = 26
# closure
why = {}
changed = True
while changed:
    changed = False
    for (m, n), (v, src) in list(L.items()):
        cands = []
        if n + 1 <= MAX: cands.append(((m, n + 1), v + 2, 'PAD col'))
        if m + 1 <= MAX: cands.append(((m + 1, n), v + 2, 'PAD row'))
        if n > 3: cands.append(((m, n - 1), v - v // n, 'DEL col'))
        if m > 3: cands.append(((m - 1, n), v - v // m, 'DEL row'))
        for key, val, how in cands:
            if key not in L or L[key][0] < val:
                L[key] = (val, '%s from %dx%d>=%d [%s]' % (how, m, n, v, src)); changed = True
    for (m, n), (v, src) in list(U.items()):
        cands = []
        if n + 1 <= MAX: cands.append(((m, n + 1), (v * (n + 1)) // n, 'DEL col'))
        if m + 1 <= MAX: cands.append(((m + 1, n), (v * (m + 1)) // m, 'DEL row'))
        if n > 3: cands.append(((m, n - 1), v - 2, 'PAD col'))
        if m > 3: cands.append(((m - 1, n), v - 2, 'PAD row'))
        for key, val, how in cands:
            if key not in U or U[key][0] > val:
                U[key] = (val, '%s from %dx%d<=%d [%s]' % (how, m, n, v, src)); changed = True

items = [(1,10,20,102),(2,11,18,101),(3,11,19,106),(4,11,23,123),(5,12,23,134),(6,13,19,120),(7,13,20,125),
(8,13,21,131),(9,13,23,140),(10,14,19,128),(11,14,20,131),(12,14,21,136),(13,14,22,142),(14,14,23,146),
(15,15,19,136),(16,15,20,139),(17,15,21,144),(18,15,22,148),(19,15,23,152),(20,16,18,137),(21,16,19,142),
(22,16,20,147),(23,16,21,152),(24,16,22,156),(25,16,23,161)]
print('item cell   claimed | base LB (source) | LB implied by PAD/DEL closure (how) | base UB | closure UB | verdict')
for it, m, n, v in items:
    b = baseL.get((m, n), (None, '-')); c = L[(m, n)]; bu = baseU.get((m, n), (None, '-')); cu = U[(m, n)]
    if b[0] is not None and b[0] >= v: verdict = 'ALREADY PUBLISHED'
    elif c[0] >= v: verdict = 'FOLLOWS by PAD/DEL'
    else: verdict = 'beats closure by %d' % (v - c[0])
    flag = '  !!CLAIM EXCEEDS UB' if v > cu[0] else ''
    print('%2d  %2dx%2d  %3d | %s (%s) | %s (%s) | %s (%s) | %s (%s) | %s%s' % (it, m, n, v, b[0], b[1], c[0], c[1], bu[0], bu[1], cu[0], cu[1], verdict, flag))
print()
print('Grid 9..16 x 16..23:  closureLB/closureUB  (= if equal)')
print('     ' + ' '.join('%9d' % n for n in range(16, 24)))
for m in range(9, 17):
    row = []
    for n in range(16, 24):
        l, u = L[(m, n)][0], U[(m, n)][0]
        row.append('%9s' % (('=%d' % l) if l == u else '%d/%d' % (l, u)))
    print('%4d ' % m + ' '.join(row))
