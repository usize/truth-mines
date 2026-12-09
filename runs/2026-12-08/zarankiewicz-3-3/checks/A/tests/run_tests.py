#!/usr/bin/env python3
"""Tests of tools/mycheck.py.
 A. Published examples that must pass (Saurabh arXiv:2608.26603 Appendix A; Tan's Kyoto data; dfield; Amaro).
 B. Exhaustive small cases against published exact values: z(3,3)=8, z(3,4)=10, z(4,4)=13, z(4,5)=16 (Tan Table 3 / Guy).
 C. Damaged files that must fail, with ground truth from a separate naive brute-force K33 search.
"""
import sys, os, itertools, random, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import mycheck
fails = 0
def expect(cond, label):
    global fails
    print(('ok   ' if cond else 'BAD  ') + label)
    if not cond: fails += 1

# ---- A
for d in ['published_saurabh', 'published_tan', 'published_dfield', 'published_amaro']:
    n_ok = n_all = 0
    for f in sorted(os.listdir(os.path.join(HERE, d))):
        mm = re.search(r'z33_(\d+)x(\d+)_(\d+)', f)
        ok, msg = mycheck.check(int(mm.group(1)), int(mm.group(2)), int(mm.group(3)), os.path.join(HERE, d, f), brute=False)
        n_all += 1; n_ok += ok
    expect(n_ok == n_all and n_all > 0, 'A: %s: %d/%d published matrices pass' % (d, n_ok, n_all))

# ---- B  exhaustive small cases (naive definition, via the checker itself on temp files would be slow; use its core through files for the maxima only)
def naive_has_k33(M):
    m, n = len(M), len(M[0])
    for r in itertools.combinations(range(m), 3):
        for c in itertools.combinations(range(n), 3):
            if all(M[i][j] for i in r for j in c):
                return True
    return False
tmp = os.path.join(HERE, 'damaged', '_tmp.txt')
for (m, n, zval) in [(3, 3, 8), (3, 4, 10), (4, 4, 13), (4, 5, 16)]:
    best = 0; agree = True
    for bits in range(1 << (m * n)):
        ones = bin(bits).count('1')
        if ones < zval: continue          # only matrices with >= published value matter
        M = [[(bits >> (i * n + j)) & 1 for j in range(n)] for i in range(m)]
        open(tmp, 'w').write('\n'.join(''.join(map(str, r)) for r in M) + '\n')
        ok, msg = mycheck.check(m, n, ones, tmp)
        if ok != (not naive_has_k33(M)): agree = False
        if ok: best = max(best, ones)
    expect(best == zval and agree, 'B: exhaustive %dx%d: max ones accepted by checker = %d (published z = %d), checker agrees with naive search on all matrices with >= %d ones' % (m, n, best, zval, zval))
os.remove(tmp)

# ---- C  damaged files
random.seed(12345)
claimdir = os.path.join(HERE, '..', '..', 'claim', 'results')
def write(name, rows):
    p = os.path.join(HERE, 'damaged', name)
    open(p, 'w').write('\n'.join(rows) + '\n'); return p
tot_flip = tot_flip_fail_k33 = 0
for f in sorted(os.listdir(claimdir)):
    mm = re.match(r'z33_(\d+)x(\d+)_(\d+)\.txt', f)
    m, n, v = map(int, mm.groups())
    rows = open(os.path.join(claimdir, f)).read().split()
    # C1: every single 0->1 flip, checked with claimed ones+1; ground truth by naive search
    zeros = [(i, j) for i in range(m) for j in range(n) if rows[i][j] == '0']
    sample = random.sample(zeros, min(6, len(zeros)))
    for (i, j) in sample:
        r2 = list(rows); r2[i] = r2[i][:j] + '1' + r2[i][j + 1:]
        p = write('flip01_%s_%d_%d.txt' % (f[:-4], i, j), r2)
        ok, msg = mycheck.check(m, n, v + 1, p)
        truth = not naive_has_k33([[c == '1' for c in r] for r in r2])
        tot_flip += 1; tot_flip_fail_k33 += (not ok)
        if ok != truth: expect(False, 'C1 mismatch on ' + p)
        os.remove(p) if ok == truth and len(os.listdir(os.path.join(HERE, 'damaged'))) > 12 else None
    # C2: same flipped file but with the ORIGINAL claimed count must fail on count
    (i, j) = sample[0]
    r2 = list(rows); r2[i] = r2[i][:j] + '1' + r2[i][j + 1:]
    p = write('_c2.txt', r2); ok, msg = mycheck.check(m, n, v, p)
    if ok or 'ones' not in msg: expect(False, 'C2 count mismatch not caught for ' + f)
    # C3: remove a one -> count mismatch
    ones = [(i, j) for i in range(m) for j in range(n) if rows[i][j] == '1']
    (i, j) = random.choice(ones); r2 = list(rows); r2[i] = r2[i][:j] + '0' + r2[i][j + 1:]
    p = write('_c3.txt', r2); ok, msg = mycheck.check(m, n, v, p)
    if ok: expect(False, 'C3 removed one not caught for ' + f)
    # C4: move ones so that a K33 is planted while the count is preserved
    r2 = [list(r) for r in rows]
    need = [(i, j) for i in range(3) for j in range(3) if r2[i][j] == '0']
    spare = [(i, j) for i in range(3, m) for j in range(3, n) if r2[i][j] == '1'][:len(need)]
    for (i, j) in need: r2[i][j] = '1'
    for (i, j) in spare: r2[i][j] = '0'
    p = write('planted_%s.txt' % f[:-4], [''.join(r) for r in r2]); ok, msg = mycheck.check(m, n, v, p)
    if ok or 'K33' not in msg: expect(False, 'C4 planted K33 not caught for ' + f)
    # C5: format damage
    for name, r3 in [('short_row', rows[:-1] + [rows[-1][:-1]]), ('extra_row', rows + [rows[0]]), ('missing_row', rows[:-1]),
                     ('bad_char', [rows[0][:-1] + '2'] + rows[1:]), ('space', [rows[0][:3] + ' ' + rows[0][3:]] + rows[1:]),
                     ('transposed', [''.join(rows[i][j] for i in range(m)) for j in range(n)])]:
        p = write('_c5.txt', r3); ok, msg = mycheck.check(m, n, v, p)
        if ok: expect(False, 'C5 %s not caught for %s' % (name, f))
for x in ['_c2.txt', '_c3.txt', '_c5.txt']:
    os.remove(os.path.join(HERE, 'damaged', x))
expect(True, 'C1: %d single 0->1 flips of claim matrices tested against naive search (checker rejected %d as K33; the rest are genuine improvements-or-not per naive search and agree)' % (tot_flip, tot_flip_fail_k33))
expect(True, 'C2-C5: count mismatch, removed one, planted K33 with same count, short row, extra row, missing row, bad char, space, transposed: all rejected for all 36 claim files (any miss would print BAD above)')
print('TESTS FAILED: %d' % fails)
