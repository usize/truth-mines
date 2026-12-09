#!/usr/bin/env python3
"""Third, independent spot check in pure Python (no shared code with covcheck.c):
for random words x of Z_q^n compute min Hamming distance to the code by brute force and
confirm it is <= R; also report the largest distance seen. Fixed seed. Not exhaustive."""
import sys, random
S = '0123456789abcdefghijklmnopqrstuvwxyz'
q, n, R, path, samples = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
code = [l.strip() for l in open(path) if l.strip()]
assert all(len(c) == n and all(S.index(ch) < q for ch in c) for c in code)
assert len(set(code)) == len(code)
rng = random.Random(20261209)
worst = 0
for _ in range(samples):
    x = ''.join(S[rng.randrange(q)] for _ in range(n))
    best = n
    for c in code:
        d = sum(1 for a, b in zip(x, c) if a != b)
        if d < best:
            best = d
            if best <= 0: break
    worst = max(worst, best)
    if best > R:
        print(f"FAIL: word {x} at distance {best} > {R}"); sys.exit(1)
print(f"q={q} n={n} R={R} M={len(code)} samples={samples} max distance seen={worst} -> all sampled words covered")
