import json, math
d=json.load(open('keri_bounds.json'))
others={tuple(map(int,k.split(','))):v[1] for k,v in json.load(open('others_best.json')).items()}
res=json.load(open('results.json'))
def V(q,n,R): return sum(math.comb(n,i)*(q-1)**i for i in range(R+1))
F={6:(2,3),10:(2,5),12:(2,3),14:(2,7),15:(3,5),18:(2,3),20:(2,5),21:(3,7)}
out=[]
for e in d['entries']:
    q,n,R=e['q'],e['n'],e['R']
    if q not in F or e.get('ub') is None or R<2 or R>=n or q**n>1.5e9: continue
    ub=min(e['ub'],others.get((q,n,R),10**18),res.get('%d,%d,%d'%(q,n,R),{}).get('M',10**18))
    p1,p2=F[q]; v=V(q,n,R)
    for a in range(0,n+1):
        for b in range(0,n+1):
            if a+b==0 or a+b>16: continue
            G=p1**a*p2**b
            if G>3e5 or (q**n)%G: continue
            if q in (6,10,14,15,21) and a==b: continue   # uniform case done elsewhere
            unit=q**n//G
            for K in (2,3):
                vg=v/G
                if K*unit<ub and ((K==2 and vg>=0.6) or (K==3 and vg>=0.45)) and vg<3*K:
                    mods=','.join([str(p1)]*a+[str(p2)]*b)
                    out.append((G,q,n,R,mods,K,K*unit,ub,vg))
out.sort()
for o in out: print('%d %d %d %s %d'%o[1:6],' # -> %d (ub %d) V/G=%.2f  G=%d'%(o[6],o[7],o[8],o[0]))
