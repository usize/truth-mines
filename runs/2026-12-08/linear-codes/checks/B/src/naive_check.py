# Second, deliberately naive implementation (numpy, byte arithmetic, no bit tricks, no projective normalisation):
# enumerates ALL q^k messages in blocks, computes each codeword by table arithmetic and counts weights.
# Used to cross-check src/mycheck.c on the files where q^k is small enough (<= ~3e8 here).
import sys,site
sys.path.append(site.getusersitepackages())  # numpy lives in the user site; -I otherwise hides it
import numpy as np,re
def tables(q):
    if q==4:
        add=np.array([[a^b for b in range(4)] for a in range(4)],dtype=np.uint8)
        mul=np.array([[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]],dtype=np.uint8)
    else:
        add=np.array([[(a+b)%q for b in range(q)] for a in range(q)],dtype=np.uint8)
        mul=np.array([[(a*b)%q for b in range(q)] for a in range(q)],dtype=np.uint8)
    return add,mul
for fn in sys.argv[1:]:
    body=[l for l in open(fn).read().split('\n') if l.strip() and not l.startswith('#')]
    q,n,k,d=map(int,body[0].split()); G=np.array([list(map(int,l.split())) for l in body[1:]],dtype=np.uint8)
    assert G.shape==(k,n)
    add,mul=tables(q)
    kl=min(k,{3:9,4:7,5:6}[q]); kh=k-kl
    # all q^kl combinations of the last kl rows
    low=np.zeros((1,n),dtype=np.uint8)
    for i in range(k-kl,k):
        low=np.concatenate([add[low, mul[c][G[i]][None,:]] for c in range(q)],axis=0)
    hist=np.zeros(n+1,dtype=np.int64)
    idx=[0]*kh
    while True:
        hv=np.zeros(n,dtype=np.uint8)
        for i in range(kh): hv=add[hv,mul[idx[i]][G[i]]]
        w=np.count_nonzero(add[low,hv[None,:]],axis=1)
        hist+=np.bincount(w,minlength=n+1)
        j=kh-1
        while j>=0:
            idx[j]+=1
            if idx[j]<q: break
            idx[j]=0; j-=1
        if j<0: break
    assert hist.sum()==q**k and hist[0]==1
    nz=[w for w in range(1,n+1) if hist[w]]
    proj=' '.join('%d:%d'%(w,hist[w]//(q-1)) for w in nz)
    assert all(hist[w]%(q-1)==0 for w in nz)
    print('%s: q=%d n=%d k=%d claimed_d=%d naive_min_weight=%d %s'%(fn.split('/')[-1],q,n,k,d,nz[0],'PASS' if nz[0]>=d else 'FAIL'))
    print('  weight distribution (projective): '+proj, flush=True)
