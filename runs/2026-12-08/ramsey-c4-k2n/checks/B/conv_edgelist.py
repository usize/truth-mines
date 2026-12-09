# convert an "i j c" edge-colour list (vertices 1..N, colour 1 = C4-free colour) into a 0/1 matrix of colour 1
import sys
N = 0; E = {}
for ln in open(sys.argv[1]):
    ln = ln.strip()
    if not ln or ln.startswith('#'): continue
    i, j, c = map(int, ln.split())
    assert i != j and c in (1, 2) and (min(i,j), max(i,j)) not in E
    E[(min(i,j), max(i,j))] = c
    N = max(N, i, j)
assert len(E) == N*(N-1)//2, (len(E), N)
M = [['0']*N for _ in range(N)]
for (i, j), c in E.items():
    if c == 1:
        M[i-1][j-1] = M[j-1][i-1] = '1'
open(sys.argv[2], 'w').write('\n'.join(''.join(r) for r in M) + '\n')
print("N =", N, "edges total", len(E), "colour-1 edges", sum(1 for c in E.values() if c == 1))
