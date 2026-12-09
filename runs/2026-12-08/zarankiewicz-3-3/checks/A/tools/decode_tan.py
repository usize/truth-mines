#!/usr/bin/env python3
"""Decode every 'z(3,3,m,n) >= k' witness in Tan's Kyoto data file (github.com/Parcly-Taxel/Kyoto, kyoto/data/3x3,
last commit April 2022) to plain 0/1 text files, and check each with my checker.
Format (from the repo's graphs.py docstring): 'h w base64'; bytes are little-endian bit groups of the row-major matrix."""
import sys, os, re, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mycheck
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
lines = open(src).read().split('\n')
cur = None; done = set(); nfail = 0; n = 0
for ln in lines:
    mm = re.match(r'z\(3,3,(\d+),(\d+)\) >= (\d+)', ln)
    if mm:
        cur = tuple(map(int, mm.groups())); continue
    mm = re.match(r'^(\d+) (\d+) ([A-Za-z0-9+/=]+)$', ln)
    if mm and cur:
        h, w = int(mm.group(1)), int(mm.group(2))
        data = base64.b64decode(mm.group(3))
        bits = []
        for b in data:
            for i in range(8):
                bits.append((b >> i) & 1)
        bits = bits[:h*w]
        rows = [''.join(str(x) for x in bits[r*w:(r+1)*w]) for r in range(h)]
        key = (cur, len(done))
        if cur in done and h == w:
            idx = sum(1 for k in os.listdir(outdir) if k.startswith('tan_z33_%dx%d_%d' % cur))
            name = 'tan_z33_%dx%d_%d_alt%d.txt' % (cur + (idx,))
        else:
            name = 'tan_z33_%dx%d_%d.txt' % cur
        done.add(cur)
        p = os.path.join(outdir, name)
        open(p, 'w').write('\n'.join(rows) + '\n')
        ok, msg = mycheck.check(h, w, cur[2], p)
        n += 1; nfail += (not ok) or (h, w) != cur[:2]
        print(name, 'PASS' if ok else 'FAIL', msg[:70])
print('decoded', n, 'witnesses; failures:', nfail)
