#!/usr/bin/env python3
# hlist.py q k nmax [maxper]  -> lines: m lam h_0 ... h_k   (monic h of degree k dividing x^m - lam, gcd(m,p)=1)
# deduplicated under x -> mu*x and Frobenius; skips h dividing x^m' - lam' for a proper divisor m' of m.
import sys, random, itertools
q=int(sys.argv[1]); k=int(sys.argv[2]); nmax=int(sys.argv[3]); maxper=int(sys.argv[4]) if len(sys.argv)>4 else 40
mmin=int(sys.argv[5]) if len(sys.argv)>5 else k; mmax=int(sys.argv[6]) if len(sys.argv)>6 else nmax//2
random.seed(12345+q*100+k)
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
out=0
for m in range(max(k,mmin),mmax+1):
    if m%p==0: continue
    # lambda representatives modulo m-th powers
    seenl=set(); lreps=[]
    for lam in range(1,q):
        if lam in seenl: continue
        lreps.append(lam)
        for mu in range(1,q):
            pw=1
            for _ in range(m): pw=MUL[pw][mu]
            seenl.add(MUL[lam][pw])
    for lam in lreps:
        f=[NEG[lam]]+[0]*(m-1)+[1]
        facs=berlekamp(f)
        assert sum(len(g)-1 for g in facs)==m, (m,lam,facs)
        prod=[1]
        for g in facs: prod=pmul(prod,g)
        assert prod==f
        degs=[len(g)-1 for g in facs]
        # scalings fixing x^m-lam: mu^m=1
        mus=[mu for mu in range(1,q) if ppowmod([mu],m,[0,0,1])==[1]] if True else [1]
        mus=[]
        for mu in range(1,q):
            pw=1
            for _ in range(m): pw=MUL[pw][mu]
            if pw==1: mus.append(mu)
        # enumerate subsets of total degree k (random order, capped)
        idx=list(range(len(facs))); res=set(); tries=0
        # exact enumeration if small, else random sampling
        def subsets(i,rem,cur):
            if rem==0: yield tuple(cur); return
            if i>=len(idx): return
            if degs[i]<=rem: yield from subsets(i+1,rem-degs[i],cur+[i])
            yield from subsets(i+1,rem,cur)
        cand=[]; seenc=set()
        # count is unknown: do several DFS rounds over reshuffled factor orders to avoid bias
        order0=list(range(len(facs)))
        for rnd_ in range(60):
            perm=order0[:]; random.shuffle(perm)
            degs_p=[degs[i] for i in perm]
            def subs(i,rem,cur):
                if rem==0: yield tuple(sorted(perm[j] for j in cur)); return
                if i>=len(perm): return
                if degs_p[i]<=rem: yield from subs(i+1,rem-degs_p[i],cur+[i])
                yield from subs(i+1,rem,cur)
            c=0; newc=0
            for sset in subs(0,k,[]):
                c+=1
                if sset not in seenc: seenc.add(sset); cand.append(sset); newc+=1
                if c>max(400,maxper): break
            if newc==0 or len(cand)>12*maxper: break
        random.shuffle(cand)
        cnt=0
        for sset in cand:
            h=[1]
            for i in sset: h=pmul(h,facs[i])
            # skip if h | x^m' - c for proper divisor m'
            bad=False
            for m2 in range(1,m):
                if m%m2==0:
                    r=ppowmod([0,1],m2,h)
                    if len(r)<=1: bad=True; break
            if bad: continue
            # canonical form under scalings and Frobenius
            forms=[]
            for mu in mus:
                g=scale(h,mu); fr=g
                for _ in range(e):
                    forms.append(tuple(fr)); fr=[frob(c) for c in fr]
            # Frobenius only keeps x^m-lam invariant if lam in prime field or after combining with scaling; keep only forms dividing f
            forms=[t for t in forms if not pmod(f,list(t))]
            key=min(forms)
            if key in res: continue
            res.add(key); cnt+=1
            print(m,lam,' '.join(map(str,h))); out+=1
            if cnt>=maxper: break
sys.stderr.write(f'total {out}\n')
