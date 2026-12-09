#!/usr/bin/env python3
# collect surviving bases (BASE lines with a long low-margin range) from logs -> deep_q{q}k{k}.txt ; prints "q k file"
import re,glob,collections,sys
minrange=int(sys.argv[1]) if len(sys.argv)>1 else 12
done=set(l.strip() for l in open('deep_done.txt')) if __import__('os').path.exists('deep_done.txt') else set()
out=collections.defaultdict(list); seen=set()
for lg in glob.glob('logs/*.log'):
    if 'deep' in lg: continue
    for l in open(lg,errors='replace'):
        if not l.startswith('BASE'): continue
        m=re.search(r'q=(\d+) k=(\d+) n0=(\d+) lam=(\d+) d0=(\d+) .*cand_s=(-?\d+)\.\.(-?\d+) .* h=(\d+)',l)
        if not m: continue
        q,k,n0,lam,d0,smin,smax,h=m.groups()
        me=re.search(r'ext_mu=(\d+)',l); emu=me.group(1) if me else None
        q=int(q);k=int(k);n0=int(n0);smax=int(smax); emu=int(emu) if emu else 0
        if len(h)!=k+1 or set(h)=={'0'} or smax<minrange: continue
        mm=n0-1 if emu else n0
        line=(f'E {emu} ' if emu else '')+f'{mm} {lam} '+' '.join(h)
        key=(q,k,line)
        if key in seen or f'{q} {k} {line}' in done: continue
        seen.add(key); out[(q,k)].append(line)
with open('deep_done.txt','a') as f:
    for (q,k),ls in sorted(out.items()):
        fn=f'deep_q{q}k{k}_{len(done)}.txt'
        open(fn,'w').write('\n'.join(ls)+'\n')
        for line in ls: f.write(f'{q} {k} {line}\n')
        print(q,k,fn,len(ls))
