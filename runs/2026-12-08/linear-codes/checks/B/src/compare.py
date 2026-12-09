# Compare each claimed cell with a list of prior [n',k',d']_q claims.
# A prior code [n',k',d'] yields [n,k,d] by the standard rules (subcode, shortening, puncturing, padding) iff
#   k' >= k, d' >= d and n' - (k'-k) - (d'-d) <= n.
# Also reports the "nearest" prior codes (same q, k'>=k) by slack = n' - (k'-k) - (d'-d) - n  (<=0 means dominated, with d' >= d).
import sys,re,csv
pack=open('/Users/Shared/eight-hours/c1208-dd708d/claim/PACK.md').read()
items=[(int(a),int(q),int(n),int(k),int(d)) for a,q,n,k,d in re.findall(r'\|\s*(\d+)\s*\|\s*GF\((\d)\)\s*\|\s*\[(\d+),(\d+),(\d+)\]',pack)]
prior=[]
for fn in sys.argv[1:]:
    for line in open(fn):
        line=line.strip()
        if not line or line.startswith('#'): continue
        q,n,k,d,src=line.split(',',4)
        prior.append((int(q),int(n),int(k),int(d),src))
dominated=0
for it,q,n,k,d in items:
    best=None; hits=[]
    for (q2,n2,k2,d2,src) in prior:
        if q2!=q or k2<k: continue
        # allow d2<d too via padding? no: distance can't be raised by standard rules. But report nearness in terms of
        # deficiency: how much higher d the prior code would need: need = d - (d2 - max(0, n2-(k2-k)-n))
        punct=max(0,n2-(k2-k)-n)
        dd=d2-punct   # distance implied at (n,k) by the prior code
        if dd>=d: hits.append((n2,k2,d2,src))
        if best is None or dd>best[0]: best=(dd,n2,k2,d2,src)
    if hits:
        dominated+=1
        print(f'item {it} GF({q}) [{n},{k},{d}]  *** DOMINATED by', hits[:5])
    else:
        print(f'item {it} GF({q}) [{n},{k},{d}]  not dominated; best implied d={best[0] if best else None} from {best[1:] if best else None}')
print('dominated:',dominated,'of',len(items),'; prior entries:',len(prior))
