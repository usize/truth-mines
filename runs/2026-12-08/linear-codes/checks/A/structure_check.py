# Independent structural check (pure Python, shares nothing with mycheck.c):
#  1. parse the header of each claim file: parent length N, check polynomial h, punctured coordinates;
#  2. verify h | x^N - 1 over GF(q); build the cyclic code with check polynomial h (generator g=(x^N-1)/h);
#  3. puncture at the listed coordinates and test whether the result has the same row space as the matrix in the file;
#  4. write parent codes to tests/parents/ for an exhaustive minimum-distance run with mycheck.
#  5. compute B_1, B_2 of the dual code directly from the columns (zero columns, proportional column pairs)
#     and compare with the MacWilliams transform of the weight distribution found by mycheck.
import re, glob, os, sys, json
from fractions import Fraction
from math import comb

def field(q):
    if q in (3, 5):
        add = [[(a+b) % q for b in range(q)] for a in range(q)]
        mul = [[(a*b) % q for b in range(q)] for a in range(q)]
    else:
        add = [[a ^ b for b in range(4)] for a in range(4)]
        # 0,1,2,3 = 0,1,w,w+1 ; w^2 = w+1  -> log table: 1=w^0, 2=w^1, 3=w^2
        lg = {1: 0, 2: 1, 3: 2}; ex = [1, 2, 3]
        mul = [[0 if a == 0 or b == 0 else ex[(lg[a]+lg[b]) % 3] for b in range(4)] for a in range(4)]
    neg = [next(b for b in range(q) if add[a][b] == 0) for a in range(q)]
    inv = [0] + [next(b for b in range(1, q) if mul[a][b] == 1) for a in range(1, q)]
    return add, mul, neg, inv

def rref(M, q, F):
    add, mul, neg, inv = F
    M = [r[:] for r in M]; r = 0; ncol = len(M[0])
    for c in range(ncol):
        p = next((i for i in range(r, len(M)) if M[i][c]), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        iv = inv[M[r][c]]; M[r] = [mul[iv][x] for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                f = neg[M[i][c]]
                M[i] = [add[x][mul[f][y]] for x, y in zip(M[i], M[r])]
        r += 1
        if r == len(M): break
    return [row for row in M[:r]]

def polydivmod(a, b, q, F):   # coefficient lists, low -> high
    add, mul, neg, inv = F
    a = a[:]; db = len(b)-1; out = [0]*(max(len(a)-db, 1))
    ib = inv[b[-1]]
    for i in range(len(a)-1, db-1, -1):
        c = mul[a[i]][ib]
        out[i-db] = c
        if c:
            nc = neg[c]
            for j in range(db+1):
                a[i-db+j] = add[a[i-db+j]][mul[nc][b[j]]]
    return out, a[:db]

res = []
for fn in sorted(glob.glob('../claim/codes/*.txt')):
    L = open(fn).read().split('\n')
    hdr = L[0]
    q, n, k, d = map(int, L[1].split())
    G = [list(map(int, l.split())) for l in L[2:2+k]]
    F = field(q)
    m = re.search(r'\[(\d+),(\d+),(\d+)\] code \(x\^(\d+) - 1, check polynomial h=([0-9 ]+)\) punctured at coordinates \(0-based\): ([0-9 ]+)', hdr)
    N, K, D, N2 = map(int, m.group(1, 2, 3, 4)); h = list(map(int, m.group(5).split())); P = list(map(int, m.group(6).split()))
    assert N == N2 and len(h) == K+1 and K == k and len(set(P)) == len(P) == N-n and all(0 <= p < N for p in P), fn
    xN1 = [F[2][1]] + [0]*(N-1) + [1]      # x^N - 1
    found = None
    for order in ('low->high', 'high->low'):
        hh = h if order == 'low->high' else h[::-1]
        g, rem = polydivmod(xN1, hh, q, F)
        if any(rem): continue
        assert len(g) == N-K+1
        par = [[0]*i + g + [0]*(N-len(g)-i) for i in range(K)]
        keep = [j for j in range(N) if j not in set(P)]
        pun = [[r[j] for j in keep] for r in par]
        if rref(pun, q, F) == rref(G, q, F):
            found = order
            pf = f'tests/parents/gf{q}_n{N}_k{K}_d{D}.txt'
            if not os.path.exists(pf):
                open(pf, 'w').write(f'# parent cyclic code, check polynomial {h} ({order}), rebuilt by structure_check.py\n{q} {N} {K} {D}\n' + '\n'.join(' '.join(map(str, r)) for r in par) + '\n')
            break
    # dual-distance facts straight from the columns
    cols = [tuple(G[i][j] for i in range(k)) for j in range(n)]
    zero = sum(1 for c in cols if not any(c))
    def norm(c):
        lead = next(x for x in c if x); iv = F[3][lead]
        return tuple(F[1][iv][x] for x in c)
    cls = {}
    for c in cols:
        if any(c): cls[norm(c)] = cls.get(norm(c), 0)+1
    B1 = (q-1)*zero
    # weight-2 dual words: supported on two proportional nonzero columns ((q-1) each), or on two zero columns ((q-1)^2 each)
    B2 = (q-1)*sum(v*(v-1)//2 for v in cls.values()) + (q-1)**2*(zero*(zero-1)//2)
    res.append((os.path.basename(fn), q, n, k, d, found, B1, B2, len(cls)))
    print(os.path.basename(fn), 'header construction reproduces the matrix row space:', found, '| distinct projective columns', len(cls), 'of', n, '| B1', B1, 'B2', B2, flush=True)
json.dump(res, open('out/structure_check.json', 'w'))
print('files whose header construction reproduces the code:', sum(1 for r in res if r[5]), 'of', len(res))
