# parse live codetables.de Tables.php pages (saved html) into json {q: {"n,k": [lb,ub]}}
import re, json, sys
out = {}
for q in (3, 4, 5):
    t = open(f'web/table_q{q}.html', errors='replace').read()
    d = {}
    for m in re.finditer(r'title="n=(\d+), k=(\d+)"[^>]*HREF="BKLC\.php\?q=(\d+)&n=\d+&k=\d+">([0-9]+)(?:-([0-9]+))?</A>', t):
        n, k, qq, lb, ub = m.groups()
        assert int(qq) == q
        d[f'{n},{k}'] = [int(lb), int(ub) if ub else int(lb)]
    out[q] = d
    print(q, len(d), 'cells', file=sys.stderr)
json.dump(out, open('out/codetables_live_2026-12-09.json', 'w'))
