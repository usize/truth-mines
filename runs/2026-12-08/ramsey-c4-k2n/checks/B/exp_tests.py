# Positive tests on PUBLISHED examples (constructed by me from the papers), negative tests on damaged files.
import sys, random, subprocess
from er import *
from mycheck import check

def run(label, path, n, expect):
    ok, info = check(path, n, slow=(info_small(path)))
    status = "ACCEPT" if ok else "REJECT"
    flag = "as expected" if ok == expect else "*** UNEXPECTED ***"
    print(f"{label}: n={n} N={info.get('N')} -> {status} ({flag}); "
          f"maxcommon={info.get('max_common_neighbours')} maxcommon-non={info.get('max_common_nonneighbours')} "
          f"problems={info.get('problems')} slow_c4={info.get('slow_c4')} slow_k2n={info.get('slow_k2n')}", flush=True)
    return ok == expect

def info_small(path):
    with open(path) as f:
        return len(f.readline().strip()) <= 60

allok = True
# 1. C5: R(C4,C4)=R(C4,K_{2,2})=6 (Chvatal-Harary).  C5 on 5 vertices is the witness.
c5 = [0]*5
for i in range(5):
    c5[i] |= 1 << ((i+1) % 5); c5[(i+1) % 5] |= 1 << i
write_matrix(c5, 'tests/C5.txt')
allok &= run("C5 (R(C4,K_{2,2})=6)", 'tests/C5.txt', 2, True)
allok &= run("C5 with n=1 (R(C4,K_{2,1})=4, must fail)", 'tests/C5.txt', 1, False)
# 2. Petersen graph: Harborth-Mengersen Thm 2: R(C4,K_{2,5}) = 11, witness = Petersen graph on 10 vertices.
import itertools
V = list(itertools.combinations(range(5), 2))
pet = [0]*10
for i, a in enumerate(V):
    for j, b in enumerate(V):
        if i != j and not set(a) & set(b):
            pet[i] |= 1 << j
write_matrix(pet, 'tests/petersen.txt')
allok &= run("Petersen (HM: R(C4,K_{2,5})=11)", 'tests/petersen.txt', 5, True)
allok &= run("Petersen with n=4 (R(C4,K_{2,4})=9, must fail)", 'tests/petersen.txt', 4, False)
# 3. HM Thm 2 constructions from ER(q), q = 3,4,5,7,8,9
for q in [2, 3, 4, 5, 7, 8, 9]:
    F, pts, adj, absolute = ER(q)
    Nv = len(adj)
    # (13) third case: s=q, n=q^2-q+1, ER(q) itself, R >= q^2+q+2
    write_matrix(adj, f'tests/ER{q}.txt')
    allok &= run(f"ER({q}) full (HM (13): R(C4,K_2,{q*q-q+1}) = {q*q+q+2})", f'tests/ER{q}.txt', q*q-q+1, True)
    allok &= run(f"ER({q}) full with n one smaller (must fail)", f'tests/ER{q}.txt', q*q-q, False)
    # (13) second case: s=q-1, n=q^2-q: delete absolute u and one neighbour v
    u = next(i for i in range(Nv) if absolute[i])
    nb = [j for j in range(Nv) if (adj[u] >> j) & 1]
    keep = [x for x in range(Nv) if x not in (u, nb[0])]
    write_matrix(induced(adj, keep), f'tests/ER{q}_HM_s_qm1.txt')
    allok &= run(f"ER({q}) - u - v (HM (13): R(C4,K_2,{q*q-q}) = {q*q+q})", f'tests/ER{q}_HM_s_qm1.txt', q*q-q, True)
    # (14): s<=q-2: delete absolute u and q-s+1 of its neighbours; s=q-2 -> 3 neighbours -> n=q^2-q-1, N=q^2+q-3
    if q >= 3:
        keep = [x for x in range(Nv) if x != u and x not in nb[:3]]
        write_matrix(induced(adj, keep), f'tests/ER{q}_HM_s_qm2.txt')
        allok &= run(f"ER({q}) - u - 3 nbrs (HM (14): R(C4,K_2,{q*q-q-1}) >= {q*q+q-2})", f'tests/ER{q}_HM_s_qm2.txt', q*q-q-1, True)

# 4. damaged versions of the claim's q=5 file
src = '../claim/graphs/q5_n19_N28.txt'
rows = [list(l.strip()) for l in open(src)]
N = len(rows)
random.seed(12345)
def dump(r, path):
    open(path, 'w').write('\n'.join(''.join(x) for x in r) + '\n')
# 4a add every possible single edge / remove every possible single edge: count how many damaged graphs still pass
import copy, os
passed_add = passed_del = 0; tot_add = tot_del = 0
for i in range(N):
    for j in range(i+1, N):
        r = copy.deepcopy(rows)
        new = '0' if r[i][j] == '1' else '1'
        r[i][j] = new; r[j][i] = new
        dump(r, 'tests/_tmp.txt')
        ok, info = check('tests/_tmp.txt', 19)
        if new == '1':
            tot_add += 1; passed_add += ok
        else:
            tot_del += 1; passed_del += ok
print(f"q5 file, single-edge damage: {passed_add}/{tot_add} edge-additions still pass, {passed_del}/{tot_del} edge-deletions still pass")
# keep three explicit damaged files
r = copy.deepcopy(rows); 
i, j = next((i, j) for i in range(N) for j in range(i+1, N) if rows[i][j] == '0')
r[i][j] = '1'; r[j][i] = '1'; dump(r, 'tests/damaged_added_edge.txt')
allok &= run(f"damaged: q5 file with edge {i}-{j} added", 'tests/damaged_added_edge.txt', 19, False)
r = copy.deepcopy(rows)
i, j = next((i, j) for i in range(N) for j in range(i+1, N) if rows[i][j] == '1')
r[i][j] = '0'; r[j][i] = '0'; dump(r, 'tests/damaged_removed_edge.txt')
allok &= run(f"damaged: q5 file with edge {i}-{j} removed", 'tests/damaged_removed_edge.txt', 19, False)
r = copy.deepcopy(rows); r[3][7] = '1' if r[3][7] == '0' else '0'; dump(r, 'tests/damaged_asymmetric.txt')
allok &= run("damaged: asymmetric entry", 'tests/damaged_asymmetric.txt', 19, False)
r = copy.deepcopy(rows)[:-1]; dump(r, 'tests/damaged_truncated.txt')
allok &= run("damaged: last row missing", 'tests/damaged_truncated.txt', 19, False)
r = copy.deepcopy(rows); r[5][5] = '1'; dump(r, 'tests/damaged_loop.txt')
allok &= run("damaged: loop", 'tests/damaged_loop.txt', 19, False)
os.remove('tests/_tmp.txt')
print("ALL TESTS AS EXPECTED" if allok else "*** SOME TEST UNEXPECTED ***")
