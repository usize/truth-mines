# Bipartite graphs: above the old wiki table, not above the world

**None of these is a record.** They beat the Combinatorics Wiki table "The Degree Diameter Problem for
Bipartite Graphs" (dated January 2012), but a literature check on 2026-11-17 found that a public project
(Doga Ozden with Claude Code, github.com/dogaozden/degree-diameter, October to November 2026) already holds
values at least as large in every cell below. They are kept as calibration: the bipartite mode of the search
(`search/lift.c -A`) reaches the known optimum for diameters 3 to 6 and rediscovered two of that project's
graphs from scratch. Each graph here was re-checked from its file by two breadth-first checkers and a
bipartite test (`search/package_bipartite.py`).

| degree | diameter | wiki table (2012) | best public (2026) | here | against the best public | shape | checks | rebuilt from its rules | found after |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 8 | 256 | 288 | 264 | short of it | 12 classes over the cyclic group Z_22 | PASS | yes | 4.3 s, 5,419,672 candidates |
| 3 | 10 | 800 | 810 | 810 | ties it | 10 classes over the group `he:3*cyc:3` | PASS | n/a | 2.5 s, 689,690 candidates |
| 4 | 5 | 160 | 162 | 162 | ties it | 6 classes over the cyclic group Z_27 | PASS | yes | 0.5 s, 1,463,340 candidates |
| 5 | 5 | 336 | 384 | 352 | short of it | 4 classes over the group `meta:22,4,21` | PASS | n/a | 0.2 s, 205,733 candidates |

Files: `d<D>_k<K>_n<N>.edges` (the graph), `.edges.how` (command, seed, code version, checker output),
`.rules` (for cyclic groups: the whole construction; `python3 ../construct_cyclic.py FILE.rules` rebuilds the graph).
