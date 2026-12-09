# Independent structural check (not required for validity, but checks the claim's description):
# each file's code should equal the cyclic code of length N with the stated check polynomial h, with the
# stated coordinates deleted.  Also writes the parent cyclic codes to tests/parents/ for the min-distance checker.
import sys,re,os,glob
def field(q):
    if q==4:
        add=[[a^b for b in range(4)] for a in range(4)]
        m=[[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]
    else:
        add=[[(a+b)%q for b in range(q)] for a in range(q)]
        m=[[(a*b)%q for b in range(q)] for a in range(q)]
    neg=[next(b for b in range(q) if add[a][b]==0) for a in range(q)]
    inv=[0]+[next(b for b in range(q) if m[a][b]==1) for a in range(1,q)]
    return add,m,neg,inv
def rank(M,q,F):
    add,mul,neg,inv=F
    M=[r[:] for r in M]; rk=0
    if not M: return 0
    n=len(M[0])
    for c in range(n):
        p=next((i for i in range(rk,len(M)) if M[i][c]),None)
        if p is None: continue
        M[rk],M[p]=M[p],M[rk]
        iv=inv[M[rk][c]]; M[rk]=[mul[iv][v] for v in M[rk]]
        for i in range(len(M)):
            if i!=rk and M[i][c]:
                f=neg[M[i][c]]; M[i]=[add[a][mul[f][b]] for a,b in zip(M[i],M[rk])]
        rk+=1
    return rk
def cyc(h,N,q,F):
    add,mul,neg,inv=F
    k=len(h)-1
    assert h[0] and h[k]
    rows=[]
    for s in range(k):
        c=[0]*N
        c[s]=1
        for j in range(k,N):
            acc=0
            for i in range(1,k+1): acc=add[acc][mul[h[i]][c[j-i]]]
            c[j]=mul[neg[acc]][inv[h[0]]]
        # periodicity check: recurrence must also hold cyclically
        for j in range(N):
            acc=0
            for i in range(0,k+1): acc=add[acc][mul[h[i]][c[(j-i)%N]]]
            if acc: return None
        rows.append(c)
    return rows
os.makedirs('/Users/Shared/eight-hours/c1208-dd708d/check/tests/parents',exist_ok=True)
allok=True; parents={}
for fn in sorted(glob.glob('/Users/Shared/eight-hours/c1208-dd708d/claim/codes/*.txt')):
    L=open(fn).read().split('\n')
    hd=L[0]
    m=re.search(r'q=(\d+) n=(\d+) k=(\d+) claimed_d=(\d+) table_lb=(\d+) : (\w+) \[(\d+),(\d+),(\d+)\] code \(x\^(\d+) - (\d+), check polynomial h=([\d ]+)\) punctured at coordinates \(0-based\): ([\d ]+)',hd)
    if not m: print(os.path.basename(fn),'HEADER NOT PARSED:',hd[:200]); allok=False; continue
    q,n,k,d,lb=map(int,m.groups()[:5]); N,K,D,N2,const=map(int,m.groups()[6:11])
    h=list(map(int,m.group(12).split())); P=list(map(int,m.group(13).split()))
    body=[list(map(int,l.split())) for l in L[1:] if l.strip()]
    assert body[0]==[q,n,k,d], (body[0],q,n,k,d)
    G=body[1:]
    F=field(q)
    ok=False; why=''
    if not (N==N2 and const==1 and K==k and len(h)==k+1 and len(set(P))==len(P)==N-n and all(0<=p<N for p in P) and len(G)==k and all(len(r)==n for r in G)):
        why='header inconsistent'
    else:
        for name,hh in (('h as given',h),('h reversed',h[::-1])):
            C=cyc(hh,N,q,F)
            if C is None: why+=name+': h does not divide x^N-1; '; continue
            keep=[j for j in range(N) if j not in set(P)]
            Cp=[[r[j] for j in keep] for r in C]
            r1=rank(Cp,q,F); r2=rank(Cp+G,q,F); r3=rank(G,q,F)
            if r1==r2==r3==k:
                ok=True; why=name; parents[(q,N,K,D,tuple(hh))]=C; break
            else: why+=f'{name}: ranks {r1},{r2},{r3}; '
    print(os.path.basename(fn), 'parent [%d,%d,%d]_%d'%(N,K,D,q), 'deleted',N-n, 'STRUCTURE OK' if ok else 'STRUCTURE MISMATCH', '(%s)'%why)
    allok&=ok
for (q,N,K,D,hh),C in parents.items():
    with open('/Users/Shared/eight-hours/c1208-dd708d/check/tests/parents/parent_gf%d_n%d_k%d_d%d.txt'%(q,N,K,D),'w') as f:
        f.write('# cyclic code of length %d over GF(%d) with check polynomial coefficients %s (rebuilt by structure_check.py)\n'%(N,q,' '.join(map(str,hh))))
        f.write('%d %d %d %d\n'%(q,N,K,D))
        for r in C: f.write(' '.join(map(str,r))+'\n')
print('ALL STRUCTURE OK' if allok else 'SOME MISMATCH', len(parents),'distinct parents')
