import er_gf, numpy as np, itertools, sys, time
q=int(sys.argv[1]); k=int(sys.argv[2])  # delete k vertices; n = q^2+q+1-k - (2q-1)... choose n via N=V-k, n=N-2q+1
M=er_gf.er_graph(q); V=M.shape[0]; N=V-k; n=N-2*q+1
C=(1-M).astype(np.int32); np.fill_diagonal(C,0)
cn=C@C
iu=np.triu_indices(V,1)
slack=cn[iu]-(n-1)
P=np.nonzero(slack>0)[0]; px=iu[0][P]; py=iu[1][P]; sl=slack[P]
print('V',V,'N',N,'n',n,'pairs needing reduction',len(P),flush=True)
# I[d][p] = contribution of deleting d to pair p
I=np.zeros((V,len(P)),dtype=np.int32)
for d in range(V):
    I[d]=C[px,d]*C[py,d]
    I[d][(px==d)|(py==d)]=10**6
deg=M.sum(1)
t=time.time(); cnt=0; found=[]
first=[0]  # placeholder
# symmetry: group transitive on non-absolute points and on absolute; fix first vertex = rep of each type (smallest index of each type) OR D subset... approximate: require D contains rep non-abs (idx a0) or rep abs
absol=[v for v in range(V) if M[v].sum()==q]  # absolute points have degree q
nonabs=[v for v in range(V) if M[v].sum()==q+1]
print('abs',len(absol),'nonabs',len(nonabs))
reps=[nonabs[0],absol[0]] if absol else [nonabs[0]]
others=lambda r:[v for v in range(V) if v!=r]
for r in reps:
    rest=[v for v in range(V) if v!=r and (r==absol[0] or True)]
    base=I[r]
    for D in itertools.combinations(rest,k-1):
        s=base+I[list(D)].sum(0)
        cnt+=1
        if (s>=sl).all():
            found.append((r,)+D); print('FOUND',(r,)+D,flush=True); break
    if found: break
print('done',cnt,'combos',time.time()-t, 'found',found)
if found:
    D=found[0]; keep=[v for v in range(V) if v not in D]
    S=M[np.ix_(keep,keep)]
    open(f'out/erexh_q{q}_n{n}_N{N}.txt','w').write('\n'.join(''.join(map(str,r)) for r in S)+'\n')
