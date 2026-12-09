import json, math
d=json.load(open('keri_bounds.json'))
marosi={(5,11,5):602,(6,7,3):227,(6,8,3):1005,(6,8,4):166,(6,9,4):660,(6,9,5):119,(6,10,4):2751,(6,10,5):484,(7,8,4):316,(7,9,4):1475,(7,9,5):240,(7,10,5):980,(8,6,4):19,(8,8,4):505,(8,8,5):79,(8,10,5):1883,(8,10,6):324,(9,9,5):684,(9,10,5):3393,(10,9,5):1055,(10,10,5):5799,(10,10,6):802,(12,6,4):39,(13,6,4):45,(14,6,4):50,(15,6,4):57,(17,7,2):245208}
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
rows=[]
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if q<4 or e.get('ub') is None or R<1 or R>=n: continue
    ub=marosi.get((q,n,R),e['ub'])
    if ub<=e.get('lb',0): continue
    N=q**n
    if N>1.1e9: continue
    v=V(q,n,R)
    best=None
    for r in range(R+1,n):
        G=q**r
        if G>3e6: continue
        unit=q**(n-r)
        Kmax=(ub-1)//unit
        Ksph=math.ceil(G/v)
        if Kmax<1: continue
        slack=Kmax/Ksph
        cand=(slack,r,Kmax,Ksph,G,unit)
        if best is None or slack>best[0]: best=cand
    if best and best[0]>=1.25:
        rows.append((best[0],q,n,R,e.get('lb'),ub,e.get('ub_key'),best[1],best[2],best[3],best[4],min(v,best[4])))
rows.sort(reverse=True)
for r in rows: print('slack=%.2f K%d(%d,%d) %s-%s key=%s  r=%d Kmax=%d Ksph=%d G=%d |S|<=%d'%r)
