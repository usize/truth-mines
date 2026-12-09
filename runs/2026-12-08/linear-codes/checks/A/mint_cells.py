# query MinT (mint.sbg.ac.at) for each claimed cell; report MinT's best known d and its upper bound
import re, glob, os, subprocess, html, time
rows = []
for f in sorted(glob.glob('../claim/codes/*.txt')):
    q, n, k, d = map(int, re.match(r'gf(\d+)_n(\d+)_k(\d+)_d(\d+)', os.path.basename(f)).groups())
    fn = f'web/mint/q_{q}_{n}_{k}.html'
    if not os.path.exists(fn) or os.path.getsize(fn) < 2000:
        subprocess.run(['curl', '-sS', '-L', '-m', '60', '-A', 'Mozilla/5.0', f'http://mint.sbg.ac.at/query.php?i=c&de=1&b={q}&s={n}&n={k}&d=&t=', '-o', fn])
        time.sleep(1)
    x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(fn, errors='replace').read())))
    ds = [(int(m.group(1)), 'Upper bound' in (m.group(2) or '')) for m in re.finditer(r'Linear \[\d+, \d+, (\d+) ?\]- Code over F \d+( — Upper bound on d| — Constructive)?', x)]
    best = max([a for a, ub in ds if not ub], default=None); ub = min([a for a, u in ds if u], default=None)
    rows.append((q, n, k, d, best, ub))
    print(q, n, k, 'claimed', d, 'MinT best known', best, 'MinT upper', ub, '' if best is not None and best < d else '<<< CHECK', flush=True)
open('out/mint_cells.tsv', 'w').write('q\tn\tk\tclaimed_d\tmint_best_known_d\tmint_upper_bound_d\n' + ''.join('\t'.join(map(str, r))+'\n' for r in rows))
print('cells where MinT best known >= claimed d:', sum(1 for r in rows if r[4] is None or r[4] >= r[3]))
