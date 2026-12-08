import json, math, sys
d=json.load(open('keri_bounds.json'))
others={tuple(map(int,k.split(','))):v[1] for k,v in json.load(open('others_best.json')).items()}
res=json.load(open('results.json'))
marosi={(5,11,5):602,(6,7,3):227,(6,8,3):1005,(6,8,4):166,(6,9,4):660,(6,9,5):119,(6,10,4):2751,(6,10,5):484,(7,8,4):316,(7,9,4):1475,(7,9,5):240,(7,10,5):980,(8,6,4):19,(8,8,4):505,(8,8,5):79,(8,10,5):1883,(8,10,6):324,(9,9,5):684,(9,10,5):3393,(10,9,5):1055,(10,10,5):5799,(10,10,6):802,(12,6,4):39,(13,6,4):45,(14,6,4):50,(15,6,4):57,(17,7,2):245208}
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
done=set(l.split()[0] for l in open(sys.argv[1])) if len(sys.argv)>1 else set()
out=[]
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if q<3 or e.get('ub') is None or R<2 or R>=n: continue
    ub=min(e['ub'],marosi.get((q,n,R),10**18),others.get((q,n,R),10**18),res.get('%d,%d,%d'%(q,n,R),{}).get('M',10**18))
    for r in range(1,n):
        G=q**r; unit=q**(n-r)
        if G>3e5: break
        v=V(q,n,R)
        for K in (2,3):
            if K*unit<ub and v*K>=1.0*G and v<G*1.0*K*3:
                tag='%d_%d_%d_%d_%d'%(q,n,R,r,K)
                if tag in done: continue
                out.append((G, q,n,R,r,K,K*unit,ub,v/G))
out.sort()
for o in out: print('%d %d %d %d %d'%o[1:6], ' # -> %d (ub %d) V/G=%.2f G=%d'%(o[6],o[7],o[8],o[0]))
