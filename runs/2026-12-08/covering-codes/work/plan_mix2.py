import json, math, itertools, re
d=json.load(open('keri_bounds.json'))
others={tuple(map(int,k.split(','))):v[1] for k,v in json.load(open('others_best.json')).items()}
res=json.load(open('results.json'))
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
comps={6:[2,3],8:[8,4,2],9:[9,3],10:[2,5],12:[4,2,3],14:[2,7],15:[3,5],16:[16,8,4,2],18:[2,9,3],20:[4,2,5],21:[3,7],11:[11],13:[13],17:[17],19:[19]}
primes_of={q:[p for p in range(2,q+1) if q%p==0 and all(p%t for t in range(2,p))] for q in comps}
done=set()
for l in open('runs/mq.txt'):
    a=l.split(); done.add((a[0],a[1],a[2],a[3],a[4]))
out=[]
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if q not in comps or e.get('ub') is None or R<2 or R>=n or q**n>1.5e9: continue
    ub=min(e['ub'],others.get((q,n,R),10**18),res.get('%d,%d,%d'%(q,n,R),{}).get('M',10**18))
    v=V(q,n,R); cs=comps[q]
    for counts in itertools.product(range(0,n+1),repeat=len(cs)):
        if sum(counts)==0 or sum(counts)>16: continue
        G=1
        for c,k in zip(cs,counts): G*=c**k
        if G>1.2e6 or (q**n)%G: continue
        ok=all(sum(k for c,k in zip(cs,counts) if c%p==0)<=n for p in primes_of[q])
        if not ok: continue
        mods=','.join(str(c) for c,k in zip(cs,counts) for _ in range(k))
        unit=q**n//G
        for K in (2,3):
            vg=v/G
            if K*unit>=ub or vg>=3*K: continue
            if (str(q),str(n),str(R),mods,str(K)) in done: continue
            if G<=3e5:
                good=(K==2 and vg>=0.6) or (K==3 and vg>=0.45)
            else:
                good=(K==2 and vg>=1.0) or (K==3 and vg>=0.8)
            if good: out.append((G,q,n,R,mods,K,K*unit,ub,vg))
out.sort()
seen=set(); res2=[]
for o in out:
    key=(o[1],o[2],o[3],tuple(sorted(o[4].split(','))),o[5])
    if key in seen: continue
    seen.add(key); res2.append(o)
with open('runs/mq2.txt','w') as f:
    for o in res2: f.write('%d %d %d %s %d G=%d # -> %d (ub %d) V/G=%.2f\n'%(o[1],o[2],o[3],o[4],o[5],o[0],o[6],o[7],o[8]))
t=sum(8 if o[0]<=10000 else 25 if o[0]<=100000 else 60 if o[0]<=3e5 else 150 for o in res2)
print(len(res2), t/60, 'min')
import collections; print(collections.Counter(o[1] for o in res2))
