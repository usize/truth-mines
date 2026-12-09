#!/usr/bin/env python3
# Find a linear [n, n-r]_q code (q prime) with covering radius <= R by random parity-check search.
# usage: lincov.py q n R r tries out
import sys, random, itertools
q, n, R, r, tries, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
random.seed(int(sys.argv[7]) if len(sys.argv) > 7 else 1)
Q = q ** r
def enc(v):
    x = 0
    for a in v: x = x * q + a
    return x
for t in range(tries):
    H = [[random.randrange(q) for _ in range(r)] for _ in range(n)]  # columns
    cov = {0}
    cur = {tuple([0]*r)}
    # syndromes reachable with exactly k columns
    for k in range(1, R + 1):
        for cols in itertools.combinations(range(n), k):
            for coefs in itertools.product(range(1, q), repeat=k):
                s = [0]*r
                for c, a in zip(cols, coefs):
                    for i in range(r): s[i] = (s[i] + a * H[c][i]) % q
                cov.add(enc(s))
    if len(cov) == Q:
        # enumerate code: x in Z_q^n with sum x_c H_c = 0
        code = []
        for x in itertools.product(range(q), repeat=n):
            s = [0]*r
            for c in range(n):
                if x[c]:
                    for i in range(r): s[i] = (s[i] + x[c] * H[c][i]) % q
            if not any(s): code.append(x)
        with open(out, 'w') as f:
            for x in code: f.write(''.join('0123456789abcdefghijklmnopqrstuvwxyz'[a] for a in x) + '\n')
        print("found after", t + 1, "tries; size", len(code)); sys.exit(0)
print("not found")
