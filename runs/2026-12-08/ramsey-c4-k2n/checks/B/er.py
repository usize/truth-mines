#!/usr/bin/env python3
"""
My own construction of the Erdos-Renyi polarity graph ER_q (q any prime power) and
experiments on vertex deletions.  Independent of the claim's search_code.

GF(p^k) is built as F_p[t]/(f) with f found by brute-force irreducibility test.
"""
import sys, itertools, random


def factor_pp(q):
    for p in range(2, q + 1):
        if q % p == 0:
            k, m = 0, q
            while m % p == 0:
                m //= p
                k += 1
            if m != 1:
                raise ValueError("not a prime power")
            return p, k


class GF:
    """Elements are integers 0..q-1 (base-p digits = polynomial coefficients)."""

    def __init__(self, q):
        self.q = q
        p, k = factor_pp(q)
        self.p, self.k = p, k
        if k == 1:
            self.add = [[(a + b) % p for b in range(q)] for a in range(q)]
            self.mul = [[(a * b) % p for b in range(q)] for a in range(q)]
        else:
            def digits(a):
                return [(a // p ** i) % p for i in range(k)]

            def undigits(d):
                return sum(c * p ** i for i, c in enumerate(d))

            def polymulmod(a, b, f):
                # a,b lists length k; f monic of degree k given as list of k low coeffs
                res = [0] * (2 * k - 1)
                for i, x in enumerate(a):
                    if x:
                        for j, y in enumerate(b):
                            res[i + j] = (res[i + j] + x * y) % p
                for d in range(2 * k - 2, k - 1, -1):
                    c = res[d]
                    if c:
                        res[d] = 0
                        for j in range(k):
                            res[d - k + j] = (res[d - k + j] - c * f[j]) % p
                return res[:k]

            # find irreducible monic f of degree k: t^k + f[k-1] t^(k-1)+...+f[0]
            # brute force: no nontrivial factorisation <=> the quotient ring has no zero divisors
            chosen = None
            for cand in range(q):
                f = digits(cand)
                ok = True
                tab = [[undigits(polymulmod(digits(a), digits(b), f)) for b in range(q)] for a in range(q)]
                for a in range(1, q):
                    row = tab[a]
                    if any(row[b] == 0 for b in range(1, q)):
                        ok = False
                        break
                if ok:
                    chosen = f
                    self.mul = tab
                    break
            assert chosen is not None
            self.add = [[undigits([(x + y) % p for x, y in zip(digits(a), digits(b))]) for b in range(q)] for a in
                        range(q)]
        self.neg = [next(b for b in range(q) if self.add[a][b] == 0) for a in range(q)]
        self.inv = [None] + [next(b for b in range(q) if self.mul[a][b] == 1) for a in range(1, q)]
        self.squares = set(self.mul[a][a] for a in range(1, q))
        # sanity: field axioms spot checks
        assert all(self.mul[a][self.inv[a]] == 1 for a in range(1, q))

    def dot(self, x, y):
        A, M = self.add, self.mul
        return A[A[M[x[0]][y[0]]][M[x[1]][y[1]]]][M[x[2]][y[2]]]


def points(F):
    q = F.q
    pts = [(1, a, b) for a in range(q) for b in range(q)]
    pts += [(0, 1, a) for a in range(q)]
    pts += [(0, 0, 1)]
    return pts


def ER(q):
    F = GF(q)
    pts = points(F)
    n = len(pts)
    assert n == q * q + q + 1
    adj = [0] * n
    absolute = [F.dot(x, x) == 0 for x in pts]
    for i in range(n):
        xi = pts[i]
        for j in range(i + 1, n):
            if F.dot(xi, pts[j]) == 0:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    return F, pts, adj, absolute


def induced(adj, keep):
    """adjacency bitsets of the induced subgraph on the list `keep`"""
    idx = {v: i for i, v in enumerate(keep)}
    out = []
    for v in keep:
        b = 0
        a = adj[v]
        for w in keep:
            if (a >> w) & 1:
                b |= 1 << idx[w]
        out.append(b)
    return out


def stats(adj):
    """returns (max common neighbours, max common non-neighbours over pairs)  -- from the definition"""
    N = len(adj)
    full = (1 << N) - 1
    mc = 0
    mn = 0
    for u in range(N):
        au = adj[u]
        nu = full & ~au & ~(1 << u)
        for v in range(u + 1, N):
            av = adj[v]
            c = bin(au & av).count('1')
            if c > mc:
                mc = c
            k = bin(nu & ~av & ~(1 << v)).count('1')
            if k > mn:
                mn = k
    return mc, mn


def stats_split(adj):
    """as stats, but max common non-neighbours split by adjacent / non-adjacent pairs"""
    N = len(adj)
    full = (1 << N) - 1
    mc = 0
    mn_adj = -1
    mn_non = -1
    for u in range(N):
        au = adj[u]
        nu = full & ~au & ~(1 << u)
        for v in range(u + 1, N):
            av = adj[v]
            c = bin(au & av).count('1')
            if c > mc:
                mc = c
            k = bin(nu & ~av & ~(1 << v)).count('1')
            if (au >> v) & 1:
                if k > mn_adj:
                    mn_adj = k
            else:
                if k > mn_non:
                    mn_non = k
    return mc, mn_adj, mn_non


def write_matrix(adj, path):
    N = len(adj)
    with open(path, 'w') as f:
        for i in range(N):
            f.write(''.join('1' if (adj[i] >> j) & 1 else '0' for j in range(N)) + '\n')


def triangles(adj):
    N = len(adj)
    out = []
    for a in range(N):
        for b in range(a + 1, N):
            if (adj[a] >> b) & 1:
                c = adj[a] & adj[b]
                while c:
                    low = c & -c
                    ci = low.bit_length() - 1
                    if ci > b:
                        out.append((a, b, ci))
                    c ^= low
    return out


def n_secant(adj, absolute, T):
    """number of vertices t of T adjacent to at least one absolute point (polar line secant, q odd)"""
    cnt = 0
    for t in T:
        a = adj[t]
        if any(absolute[j] for j in range(len(adj)) if (a >> j) & 1):
            cnt += 1
    return cnt
