# Build damaged versions of claim files that must FAIL:
#  A. one matrix entry changed so that a known minimum-weight codeword loses one nonzero position (min weight d-1)
#  B. a row replaced by a copy of another row (rank k-1)
#  C. one entry out of range for the field
#  D. last row truncated (too few entries)
#  E. header d raised by one (claims d+1, true d)
import re,sys,os
src='/Users/Shared/eight-hours/c1208-dd708d/claim/codes/'; dst='/Users/Shared/eight-hours/c1208-dd708d/check/tests/damaged/'
out=open('/Users/Shared/eight-hours/c1208-dd708d/check/out/mycheck_all_items.txt').read()
def field(q):
    if q==4:
        add=[[a^b for b in range(4)] for a in range(4)]; m=[[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]
    else:
        add=[[(a+b)%q for b in range(q)] for a in range(q)]; m=[[(a*b)%q for b in range(q)] for a in range(q)]
    return add,m
for name in ('gf3_n223_k20_d116.txt','gf4_n235_k7_d169.txt','gf5_n94_k12_d57.txt','gf4_n229_k15_d146.txt','gf3_n229_k11_d140.txt'):
    L=open(src+name).read().split('\n'); body=[l for l in L if l.strip() and not l.startswith('#')]
    q,n,k,d=map(int,body[0].split()); G=[list(map(int,l.split())) for l in body[1:]]
    add,mul=field(q)
    m=re.search(re.escape(name)+r':.*?\n  witness message:([\d ]+)\n',out); msg=list(map(int,m.group(1).split()))
    cw=[0]*n
    for i in range(k):
        for j in range(n): cw[j]=add[cw[j]][mul[msg[i]][G[i][j]]]
    assert sum(1 for v in cw if v)==d
    # A: pick row i with msg[i]!=0 and column j with cw[j]!=0; change G[i][j] to x so that the new codeword symbol is 0
    i=next(i for i in range(k) if msg[i]); j=next(j for j in range(n) if cw[j])
    rest=add[cw[j]][mul[msg[i]][[t for t in range(q) if add[G[i][j]][t]==0][0]]]  # cw[j] - msg[i]*G[i][j]
    x=next(x for x in range(q) if add[rest][mul[msg[i]][x]]==0)
    GA=[r[:] for r in G]; GA[i][j]=x
    def write(tag,hdr,M,comment):
        with open(dst+tag+'_'+name,'w') as f:
            f.write('# DAMAGED (%s) copy of %s\n'%(comment,name)); f.write(hdr+'\n')
            for r in M: f.write(' '.join(map(str,r))+'\n')
    write('A_onecell',body[0],GA,'entry row %d col %d changed %d->%d; expected min weight %d'%(i,j,G[i][j],x,d-1))
    GB=[r[:] for r in G]; GB[k-1]=G[0][:]; write('B_duprow',body[0],GB,'last row replaced by first row; expected rank %d'%(k-1))
    GC=[r[:] for r in G]; GC[1][2]=q; write('C_range',body[0],GC,'entry out of range')
    GD=[r[:] for r in G]; GD[k-1]=GD[k-1][:-1]; write('D_short',body[0],GD,'one entry missing')
    write('E_dplus1','%d %d %d %d'%(q,n,k,d+1),G,'header claims d+1')
