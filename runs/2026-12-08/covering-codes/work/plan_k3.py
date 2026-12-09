import json, math
d=json.load(open('keri_bounds.json'))
others={tuple(map(int,k.split(','))):v[1] for k,v in json.load(open('others_best.json')).items()}
res=json.load(open('results.json'))
marosi={(5,11,5):602,(6,7,3):227,(6,8,3):1005,(6,8,4):166,(6,9,4):660,(6,9,5):119,(6,10,4):2751,(6,10,5):484,(7,8,4):316,(7,9,4):1475,(7,9,5):240,(7,10,5):980,(8,6,4):19,(8,8,4):505,(8,8,5):79,(8,10,5):1883,(8,10,6):324,(9,9,5):684,(9,10,5):3393,(10,9,5):1055,(10,10,5):5799,(10,10,6):802,(12,6,4):39,(13,6,4):45,(14,6,4):50,(15,6,4):57,(17,7,2):245208}
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if e.get('ub') is None or R<2 or R>=n: continue
    ub=min(e['ub'],marosi.get((q,n,R),10**18),others.get((q,n,R),10**18),res.get('%d,%d,%d'%(q,n,R),{}).get('M',10**18))
    if q**n>2e9: continue
    for r in range(1,n):
        G=q**r; unit=q**(n-r)
        if G>1.2e6: break
        for K in (2,3):
            if K*unit<ub and V(q,n,R)>=1.0*G and (K-1)*unit>=0:
                if K==3 and 2*unit<ub and V(q,n,R)>=1.0*G: pass
                print('K%d(%d,%d) r=%d K=%d -> %d (ub %s, lb %s) G=%d V/G=%.2f'%(q,n,R,r,K,K*unit,ub,e.get('lb'),G,V(q,n,R)/G))
