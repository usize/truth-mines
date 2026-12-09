#!/usr/bin/env python3
# For each hit file in search/found3, search/found4: run the independent checker, compare with master table,
# look up the live codetables entry (rate limited), and if still new copy into submission/codes + results.tsv.
import os,re,subprocess,sys,time,glob,shutil
B='/Users/Shared/eight-hours/1208-b4af33'
res=B+'/tools/results.tsv'
done={}
for l in open(res):
    if l.strip() and not l.startswith('#'):
        p=l.split('\t'); done[(int(p[0]),int(p[1]),int(p[2]))]=int(p[3])
rej=B+'/tools/rejected.tsv'
rejected=set()
if os.path.exists(rej):
    for l in open(rej):
        p=l.split('\t'); rejected.add((int(p[0]),int(p[1]),int(p[2]),int(p[3])))
master={}
for l in open(B+'/search/master.txt'):
    p=l.split()
    if len(p)>=5: master[(int(p[0]),int(p[1]),int(p[2]))]=(int(p[3]),int(p[4]),p[5] if len(p)>5 else '')
files=sorted(glob.glob(B+'/search/found3/*.txt')+glob.glob(B+'/search/found4/*.txt'))
cells={}
for f in files:
    m=re.search(r'q(\d+)_n(\d+)_k(\d+)_d(\d+)_punct_n0(\d+)',os.path.basename(f))
    if not m: continue
    q,n,k,d,n0=map(int,m.groups())
    hdr=open(f).readline()
    plain=('constacyclic [' in hdr) and ('extra coordinate' not in hdr)
    cells.setdefault((q,n,k,d),[]).append((0 if plain else 1,f))
for (q,n,k,d),fl in sorted(cells.items()):
    if (q,n,k) in done and done[(q,n,k)]>=d: continue
    if (q,n,k,d) in rejected: continue
    f=sorted(fl)[0][1]
    mlb=master.get((q,n,k),(None,None,''))
    if mlb[0] is None or mlb[0]>=d:
        print('NOT ABOVE MASTER',q,n,k,d,mlb); open(rej,'a').write(f'{q}\t{n}\t{k}\t{d}\tmaster {mlb}\n'); continue
    r=subprocess.run([B+'/submission/check',f],capture_output=True,text=True)
    if 'ALL PASS' not in r.stdout:
        print('CHECK FAILED',f,r.stdout[-300:]); open(rej,'a').write(f'{q}\t{n}\t{k}\t{d}\tcheckfail\n'); continue
    mw=int(re.search(r'minimum weight=(\d+)',r.stdout).group(1))
    raw=f'{B}/dl/codetables/raw/q{q}_n{n}_k{k}_live.html'
    if not os.path.exists(raw) or os.path.getsize(raw)<500:
        subprocess.run(['curl','-sS','-m','60','-o',raw,f'https://www.codetables.de/BKLC/BKLC.php?q={q}&n={n}&k={k}']); time.sleep(1.5)
    s=open(raw,encoding='latin-1').read()
    lbm=re.search(r'lower bound:</TD><TD>(\d+)',s); ubm=re.search(r'upper bound:</TD><TD>(\d+)',s)
    if not lbm: 
        t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)); lbm=re.search(r'lower bound: (\d+)',t); ubm=re.search(r'upper bound: (\d+)',t)
    dm=re.search(r'last modified: (\d{4}-\d\d-\d\d)',re.sub(r'<[^>]+>',' ',s))
    if not lbm: print('LIVE LOOKUP FAILED',q,n,k); continue
    llb=int(lbm.group(1)); ub=int(ubm.group(1)); dt=dm.group(1) if dm else '?'
    if llb>=mw:
        print('NOT ABOVE LIVE TABLE',q,n,k,d,llb); open(rej,'a').write(f'{q}\t{n}\t{k}\t{d}\tlive {llb}\n'); continue
    name=f'gf{q}_n{n}_k{k}_d{mw}.txt'
    shutil.copy(f,f'{B}/submission/codes/{name}')
    open(res,'a').write(f'{q}\t{n}\t{k}\t{mw}\t{llb}\t{ub}\t{dt}\t{name}\n')
    print('NEW',q,n,k,'d',mw,'live lb',llb,'ub',ub,dt,'master',mlb,'<-',os.path.basename(f), '' if mw==d else f'(claimed {d})', '' if mw-llb==1 else f'GAIN {mw-llb}')
