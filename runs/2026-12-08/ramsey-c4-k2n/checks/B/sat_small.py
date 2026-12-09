# Exhaustive (SAT) determination of R(C4,K_{2,n}) for small n straight from the definition, to validate
# both the definition used by mycheck.py and the small published values (HM Table 1 / DS1 Table IVb):
#   n = 2..7  ->  6, 8, 9, 11, 12, 14
import sys, itertools, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from mycheck import check
from er import write_matrix

def solve(N, n, tlimit=None):
    var = {}
    cnt = 0
    for i in range(N):
        for j in range(i+1, N):
            cnt += 1; var[(i, j)] = cnt
    e = lambda i, j: var[(min(i, j), max(i, j))]
    clauses = []
    # no C4 in graph: for each 4-set, the 3 distinct 4-cycles
    for a, b, c, d in itertools.combinations(range(N), 4):
        for (w, x, y, z) in ((a, b, c, d), (a, b, d, c), (a, c, b, d)):
            clauses.append([-e(w, x), -e(x, y), -e(y, z), -e(z, w)])
    top = cnt
    # complement has no K_{2,n}: for each pair u<v, at most n-1 vertices w non-adjacent to both
    for u, v in itertools.combinations(range(N), 2):
        lits = []
        for w in range(N):
            if w in (u, v): continue
            top += 1
            t = top           # t <-> (not e(u,w)) and (not e(v,w));  only need (not e_uw & not e_vw) -> t
            clauses.append([e(u, w), e(v, w), t])
            lits.append(t)
        if len(lits) > n - 1:
            enc = CardEnc.atmost(lits=lits, bound=n-1, top_id=top, encoding=EncType.seqcounter)
            clauses.extend(enc.clauses)
            top = max(top, enc.nv)
    # light symmetry breaking is omitted on purpose (keep the encoding literal)
    s = Cadical153(bootstrap_with=clauses)
    r = s.solve()
    model = s.get_model() if r else None
    s.delete()
    if not r:
        return None
    ms = set(l for l in model if l > 0)
    adj = [0]*N
    for (i, j), x in var.items():
        if x in ms:
            adj[i] |= 1 << j; adj[j] |= 1 << i
    return adj

expected = {2: 6, 3: 8, 4: 9, 5: 11, 6: 12, 7: 14}
for n in [int(a) for a in sys.argv[1:]]:
    R = expected[n]
    t0 = time.time()
    adj = solve(R-1, n)
    assert adj is not None, "expected a witness"
    path = f"tests/sat_n{n}_N{R-1}.txt"
    write_matrix(adj, path)
    ok, info = check(path, n, slow=True)
    t1 = time.time()
    adj2 = solve(R, n)
    t2 = time.time()
    print(f"n={n}: SAT at N={R-1} (witness accepted by mycheck: {ok}; {t1-t0:.1f}s); "
          f"N={R}: {'UNSAT' if adj2 is None else 'SAT (!!)'} ({t2-t1:.1f}s)  => R(C4,K_2,{n}) = {R} "
          f"{'confirmed' if (ok and adj2 is None) else 'NOT confirmed'}", flush=True)
