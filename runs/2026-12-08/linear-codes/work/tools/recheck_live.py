import re,subprocess,time,os
B='/Users/Shared/eight-hours/1208-b4af33'
rows=[l.split('\t') for l in open(B+'/tools/results.tsv') if l.strip() and l[0].isdigit()]
bad=0;ok=0
for r in rows:
    q,n,k,d,old=map(int,r[:5])
    raw=f'{B}/dl/codetables/recheck/q{q}_n{n}_k{k}.html'
    if not os.path.exists(raw) or os.path.getsize(raw)<500:
        subprocess.run(['curl','-sS','-m','60','-o',raw,f'https://www.codetables.de/BKLC/BKLC.php?q={q}&n={n}&k={k}']); time.sleep(1.5)
    s=open(raw,encoding='latin-1').read()
    t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s))
    lbm=re.search(r'lower bound:</TD><TD>(\d+)',s) or re.search(r'lower bound: (\d+)',t)
    dm=re.search(r'last modified: (\d{4}-\d\d-\d\d)',t)
    if not lbm: print('LOOKUP FAILED',q,n,k); bad+=1; continue
    llb=int(lbm.group(1))
    if llb!=old or llb>=d: print('CHANGED',q,n,k,'d',d,'old',old,'live now',llb,dm.group(1) if dm else '?'); bad+=1
    else: ok+=1
print('ok',ok,'bad',bad)
