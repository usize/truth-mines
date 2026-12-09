#!/usr/bin/env python3
"""Independent checker for lower-bound witnesses for R(C4, K_{2,n}).

Definition (Radziszowski DS1, Sec. 1): R(G,H) is the least N such that every
red/blue colouring of the edges of K_N has a red copy of G or a blue copy of H
(as subgraphs, not necessarily induced).  A graph F on N vertices with
  (a) no subgraph C4, and
  (b) no subgraph K_{2,n} in its complement
is therefore a witness for R(C4,K_{2,n}) >= N+1  (red = F, blue = complement).

This file was written from that definition, without looking at the claim's
check.py.  Two deliberately different tests are run for each property:

 C4 test 1 (literal): look for 4 distinct vertices a,b,c,d with ab,bc,cd,da edges.
 C4 test 2 (counting): any two distinct vertices have <= 1 common neighbour.
 K2n test 1 (literal): for every unordered pair {x,y}, build the set S of
     vertices z not in {x,y} with xz and yz both NON-edges of F (edges of the
     complement); a blue K_{2,n} with 2-side {x,y} exists iff |S| >= n.
     (For n >= 3 the 2-side of K_{2,n} is determined; for a copy of K_{2,n}
     the edge/non-edge xy is irrelevant.)
 K2n test 2 (matrix): complement matrix B = J - I - A, (B*B)[x][y] for x != y
     counts common complement-neighbours; need max < n.

Usage: mycheck.py FILE n
Exit status 0 iff witness accepted.
"""
import sys, itertools

def read_matrix(path):
    rows = []
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith('#'):
                continue
            s = s.replace(' ', '').replace(',', '')
            if set(s) - set('01'):
                raise ValueError('non 0/1 character in row %d' % (len(rows) + 1))
            rows.append([int(ch) for ch in s])
    N = len(rows)
    for i, r in enumerate(rows):
        if len(r) != N:
            raise ValueError('row %d has length %d, expected %d' % (i, len(r), N))
    for i in range(N):
        if rows[i][i] != 0:
            raise ValueError('non-zero diagonal at %d' % i)
        for j in range(N):
            if rows[i][j] != rows[j][i]:
                raise ValueError('not symmetric at (%d,%d)' % (i, j))
    return rows

def find_c4_literal(A):
    N = len(A)
    adj = [[j for j in range(N) if A[i][j]] for i in range(N)]
    for a in range(N):
        for b in adj[a]:
            for c in adj[b]:
                if c == a:
                    continue
                for d in adj[c]:
                    if d == b or d == a:
                        continue
                    if A[d][a]:
                        return (a, b, c, d)
    return None

def max_common_neighbours(A):
    N = len(A)
    best = (-1, None)
    for x in range(N):
        for y in range(x + 1, N):
            c = sum(1 for z in range(N) if A[x][z] and A[y][z])
            if c > best[0]:
                best = (c, (x, y))
    return best

def find_blue_k2n_literal(A, n):
    """Return (x,y,S) for a K_{2,n} in the complement, or None; also max |S|."""
    N = len(A)
    worst = (-1, None)
    for x, y in itertools.combinations(range(N), 2):
        S = [z for z in range(N) if z != x and z != y and A[x][z] == 0 and A[y][z] == 0]
        if len(S) > worst[0]:
            worst = (len(S), (x, y))
        if len(S) >= n:
            return (x, y, S), worst
    return None, worst

def max_common_complement_neighbours_matrix(A):
    N = len(A)
    B = [[0 if (i == j or A[i][j]) else 1 for j in range(N)] for i in range(N)]
    best = -1
    for x in range(N):
        Bx = B[x]
        for y in range(N):
            if x == y:
                continue
            By = B[y]
            v = sum(Bx[z] * By[z] for z in range(N))
            if v > best:
                best = v
    return best

def check(path, n, verbose=True):
    A = read_matrix(path)
    N = len(A)
    m = sum(map(sum, A)) // 2
    degs = sorted(sum(r) for r in A)
    ok = True
    c4 = find_c4_literal(A)
    mc, pair = max_common_neighbours(A)
    if (c4 is None) != (mc <= 1):
        raise AssertionError('the two C4 tests disagree')
    k2n, worst = find_blue_k2n_literal(A, n)
    mm = max_common_complement_neighbours_matrix(A)
    if (k2n is None) != (mm < n):
        raise AssertionError('the two K_{2,n} tests disagree')
    if verbose:
        print('file: %s' % path)
        print('  N = %d vertices, %d edges, degree multiset: %s' % (
            N, m, ' '.join('%d^%d' % (d, degs.count(d)) for d in sorted(set(degs)))))
        print('  red C4: %s (max common neighbours of a pair = %d)' % (
            'NONE' if c4 is None else 'FOUND %s' % (c4,), mc))
        print('  blue K_{2,%d}: %s (max common non-neighbours of a pair = %d)' % (
            n, 'NONE' if k2n is None else 'FOUND with 2-side (%d,%d)' % (k2n[0], k2n[1]), mm))
    ok = (c4 is None) and (k2n is None)
    if verbose:
        if ok:
            print('  ACCEPT: witness for R(C4,K_{2,%d}) >= %d' % (n, N + 1))
        else:
            print('  REJECT: not a witness for R(C4,K_{2,%d}) >= %d' % (n, N + 1))
    return ok

if __name__ == '__main__':
    path, n = sys.argv[1], int(sys.argv[2])
    try:
        ok = check(path, n)
    except ValueError as e:
        print('file: %s\n  REJECT (malformed): %s' % (path, e))
        ok = False
    sys.exit(0 if ok else 1)
