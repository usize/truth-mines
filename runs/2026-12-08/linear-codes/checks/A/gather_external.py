# Collect every externally published 2026 code over GF(3), GF(4), GF(5) that I could read into out/external_codes.tsv
# columns: q n k d source   (source text starts with PRE or POST relative to the claim session start 2026-12-08 15:34 UTC)
import json, os, re, glob
out = []
Z = 'web/zenodo/'
def add(q, n, k, d, s): out.append((int(q), int(n), int(k), int(d), s))
for ver, tag in (('crawford', 'POST Crawford v2.1.0 (Zenodo 24979638, 2026-12-08 15:59 UTC)'), ('crawford_v2.0.0', 'PRE Crawford v2.0.0 (Zenodo 24972836, 2026-12-08 11:54 UTC)')):
    for q in (3, 4, 5):
        for e in json.load(open(Z+ver+f'/submissions/tier1_magma_verified/tier1_gf{q}.json')):
            add(q, e['n'], e['k'], e['d'], tag+' tier1')
    d = json.load(open(Z+ver+'/data/external_bounds_2026.json'))
    for c in d['raw_codes']:
        if c['q'] in (3, 4, 5): add(c['q'], c['n'], c['k'], c['d'], tag+' external_bounds raw: '+c['short']+' '+c['date'])
    for F, q in (('GF3', 3), ('GF4', 4), ('GF5', 5)):
        for key, c in d['propagated'][F].items():
            add(q, c['n'], c['k'], c['d'], tag+' external_bounds propagated: '+c['source'])
for q in (3, 4, 5):
    for e in json.load(open(Z+f'crawford_v1/crt-qt-code-hunter-v1.0.0/records_gf{q}_verified.json')):
        add(q, e['n'], e['k'], e['d'], 'PRE Crawford v1.0.0 (Zenodo 24865345, 2026-12-05)')
v = json.load(open(Z+'vivas/codes.json'))
for e in v['codes']:
    if e['q'] in (3, 4, 5): add(e['q'], e['n'], e['k'], e['d'], 'PRE Vivas (Zenodo 24962158, 2026-12-08 04:29 UTC)')
for e in v['improved_table_entries']:
    if e['q'] in (3, 4, 5): add(e['q'], e['n'], e['k'], e['d'], 'PRE Vivas derived (Zenodo 24962158)')
for f in glob.glob(Z+'bolivar/*/codes/GF4_*.magma'):
    n, k, d = re.match(r'GF4_(\d+)_(\d+)_(\d+)', os.path.basename(f)).groups()
    add(4, n, k, d, 'PRE Bolivar Centeno (Zenodo 23989999, 2026-11-05)')
# manually transcribed sources (added as they are read)
if os.path.exists('out/manual_external.tsv'):
    for l in open('out/manual_external.tsv'):
        if l.strip() and not l.startswith('#'):
            p = l.rstrip('\n').split('\t'); add(p[0], p[1], p[2], p[3], p[4])
out = sorted(set(out))
# drop records that are impossible (d above the table's upper bound: misprints in the source) and list them
live = json.load(open('out/codetables_live_2026-12-09.json'))
bad = [r for r in out if (f'{r[1]},{r[2]}' in live[str(r[0])] and r[3] > live[str(r[0])][f'{r[1]},{r[2]}'][1]) or r[3] > r[1]-r[2]+1]
out = [r for r in out if r not in bad]
open('out/external_codes_dropped_as_impossible.tsv', 'w').write(''.join('\t'.join(map(str, r))+'\n' for r in bad))
print('dropped as impossible (d above upper bound):', [r[:4] for r in bad])
with open('out/external_codes.tsv', 'w') as o:
    o.write('# q\tn\tk\td\tsource\n')
    for r in out: o.write('\t'.join(map(str, r))+'\n')
print(len(out), 'external code records; distinct (q,n,k):', len(set(r[:3] for r in out)))
