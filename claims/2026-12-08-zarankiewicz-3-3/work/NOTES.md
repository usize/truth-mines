# Working notes (Zarankiewicz K_{3,3} lower bounds)

## Chosen target and why
- Forbidden-rectangle Zarankiewicz numbers z(m,n;3,3) (largest 0/1 m x n matrix with no all-ones 3x3 submatrix).
  Exact check is a triple-of-rows scan; a file is a matrix; published tables exist and are being updated in 2026.
- Reviewed and rejected first: Ramsey lower bounds (Radziszowski survey DS1 v18; cyclic constructions below 102 vertices are
  already exhausted by Harborth-Krause, and the table is heavily worked); La Jolla covering repository (not reachable from this
  machine: 502 / 404); linear-code tables (codetables.de only partly reachable); z(32;2) bipartite C4 (first open case of
  z(n;2), 189 <= z(32;2) <= 190; PG(2,5) extension gives 189; a 190 witness would be a real result but is a long-standing
  open case that I judged unlikely to fall to a 7-hour local search).

## Files
- zar/sa.c: simulated annealing. State: m rows as 32-bit masks. Cost = -ones + lambda * V, V = sum over row triples of C(|AND|,3).
  Compile with plain `gcc -O2` (the `-march=native` flag fails on this machine).
- zar/run_job*.sh, zar/jobs*.txt: the four passes. Logs in zar/logs/sweep{1,2,3,4}.log.
- zar/runs/, zar/extra/: all best matrices found (checked later by collect.py).
- tools/collect.py: verifies every candidate file with the standalone checker, keeps the best per cell, writes submission/results and submission/RESULTS.tsv.
- tools/records.json: published lower and upper bounds used as the bar for each cell (sources in the file and in CLAIM.md).
- tools/make_claim.py: writes submission/CLAIM.md from RESULTS.tsv.
- exact/colmodel.py, exact/feas.py: CP-SAT over column multiplicities (exact model; see below).

## Results of the search (chronological)
- Calibration on 16x16 (exact 128): SA reached 127 in every run. Not closed.
- Calibration on published exact cells (12x18, 13x17, 13x18, 14x16, 14x17, 14x18, 15x16, 15x17, 15x18) hit the published values exactly.
- Pass 1 (288 runs, 3e8 steps): 36 open cells; 25 cells beat the published lower bound; 11 matched existing values.
- Pass 2 (144 runs, 1e9 steps): only 14x19 improved (127 -> 128).
- Pass 3 (108 runs, restart from best): nothing.
- Pass 4 (24 runs, 3e9 steps) on 9x23, 10x22, 11x20, 16x17 (each one edge below its upper bound): nothing.
- So the SA plateau is stable; the values above are the best this method reached.

## What did not work
- CP-SAT column model: 8x16 proved optimal (70) in 19 s; 9x16 not proved in 300 s (bound 80 vs 77). Row-degree symmetry breaking did not help.
  The triple-count bound sum_S C(|S|,3) x_S <= 2*C(m,3) gives 80 at 9x16 and 104 at 9x23, which is no better than the published bound.
- CP-SAT feasibility for 9x23 with 104 ones: UNKNOWN after 600 s.
- Tan's SAT paper (arXiv:2203.02283): table extraction from PDF text was ambiguous (rows and labels did not line up with K_{3,3}
  values). Not used for claims.

## Record bookkeeping pitfalls found
- The LLM paper's Figure 2 upper numbers are not always the best known: Collins et al. give 16x18 <= 140 (figure says 146) and
  12x17 = 103 exact (figure says upper 108, lower 102). Lower bounds in records.json are the max over sources; for 12x17 the
  published exact value 103 is higher than the figure's 102, so there is no claim there.
- Afrasyab (2608.08154) gives exact 12x19=114, 12x20=120, 12x21=126 and 13x22=137; the SA reproduces these, so they are not claimed.
- Hou (2608.08549) gives exact 13x17=110, 13x18=116, 14x17=118, 14x18=124, 15x17=126, 15x18=132; the SA reproduces these.
