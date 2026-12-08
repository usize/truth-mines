#!/usr/bin/env python3
# Build master table of best published lower bounds: codetables snapshot (from Crawford's deposit),
# my own live lookups, and all 2026 claims I could find; then propagate by the standard rules.
import json, glob, os, sys, re
B='/Users/Shared/eight-hours/1208-b4af33'
CR=B+'/dl/zenodo/crawford/x'
NMAX={2:256,3:243,4:256,5:130,7:100,8:130,9:130}
lb={}; ub={}; src={}
def put(q,n,k,d,s):
    if q not in NMAX or n>NMAX[q] or k<1 or k>n: return
    if d>lb.get((q,n,k),-1): lb[(q,n,k)]=d; src[(q,n,k)]=s
for q in NMAX:
    d=json.load(open(f'{CR}/data/codetables/codetables_gf{q}.json'))
    for key,(l,u) in d.items():
        n,k=map(int,key.split(',')); put(q,n,k,l,'codetables-snapshot'); ub[(q,n,k)]=u
# my live lookups
for line in open(B+'/dl/codetables/bounds.tsv'):
    f=line.split('\t')
    if len(f)>=5 and f[3].isdigit():
        q,n,k,l=int(f[0]),int(f[1]),int(f[2]),int(f[3])
        if lb.get((q,n,k))!=l: sys.stderr.write(f'live differs from snapshot: q={q} n={n} k={k} live={l} snap={lb.get((q,n,k))}\n')
        put(q,n,k,l,'codetables-live')
# Crawford records
for fn in glob.glob(CR+'/submissions/*/tier*.json'):
    for c in json.load(open(fn)):
        put(c['q'],c['n'],c['k'],c['d'],'Crawford')
ext=json.load(open(CR+'/data/external_bounds_2026.json'))
for c in ext['raw_codes']: put(c['q'],c['n'],c['k'],c['d'],c['short'])
for F,dd in ext['propagated'].items():
    q=int(F[2:])
    for v in dd.values(): put(q,v['n'],v['k'],v['d'],v['short'])
# Vivas
for c in json.load(open(B+'/dl/zenodo/vivas/codes.json'))['improved_table_entries']: put(c['q'],c['n'],c['k'],c['d'],'Vivas')
# extra claims file: q n k d source
xf=B+'/tools/extra_claims.txt'
if os.path.exists(xf):
    for line in open(xf):
        line=line.split('#')[0].split()
        if len(line)>=5: put(int(line[0]),int(line[1]),int(line[2]),int(line[3]),line[4])
# propagate
changed=True
while changed:
    changed=False
    for (q,n,k),d in list(lb.items()):
        for (n2,k2,d2) in ((n+1,k,d),(n-1,k,d-1),(n-1,k-1,d),(n,k-1,d)):
            if n2<=NMAX[q] and 1<=k2<=n2 and d2>lb.get((q,n2,k2),-1):
                lb[(q,n2,k2)]=d2; src[(q,n2,k2)]='derived<-'+src[(q,n,k)].replace('derived<-',''); changed=True
with open(B+'/search/master.txt','w') as f:
    for (q,n,k) in sorted(lb): f.write(f'{q} {n} {k} {lb[(q,n,k)]} {ub.get((q,n,k),-1)} {src[(q,n,k)]}\n')
print('cells',len(lb),'non-table',sum(1 for s in src.values() if not s.startswith('codetables')))
