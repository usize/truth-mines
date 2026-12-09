# Independent re-derivation for GF(4) files: cyclic code (x^m - 1)/h punctured -> same row space as the file?
# GF(4) elements 0,1,2,3 = 0,1,w,w+1 ; addition = xor
import sys,re
MUL=[[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]; INV=[0,1,3,2]
fn=sys.argv[1]; lines=open(fn).read().split('\n'); hdr=lines[0]
m=int(re.search(r'\[(\d+),',hdr).group(1))
assert 'x^%d - 1,'%m in hdr
h=[int(x) for x in re.search(r'h=([0-9 ]+)\)',hdr).group(1).split()]
S=set(int(x) for x in hdr.split('(0-based):')[1].split())
q,n,k,d=[int(x) for x in lines[1].split()]; assert q==4
G=[[int(x) for x in l.split()] for l in lines[2:2+k]]
num=[0]*(m+1); num[0]=1; num[m]=1   # x^m - 1 = x^m + 1 in char 2
dh=len(h)-1; inv=INV[h[-1]]; quo=[0]*(m-dh+1)
for i in range(m-dh,-1,-1):
    c=MUL[num[i+dh]][inv]; quo[i]=c
    for j in range(dh+1): num[i+j]^=MUL[c][h[j]]
assert not any(num), 'h does not divide x^m-1'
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
        M[r],M[p]=M[p],M[r]; iv=INV[M[r][c]]; M[r]=[MUL[iv][x] for x in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]:
                f=M[i][c]; M[i]=[a^MUL[f][b] for a,b in zip(M[i],M[r])]
        r+=1
    return M[:r]
print(fn.split('/')[-1],'m',m,'deg h',dh,'h=',h,'punctured',len(S),'-> n',m-len(S),'| same code as file:', rref(rows)==rref(G))
