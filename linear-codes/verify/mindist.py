#!/usr/bin/env python3
"""Independent check of a linear code: rank and minimum distance from its generator matrix alone.

Shares no code with the search (search/qt.c) and needs nothing but Python. Reads a .gen file: lines
starting with # are comments, then "q n k", then k rows of n symbols. Symbols are integers: for a
prime q, integers mod q; for q = 4, 8, 9 the integer c0 + p*c1 + p^2*c2 stands for
c0 + c1*w + c2*w^2 with  w^2 = w + 1 (GF(4)),  w^3 = w + 1 (GF(8)),  w^2 = 2 (GF(9)).

Method: the plainest one. Every nonzero codeword is a constant times one whose first nonzero
coefficient is 1, so walk through all such coefficient vectors, building each codeword by adding one
row multiple at a time, and count nonzero symbols. Slow and simple on purpose.

Usage: mindist.py FILE [-d CLAIMED]      prints n, k, rank, minimum distance; PASS/FAIL if -d is given
"""
import sys


def field(q):
    p, e = {4: (2, 2), 8: (2, 3), 9: (3, 2)}.get(q, (q, 1))
    red = {4: [1, 1], 8: [1, 1, 0], 9: [2, 0]}.get(q)            # w^e = red[0] + red[1] w + ...
    dig = lambda a: [(a // p ** i) % p for i in range(e)]
    und = lambda d: sum(x * p ** i for i, x in enumerate(d))
    add = [[0] * q for _ in range(q)]
    mul = [[0] * q for _ in range(q)]
    for a in range(q):
        for b in range(q):
            da, db = dig(a), dig(b)
            add[a][b] = und([(x + y) % p for x, y in zip(da, db)])
            if e == 1:
                mul[a][b] = (a * b) % q
                continue
            prod = [0] * (2 * e - 1)
            for i in range(e):
                for j in range(e):
                    prod[i + j] = (prod[i + j] + da[i] * db[j]) % p
            for i in range(2 * e - 2, e - 1, -1):
                c, prod[i] = prod[i], 0
                for j in range(e):
                    prod[i - e + j] = (prod[i - e + j] + c * red[j]) % p
            mul[a][b] = und(prod[:e])
    return add, mul


def rank(G, q, add, mul):
    M = [list(r) for r in G]
    rk = 0
    inv = {a: next(b for b in range(1, q) if mul[a][b] == 1) for a in range(1, q)}
    neg = {a: next(b for b in range(q) if add[a][b] == 0) for a in range(q)}
    for col in range(len(M[0])):
        piv = next((r for r in range(rk, len(M)) if M[r][col]), None)
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        s = inv[M[rk][col]]
        M[rk] = [mul[s][x] for x in M[rk]]
        for r in range(len(M)):
            if r != rk and M[r][col]:
                f = neg[M[r][col]]
                M[r] = [add[x][mul[f][y]] for x, y in zip(M[r], M[rk])]
        rk += 1
        if rk == len(M):
            break
    return rk


def main():
    path = sys.argv[1]
    claimed = int(sys.argv[sys.argv.index("-d") + 1]) if "-d" in sys.argv else None
    rows = [l.split() for l in open(path) if l.strip() and not l.startswith("#")]
    q, n, k = map(int, rows[0])
    G = [[int(x) for x in r] for r in rows[1:1 + k]]
    assert len(G) == k and all(len(r) == n and max(r) < q for r in G), "matrix does not match its header"
    add, mul = field(q)
    rk = rank(G, q, add, mul)
    # translation tables: adding the symbol s is  word.translate(T[s]);  we need word + c*row, symbol by symbol
    mult = [[bytes(mul[c][x] for x in G[r]) for c in range(q)] for r in range(k)]
    flat = [bytes(add[a][b] for b in range(q)) for a in range(q)]   # flat[a][b] = a + b
    best, count, words = n + 1, 0, 0
    zero = bytes(n)

    def walk(cur, r):
        nonlocal best, count, words
        if r == k:
            w = n - cur.count(0)
            words += 1
            if w < best:
                best, count = w, 1
            elif w == best:
                count += 1
            return
        walk(cur, r + 1)
        for c in range(1, q):
            row = mult[r][c]
            walk(bytes(flat[a][b] for a, b in zip(cur, row)), r + 1)

    for lead in range(k):                                         # first nonzero coefficient: 1, at row `lead`
        walk(mult[lead][1], lead + 1)
    print(f"q={q} n={n} k={k} rank={rk} minimum distance={best} "
          f"({count * (q - 1)} words of that weight; {words} codewords checked, one per constant multiple)")
    if claimed is not None:
        print("RESULT:", "PASS" if rk == k and best == claimed else "FAIL", f"(claimed {claimed})")


main()
