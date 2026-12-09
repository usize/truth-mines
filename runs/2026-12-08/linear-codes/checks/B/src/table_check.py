import re,html,sys
base='/Users/Shared/eight-hours/c1208-dd708d/check/web/codetables/'
T={}
for q in (3,4,5):
    s=open(base+'table_q%d.html'%q,errors='replace').read()
    rows=re.findall(r'<TR>(.*?)</TR>',s,re.S)
    hdr=None
    for r in rows:
        cells=re.findall(r'<TD[^>]*>(.*?)</TD>',r,re.S)
        txt=[html.unescape(re.sub(r'<[^>]+>','',c)).strip() for c in cells]
        if txt and txt[0]=='n/k': hdr=[int(x) for x in txt[1:]]; continue
        if hdr and txt and txt[0].isdigit():
            n=int(txt[0])
            for k,c in zip(hdr,txt[1:]):
                m=re.match(r'(\d+)(?:\s*-\s*(\d+))?',c)
                if m: T[(q,n,k)]=(int(m.group(1)), int(m.group(2) or m.group(1)))
print('table cells parsed:',len(T))
pack=open('/Users/Shared/eight-hours/c1208-dd708d/claim/PACK.md').read()
items=[(int(a),int(q),int(n),int(k),int(d)) for a,q,n,k,d in re.findall(r'\|\s*(\d+)\s*\|\s*GF\((\d)\)\s*\|\s*\[(\d+),(\d+),(\d+)\]',pack)]
bad=0
for it,q,n,k,d in items:
    lb,ub=T[(q,n,k)]
    if lb!=d-1 or d>ub: bad+=1; print('MISMATCH item',it,q,n,k,d,'table',lb,ub)
print('items where bulk table lb != d-1 or d > ub:',bad)
# table internal consistency around the claimed cells: is any claimed cell implied by another table cell by basic rules?
imp=0
for it,q,n,k,d in items:
    for (q2,n2,k2),(lb2,ub2) in T.items():
        if q2==q and k2>=k and lb2>=d and n2-(k2-k)-(lb2-d)<=n: imp+=1; print('IMPLIED BY TABLE: item',it,(q,n,k,d),'from',(n2,k2,lb2))
print('claimed cells already implied by other table cells:',imp)
# closure of the claimed codes: which other cells would improve by subcode/shorten/puncture/pad?
claimed={(q,n,k):d for it,q,n,k,d in items}
improved_outside=[]
for (q,n,k),(lb,ub) in T.items():
    best=0
    for (q2,n2,k2),d2 in claimed.items():
        if q2!=q or k2<k: continue
        for a in range(0,k2-k+1):         # a shortenings, the rest subcodes
            nn=n2-a
            if nn<=n: dd=d2                # pad
            else: dd=d2-(nn-n)             # puncture
            best=max(best,dd)
    if best>lb and (q,n,k) not in claimed: improved_outside.append((q,n,k,lb,best))
print('cells outside the list improved by standard derivations from the 61 codes:',len(improved_outside), improved_outside[:20])
# independence: which claimed cells follow from another claimed cell by deleting or appending one coordinate
dep=[]
for it,q,n,k,d in items:
    if claimed.get((q,n+1,k))==d+1 or claimed.get((q,n-1,k))==d: dep.append(it)
print('claimed cells that follow from a neighbouring claimed cell by one puncture or one padding:',len(dep),dep)
# Griesmer check
for it,q,n,k,d in items:
    g=sum(-(-d//q**i) for i in range(k))
    if g>n: print('GRIESMER VIOLATION',it)
