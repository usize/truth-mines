#!/usr/bin/env python3
# collect.py: scan runs/ for FOUND lines, verify each code with the submission checker, keep best per cell.
import json, re, glob, subprocess, os, shutil
base='/Users/Shared/eight-hours/1208-7bd306'
d=json.load(open(base+'/work/keri_bounds.json'))
keri={(e['q'],e['n'],e['R']):(e.get('lb'),e.get('ub'),e.get('ub_key')) for e in d['entries']}
marosi={(5,11,5):602,(6,7,3):227,(6,8,3):1005,(6,8,4):166,(6,9,4):660,(6,9,5):119,(6,10,4):2751,(6,10,5):484,(7,8,4):316,(7,9,4):1475,(7,9,5):240,(7,10,5):980,(8,6,4):19,(8,8,4):505,(8,8,5):79,(8,10,5):1883,(8,10,6):324,(9,9,5):684,(9,10,5):3393,(10,9,5):1055,(10,10,5):5799,(10,10,6):802,(12,6,4):39,(13,6,4):45,(14,6,4):50,(15,6,4):57,(17,7,2):245208}
others={tuple(map(int,k.split(','))):tuple(v) for k,v in json.load(open(base+'/work/others_best.json')).items()}
resf=base+'/work/results.json'
res=json.load(open(resf)) if os.path.exists(resf) else {}
found=[]
for lf in glob.glob(base+'/work/runs/*.txt')+glob.glob(base+'/work/runs/*.tmp')+glob.glob(base+'/work/runs/*.out'):
    for line in open(lf,errors='ignore'):
        m=re.search(r'FOUND q=(\d+) n=(\d+) R=(\d+) r=(\d+) \|D\|=(\d+) distinct=(\d+) codesize=(\d+) file=(\S+)',line)
        if m: found.append(tuple(map(int,m.groups()[:7]))+(m.group(8),))
for q,n,R,r,K,dist,M,fn in set(found):
    key='%d,%d,%d'%(q,n,R)
    lb,ub,uk=keri[(q,n,R)]
    prev=min(ub, marosi.get((q,n,R),ub), others.get((q,n,R),(None,ub))[1])
    if M>=prev: continue
    if key in res and res[key]['M']<=M: continue
    path=base+'/work/runs/'+fn
    if not os.path.exists(path): continue
    # sanity: file line count
    cnt=sum(1 for l in open(path) if l.strip())
    if cnt!=M: print('size mismatch',fn,cnt,M); continue
    out=subprocess.run(['python3',base+'/submission/check_covering.py',str(q),str(n),str(R),path,str(M)],capture_output=True,text=True)
    ok='PASS' in out.stdout
    print(key,M,'prev',prev,'PASS' if ok else 'FAIL', out.stdout.strip().splitlines()[-1])
    if ok:
        dst='codes/K%d_%d_%d_M%d.txt'%(q,n,R,M)
        if key in res:
            try: os.remove(base+'/submission/'+res[key]['file'])
            except OSError: pass
        shutil.copy(path, base+'/submission/'+dst)
        res[key]=dict(q=q,n=n,R=R,M=M,file=dst,r=r,K=K,keri_lb=lb,keri_ub=ub,keri_key=uk,marosi=marosi.get((q,n,R)),others=others.get((q,n,R)),prev=prev)
for key in list(res):
    v=res[key]; k=(v['q'],v['n'],v['R'])
    pv=min(v['keri_ub'], marosi.get(k,v['keri_ub']), others.get(k,(None,v['keri_ub']))[1])
    if v['M']>=pv:
        print('DROP (not better than published', pv, others.get(k),')', key, v['M'])
        os.makedirs(base+'/work/dropped',exist_ok=True)
        try: shutil.move(base+'/submission/'+v['file'], base+'/work/dropped/')
        except OSError: pass
        del res[key]
    else:
        v['prev']=pv; v['others']=others.get(k)
json.dump(res,open(resf,'w'),indent=1)
for k,v in sorted(res.items(), key=lambda kv:(kv[1]['q'],kv[1]['n'],kv[1]['R'])):
    print('K_%d(%d,%d) <= %d  prev %d (Keri %d key %s%s) lb %s  %s'%(v['q'],v['n'],v['R'],v['M'],v['prev'],v['keri_ub'],v['keri_key'],(', Marosi %d'%v['marosi']) if v['marosi'] else '',v['keri_lb'],v['file']))
