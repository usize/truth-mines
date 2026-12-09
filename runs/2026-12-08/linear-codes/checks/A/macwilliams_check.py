# MacWilliams consistency check of the weight distributions printed by mycheck:
# B_j = q^-k * sum_i A_i K_j(i) must be a nonnegative integer for every j, B_0 = 1, and B_1, B_2 must equal the
# values computed directly from the columns of the matrix by structure_check.py (independent code path).
import re, json, sys
from math import comb
st = {r[0]: r for r in json.load(open('out/structure_check.json'))}
JMAX = 12
ok = 0; tot = 0
for l in open(sys.argv[1]):
    m = re.match(r'\s*WD (\S+) :(.*)', l)
    if not m: continue
    fn = m.group(1).split('/')[-1]
    q, n, k, d = map(int, re.match(r'gf(\d+)_n(\d+)_k(\d+)_d(\d+)', fn).groups())
    A = {0: 1}
    for t in m.group(2).split():
        w, c = t.split(':'); A[int(w)] = int(c)
    tot += 1
    good = sum(A.values()) == q**k and min(w for w in A if w) == d
    B = []
    for j in range(JMAX+1):
        s = 0
        for i, a in A.items():
            s += a*sum((-1)**t*(q-1)**(j-t)*comb(i, t)*comb(n-i, j-t) for t in range(j+1))
        if s % q**k or s < 0: good = False
        B.append(s//q**k)
    if B[0] != 1: good = False
    if fn in st and (B[1] != st[fn][6] or B[2] != st[fn][7]): good = False
    dd = next((j for j in range(1, JMAX+1) if B[j]), None)
    print(fn, 'sum A = q^k:', sum(A.values()) == q**k, 'dual B_0..B_6 =', B[:7], 'dual distance', dd, 'OK' if good else 'INCONSISTENT')
    ok += good
print('consistent:', ok, 'of', tot)
