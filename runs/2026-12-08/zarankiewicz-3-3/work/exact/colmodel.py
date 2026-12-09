# Exact column-type model for z(m,n;3,3): choose multiplicities x_S (S subset of rows) of columns.
# Constraints: sum_S x_S = n; for every 3-set T of rows, sum_{S superset of T} x_S <= 2.
# Objective: maximize sum_S |S| x_S. Exact because the matrix is determined (up to column order) by the column multiset.
import sys, itertools, time, json
from ortools.sat.python import cp_model

def solve(m, n, tlimit, workers, hint_ones=None, out=None):
    model = cp_model.CpModel()
    N = 1 << m
    x = [model.NewIntVar(0, n, f"x{S}") for S in range(N)]
    model.Add(sum(x) == n)
    for T in itertools.combinations(range(m), 3):
        tm = sum(1 << r for r in T)
        model.Add(sum(x[S] for S in range(N) if (S & tm) == tm) <= 2)
    # row symmetry breaking: row degrees non-increasing (valid: permute rows)
    deg = [sum(x[S] for S in range(N) if (S >> i) & 1) for i in range(m)]
    for i in range(m - 1):
        model.Add(deg[i] >= deg[i + 1])
    obj = sum(bin(S).count("1") * x[S] for S in range(N))
    model.Maximize(obj)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = tlimit
    solver.parameters.num_workers = workers
    t0 = time.time()
    st = solver.Solve(model)
    res = {"m": m, "n": n, "status": solver.StatusName(st), "obj": None, "bound": None, "time": round(time.time() - t0, 1)}
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res["obj"] = int(solver.ObjectiveValue())
        res["bound"] = int(solver.BestObjectiveBound())
        cols = []
        for S in range(N):
            c = solver.Value(x[S])
            cols += [S] * c
        # write matrix: row i, column j has 1 iff bit i of cols[j]
        if out:
            with open(out, "w") as f:
                for i in range(m):
                    f.write("".join("1" if (cols[j] >> i) & 1 else "0" for j in range(n)) + "\n")
    return res

if __name__ == "__main__":
    m, n = int(sys.argv[1]), int(sys.argv[2])
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 600
    w = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    out = sys.argv[5] if len(sys.argv) > 5 else None
    print(json.dumps(solve(m, n, tl, w, out=out)))
