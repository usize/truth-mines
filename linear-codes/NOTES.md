# Best known linear codes: lab notebook

The second problem in The Truth Mines, started 2026-11-17 at 14:50 (Pacific), the afternoon the first
one (`../degree-diameter/`) produced its result. Morgan's steer: do not squeeze one cell further;
"identify other best in class or theoretical limit results to grind out and create a number of
results to show that the general approach works".

## Why this table

A research helper read the live pages of a dozen record tables that afternoon. Two findings shaped
the choice:

- Almost every table of this kind is in a 2026 rush of newcomers running hill-climbers, several
  openly with AI agents. Cells fall within weeks and keepers are swamped. The La Jolla covering
  repository has been retired; the rectilinear crossing table has not changed since 2015.
- The table of best known linear codes (codetables.de, kept by Markus Grassl) is the exception: about
  126,000 cells, about 106,000 of them open (lower bound below upper bound), and only five update
  entries in 2026. Finders are named on its Updates page and in each cell. Submission is by email,
  and the keeper rebuilds every code in Magma.

## The problem in one paragraph

A linear code with parameters [n, k, d] over the field with q elements is a k-dimensional subspace
of the n-symbol words in which any two words differ in at least d places (equivalently: every
nonzero word has at least d nonzero symbols). For each q, n and k the table records the largest d
anyone has achieved and the best upper limit anyone has proved. Checking a claimed code is easy
(list the words, count nonzero symbols; about q^k words). Finding one is hard. Same shape as the
graph problem: easy to check, hard to find.

## The same eight steps, in this problem's clothes

| step of the method | here |
|---|---|
| a table with named finders, checkable from a file | codetables.de; a code is its generator matrix |
| checker first, tested against the world | `verify/mindist.py`: rank and minimum distance from the matrix alone, pure Python, no shared code with the search |
| compact description with symmetry | quasi-twisted codes: m blocks of length p, described by one polynomial h and m-1 polynomials |
| graded score | total shortfall below the target distance, summed over classes of messages; zero means the target is met |
| climber | annealing that swaps one block at a time (`search/qt.c`) |
| calibrate | ties with the table in the well-mined small cases; no false records |
| exact tools | the score is itself exact: the smallest row sum IS the minimum distance |
| independent verification | every claimed record is re-checked from its matrix file by the Python checker |

## Setup log

**14:55. Bounds.** The helper had saved the seven bound tables (q = 2, 3, 4, 5, 7, 8, 9) at 14:01.
`data/parse_bounds.py` turns them into `data/bounds_q<q>.tsv` (n, k, lower, upper). Neither the raw
pages nor the parsed tables are committed; they are Grassl's.

**15:00. The search, `search/qt.c`.** For a field size q and dimension k:

1. find every polynomial h of degree k that divides some x^p - lam (p up to a limit);
2. keep, for each block length p, the few h whose block code [p, k] is as good as the table's;
3. for each, tabulate the weight of every message's block (q^k bytes), group messages into classes
   that must have equal weight (multiply by x, multiply by a constant), and build a pool of a few
   thousand candidate blocks, each a byte vector over the classes. The pool is nearly free: the
   blocks are powers of a random unit, and each power is the previous vector with its entries
   permuted;
4. for every number of blocks m (n = m p), anneal: swap one block for another from the pool, score =
   total shortfall below (table value + 1).

**15:05. Calibration of the scorer** (`verify/crosscheck.sh`). On small cases over GF(3), GF(4),
GF(5), GF(7), GF(8) and GF(9) the search wrote 131 codes that tie the table; the independent checker
recomputed the minimum distance of 19 of them from their matrices: 19 agree, 0 disagree. In those
well-mined cells the search reports 181 ties and no record, which is what a correct search should
say there.

**15:10. First real scans** (in the background, low priority): GF(7) with k = 7 and 8 (n up to 100),
GF(8) with k = 7 (n up to 130). The region with the widest gaps, by the helper's count, is GF(7)
k = 8 to 12, and GF(8), GF(9) k = 7 to 12.

## Outcome of the first afternoon (2026-11-17, 15:10 to 16:00): ties, no record

| scan | block lengths with a good block code | ties with the table | below the table | records |
|---|---|---|---|---|
| GF(7), k = 6, n up to 100 | 39 blocks | 54 | 162 | 0 |
| GF(7), k = 7 | 22 | 26 | 76 | 0 |
| GF(7), k = 8 | 20 | 27 | 65 | 0 |
| GF(8), k = 7, n up to 130 | 16 | 23 | 91 | 0 |

Most of the "below" cells are one below the table. An experiment on one block length (GF(7), k = 8,
blocks of 14) with fifteen times more climbing turned one "one below" into a tie and nothing into a
record, so the search is not the limit: in these regions the table already sits at this family's
ceiling. That is what one would expect if the table's entries there came from the same kind of
search, which the literature says they did.

Where there might still be room, untested: dimensions 9 to 12, where older searches could not afford
exact scoring (this program's tables need q^k bytes: fine up to about k = 10 over GF(7) on this
laptop, more on a bigger machine); several good block codes per length instead of the best two; and
constructions on top of these codes (Construction X, which is how the September 2026 entries were
made).

**Stopped at 16:00** on Morgan's call: breadth was not producing a second record, so the effort went
back to making sure of the first (`../degree-diameter/NOTES.md`, "Doubling down"). `search/qt.c` at
this commit also scores proposals only on the rows near the target (about the same results, not
faster on this size; kept because it is what larger dimensions would need).
