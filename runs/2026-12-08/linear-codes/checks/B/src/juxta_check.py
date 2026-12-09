# Does a claimed cell follow from two table entries of the same dimension by juxtaposition
# ([n1,k,d1] and [n2,k,d2] give [n1+n2,k,d1+d2]), or from three?  Uses the live table lower bounds.
import re,html
base='/Users/Shared/eight-hours/c1208-dd708d/check/web/codetables/'
T={}
for q in (3,4,5):
    s=open(base+'tablefull_q%d.html'%q,errors='replace').read()
    hdr=None
    for r in re.findall(r'<TR>(.*?)</TR>',s,re.S):
        txt=[html.unescape(re.sub(r'<[^>]+>','',c)).strip() for c in re.findall(r'<TD[^>]*>(.*?)</TD>',r,re.S)]
        if txt and txt[0]=='n/k': hdr=[int(x) for x in txt[1:]]; continue
        if hdr and txt and txt[0].isdigit():
            n=int(txt[0])
            for k,c in zip(hdr,txt[1:]):
                m=re.match(r'(\d+)(?:\s*-\s*(\d+))?',c)
                if m: T[(q,n,k)]=int(m.group(1))
pack=open('/Users/Shared/eight-hours/c1208-dd708d/claim/PACK.md').read()
items=[(int(a),int(q),int(n),int(k),int(d)) for a,q,n,k,d in re.findall(r'\|\s*(\d+)\s*\|\s*GF\((\d)\)\s*\|\s*\[(\d+),(\d+),(\d+)\]',pack)]
hits=0
for it,q,n,k,d in items:
    lb=lambda m: T.get((q,m,k),0) if m>=k else 0
    # best sum over compositions of n into parts >= k (dynamic programming), any number of parts
    best=[0]*(n+1)
    for m in range(k,n+1):
        best[m]=lb(m) if m<n else 0
        for a in range(k,m-k+1):
            best[m]=max(best[m], best[a]+ (lb(m-a)))
    two=max((lb(a)+lb(n-a) for a in range(k,n-k+1)),default=0)
    if best[n]>=d: hits+=1; print('FOLLOWS BY JUXTAPOSITION: item',it,(q,n,k,d),'best sum',best[n])
    else: print('item',it,(q,n,k,d),'table lb',T[(q,n,k)],'best juxtaposition of 2:',two,' of any number:',best[n])
print('cells that follow by juxtaposition of table entries:',hits)
