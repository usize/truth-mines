#!/usr/bin/env python3
"""Optional extra (not needed for any verdict): SAT re-check of an upper bound z(m,n;3,3) <= E-1, i.e.
"no K33-free m x n 0/1 matrix has exactly E ones", split by column-degree profile.

Usage: satub.py m n E colmin rowmin [profile_index|list|all] [timeout_s]
  colmin / rowmin: lower bounds on every column / row sum that the caller justifies (e.g. by the deletion lemma
  from an upper bound for the (m, n-1) and (m-1, n) cells).  Use 0 for none.
Encoding: x[i][j]; for every row triple, at most 2 columns contain all three rows (pair/triple auxiliaries +
sequential-counter cardinality); exact column sums in non-increasing order; row sums >= rowmin;
symmetry breaking: rows lexicographically non-increasing, columns of equal degree lexicographically non-increasing
(valid: the row-wise lexicographically largest matrix in an orbit of S_rows x prod S_colclass satisfies both).
"""
import sys, itertools, time
sys.path.append('/home/agent/.local/lib/python3.14/site-packages')
from math import comb
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

def profiles(m, n, E, colmin):
    cap = 2 * comb(m, 3)
    out = []
    def rec(k, rem, mx, cur, used):
        if used > cap: return
        if k == 0:
            if rem == 0: out.append(tuple(cur))
            return
        lo = max(colmin, 0)
        for d in range(min(mx, rem - lo * (k - 1)), lo - 1, -1):
            if d * k < rem: break           # non-increasing: remaining k parts each <= d
            rec(k - 1, rem - d, d, cur + [d], used + comb(d, 3))
    rec(n, E, m, [], 0)
    return out

def build(m, n, prof, rowmin):
    pool = IDPool()
    x = [[pool.id(('x', i, j)) for j in range(n)] for i in range(m)]
    cls = []
    # pair and triple auxiliaries
    for a, b in itertools.combinations(range(m), 2):
        for j in range(n):
            cls.append([-x[a][j], -x[b][j], pool.id(('p', a, b, j))])
    for a, b, c in itertools.combinations(range(m), 3):
        ts = []
        for j in range(n):
            t = pool.id(('t', a, b, c, j)); ts.append(t)
            cls.append([-pool.id(('p', a, b, j)), -x[c][j], t])
        cnf = CardEnc.atmost(lits=ts, bound=2, vpool=pool, encoding=EncType.seqcounter)
        cls.extend(cnf.clauses)
    for j in range(n):
        cnf = CardEnc.equals(lits=[x[i][j] for i in range(m)], bound=prof[j], vpool=pool, encoding=EncType.seqcounter)
        cls.extend(cnf.clauses)
    if rowmin > 0:
        for i in range(m):
            cnf = CardEnc.atleast(lits=x[i], bound=rowmin, vpool=pool, encoding=EncType.seqcounter)
            cls.extend(cnf.clauses)
    def lex_ge(A, B, tag):
        # A >=lex B (first position most significant)
        k = len(A); prev = None
        for q in range(k):
            a, b = A[q], B[q]
            if prev is None:
                cls.append([a, -b])
                if q < k - 1:
                    e = pool.id(('e', tag, q)); cls.append([-e, a, -b]); cls.append([-e, -a, b]); cls.append([e, a, b]); cls.append([e, -a, -b])
                    # e <-> (a == b)   (only e -> eq is needed for soundness of the ordering; full equivalence keeps it tight)
                    prev = e
            else:
                cls.append([-prev, a, -b])
                if q < k - 1:
                    e = pool.id(('e', tag, q)); cls.append([-e, prev]); cls.append([-e, a, -b]); cls.append([-e, -a, b])
                    cls.append([e, -prev, a, b]); cls.append([e, -prev, -a, -b])
                    prev = e
    for i in range(m - 1):
        lex_ge(x[i], x[i + 1], ('r', i))
    for j in range(n - 1):
        if prof[j] == prof[j + 1]:
            lex_ge([x[i][j] for i in range(m)], [x[i][j + 1] for i in range(m)], ('c', j))
    return x, cls, pool

def solve(m, n, prof, rowmin, timeout=None):
    x, cls, pool = build(m, n, prof, rowmin)
    s = Cadical153(bootstrap_with=cls)
    t0 = time.time()
    r = s.solve()
    dt = time.time() - t0
    model = None
    if r:
        mod = set(l for l in s.get_model() if l > 0)
        model = [''.join('1' if x[i][j] in mod else '0' for j in range(n)) for i in range(m)]
    s.delete()
    return r, dt, model, len(cls), pool.top

if __name__ == '__main__':
    m, n, E, colmin, rowmin = map(int, sys.argv[1:6])
    which = sys.argv[6] if len(sys.argv) > 6 else 'list'
    P = profiles(m, n, E, colmin)
    if which == 'list':
        print(len(P), 'profiles'); [print(i, p) for i, p in enumerate(P)]; sys.exit()
    idx = range(len(P)) if which == 'all' else [int(which)]
    allunsat = True
    for i in idx:
        r, dt, model, nc, nv = solve(m, n, P[i], rowmin)
        print('profile %d %s: %s in %.1fs (%d clauses, %d vars)' % (i, P[i], 'SAT' if r else 'UNSAT', dt, nc, nv), flush=True)
        if r:
            allunsat = False; print('\n'.join(model), flush=True)
    if which == 'all':
        print('RESULT z(%d,%d;3,3) %s %d  [colmin=%d rowmin=%d, %d profiles]' % (m, n, '<=' if allunsat else '>=', E - 1 if allunsat else E, colmin, rowmin, len(P)))
