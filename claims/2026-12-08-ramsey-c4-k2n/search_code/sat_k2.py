import sys, itertools, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
# usage: sat_k2.py N A B [solver]  : graph on N vertices, no K_{2,A} in G, no K_{2,B} in complement
N,A,B=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); sname=sys.argv[4] if len(sys.argv)>4 else 'cadical153'
pool=IDPool()
x=lambda u,v: pool.id(('x',min(u,v),max(u,v)))
clauses=[]
for u,v in itertools.combinations(range(N),2):
    pass
# common nbr indicator p[u,v,w] <-> x_uw & x_vw ; q[u,v,w] <-> ~x_uw & ~x_vw
for u,v in itertools.combinations(range(N),2):
    ps=[];qs=[]
    for w in range(N):
        if w in (u,v): continue
        p=pool.id(('p',u,v,w)); q=pool.id(('q',u,v,w))
        # p <- x_uw & x_vw  (need only: if both edges then p true) ; q <- ~x_uw & ~x_vw
        clauses.append([-x(u,w),-x(v,w),p]); clauses.append([x(u,w),x(v,w),q])
        ps.append(p);qs.append(q)
    for lits,k in ((ps,A-1),(qs,B-1)):
        if k<len(lits):
            enc=CardEnc.atmost(lits=lits,bound=k,vpool=pool,encoding=EncType.seqcounter)
            clauses.extend(enc.clauses)
t=time.time()
s=Solver(name=sname,bootstrap_with=clauses)
r=s.solve()
print('N',N,'A',A,'B',B,'SAT' if r else 'UNSAT',round(time.time()-t,1),flush=True)
if r:
    m=set(l for l in s.get_model() if l>0)
    with open(f'out/sat_{N}_{A}_{B}.txt','w') as f:
        for u in range(N):
            f.write(''.join('1' if (u!=v and x(u,v) in m) else '0' for v in range(N))+'\n')
