# Merge known lower bounds (live codetables + external claims), close under standard derivations,
# and compare with the claimed cells.
#   usage: python3 -I closure.py [extra_codes.tsv ...]   (tsv lines: q n k d source)
import json, sys, re, glob, os
live = json.load(open('out/codetables_live_2026-12-09.json'))
claim = []
for f in sorted(glob.glob('../claim/codes/*.txt')):
    claim.append(tuple(map(int, re.match(r'gf(\d+)_n(\d+)_k(\d+)_d(\d+)', os.path.basename(f)).groups())))
NMAX = {3: 243, 4: 256, 5: 130}
def build(q, extra):
    N = NMAX[q]
    L = [[0]*(N+2) for _ in range(N+2)]   # L[n][k]
    src = {}
    for c, (lb, ub) in live[str(q)].items():
        n, k = map(int, c.split(','))
        L[n][k] = lb
    for (qq, n, k, d, s) in extra:
        if qq == q and n <= N and d > L[n][k]:
            L[n][k] = d; src[(n, k)] = s
    return L, src
def close(q, L, juxt=False):
    N = NMAX[q]
    changed = True
    while changed:
        changed = False
        for n in range(1, N+1):
            for k in range(1, min(n, 41)+0):
                v = L[n][k]
                c = [L[n-1][k] if n-1 >= k else 0,          # lengthen (append a zero coordinate)
                     L[n+1][k]-1 if n+1 <= N else 0,        # puncture
                     L[n+1][k+1] if n+1 <= N else 0,        # shorten
                     L[n][k+1] if k+1 <= n else 0]          # subcode
                m = max(c)
                if m > v: L[n][k] = m; changed = True
        if juxt:
            for k in range(1, 41):
                for n in range(2*k, N+1):
                    best = max(L[a][k] + L[n-a][k] for a in range(k, n-k+1))
                    if best > L[n][k]: L[n][k] = best; changed = True
    return L
extra = []
for fn in sys.argv[1:]:
    for l in open(fn):
        if l.strip() and not l.startswith('#'):
            p = l.rstrip('\n').split('\t')
            extra.append((int(p[0]), int(p[1]), int(p[2]), int(p[3]), p[4] if len(p) > 4 else fn))
print('extra codes loaded:', len(extra))
for label, ex, jx in (('live table only, trivial derivations', [], False),
                      ('live table only, + juxtaposition', [], True),
                      ('live + external, trivial derivations', extra, False),
                      ('live + external, + juxtaposition', extra, True)):
    hit = []; raised = 0
    for q in (3, 4, 5):
        L, src = build(q, ex)
        base = [row[:] for row in L]
        L = close(q, L, jx)
        for (qq, n, k, d) in claim:
            if qq != q: continue
            if L[n][k] >= d: hit.append((q, n, k, d, L[n][k]))
            if L[n][k] > live[str(q)][f'{n},{k}'][0]: raised += 1
    print(f'{label}: claimed cells already reached: {len(hit)} {hit}; claimed cells where merged bound > table: {raised}')
