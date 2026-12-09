import json, math, sys, itertools
d=json.load(open('keri_bounds.json'))
res=json.load(open('results.json'))
others={tuple(map(int,k.split(','))):v[1] for k,v in json.load(open('others_best.json')).items()}
marosi={(5,11,5):602,(6,7,3):227,(6,8,3):1005,(6,8,4):166,(6,9,4):660,(6,9,5):119,(6,10,4):2751,(6,10,5):484,(7,8,4):316,(7,9,4):1475,(7,9,5):240,(7,10,5):980,(8,6,4):19,(8,8,4):505,(8,8,5):79,(8,10,5):1883,(8,10,6):324,(9,9,5):684,(9,10,5):3393,(10,9,5):1055,(10,10,5):5799,(10,10,6):802,(12,6,4):39,(13,6,4):45,(14,6,4):50,(15,6,4):57,(17,7,2):245208}
comps={5:[5],7:[7],11:[11],13:[13],17:[17],19:[19],3:[3],2:[2],4:[4,2],6:[2,3],8:[8,4,2],9:[9,3],10:[2,5],12:[4,2,3],14:[2,7],15:[3,5],16:[16,8,4,2],18:[2,9,3],20:[4,2,5],21:[3,7]}
qs=[int(x) for x in sys.argv[1].split(',')]; Rmin=int(sys.argv[2]); Klim=int(sys.argv[3]); minslack=float(sys.argv[4])
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
jobs=[]
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if q not in qs or e.get('ub') is None or R<Rmin or R>=n: continue
    ub=min(marosi.get((q,n,R),e['ub']), others.get((q,n,R),10**18), res.get('%d,%d,%d'%(q,n,R),{}).get('M',10**18))
    if ub<=e.get('lb',0) or q**n>1.1e9: continue
    v=V(q,n,R); N=q**n
    cs=comps[q]
    seen=set()
    for counts in itertools.product(range(0,n+1), repeat=len(cs)):
        G=1
        for c,k in zip(cs,counts): G*=c**k
        if G<2 or G>1.2e6 or N%G: continue
        # p-rank check
        ok=True
        for p in set(f for f in range(2,q+1) if q%f==0 and all(f%t for t in range(2,f))):
            rk=sum(k for c,k in zip(cs,counts) if c%p==0)
            if rk>n: ok=False
        if not ok: continue
        unit=N//G; Kmax=(ub-1)//unit; Ksph=math.ceil(G/v)
        if Kmax<1 or Kmax>Klim: continue
        if Kmax/Ksph<minslack: continue
        mods=','.join(str(c) for c,k in zip(cs,counts) for _ in range(k))
        jobs.append((Kmax/Ksph, q,n,R,mods,Kmax,Ksph,ub,G,min(v,G)))
best={}
for j in jobs:
    k=(j[1],j[2],j[3])
    best.setdefault(k,[]).append(j)
out=[]
for k,L in best.items():
    L.sort(key=lambda j:(j[8]*j[5]))  # cheapest first
    out.extend(L[:3])
out.sort(key=lambda j:j[8]*j[5]*j[9]/1e9)
for j in out: print('slack=%.2f K%d(%d,%d) mods=%s K=%d Ksph=%d ub=%d G=%d S<=%d'%j)
