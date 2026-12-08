import json, math, sys
d=json.load(open('keri_bounds.json'))
marosi={(5,11,5):602,(6,7,3):227,(6,8,3):1005,(6,8,4):166,(6,9,4):660,(6,9,5):119,(6,10,4):2751,(6,10,5):484,(7,8,4):316,(7,9,4):1475,(7,9,5):240,(7,10,5):980,(8,6,4):19,(8,8,4):505,(8,8,5):79,(8,10,5):1883,(8,10,6):324,(9,9,5):684,(9,10,5):3393,(10,9,5):1055,(10,10,5):5799,(10,10,6):802,(12,6,4):39,(13,6,4):45,(14,6,4):50,(15,6,4):57,(17,7,2):245208}
others={tuple(map(int,k.split(','))):v[1] for k,v in json.load(open('others_best.json')).items()}
res=json.load(open('results.json'))
mine0={(7,8,3):2058,(6,7,3):216,(6,8,3):864,(5,9,3):1250,(5,9,4):250}
done=set(tuple(map(int,l.split()[:5])) for l in open(sys.argv[2])) if len(sys.argv)>2 else set()
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
minslack=float(sys.argv[1]); KMAXLIM=int(sys.argv[3]) if len(sys.argv)>3 else 200
jobs=[]
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if q<6 or q in (7,8) or e.get('ub') is None or R<3 or R>=n: continue
    ub=min(marosi.get((q,n,R),e['ub']), others.get((q,n,R),10**18), res.get('%d,%d,%d'%(q,n,R),{}).get('M',10**18))
    if ub<=e.get('lb',0): continue
    if q**n>1.1e9: continue
    v=V(q,n,R)
    for r in range(R+1,n):
        G=q**r
        if G>2.0e6: break
        unit=q**(n-r); Kmax=(ub-1)//unit; Ksph=math.ceil(G/v)
        if Kmax<1 or Kmax>KMAXLIM: continue
        if Kmax/Ksph>=minslack and (q,n,R,r,Kmax) not in done:
            S=min(v,G)
            jobs.append((G*min(Kmax,50)/1e6*S/1e4, q,n,R,r,Kmax,Ksph,ub,e.get('lb'),e.get('ub_key'),G,S))
jobs.sort()
for j in jobs: print('cost=%.1f K%d(%d,%d) r=%d K=%d Ksph=%d ub=%d lb=%s key=%s G=%d S<=%d'%j)
