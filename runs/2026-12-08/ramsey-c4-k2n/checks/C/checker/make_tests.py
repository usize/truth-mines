#!/usr/bin/env python3
"""Build test inputs for mycheck.py (published examples + damaged files)."""
import sys, itertools, os
out = sys.argv[1]
claimfile = sys.argv[2]

def write(name, A):
    with open(os.path.join(out, name), 'w') as f:
        for r in A:
            f.write(''.join(map(str, r)) + '\n')

# 1. C5: classical witness R(C4,C4)=R(C4,K_{2,2}) >= 6 (Chvatal-Harary 1972).
A = [[1 if (i - j) % 5 in (1, 4) else 0 for j in range(5)] for i in range(5)]
write('c5.txt', A)

# 2. Petersen graph: C4-free (girth 5), 10 vertices; R(C4,K_{2,5}) = 11 in DS1 table
#    (so it must pass for n=5 and fail for n=4 since R(C4,K_{2,4}) = 9 <= 10).
verts = list(itertools.combinations(range(5), 2))
A = [[1 if not set(u) & set(v) else 0 for v in verts] for u in verts]
write('petersen.txt', A)

# 3. Erdos-Renyi polarity graph ER_5 over GF(5), 31 vertices: the Harborth-Mengersen
#    lower-bound graph giving R(C4,K_{2,21}) >= 32 (DS1 table: 32); must fail for n=20
#    (DS1: R(C4,K_{2,20}) = 30 <= 31).
def er(p):
    pts = []
    for v in itertools.product(range(p), repeat=3):
        if v == (0, 0, 0):
            continue
        # normalise: first non-zero coordinate 1
        f = next(c for c in v if c)
        inv = pow(f, p - 2, p)
        w = tuple(c * inv % p for c in v)
        if w == v:
            pts.append(v)
    return pts, [[1 if (u != v and sum(a * b for a, b in zip(u, v)) % p == 0) else 0
                  for v in pts] for u in pts]
pts, A = er(5)
assert len(pts) == 31
write('er5.txt', A)
pts, A = er(7)
assert len(pts) == 57
write('er7.txt', A)   # HM: R(C4,K_{2,37}) >= 58? (n=(q-1)^2+1=37, n+2q = 51?? not used) -- see run_tests

# 4. Damaged copies of the claim's file.
rows = [list(map(int, l.strip())) for l in open(claimfile) if l.strip()]
N = len(rows)
# 4a. add one edge (first non-adjacent pair) -> expect a C4 or still fine? record result
B = [r[:] for r in rows]
done = False
for i in range(N):
    for j in range(i + 1, N):
        if not B[i][j]:
            B[i][j] = B[j][i] = 1; done = True; break
    if done: break
write('claim_plus_edge.txt', B)
# 4b. remove one edge
B = [r[:] for r in rows]
done = False
for i in range(N):
    for j in range(i + 1, N):
        if B[i][j]:
            B[i][j] = B[j][i] = 0; done = True; break
    if done: break
write('claim_minus_edge.txt', B)
# 4c. asymmetric flip
B = [r[:] for r in rows]
B[0][2] ^= 1
write('claim_asym.txt', B)
# 4d. loop
B = [r[:] for r in rows]
B[3][3] = 1
write('claim_loop.txt', B)
# 4e. truncated row
with open(os.path.join(out, 'claim_trunc.txt'), 'w') as f:
    for i, r in enumerate(rows):
        f.write(''.join(map(str, r))[: (N - 1 if i == 5 else N)] + '\n')
