#!/usr/bin/env python3
"""Check the matrices of github.com/joaoamaro70/zarankiewicz (commit d9ce644d, 2026-10-25) with my checker and
compare each with the claim's value for the same cell. Also test whether the claim's matrix is the same matrix
(identical, or equal up to row/column permutation via sorted degree sequences + canonical-ish invariants)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mycheck
src, outdir, claimdir = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
claim = {}
for f in os.listdir(claimdir):
    mm = re.match(r'z33_(\d+)x(\d+)_(\d+)\.txt', f)
    claim[(int(mm.group(1)), int(mm.group(2)))] = (int(mm.group(3)), os.path.join(claimdir, f))
def invariants(rows):
    m, n = len(rows), len(rows[0])
    R = [int(r, 2) for r in rows]
    C = [int(''.join(rows[i][j] for i in range(m)), 2) for j in range(n)]
    rd = sorted(bin(x).count('1') for x in R); cd = sorted(bin(x).count('1') for x in C)
    rp = sorted(bin(R[a] & R[b]).count('1') for a in range(m) for b in range(a))
    cp = sorted(bin(C[a] & C[b]).count('1') for a in range(n) for b in range(a))
    return (tuple(rd), tuple(cd), tuple(rp), tuple(cp))
for f in sorted(os.listdir(src), key=lambda s: tuple(map(int, re.findall(r'\d+', s)))):
    mm = re.match(r'Z_(\d+)_(\d+)\.txt', f)
    if not mm: continue
    m, n = int(mm.group(1)), int(mm.group(2))
    lines = open(os.path.join(src, f)).read().split('\n')
    head = [l for l in lines if l.startswith('#')]
    rows = [l for l in lines if l and not l.startswith('#')]
    ones = sum(r.count('1') for r in rows)
    p = os.path.join(outdir, 'amaro_z33_%dx%d_%d.txt' % (m, n, ones))
    open(p, 'w').write('\n'.join(rows) + '\n')
    ok, msg = mycheck.check(m, n, ones, p)
    c = claim.get((m, n))
    extra = ''
    if c:
        crow = open(c[1]).read().split()
        same = 'IDENTICAL FILE CONTENT' if crow == rows else ('same invariants (possibly isomorphic)' if invariants(crow) == invariants(rows) else 'different matrix')
        extra = ' | claim has %d (%s) -> repo %s claim; %s' % (c[0], os.path.basename(c[1]), '>' if ones > c[0] else ('=' if ones == c[0] else '<'), same)
    print('%2dx%2d repo ones=%3d %s header=%s%s' % (m, n, ones, 'PASS' if ok else 'FAIL ' + msg, head[:1], extra))
