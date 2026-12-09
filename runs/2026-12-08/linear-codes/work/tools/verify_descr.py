# Independent re-derivation of the claimed construction: cyclic code (x^m-1)/h punctured -> same row space as the file?
import sys
fn=sys.argv[1]
lines=open(fn).read().split('\n')
hdr=lines[0]
import re
m=int(re.search(r'\[(\d+),',hdr).group(1))
h=[int(x) for x in re.search(r'h=([0-9 ]+)\)',hdr).group(1).split()]
S=[int(x) for x in hdr.split('(0-based):')[1].split()]
q,n,k,d=[int(x) for x in lines[1].split()]
G=[[int(x) for x in l.split()] for l in lines[2:2+k]]
# g = (x^m - 1)/h over GF(q), q prime
num=[0]*(m+1); num[0]=(-1)%q; num[m]=1
dh=len(h)-1; inv=pow(h[-1],q-2,q)
quo=[0]*(m-dh+1)
for i in range(m-dh,-1,-1):
    c=num[i+dh]*inv%q; quo[i]=c
    for j in range(dh+1): num[i+j]=(num[i+j]-c*h[j])%q
assert all(x==0 for x in num), 'h does not divide x^m-1'
rows=[]
for i in range(k):
    r=[0]*m
    for j,c in enumerate(quo): r[(i+j)%m]=c
    rows.append([r[j] for j in range(m) if j not in S])
def rref(M):
    M=[r[:] for r in M]; r=0
    for c in range(len(M[0])):
        p=next((i for i in range(r,len(M)) if M[i][c]),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]; iv=pow(M[r][c],q-2,q); M[r]=[x*iv%q for x in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]:
                f=M[i][c]; M[i]=[(a-f*b)%q for a,b in zip(M[i],M[r])]
        r+=1
    return M[:r]
print('m',m,'deg h',dh,'punctured',len(S),'n',m-len(S),'file n',n)
print('same code as file:', rref(rows)==rref(G), ' rank', len(rref(G)))
