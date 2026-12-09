# CP-SAT feasibility search: find an m x n K33-free matrix with at least `target` ones, via column multiplicities.
import sys, itertools, time
from ortools.sat.python import cp_model
m, n, target, tl, w = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
out = sys.argv[6] if len(sys.argv) > 6 else None
model = cp_model.CpModel()
N = 1 << m
x = [model.NewIntVar(0, n, f"x{S}") for S in range(N)]
model.Add(sum(x) == n)
for T in itertools.combinations(range(m), 3):
    tm = sum(1 << r for r in T)
    model.Add(sum(x[S] for S in range(N) if (S & tm) == tm) <= 2)
model.Add(sum(bin(S).count("1") * x[S] for S in range(N)) >= target)
s = cp_model.CpSolver()
s.parameters.max_time_in_seconds = tl
s.parameters.num_workers = w
t0 = time.time()
st = s.Solve(model)
print(m, n, target, s.StatusName(st), round(time.time() - t0, 1), flush=True)
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and out:
    cols = []
    for S in range(N):
        cols += [S] * s.Value(x[S])
    with open(out, "w") as f:
        for i in range(m):
            f.write("".join("1" if (cols[j] >> i) & 1 else "0" for j in range(n)) + "\n")
    print("wrote", out)
