# Extract (q,n,k,d,source) from Crawford's Zenodo deposit v2.1.0 (tier1 for GF3/4/5 and external_bounds_2026.json)
import json,sys,os
base=sys.argv[1]; out=sys.argv[2]
rows=[]
for q in (2,3,4,5):
    p=os.path.join(base,'submissions/tier1_magma_verified/tier1_gf%d.json'%q)
    for r in json.load(open(p)):
        rows.append((r['q'],r['n'],r['k'],r['d'],'Crawford-Zenodo24979638-tier1'))
j=json.load(open(os.path.join(base,'data/external_bounds_2026.json')))
for r in j['raw_codes']:
    rows.append((r['q'],r['n'],r['k'],r['d'],'CrawfordExt-raw:'+r['short']))
for fld,cells in j['propagated'].items():
    q=int(fld.replace('GF',''))
    for key,r in cells.items():
        rows.append((q,r['n'],r['k'],r['d'],'CrawfordExt-prop:'+r['short']))
with open(out,'w') as f:
    for r in rows: f.write('%d,%d,%d,%d,%s\n'%r)
print(len(rows))
from collections import Counter
print(Counter((r[0],r[4]) for r in rows if r[0] in (3,4,5)))
