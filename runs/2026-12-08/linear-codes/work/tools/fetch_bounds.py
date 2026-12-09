#!/usr/bin/env python3
# Fetch individual BKLC entries (rate limited) and store raw html + a summary tsv.
import sys, os, re, time, subprocess
raw = '/Users/Shared/eight-hours/1208-b4af33/dl/codetables/raw'
out = '/Users/Shared/eight-hours/1208-b4af33/dl/codetables/bounds.tsv'
def get(q,n,k):
    fn = f'{raw}/q{q}_n{n}_k{k}.html'
    if os.path.exists(fn) and os.path.getsize(fn) > 500:
        return open(fn, encoding='latin-1').read(), False
    url = f'https://www.codetables.de/BKLC/BKLC.php?q={q}&n={n}&k={k}'
    for attempt in range(4):
        try:
            s = subprocess.run(['curl','-sS','-m','40',url],capture_output=True,timeout=60).stdout.decode('latin-1')
            if 'lower bound' not in s: raise Exception('bad page')
            open(fn, 'w', encoding='latin-1').write(s)
            return s, True
        except Exception as e:
            sys.stderr.write(f'retry {url} {e}\n'); time.sleep(5)
    return None, True
def parse(s):
    lb = re.search(r'lower bound:</TD><TD>(\d+)', s)
    ub = re.search(r'upper bound:</TD><TD>(\d+)', s)
    ct = re.search(r'Construction type: <A HREF="[^"]*">([^<]*)</A>', s)
    m = re.search(r'\[1\]:\s*(.*)', s)
    return (lb.group(1) if lb else '?', ub.group(1) if ub else '?', ct.group(1) if ct else '-', m.group(1).strip() if m else '-')
if __name__ == '__main__':
    q = int(sys.argv[1]); ks = [int(x) for x in sys.argv[2].split(',')]
    n0 = int(sys.argv[3]); n1 = int(sys.argv[4]); step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    with open(out, 'a') as f:
        for k in ks:
            for n in range(max(n0, k+1), n1+1, step):
                s, fetched = get(q, n, k)
                if s is None: continue
                lb, ub, ct, c1 = parse(s)
                f.write(f'{q}\t{n}\t{k}\t{lb}\t{ub}\t{ct}\t{c1}\n'); f.flush()
                if fetched: time.sleep(1.2)
