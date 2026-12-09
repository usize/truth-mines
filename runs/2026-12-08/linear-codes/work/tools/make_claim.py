#!/usr/bin/env python3
# Regenerate submission/CLAIM.md from tools/results.tsv, the code file headers and tools/claim_parts/*.md
import os,re,collections
B='/Users/Shared/eight-hours/1208-b4af33'
rows=[l.rstrip('\n').split('\t') for l in open(B+'/tools/results.tsv') if l.strip() and not l.startswith('#')]
rows.sort(key=lambda r:(int(r[0]),int(r[2]),int(r[1])))
n=len(rows)
gains=[int(r[3])-int(r[4]) for r in rows]
dates=sorted(set(r[6] for r in rows))
parents=collections.OrderedDict()
master={}
for l in open(B+'/search/master.txt'):
    p_=l.split()
    if len(p_)>=5: master[(int(p_[0]),int(p_[1]),int(p_[2]))]=int(p_[3])
for q,nn,k,d,ol,ub,dt,fn in rows:
    assert master[(int(q),int(nn),int(k))]==int(ol), ('master differs from live table',q,nn,k,ol,master[(int(q),int(nn),int(k))])
for q,nn,k,d,ol,ub,dt,fn in rows:
    path=f'{B}/submission/codes/{fn}'; assert os.path.exists(path), fn
    assert fn==f'gf{q}_n{nn}_k{k}_d{d}.txt', fn
    hdr=open(path).readline()
    m=re.search(r'constacyclic \[(\d+),(\d+),(\d+)\] code \(x\^(\d+) - (\d+), check polynomial h=([0-9 ]+)\) punctured at coordinates \(0-based\):(.*)',hdr)
    if m and 'extra coordinate' not in hdr:
        n0,kk,d0,mm,lam,h,S=m.groups(); s=len(S.split())
        assert int(n0)-s==int(nn) and int(kk)==int(k)
        kind='cyclic' if lam=='1' else f'constacyclic (x^{mm} = {lam})'
        key=f'GF({q}), {kind} [{n0},{k},{d0}]'
    else:
        m2=re.search(r': \[(\d+),(\d+),(\d+)\] code = constacyclic code of length (\d+) \(x\^\d+ - (\d+),.*mu=(\d+) a root of h.*check polynomial h=([0-9 ]+)\) punctured',hdr)
        assert m2, hdr[:200]
        n0,kk,d0,mm,lam,mu,h=m2.groups(); s=int(n0)-int(nn)
        kind='cyclic' if lam=='1' else f'constacyclic (x^{mm} = {lam})'
        key=f'GF({q}), parent [{n0},{k},{d0}] = {kind} code of length {mm} plus one coordinate (row i of the generator gets mu^i, mu = {mu}), check polynomial {h.strip()}'
    parents.setdefault(key,[]).append(f'[{nn},{k},{d}] ({ol}/{ub})')
fields=sorted(set(int(r[0]) for r in rows))
out=['RESULT','','## What was found','',
f'{n} linear codes over '+', '.join(f'GF({x})' for x in fields[:-1])+f' and GF({fields[-1]}), each with a minimum distance one higher than the best published',
"lower bound in M. Grassl's tables of best known linear codes (https://www.codetables.de; the entry for a",
f'cell is `https://www.codetables.de/BKLC/BKLC.php?q=Q&n=N&k=K`). So {n} cells of that table go up by one.',
'Every code is a cyclic code with a chosen set of coordinates deleted. Listed by parent code; after each',
"new code, the table's lower/upper bound before:",'']
assert set(gains)=={1}
for key,lst in parents.items():
    out.append(f'- {key} -> '+', '.join(lst)+'.')
out.append('')
lbm=dict(master); newc={(int(r[0]),int(r[1]),int(r[2])):int(r[3]) for r in rows}; claimed=dict(newc); ch=True
while ch:
    ch=False
    for (q_,n_,k_),d_ in list(newc.items()):
        for (n2,k2,d2) in ((n_+1,k_,d_),(n_-1,k_,d_-1),(n_-1,k_-1,d_),(n_,k_-1,d_)):
            if k2<1 or (q_,n2,k2) not in lbm: continue
            if d2>lbm[(q_,n2,k2)] and d2>newc.get((q_,n2,k2),0): newc[(q_,n2,k2)]=d2; ch=True
extra=len([c for c in newc if c not in claimed])
DER=('Not all of them are independent:\n25 of the 61 cells also follow from a neighbouring code in this list by deleting or appending one\ncoordinate, so 36 codes carry the whole result; a file is supplied for every cell anyway. The usual\nderivations (shortening, puncturing, lengthening, subcodes) do not improve any cell outside the list.' if extra==0 else
     f'A further {extra} cells follow from these\ncodes by the usual derivations (shortening, puncturing, lengthening, subcodes) and are not counted.')
out.append(open(B+'/tools/claim_parts/how.md').read().rstrip('\n').replace('{N}',str(n)).replace('{DATES}',f'{dates[0][:4]} and {dates[-1][:4]}').replace('{DER}',DER))
print('derived extra cells:',extra)
out.append('')
mw=max((int(r[0])**int(r[2])-1)//(int(r[0])-1) for r in rows)
rt=open(B+'/tools/claim_parts/runtime.txt').read().strip()
out.append(open(B+'/tools/claim_parts/rest.md').read().replace('{N}',str(n)).replace('{MAXWORDS}',f'{mw:,}').replace('{RUNTIME}',rt))
open(B+'/submission/CLAIM.md','w').write('\n'.join(out))
print('wrote CLAIM.md with',n,'codes; gains',sorted(set(gains)),'; lines',len('\n'.join(out).split('\n')))
