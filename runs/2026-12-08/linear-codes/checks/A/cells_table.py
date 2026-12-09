# tabulate the live codetables.de per-cell pages (web/bklc_Q_N_K.html) for the 61 claimed cells
import re, glob, os
claim = {}
for f in glob.glob('../claim/codes/*.txt'):
    q, n, k, d = map(int, re.match(r'gf(\d+)_n(\d+)_k(\d+)_d(\d+)', os.path.basename(f)).groups()); claim[(q, n, k)] = d
bad = 0; rows = []
for (q, n, k), d in sorted(claim.items()):
    t = open(f'web/bklc_{q}_{n}_{k}.html', errors='replace').read()
    lb = int(re.search(r'lower bound:[^0-9]*(\d+)', t).group(1)); ub = int(re.search(r'upper bound:[^0-9]*(\d+)', t).group(1))
    lm = re.search(r'last modified:\s*([0-9-]+)', t).group(1)
    txt = re.sub(r'<[^>]+>', '', t)
    cons = re.findall(r'\[\d+\]:\s+(\[[^\n]*)\n\s+([^\n]*)', txt)
    refs = sorted(set(re.findall(r'Lb\(\d+,\d+\) = \d+ (?:is found by [a-z ]+of:|([A-Za-z0-9]+))', txt)) - {''})
    if d != lb+1 or d > ub: bad += 1
    rows.append((q, n, k, d, lb, ub, lm, (cons[0][0][:70]+' / '+cons[0][1][:60]) if cons else '', ' '.join(refs)))
with open('out/codetables_cells.tsv', 'w') as o:
    o.write('q\tn\tk\tclaimed_d\ttable_lb\ttable_ub\tlast_modified\tfirst_construction_step\tBrouwer_Lb_reference\n')
    for r in rows: o.write('\t'.join(map(str, r))+'\n')
print(len(rows), 'cells; cells where claimed d != table lb + 1 or d > ub:', bad)
