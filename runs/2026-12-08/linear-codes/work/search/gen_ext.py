#!/usr/bin/env python3
# From BASE lines of punct logs (prime q): write extended codes  [x^i g | mu^i]  for each root mu of h in GF(q)*
# and, for pairs of roots, two extra columns. Output: ext/q{q}k{k}_{id}.txt (matrix files) + list file with "G path".
import sys,re
q=int(sys.argv[1]); logs=sys.argv[2:]
seen=set(); out=[]
for lg in logs:
    for l in open(lg):
        if not l.startswith('BASE'): continue
        mm=re.search(r'k=(\d+) n0=(\d+) lam=(\d+) d0=(\d+).*h=(\d+)',l)
        if not mm: continue
        k,m,lam,d0,hs=int(mm.group(1)),int(mm.group(2)),int(mm.group(3)),int(mm.group(4)),mm.group(5)
        h=[int(c) for c in hs]
        if len(h)!=k+1 or (k,m,lam,hs) in seen: continue
        seen.add((k,m,lam,hs))
        num=[0]*(m+1); num[0]=(-lam)%q; num[m]=1
        inv=pow(h[-1],q-2,q); g=[0]*(m-k+1)
        for i in range(m-k,-1,-1):
            c=num[i+k]*inv%q; g[i]=c
            for j in range(k+1): num[i+j]=(num[i+j]-c*h[j])%q
        assert not any(num)
        roots=[mu for mu in range(1,q) if sum(c*pow(mu,i,q) for i,c in enumerate(h))%q==0]
        rows=[[0]*i+g+[0]*(k-1-i) for i in range(k)]
        variants=[[mu] for mu in roots]+[[a,b] for ai,a in enumerate(roots) for b in roots[ai+1:]]
        for v in variants:
            fn=f'ext/q{q}k{k}_m{m}l{lam}_{hs}_x{"".join(map(str,v))}.txt'
            with open(fn,'w') as f:
                f.write(f'# extended constacyclic code: m={m} lam={lam} h={" ".join(map(str,h))} (h_0..h_k), rows x^i*g with extra columns mu^i for mu in {v}; base d0={d0}\n')
                f.write(f'{q} {m+len(v)} {k} 0\n')
                for i in range(k): f.write(' '.join(map(str,rows[i]+[pow(mu,i,q) for mu in v]))+'\n')
            out.append((k,fn))
for k in sorted(set(k for k,_ in out)):
    with open(f'ext_q{q}k{k}.txt','w') as f:
        for kk,fn in out:
            if kk==k: f.write('G '+fn+'\n')
    print(k, sum(1 for kk,_ in out if kk==k))
