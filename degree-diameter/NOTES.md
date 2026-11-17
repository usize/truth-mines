# Degree-diameter: lab notebook

Running notes, written as the work happens, so the explainer video can be cut from them.
Times are local (Pacific). Machine: MacBook Pro, Apple M4, 10 cores, 16 GB.

## The problem in one paragraph

Take a network where no node has more than `d` links (the degree) and any node can reach any other
in at most `k` hops (the diameter). How many nodes can it have? Nobody knows, except in a handful of
tiny cases. For each pair (d, k) the world keeps a table of the largest graph anyone has found.
Checking a claimed graph is easy: count the links at each node, then do a breadth-first search from
every node. Finding one is hard. That gap between "easy to check" and "hard to find" is what makes a
problem good for hill-climbing.

## 2026-11-17, morning: choosing the target

Morgan's brief: pick the candidate with the surest path to a small Wikipedia citation, hill-climb it,
keep notes. Candidates from her research with Opus: sorting networks, snake-in-the-box, the
degree-diameter table, Kobon triangles (18 lines), rectilinear crossing number of K28, no-three-in-line,
circle packings.

What I checked first (raw page text, pulled today):

- **Wikipedia's degree-diameter table names the finder of every cell in a footnote.** As of its
  14 October 2026 revision it credits ten different people for 2026 results, several of them for a
  single cell, and the footnotes say things like "found by ... in 2026 with Claude assistance". No
  other candidate has that. Snake-in-the-box and sorting networks cite the record keeper's page, not
  the finder. Kobon-18 and K28 would cite a paper, but each is one long shot with no partial credit.
- The table has 126 cells (degree 3 to 16, diameter 2 to 10). Only seven are proved optimal.
- The record keeper is Francesc Comellas (UPC Barcelona). His page takes submissions by email and
  lists every contributor by name and date, including people whose record was later beaten.
- The catch: it is a gold rush. His page was last changed today. About twenty people have entered
  results since August, most with LLM help, and one of them updated ten cells this morning.

Decision: the degree-diameter table. The citation path is the most direct of all the candidates and
partial success still counts (any one cell). The risk is competition, so the plan has to aim at
something the crowd is not already doing.

How the current records were made (from the record keeper's notes and two public repositories):

- Large cells (diameter 7 to 10): Cayley graphs of groups of the form Z_n x| Z_m, found by simulated
  annealing over generator sets. Several people run this with C code and a lot of compute. Records
  move by about 1% per update. Not a good place for a laptop to compete.
- Middle cells: lifts of small "voltage graphs", orbit graphs of medium-sized groups (PSL(2,q), A7,
  PSU(3,3)), generalized hexagons with vertices added.
- Small cells (diameter 2 to 4): an algebraic core plus a few vertices added by local search, one or
  two at a time. The record keeper himself is doing this with GPT 6 Astra.

## Setup: the verifier comes first

Rule for this folder: nothing counts until a checker that shares no code with the search confirms it
from the result file alone.

- `verify/verify.c`: reads a graph file, rejects loops, builds adjacency lists, runs a breadth-first
  search from every vertex, prints order, degrees, diameter. Deliberately plain.
- `verify/verify.py`: the same check written again in plain Python with different data structures.
- `verify/check_baselines.sh`: **milestone 1.** Both checkers are run on nine record graphs that
  other people found (downloaded by `data/fetch_baselines.sh`, checksums in `data/baselines.sha256`).

Milestone 1 result (2026-11-17 08:15): all nine reproduce the published numbers in both checkers.

| published record | degree | diameter | order | C | Python |
|---|---|---|---|---|---|
| Rajiv 2026 (bi-Cayley) | 16 | 2 | 216 | pass | pass |
| Yugeswardeenoo 2026 | 15 | 2 | 190 | pass | pass |
| Yugeswardeenoo 2026 | 11 | 2 | 106 | pass | pass |
| polarity graph of PG(2,13) | 14 | 2 | 183 | pass | pass |
| McKay, Miller, Siran 1998 | 13 | 2 | 162 | pass | pass |
| polarity graph of PG(2,11) | 12 | 2 | 133 | pass | pass |
| Comellas, Mitjana 1994 | 8 | 3 | 253 | pass | pass |
| Yugeswardeenoo 2026 | 7 | 3 | 176 | pass | pass |
| Mizuno 2026 | 6 | 3 | 126 | pass | pass |

Small lesson for the video: my first run "failed" two of the nine. The graphs were fine; I had told
the checker their labels started at 1 when they start at 0. The checker now refuses to guess and
warns when a file's edge listings are not symmetric.
