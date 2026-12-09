# Generic scan: extract every (n,k,d) triple mentioned in any text file under the given directories
# (bracket form [n,k,d], n..k..d.. in names, JSON objects with n,k,d keys, CSV rows) and report those that
# would dominate a claimed cell by standard rules, IGNORING the field (q is then checked by hand from context).
import sys,os,re,json
pack=open('/Users/Shared/eight-hours/c1208-dd708d/claim/PACK.md').read()
items=[(int(a),int(q),int(n),int(k),int(d)) for a,q,n,k,d in re.findall(r'\|\s*(\d+)\s*\|\s*GF\((\d)\)\s*\|\s*\[(\d+),(\d+),(\d+)\]',pack)]
pats=[re.compile(r'\[\s*(\d{2,3})\s*,\s*(\d{1,3})\s*,\s*(\d{2,3})\s*\]'),
      re.compile(r'n[=_-]?(\d{2,3})[\W_]{1,3}k[=_-]?(\d{1,3})[\W_]{1,3}d[=_-]?(\d{2,3})'),
      re.compile(r'(?<!\d)(\d{2,3})[_,; \t-]{1,3}(\d{1,2})[_,; \t-]{1,3}(\d{2,3})(?!\d)'),
      re.compile(r'"n"\s*:\s*(\d{2,3})\s*,\s*"k"\s*:\s*(\d{1,3})\s*,\s*"d"\s*:\s*(\d{2,3})'),
      re.compile(r'\(\s*(\d{2,3})\s*,\s*(\d{1,3})\s*,\s*(\d{2,3})\s*\)')]
def dom(n2,k2,d2):
    out=[]
    for it,q,n,k,d in items:
        if k2>=k and d2>=d and n2-(k2-k)-(d2-d)<=n and k2<=k+12 and n2<=n+60: out.append(it)
    return out
seen={}
tot=0
for root in sys.argv[1:]:
    for dp,dn,fns in os.walk(root):
        for fn in fns:
            p=os.path.join(dp,fn)
            try:
                if os.path.getsize(p)>30_000_000: continue
                s=open(p,errors='replace').read()
            except Exception: continue
            for src in (s, p):
                for pi,pat in enumerate(pats):
                    for m in pat.finditer(src):
                        n2,k2,d2=map(int,m.groups())
                        if not (k2<n2 and d2<n2 and n2>=80 and d2>=50): continue
                        tot+=1
                        h=dom(n2,k2,d2)
                        if h:
                            # try to detect the field from the immediate context, the line, or the path
                            ctxq=src[max(0,m.start()-150):m.end()+150] if src is s else ''
                            qs=set(int(x) for x in re.findall(r'(?:GF\(?|gf_?|F_|q\s*[=:_-]?\s*"?|\]_\{?)([2345789])(?!\d)',ctxq+' '+p))
                            if qs:
                                h=[it for it in h if items[it-1][1] in qs]
                                if not h: continue
                            key=(p,n2,k2,d2)
                            if key not in seen:
                                seen[key]=(h+[('q?',sorted(qs))],src[max(0,m.start()-80):m.end()+60].replace('\n',' ') if src is s else p)
for (p,n2,k2,d2),(h,ctx) in sorted(seen.items()):
    print(f'{p}: [{n2},{k2},{d2}] would dominate items {h[:6]}{"..." if len(h)>6 else ""}\n      ctx: {ctx[:240]}')
print('triples scanned:',tot,' hits:',len(seen))
