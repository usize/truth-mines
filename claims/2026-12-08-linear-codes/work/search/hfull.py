#!/usr/bin/env python3
# hlist.py q k nmax [maxper]  -> lines: m lam h_0 ... h_k   (monic h of degree k dividing x^m - lam, gcd(m,p)=1)
# deduplicated under x -> mu*x and Frobenius; skips h dividing x^m' - lam' for a proper divisor m' of m.
import sys, random, itertools
q=int(sys.argv[1]); k=int(sys.argv[2]); m=int(sys.argv[3]); cap=int(sys.argv[4]) if len(sys.argv)>4 else 2000000
random.seed(777+q*100+k+m)
if q in (4,8): p=2; e={4:2,8:3}[q]; red={4:[1,1],8:[1,1,0]}[q]
elif q==9: p=3; e=2; red=[1,1]
else: p=q; e=1; red=[0]
def dig(a): return [(a//p**i)%p for i in range(e)]
def und(d): return sum(d[i]*p**i for i in range(e))
ADD=[[und([(x+y)%p for x,y in zip(dig(a),dig(b))]) for b in range(q)] for a in range(q)]
def mul1(a,b):
    da,db=dig(a),dig(b); z=[0]*(2*e)
    for i in range(e):
        for j in range(e): z[i+j]=(z[i+j]+da[i]*db[j])%p
    for i in range(2*e-2,e-1,-1):
        c=z[i]; z[i]=0
        for j in range(e): z[i-e+j]=(z[i-e+j]+c*red[j])%p
    return und(z[:e])
MUL=[[mul1(a,b) for b in range(q)] for a in range(q)]
NEG=[next(b for b in range(q) if ADD[a][b]==0) for a in range(q)]
INV=[0]+[next(b for b in range(q) if MUL[a][b]==1) for a in range(1,q)]
def frob(a):
    r=1
    for _ in range(p): r=MUL[r][a]
    return r if a else 0
# polys: lists low->high, no trailing zeros (zero = [])
def trim(a):
    while a and a[-1]==0: a.pop()
    return a
def padd(a,b):
    n=max(len(a),len(b)); return trim([ADD[a[i] if i<len(a) else 0][b[i] if i<len(b) else 0] for i in range(n)])
def psub(a,b): return padd(a,[NEG[c] for c in b])
def pmul(a,b):
    if not a or not b: return []
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            Mx=MUL[x]
            for j,y in enumerate(b):
                if y: r[i+j]=ADD[r[i+j]][Mx[y]]
    return trim(r)
def pdivmod(a,b):
    a=a[:]; db=len(b)-1; ib=INV[b[-1]]; qd=[0]*max(0,len(a)-db)
    for i in range(len(a)-1,db-1,-1):
        c=a[i]
        if c:
            f=MUL[c][ib]; qd[i-db]=f; nf=NEG[f]
            for j in range(db+1): a[i-db+j]=ADD[a[i-db+j]][MUL[nf][b[j]]]
    return trim(qd),trim(a[:db])
def pmod(a,b): return pdivmod(a,b)[1]
def pgcd(a,b):
    while b: a,b=b,pmod(a,b)
    if a: ia=INV[a[-1]]; a=[MUL[ia][c] for c in a]
    return a
def ppowmod(a,n,f):
    r=[1]; a=pmod(a,f)
    while n:
        if n&1: r=pmod(pmul(r,a),f)
        a=pmod(pmul(a,a),f); n>>=1
    return r
def berlekamp(f):
    # f monic squarefree; returns list of monic irreducible factors
    n=len(f)-1
    if n<=1: return [f]
    # Q matrix rows: x^(i q) mod f
    xq=ppowmod([0,1],q,f); rows=[]; cur=[1]
    for i in range(n):
        rows.append([cur[j] if j<len(cur) else 0 for j in range(n)]); cur=pmod(pmul(cur,xq),f)
    # nullspace of (Q - I) (left nullspace: v*(Q-I)=0)
    M=[[ADD[rows[i][j]][NEG[1] if i==j else 0] for j in range(n)] for i in range(n)]
    # left nullspace = nullspace of transpose
    A=[[M[j][i] for j in range(n)] for i in range(n)]
    piv=[]; r=0; A=[row[:] for row in A]
    for c in range(n):
        pr=next((i for i in range(r,n) if A[i][c]),None)
        if pr is None: continue
        A[r],A[pr]=A[pr],A[r]; iv=INV[A[r][c]]; A[r]=[MUL[iv][x] for x in A[r]]
        for i in range(n):
            if i!=r and A[i][c]:
                fct=NEG[A[i][c]]; A[i]=[ADD[x][MUL[fct][y]] for x,y in zip(A[i],A[r])]
        piv.append(c); r+=1
    free=[c for c in range(n) if c not in piv]; basis=[]
    for fc in free:
        v=[0]*n; v[fc]=1
        for i,pc in enumerate(piv): v[pc]=NEG[A[i][fc]]
        basis.append(trim(v[:]))
    nf=len(basis); factors=[f]
    for v in basis:
        if len(factors)>=nf: break
        if len(v)<=1: continue
        new=[]
        for g in factors:
            if len(g)-1<=1: new.append(g); continue
            parts=[]; rem=g
            for s in range(q):
                h=pgcd(rem,psub(v,[s]) if s else v)
                if len(h)>1:
                    parts.append(h)
            if parts and sum(len(h)-1 for h in parts)==len(g)-1: new.extend(parts)
            else: new.append(g)
        factors=new
    return factors
def scale(h,mu):  # h(mu x) made monic
    r=[]; pw=1
    for c in h: r.append(MUL[c][pw]); pw=MUL[pw][mu]
    iv=INV[r[-1]]; return [MUL[iv][c] for c in r]

# hfull.py q k m [cap] : all monic degree-k divisors h of x^m - lam (all lam classes), one per class under
# multipliers x->x^u (u = 1 mod ord(lam)), scalings x->mu x (mu^m=1) and Frobenius.  Output: m lam h_0..h_k
from math import gcd
def pw(a,n):
    r=1
    for _ in range(n): r=MUL[r][a]
    return r
def order(a):
    r=1; x=a
    while x!=1: x=MUL[x][a]; r+=1
    return r
def peval_mod(f,y,g):  # f(y) mod g
    r=[]
    for c in reversed(f):
        r=pmod(pmul(r,y),g); r=padd(r,[c] if c else [])
    return r
seenl=set(); lreps=[]
for lam in range(1,q):
    if lam in seenl: continue
    lreps.append(lam)
    for mu in range(1,q): seenl.add(MUL[lam][pw(mu,m)])
total=0
for lam in lreps:
    F=[NEG[lam]]+[0]*(m-1)+[1]
    facs=berlekamp(F); assert sum(len(g)-1 for g in facs)==m
    prod=[1]
    for g in facs: prod=pmul(prod,g)
    assert prod==F
    nf=len(facs); degs=[len(g)-1 for g in facs]; fidx={tuple(g):i for i,g in enumerate(facs)}
    r=order(lam); N=r*m
    gens=[]
    for u in range(2,N):
        if gcd(u,N)!=1 or u%r!=1%r: continue
        perm=[None]*nf
        for gi,g in enumerate(facs):
            y=ppowmod([0,1],u,g)
            for fi,f in enumerate(facs):
                if degs[fi]==degs[gi] and not peval_mod(f,y,g): perm[gi]=fi; break
        assert None not in perm and sorted(perm)==list(range(nf)), (u,perm)
        gens.append(tuple(perm))
    for mu in range(2,q):
        if pw(mu,m)!=1: continue
        perm=[fidx.get(tuple(scale(g,mu))) for g in facs]
        assert None not in perm; gens.append(tuple(perm))
    if e>1:
        perm=[fidx.get(tuple(frob(c) for c in g)) for g in facs]
        if None not in perm: gens.append(tuple(perm))
    gens=list(set(gens))
    # group closure
    ident=tuple(range(nf)); group={ident}; frontier=[ident]
    while frontier:
        new=[]
        for a in frontier:
            for b in gens:
                c=tuple(b[a[i]] for i in range(nf))
                if c not in group: group.add(c); new.append(c)
        frontier=new
        if len(group)>20000: break
    group=list(group)
    # orbits of factors
    orb=list(range(nf))
    for a in group:
        for i in range(nf):
            if a[i]<orb[i]: orb[i]=a[i]
    for _ in range(3): orb=[min(orb[i],orb[orb[i]]) for i in range(nf)]
    sys.stderr.write(f'm={m} lam={lam} factors={nf} degs={sorted(set(degs))} group={len(group)} factor-orbits={len(set(orb))}\n')
    bitperm=[[1<<a[i] for i in range(nf)] for a in group]
    def canon(sub):
        best=None
        for bp in bitperm:
            v=0
            for i in sub: v|=bp[i]
            if best is None or v<best: best=v
        return best
    # enumerate subsets of total degree k; restrict: the subset must contain the orbit representative of the
    # orbit of (one of) its max-degree element(s): enumerate with "first chosen max-degree element is an orbit rep"
    order_idx=sorted(range(nf),key=lambda i:(-degs[i],i))
    res={}; count=[0]
    def rec(pos,rem,cur):
        if count[0]>cap: return
        if rem==0:
            count[0]+=1
            c=canon(cur)
            if c not in res: res[c]=tuple(cur)
            return
        if pos>=nf: return
        i=order_idx[pos]
        if degs[i]<=rem and (cur or orb[i]==i):
            cur.append(i); rec(pos+1,rem-degs[i],cur); cur.pop()
        # skipping i: if cur empty we may only skip to later elements; any subset's first element (in order) can be
        # moved to its orbit rep, but then it may no longer be first; to stay complete allow first element = any orbit rep
        rec(pos+1,rem,cur)
    sys.setrecursionlimit(10000)
    rec(0,k,[])
    out=0
    for c,sub in res.items():
        h=[1]
        for i in sub: h=pmul(h,facs[i])
        bad=False
        for m2 in range(1,m):
            if m%m2==0 and len(ppowmod([0,1],m2,h))<=1: bad=True; break
        if bad: continue
        print(m,lam,' '.join(map(str,h))); out+=1
    total+=out
    sys.stderr.write(f'  subsets visited={count[0]} classes={len(res)} printed={out}\n')
