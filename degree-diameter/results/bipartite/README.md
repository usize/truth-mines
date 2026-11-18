# Bipartite graphs above the table of largest known bipartite graphs

Table values and upper limits are those of the Combinatorics Wiki page "The Degree Diameter Problem for
Bipartite Graphs" as read on 2026-11-17 (its table is dated January 2012). Every graph here was found by
`search/lift.c -A` and re-checked by `search/package_bipartite.py`: two independent breadth-first
checkers and a bipartite test, from the edge file alone. **Status: verified here; whether each is new
depends on the literature since 2012, which is being checked. Nothing has been submitted.**

| degree | diameter | table | upper limit | here | shape | checks | regular | rebuilt from its rules | found after |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 8 | 256 | 504 | 264 | 12 classes over the cyclic group Z_22 | PASS | yes | yes | 4.3 s, 5,419,672 candidates |
| 3 | 10 | 800 | 2040 | 810 | 10 classes over the group `he:3*cyc:3` | PASS | yes | n/a | 2.5 s, 689,690 candidates |
| 4 | 5 | 160 | 236 | 162 | 6 classes over the cyclic group Z_27 | PASS | yes | yes | 0.5 s, 1,463,340 candidates |
| 5 | 5 | 336 | 676 | 352 | 4 classes over the group `meta:22,4,21` | PASS | yes | n/a | 0.2 s, 205,733 candidates |

Files: `d<D>_k<K>_n<N>.edges` (the graph), `.edges.how` (command, seed, code version, checker output),
`.rules` (for cyclic groups: the whole construction; `python3 ../construct_cyclic.py FILE.rules` rebuilds the graph).
