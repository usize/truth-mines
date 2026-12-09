import sys,re,glob
for f in sorted(glob.glob('runs/jlog[C-Z]*.txt')):
    cur=None
    for line in open(f):
        m=re.match(r'=== JOB q=(\d+) n=(\d+) R=(\d+) r=(\d+) K=(\d+)',line)
        if m: cur=m.groups(); continue
        if line.startswith('FOUND') and cur: print('FOUND',*cur)
        m=re.match(r'tries=(\d+) minunc=(\d*)',line)
        if m and cur: print('K%s(%s,%s) r=%s K=%s'%cur,'tries',m.group(1),'minunc',m.group(2))
