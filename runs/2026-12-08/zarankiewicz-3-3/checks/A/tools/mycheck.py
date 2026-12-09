#!/usr/bin/env python3
"""Independent checker for K_{3,3}-free 0/1 matrices (Zarankiewicz z(m,n;3,3)).

Definition used (Zarankiewicz 1951; Guy 1969; Collins et al. arXiv:1604.01257):
z(m,n;s,t) = max number of ones in an m x n 0/1 matrix containing no s x t
submatrix (any s rows, any t columns, not necessarily contiguous) of all ones.
Here s = t = 3, so the symmetric case: no 3 rows and 3 columns all ones.

A file passes iff
  * it has exactly m non-empty lines, each of exactly n characters from {0,1}
    (nothing else in the file except a trailing newline),
  * the number of ones is exactly the claimed value,
  * for every 3 rows, at most 2 columns have ones in all three  (row test),
  * for every 3 columns, at most 2 rows have ones in all three  (column test;
    logically equivalent, computed independently as a cross-check),
  * brute force over all (3 rows, 3 columns) when small enough (third method).
Usage: mycheck.py m n ones FILE
"""
import sys, itertools

def load(path):
    raw = open(path, 'rb').read()
    try:
        txt = raw.decode('ascii')
    except UnicodeDecodeError:
        return None, 'non-ascii bytes'
    lines = txt.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    for i, l in enumerate(lines):
        if l == '' or any(c not in '01' for c in l):
            return None, 'line %d has characters outside {0,1} or is empty: %r' % (i + 1, l)
    return lines, None

def check(m, n, ones, path, brute=True):
    lines, err = load(path)
    if err:
        return False, err
    if len(lines) != m:
        return False, 'expected %d rows, got %d' % (m, len(lines))
    for i, l in enumerate(lines):
        if len(l) != n:
            return False, 'row %d has length %d, expected %d' % (i + 1, len(l), n)
    cnt = sum(l.count('1') for l in lines)
    if cnt != ones:
        return False, 'ones = %d, claimed %d' % (cnt, ones)
    rows = [int(l, 2) for l in lines]
    cols = [int(''.join(lines[i][j] for i in range(m)), 2) for j in range(n)]
    worst_r = 0
    for a, b, c in itertools.combinations(range(m), 3):
        k = (rows[a] & rows[b] & rows[c]).bit_count()
        if k > worst_r:
            worst_r = k
        if k >= 3:
            return False, 'K33: rows %d,%d,%d share %d columns' % (a, b, c, k)
    worst_c = 0
    for a, b, c in itertools.combinations(range(n), 3):
        k = (cols[a] & cols[b] & cols[c]).bit_count()
        if k > worst_c:
            worst_c = k
        if k >= 3:
            return False, 'K33: cols %d,%d,%d share %d rows' % (a, b, c, k)
    if brute:
        M = [[ch == '1' for ch in l] for l in lines]
        for a, b, c in itertools.combinations(range(m), 3):
            common = [j for j in range(n) if M[a][j] and M[b][j] and M[c][j]]
            if len(common) >= 3:
                return False, 'K33 (brute): rows %d,%d,%d cols %s' % (a, b, c, common[:3])
    rs = sorted(l.count('1') for l in lines)
    cs = sorted(c.bit_count() for c in cols)
    return True, 'ones=%d maxcommon(row-triples)=%d maxcommon(col-triples)=%d rowdeg=%s coldeg=%s' % (
        cnt, worst_r, worst_c, rs, cs)

if __name__ == '__main__':
    m, n, ones = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    ok, msg = check(m, n, ones, sys.argv[4])
    print(('PASS ' if ok else 'FAIL ') + msg)
    sys.exit(0 if ok else 1)
