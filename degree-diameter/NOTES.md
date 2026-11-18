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

## Two loops (read this first if you are cutting the video)

There are two hill-climbs in this folder, one inside the other.

- **The inner loop is a program.** It changes one number in a graph description, asks "better or
  worse?", and keeps or discards the change, a million times a second.
- **The outer loop is the one this notebook is about.** It is Morgan's sense of the word: an agent
  iterating on a problem. Try an approach, measure it, keep what helped, change what did not. The
  programs are things the outer loop built and threw away along the way.

What makes the outer loop possible is the same thing that makes the inner one possible: **a score
that cannot be argued with.** Here there are two.

1. *Pass or fail:* `verify/verify` reads a graph file and reports order, degree and diameter. It
   shares no code with any search. A result exists only if it passes.
2. *How close:* the number of vertex pairs that are still too far apart ("pairs short"). Zero means
   a record. This is what lets a failed experiment still say something: 20 short and 2 short are
   both failures, but they are not the same failure.

The outer loop so far, one row per step (details and exact commands are in the log below):

| # | approach tried | what the score said | what I did next |
|---|---|---|---|
| 0 | build the checker; reproduce 9 published records | 9 of 9 pass in two independent checkers | trust the yardstick |
| 1 | diameter 2 as a covering problem | rediscovers known optima in seconds, nothing new; worked out why by hand | drop diameter 2 |
| 2 | cyclic lifts with a bit-parallel evaluator | ties this month's record (208) from scratch in 30 s | aim it at older records |
| 3 | same, on the 2008 record (600 vertices) | 20 short at 616 vertices | improve the climber |
| 4 | compound moves, reheating | 10 short | tune temperature |
| 5 | steady warm temperature | 6 short, then a flat line: logged the score over time and saw it freeze | add kicks |
| 6 | kicks from the best state | 4 short | let it wander between optima |
| 7 | basin hopping | 2 short (one orbit of pairs) | ask what the near misses have in common |
| 8 | look at the near misses themselves | all eleven use one of two wirings | the question is now small: solve it exactly |
| 9 | exhaustive search over all 4.4 billion labelings of the best wiring | proved: best possible is 2 short | this hill's summit is below the line: change the family |
| 10 | same construction over groups that do not commute | 4 short at 624 vertices with a third of the effort | sweep all such groups with small bases |
| 11 | sweep 55 group families, longer runs on the best | 4 to 14 short, and the 4 is proved optimal for its wiring | stop guessing families |
| 12 | measure the symmetry of the 2008 record graph itself | 10 classes of 60: a 10-vertex base over a specific group of order 60 | try my climber in that family |
| 13 | calibration in the record's family | 3 of 8 seeds rebuild a 600-vertex record-size graph from scratch (14 s) | relatives of that group, above 600 |
| 14 | 26 relatives of that group at 612 to 640 vertices | one of them is 2 short at 624 vertices after 300 s | put 8 seeds on it |
| 15 | 8 seeds, 9 CPU-minutes each | **3 of 8 find a 624-vertex graph of degree 3, diameter 9. Published record: 600 (2008)** | verify three ways, rebuild from a standalone script, write it up |

Dead ends worth showing, because the score killed them quickly: a tie-breaker term in the score
(worse), loosening the symmetry of a stuck state (no change), a "rewire then re-tune two labels"
step (only ever accepted no-op rewirings), dihedral groups (much worse).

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

Milestone 1 result (2026-11-17 08:12): all nine reproduce the published numbers in both checkers.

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

## First hill-climber: diameter 2 as a covering problem (`search/cover2.c`)

Idea: describe the whole graph by a few small sets of elements of a group. Then "diameter 2" turns
into "these sets cover every group element by quotients", the score is the number of elements not
covered, and changing one element of one set only touches a few dozen counters. About a million
moves per second.

Calibration (all confirmed by `verify`): it rediscovers known optimal graphs in seconds.

| what it found | degree | order | time | known as |
|---|---|---|---|---|
| perfect difference set in Z_57 | 8 | 57 | 0.3 s | polarity graph of the plane of order 7 |
| perfect difference set in Z_91 | 10 | 91 | 3 s | record for degree 10 since 1984 |
| difference cover in Z_95 (and none in Z_96) | 11 | 95 | 2 s | matches the known limit for 11 marks |
| perfect difference set in Z_133 | 12 | 133 | 33 s | record for degree 12 |
| two-class lift over Z_3^4 | 13 | 162 | instant | McKay-Miller-Siran graph, record since 1998 |

It did NOT find the two it would need to be useful: the 183-vertex degree-14 record, or the
216-vertex degree-16 record (best score 4, not 0, in 50 s).

Sweep E1 (`jobs/E1_cyclic_covers.txt`, 40 jobs, 45 s each): one-class polarity graphs for degree 15
on 184 to 199 vertices and degree 16 on 200 to 223. Result: nothing. Best scores 8 to 19. The records
(190 and 216) are out of reach for this family.

What I learned, and it matters for the video: **annealing finds graphs that have slack and misses
needles.** The degree-2 records at degrees 12 to 16 are needles: nearly every pair of vertices has
exactly one common neighbour, so almost every move breaks something. I also worked out by hand why
the known degree-16 record cannot be stretched within its own family (the next sizes would need a
function from Z_11 with all differences onto a group of order 9 or 10; a counting estimate says
essentially none exist), and why deleting vertices from the degree-17 polarity graph cannot work
(every path of length 2 there is unique). So diameter 2 is the wrong hill.

## Second hill-climber: cyclic lifts (`search/lift.c`)

The clue was in the record keeper's notes. This month's new record for degree 3, diameter 7
(208 vertices, Mizuno) is a *cyclic lift with many base vertices*: 13 base vertices, each copied 16
times around a cycle. Earlier sweeps by others used at most 5 base vertices. The neighbouring cubic
records are old: diameter 8 from 2018, diameter 9 from 2008, diameter 10 from 2006.

Why this family is good to climb in:

- A graph is a short list: which half-edges are paired, and one shift per pair.
- Rotation is always a symmetry, so we only search from b vertices, not b*g.
- The set of cycle positions reached inside one base vertex is one 64-bit word, and following an
  edge is one bit rotation. One full evaluation is a few thousand machine instructions.
  Measured: about 1.5 million evaluations per second on one core at 208 vertices.
- An evaluation can stop early: draw the acceptance threshold first, then quit as soon as the
  partial score exceeds it. The sources are kept sorted worst-first so that happens soon.

Calibration (2026-11-17 08:28): from a random start, seed 1, one core, **30 seconds**: a cubic graph
with 208 vertices and diameter 7. Both checkers pass it. That ties the current record, so the
method is at the frontier for this kind of cell.

One wrong turn worth keeping: my first sanity test asked for the Petersen graph as 5 base vertices
with a cycle of 2 and the search "failed". The search was right. The Petersen graph has no symmetry
of order 2 without fixed points, so it is not a lift of that shape. As 2 base vertices with a cycle
of 5 it appears instantly.

## Climbing log, 2026-11-17 (every job is a line in `logs/sweep_lift.tsv`)

**L1, 08:30. Degree 3, diameter 7, 210 to 224 vertices (record 208).** 38 shapes, 150 s each.
Nothing. Closest: 8 pairs short at 210 vertices. Shapes with a tiny cycle and a huge base were
hopeless (scores above 100). Verdict: 208 is about where this climber tops out at diameter 7, so a
cell someone optimised this month is not the place to win.

**Tie-breaker experiment, 08:36.** Added a second term to the score (pairs at distance exactly k) so
the climb would have a slope on plateaus. On the 208 test it was clearly worse (15 to 20 pairs short
against 7 without it, same budget). Left in the code, off by default.

**L3a, 08:39. Degree 3, diameter 9, 600 to 640 vertices (record 600, Exoo, 2008).** 18 shapes, 200 s.
Nothing, but a clear pattern in how close each shape got:

| base x cycle | vertices | pairs short |
|---|---|---|
| 11 x 56 | 616 | 20 |
| 13 x 48 | 624 | 20 |
| 15 x 40 | 600 | 22 |
| 10 x 64 | 640 | 35 |
| 20 x 30 | 600 | 42 |
| 25 x 24 | 600 | 61 |
| 30 x 20 | 600 | 84 |
| 38 x 16 | 608 | 172 |

A longer cycle with fewer base vertices is much easier to climb. And the score does not blow up
going from 600 to 624 vertices, which suggests the 2008 record is not near the true limit.

**Three upgrades, 08:41 to 08:54.**
1. Compound moves: a quarter of the time a move changes two things at once. Single moves get
   exhausted quickly at this speed (the whole one-move neighbourhood is tried many times a second),
   so the climber needs a bigger step size to leave a local optimum.
2. Reheats: go back to the best state of the run and cool again, instead of starting from nothing.
3. A 128-bit build (`-DWIDE`) so cycles up to 128 fit in one word per base vertex.

**L3b, 08:54. Same cell, long cycles, upgraded climber.** 16 shapes, 240 s.

| base x cycle | vertices | pairs short |
|---|---|---|
| 11 x 56 | 616 | 10 |
| 8 x 75 | 600 | 10 |
| 10 x 61 | 610 | 12 |
| 12 x 51 | 612 | 12 |
| 6 x 100 | 600 | 56 |
| 5 x 120 | 600 | 178 |
| 5 x 128 | 640 | 242 |

The sweet spot is 8 to 12 base vertices. With 5 or 6 the graph is too rigid. That fits the history:
an earlier exhaustive sweep by someone else used 5-vertex bases and found nothing here.

**Temperature tuning, 08:57 to 09:05.** Holding the temperature steady around 1.4 to 1.6 beats cooling
to near zero: best runs were 6 pairs short at 616 vertices after 150 s. (Score 6 means three pairs
of vertices, up to the rotation symmetry, are one step too far apart.)

**L3c, 09:05.** Eight shapes from 602 to 616 vertices, steady temperature 1.5, ten CPU-minutes each.
Result: nothing, and no better than the 150 s runs. Two extra runs with a heartbeat showed why.

**The freeze, 09:07 to 09:16.** I logged the score every 20 s in two long runs at steady temperature.
One read `10, 10, 10, ...` for eight minutes straight. The climber was not wandering near the top;
it had fallen into one deep local optimum in the first 20 seconds and every single move out of it
cost far more than the temperature would ever pay. So a long run is one descent plus a long wait.
This is the most useful picture for the video: *the score over time is a cliff and then a flat line*.

**Kicks, 09:16.** New loop: descend, then go back to the best state, make one or two random changes
whatever they cost, and descend again. Keep the result if it is no worse. With kicks, three
different seeds on 11 x 56 all reached 6 pairs short in 200 s, and at 240 s three of eight seeds
reached 4. Scores are almost always even: each far pair is counted from both ends.

**What a near miss looks like** (`search/inspect_state.py`, seed 53): 616 vertices, every vertex of
degree 3, 189,420 pairs of vertices, and all but 112 of them (two orbits of 56 under the rotation)
are within 9 steps. Those 112 are at distance exactly 10. From any vertex the counts at distance
0..9 are 1, 3, 6, 12, 24, 48, 91, 159, 199, 73, so the graph is a perfect tree out to distance 5.

**Loosening the symmetry, 09:25 (a good idea that did not work).** A graph with rotation symmetry 56
also has rotation symmetry 28, so the same graph can be rewritten with twice as many base vertices
and half the cycle (`search/unfold.py`), which gives the climber twice as many knobs, each half as
blunt. Sanity check passed (the 208 graph unfolds to a state with score 0 that verifies). But five
stuck states, unfolded and climbed for 300 s each, did not improve at all. The local optima are
deep in the looser space too.

**Basin hopping, 09:32.** Kicks only ever accepted an equal or better optimum, so the climb could
not walk between neighbouring optima. Now a slightly worse optimum is accepted with probability
exp(-rise/Tb). Check: finds and verifies the 208 graph in a single run (53 s, seed 3).

**L3d, 09:33.** Eight runs of 15 CPU-minutes with basin hopping: six on 11 x 56 (616 vertices), one
on 14 x 43 (602), one on 10 x 61 (610).
Result (L3d): four of the six 616-vertex runs ended **one orbit-pair short** (score 2). Progress
across the morning on the same shape: 20, 10, 6, 4, 2.

**The compound step, 09:34 (did not help).** Idea: a plain rewiring is judged with shifts tuned for
the old wiring, so judge it only after trying every pair of shift values on the two new links
(3,136 candidates). About 330 such steps a second. Result: the only ones ever accepted were the
ones that change nothing (swapping two half-edges of the same base vertex). No real rewiring is
acceptable even with its two shifts re-tuned.

**Who are the near misses? 10:08.** `search/base_info.py` looks only at the wiring (the base graph)
of a saved state. All eleven near-miss states for 11 x 56, from eleven different seeds, have one of
just two wirings: simple graphs on 11 vertices, no triangles, two 4-cycles, and five or six
5-cycles. So the climber was not failing to find good wirings. It finds the same two every time.
That turns a huge search into a small exact question: *for this wiring, is there any choice of
shifts that works?*

**Exact answer, 10:09 to 10:13 (`search/exhaust.c`).** For one wiring most shifts are redundant
(relabelling positions inside a base vertex changes shifts but not the graph). Fix a spanning tree,
make its shifts zero, and 6 free shifts remain, each in 0..55. Multiplying everything by a unit
mod 56 gives the same graph, so the first only needs the 8 divisors of 56. That is
8 x 56^5 = 4,405,854,208 assignments. All of them tried, 8 processes, 3 min 54 s:

> **No assignment has diameter 9. The best possible for this wiring is one orbit-pair short**,
> which is exactly where the climber had stopped.

For the video this is the honest shape of a hill-climb: we now *know* where the summit of this hill
is, and it is 112 vertex pairs (out of 189,420) below the line. The climber did its job. The hill
was the wrong height. (Deeper partial scans on other near misses agree: all ways of changing any
4 of the 6 shifts, 147 million candidates each, no improvement.)

Also tried: the same family over dihedral groups (`-DDIH`, rotations and reflections, which do not
commute). Implementation checked against the verifier on two cases. First run at 616 vertices was
much worse than cyclic (31 pairs short after 240 s), so it is parked.

**L5, 10:14. Broad sweep.** Instead of pushing one cell, run the improved climber on every small
cell of the table: 37 cells, up to 4 shapes each just above the current record (6 to 16 base
vertices), 150 s per shape, 147 jobs. Anything it finds is checked by the verifier on the spot.

## Late morning: learn from the incumbent

**L5, 10:14 to 10:37 (stopped two thirds through).** Cyclic lifts on every small cell: nothing past a
record. Closest: one pair short on 42 vertices for degree 4, diameter 3 (record 41, from 1992).
Cubic diameter 10 and the degree 4 to 6 cells were far off (dozens to hundreds short).

**Theory break.** Why would cyclic lifts stall? On a cycle, shifts commute. Two walks that use the
same edges in a different order must end at the same vertex, so many of the 1,534 possible walks of
length 9 from a vertex are wasted on places already reached. Groups whose elements do not commute
do not force that waste.

**General groups, 10:15 to 10:40.** New build (`-DGEN`): the positions inside a base vertex are the
elements of any small group, and following an edge is a table lookup per byte instead of one
rotation (about 3 times slower, still a few hundred thousand evaluations a second). Checked against
the verifier on a Frobenius group of order 21, a dicyclic group times Z2, a dihedral group, and
later an odd shape with unused half-edges. `exhaust.c` was rewritten to handle any group too.

**G1 and G2, 10:38 to 11:15.** 55 (base size, group) pairs at 602 to 640 vertices, then longer
runs on the best five. Best: 4 short at 624 vertices (8 base vertices, the Frobenius group of
order 78), most others 7 to 14 short. Longer runs did not go lower, and the exact search on the
4-short wiring proved it cannot do better than 4. Allowing unused half-edges to reach 605 vertices
with an order-55 group: 114 short, dead.

**Asking the record holder, 11:11.** Instead of guessing more families I downloaded the 2008 record
graph and measured its symmetry with two small scripts (`symmetry_probe.py`, `find_group.py`):

- It verifies: 600 vertices, degree 3, diameter 9.
- It has exactly 10 classes of 60 vertices, and 60 symmetries that move every vertex.
- Their orders (1, 2, 3, 4, 5, 6, 10, 12, 15, 30 occurring 1, 1, 2, 10, 4, 2, 4, 20, 8, 8 times)
  identify the group: a cyclic group of order 3 times the dicyclic group of order 20.

So the record is a lift with **10 base vertices over that group of order 60**: exactly my
construction, with a group I had not tried.

**Calibration in the record's own family, 11:13.** Eight seeds, 300 s each: three found a
600-vertex graph of diameter 9 from scratch (14 s, 86 s, 252 s; all pass the verifier), the other
five ended 1 or 2 short. Twenty minutes earlier my best families were 4 to 14 short at similar
sizes. Lesson for the video: **when the climb stalls, look at what the current champion is made
of.** One measurement of the incumbent was worth more than the previous hour of sweeps.

**G3, 11:19.** 26 relatives of that group (dicyclic and near-dicyclic groups of order 44 to 68 with
9 to 14 base vertices, 612 to 640 vertices), plus other groups of order 60 at exactly 600 to learn
whether it is the group or the size that makes 600 easy.
Result (G3, 11:19 to 11:40):

| base x group | vertices | result |
|---|---|---|
| 10 x Dic15 (order 60) | 600 | **found**, verified (a second group that ties the record) |
| 10 x (Z5 x Dic3), (F20 x Z3), Z60, D30 | 600 | 4, 7, 3, 30 short: the group matters even at the same size |
| 11 x eight groups of order 56 | 616 | 6 to 39 short |
| 13 x (Z3 extended by Z16, order 48) | 624 | **2 short** in 300 s |
| 12 x Dic13, 13 x Dic12 | 624 | 10, 12 short |
| 9 x Dic17, 9 x F68 | 612 | 36, 19 short |

Exact negative, 11:26 to 11:33: the wiring shared by the 600-vertex solutions, relabelled on a cycle
of 61 (610 vertices): all 1,689,192,602 assignments tried, best possible is 6 short.

**Top-up scanner, 11:27 (`search/topup.c`).** With 600-vertex graphs now available on demand, try to
add vertices to them directly. In a graph where every vertex is full, the only way in is to split
an edge; the new vertex has one free link, so split two edges and join the two new vertices. All
404,550 pairs of edges checked exactly, in seconds, on three different 600-vertex graphs. In each,
exactly one orbit of 60 pairs keeps both new vertices within 9 of everything, but the best of
those leaves 48 older pairs one step too far. No 602 this way.

**G4, 11:40.** Eight seeds on the 624-vertex lead, 9 CPU-minutes each. Then G5: every family I can
build with 602 to 612 vertices (54 of them).

Result (G4): **found.** Seed 42 after 324 CPU-seconds, then seeds 43 and 48. The other five seeds
ended one orbit short, so even in the right family a single climb succeeds less than half the time.

## 2026-11-17, 11:46: a graph with 624 vertices, degree 3, diameter 9

The published record for this cell is 600 (G. Exoo, 2008). The live table still said 600 when I
re-read it at 11:46 PST. Everything about the new graph is in `results/d3_k9_n624/README.md`.

What "found" means here, in order:

1. The search reported score 0 and wrote an edge list.
2. `verify/verify` (C, plain breadth-first search from every vertex): 624 vertices, 936 edges,
   every degree 3, diameter 9. PASS.
3. `verify/verify.py` (separate Python implementation): the same numbers.
4. `verify/verify_matrix.py` (written after the find, a different method with no search queue): the
   same numbers. It also confirms the 2008 record graph, so it is not a checker that says yes to
   everything.
5. `results/d3_k9_n624/construct.py` rebuilds the graph from a 20-line description (a group law and
   20 links) using none of the search code. Its output has the same 936 edges as the search's file
   and passes all three checkers.
6. Two more seeds produced two more 624-vertex graphs in the same family.

It is still a *claim* until the record keeper checks it. Nothing has been sent to anyone.

The chain that led here, for the video. None of these steps was planned at the start; each came
from what the previous measurement said:

- The yardstick first (verifier, nine baselines).
- A fast inner loop (one machine word per base vertex), calibrated on a record it could tie.
- A number for "how close" that kept improving as the method changed: 20, 10, 6, 4, 2.
- An exact search that turned "stuck at 2" into "proved: this hill stops at 2".
- A measurement of the champion (the 2008 graph has 10 classes of 60, a specific group), which
  redirected the search to a family nobody had asked the climber to try.
- A calibration in that family (rebuild 600 from scratch in 14 s) before trusting it.
- Then the same climber, one size up: 13 base vertices over a relative of the champion's group.

**I1, 11:49.** The same family (cyclic 2-groups inverting an odd cyclic group, and quaternion
groups) on the other cubic cells: diameters 6, 7, 8 and 10. 82 shapes, 240 s each.
Result (I1, stopped after diameters 8, 7 and 6): nothing. Closest were 8 short at 364 vertices
(diameter 8, record 360) and 8 short at 220 vertices (diameter 7, record 208). The diameter-10
shapes (1,260 vertices and up) were dropped: a 240 s slot is far too short for them.

Facts about the 624-vertex graph worked out afterwards: its automorphism group has order exactly 48
(`search/find_group.py`), acting with 13 classes of 48 vertices; girth 10; all three solutions found
share one base wiring.

**N1a, 12:14.** Is there anything above 624 at diameter 9? 55 shapes with 626 to 680 vertices from
the same family of groups, 200 s each.

Housekeeping for anyone re-running this: `search/summary.sh` lists every verified graph and the
state of each sweep; `search/stop_all.sh` stops all searches (found results are already on disk).
Result (N1a, first 16 shapes, then stopped to chase a lead): one stood out. 9 base vertices over Z9
extended by Z8 (order 72), 648 vertices: 4 short after 200 s.

**G6, 12:21.** Eight seeds on that 648-vertex shape, 10 CPU-minutes each. Result: all eight ended at
exactly 4 short. Compare the 624 shape (3 of 8 found, the rest 2 short). Eight identical near
misses is what a hill whose summit sits just below the line looks like, as with 616 this morning.
So 624 stands.

**What the champions are made of, 12:15.** Same measurement as for the diameter-9 record, on 13 more
record graphs (`data/fetch_more.sh`, `search/symmetry_probe.py`):

| cell | record | symmetry classes | reads as |
|---|---|---|---|
| (3,7) | 208 | 13 of size 16 | 13 base vertices over a cycle of 16 |
| (3,8) | 360 | 72, 72, 216 | 5 base vertices over a group of order 72 |
| (3,9) | 600 | 10 of size 60 | 10 base vertices over a group of order 60 |
| (3,10) | 1250 | (a known cover of the Petersen graph) | 10 base vertices over a group of order 125 |
| (4,7) | 1344 | 672, 672 | 2 base vertices over a group of order 672 |
| (5,3) | 72 | one class | vertex-transitive |
| (5,5) | 660 | six of 30, eight of 60 | a group of order 60, some vertices fixed by a symmetry |
| (8,4) | 1100 | one class | vertex-transitive |
| (3,6), (4,3) | 132, 41 | dozens of tiny classes | almost no symmetry: found by unstructured search |

**T1, 12:33.** Diameter 10, degree 3 (record 1250, from 2006): 16 shapes with 1,260 to 1,352 vertices
from the family that worked at diameter 9, 15 CPU-minutes each.

Exact confirmation for 648 (12:22 to 12:36): all 644,972,544 labelings of the best 648-vertex wiring
tried. Best possible: 4 short. And the 624-vertex graphs cannot be grown by splitting edges: all
936 single splits and all 437,580 pairs of splits fail, on all three graphs.

Result (T1, first 8 shapes, then stopped): the diameter-9 family does not carry over. 148 to 381
short at 1,260 to 1,320 vertices after 15 CPU-minutes each.

**Calibration at diameter 10, 12:44.** Same move as at diameter 9: try the champion's own family
first. The 1,250-vertex record is the Petersen graph (10 vertices) lifted over Z5 x Z5 x Z5. Two
seeds, each **rebuilt a 1,250-vertex graph of diameter 10 from scratch, in 160 s and 193 s**; both
pass the verifier, and both chose the Petersen graph as their wiring without being told to. So at
diameter 10 the right relatives are groups with several independent directions, not the
diameter-9 family.

**T2, 12:49.** 24 shapes at 1,260 to 1,320 vertices: 10 to 18 base vertices over products of cyclic
groups (orders 81 to 128), 10 CPU-minutes each.

Result (T2, first 8 shapes): the Petersen graph over groups of order 126 to 128 is 155 to 493 short
at 1,260 to 1,280 vertices, where order 125 succeeds in three minutes. The 2006 record is a sharp
peak: its group fits perfectly and its neighbours do not come close. No second record today.

## Where things stand at 13:00

- **One result:** 624 vertices for degree 3, diameter 9 (`results/d3_k9_n624/`). Not yet submitted.
- **Tied from scratch, as calibration:** 208 (diameter 7), 600 (diameter 9, two different groups),
  1,250 (diameter 10), plus the older optimal graphs of degree 7 to 13 at diameter 2.
- **Proved out of reach for a specific wiring by exhaustive search:** 616 on a cycle of 56, 610 on a
  cycle of 61, 624 over the order-78 group, 648 over the order-72 group.
- **Still running unattended:** the rest of T2, then `jobs/N1_all.txt` (244 shapes on higher-degree
  cells and a few more above 624), 6 processes at low priority, about two and a half hours.
  `search/summary.sh` shows progress and any verified finds; `search/stop_all.sh` stops everything.

## Afternoon: the explainer, a new direction, and a second near miss

**13:45.** Morgan asked for a thorough explainer "for a model to read and then to teach me with", and
proposed the next direction herself: instead of squeezing this one cell, "identify other best in
class or theoretical limit results to grind out and create a number of results to show that the
general approach works". The explainer is a Claude Doc (fourteen sections: the problem, the
yardstick, lifts, groups, the search, the exact tool, the outer loop, the graph in full, an honest
assessment, a lesson plan with exercises, glossary, file map). Two research helpers were sent to
survey other live record tables (neighbouring graph tables; covering designs, codes, sorting
networks and others) for current values, keepers and how records are credited.

**14:09, from the unattended sweep N1.** Degree 7, diameter 3, where the table says 176
(Yugeswardeenoo, 2026): **3 base vertices over a group of order 60 = 180 vertices is 2 short**, in
two different groups (`meta:15,4,14`, the dicyclic group of order 60, and `meta:15,4,4`, the very
group behind the 2008 (3,9) record), after 200 s each. A third group of order 60 is 4 short. This is
the same picture as row 14 of the outer-loop table, so the same response:

- Exact neighbourhood search on the saved states (`exhaustg -m 2`, `-m 3`: every way of changing any
  2 or 3 of the 8 free labels): nothing better than 2. `-m 4` (907 million candidates each) running.
- **R1, 14:11.** 42 jobs: 8 seeds on each of the two 2-short groups, and 2 seeds on each of the
  other 13 groups of order 60 (all of them: cyclic, abelian, A5, Z5 x A4, the dihedral kinds, the
  seven semidirect products Z15 x| Z4), 240 s each, 4 at a time beside N1.
- Measured the 176-vertex record graph itself: colour classes of 16, 32 and 128 vertices, so it is
  not in the family we are searching (ours would be 3 classes of 60). The simple group finder
  cannot finish on it.

Other N1 near misses so far (all 200 s, one seed): (6,3) 16 short at 128 (table 126); (8,3) 16
short at 256 (table 253); (6,4) 20 short at 448 (table 441); (5,4) 22 short at 256 (table 252).

**14:27. The unattended sweep N1 died at job 112 of 244** with `KeyError: 'aff'`: the job runner did
not know the order of the `aff:` groups, so the first such job killed the whole sweep. (Fixed in the
runner at 14:11 for other reasons; the running copy still had the old code.) Lesson for the video:
a 2.5-hour unattended run needs a dry pass over its own job list first.

**R1, 14:11 to 14:55: every seed stops at exactly 2.** All 8 seeds in each of the two groups ended
2 short at 180 vertices, always with the same wiring (4, 3 and 3 links between the three base
vertices, one semi-edge) and always missing one element and its inverse inside one class. The other
groups of order 60: 4 to 6 short. This is the 616 story again, so the same move: stop sampling and
ask whether an answer exists.

**A sharper exact tool, `search/tri3.c` (14:40).** `exhaust.c` cannot settle this (60^8 labelings).
But with only 3 base vertices and diameter 3 there is structure to use:

- the labels on the links between two base vertices form a *set* (order does not matter), and
  renaming inside classes 1 and 2 puts the identity into the sets A (links 0-1) and B (links 0-2);
- what remains is A -> f(A a^-1) for a in A and f an automorphism of the group, so A needs only one
  representative per orbit (216 instead of 32,509 for the dicyclic group);
- from (0, identity), any walk of at most 3 steps that returns to class 0 through a 1-2 link is
  a c b^-1 or its inverse. So for fixed A and B each candidate label c covers a known set of
  elements, and "class 0 is covered" is a set-cover test in a few 64-bit ORs. Only survivors get
  the full breadth-first check.

Checked before use: with and without the symmetry reduction it gives the same yes/no on 12 small
cases (solution counts in the expected ratio); and for degree 5 it finds, in a hundredth of a
second, a **72-vertex graph of diameter 3 over the dicyclic group of order 24**, which the
independent checker confirms. 72 is the 2001 record for (5,3), so the exact tool ties a 25-year-old
record from scratch.

**Exact negatives for (7,3) at 180 = 3 x 60** (loop-free wirings; both possible ones):

| group of order 60 | (A,B) pairs tried | passed the filter | best | diameter 3 |
|---|---|---|---|---|
| `meta:15,4,14` (dicyclic) | 369,576 + 54,752 | 39.1 million | 2 short | none |
| `meta:15,4,4` (the 2008 record's group) | 508,167 + 66,729 | 41.9 million | 2 short | none |
| `meta:15,4,11` | 634,781 + 73,573 | 54.6 million | 4 short | none |
| `cyc:5*alt:4` (one-semi-edge wiring only) | 263,494 | 71.3 million | 11 short | none |

About 95 seconds each. In all four the annealer had already found the true optimum. So 180 is
closed for these families, and the day's count of exact negatives is eight.

Also exact, same tool: (5,3) at 78 = 3 x 26: none. (4,3) at 42 to 51 = 3 x (14..17), all 13 groups:
none.

**S1 (small bases over every catalogued group, 45 s each) so far:** nearest misses (8,3) 8 short at
255 = 3 x Z85 (table 253, an old entry), (6,3) 9 short at 128. **R2** (14:50) gives those and the
degree-3 near misses (6 short at 216 for diameter 7, 8 short at 364 for diameter 8) longer runs.

## 15:10. A sister table: bipartite graphs

The second research helper came back with a table next door: the largest known **bipartite** graphs
of given degree and diameter (Combinatorics Wiki, "The Degree Diameter Problem for Bipartite Graphs";
table "as of January 2012", last edited 2021). Its degree-3 row: 168, 256, 506, 800 for diameters 7
to 10, with proved upper limits 248, 504, 1016, 2040. Every entry that is not proved optimal is
older than 2010; 256 and 800 come from an algebraic construction (Delorme, Gomez, Quisquater), 168
and 506 are Cayley graphs.

**A free check first:** is the 624-vertex graph bipartite? If it were, it would already beat 506.
`search/is_bipartite.py` says no (all three 624-vertex graphs contain odd cycles).

**The change to the search: ten lines.** `lift -A`: base vertices alternate sides (even numbers on
one side, odd on the other), link ends are only ever paired across the two sides, no semi-edges.
A lift of a bipartite base graph is bipartite, so every candidate is bipartite by construction.

**Calibration (15:14), all from random starts, cyclic groups, each within 40 s:**

| cell | known best | rebuilt as | checker |
|---|---|---|---|
| (3,3) | 14, optimal (Heawood graph) | 2 x Z7 | 14 vertices, diameter 3, bipartite |
| (3,4) | 30, optimal (Tutte-Coxeter graph) | 6 x Z5 | 30, diameter 4, bipartite |
| (3,5) | 56, optimal | 8 x Z7 | 56, diameter 5, bipartite |
| (3,6) | 126, optimal (Tutte 12-cage) | 18 x Z7 | 126, diameter 6, bipartite |
| (3,7) | 168, the table's record | 8 x Z21 | 168, diameter 7, bipartite |

So in this family the search reaches the known optimum at every diameter where the optimum is known.

**B1, 15:15: bipartite, degree 3, diameter 8, above 256.** The first job above the table value
succeeded at once:

- **258 vertices = 6 x Z43, found after 2,615 candidates (0.0 s).** Verified by all three checkers
  (258 vertices, degree 3 everywhere, diameter 8) and by the bipartite test (129 + 129). Its base
  graph is K(3,3) and the whole construction is nine numbers:
  `0 3 2 / 0 1 38 / 0 5 15 / 1 2 31 / 1 4 33 / 2 3 9 / 2 5 6 / 3 4 14 / 4 5 1` (rule i j s: join
  (i, x) to (j, x + s mod 43)).
- 260 = 10 x Z26 and 264 = 12 x Z22: found as well.

A record found in a few thousand candidates means the table value was far below what this family
can do, so the real question is where the frontier is. **F1** (cyclic groups, one seed, 90 s) says:
2 short at 266 (14 x Z19) and at 280 (8 x Z35), 4 short at 270 and 288, 6 short at 276, 18 or more
from 300 up. **F3** (15:29) puts 8 seeds and non-commuting groups on 266 to 288.

Diameter 7 (table 168): 10 to 12 short at 170 to 176 after 60 s; the table value may be the
frontier there. Diameter 9 (table 506): 8 short at 510 = 10 x Z51 so far. Diameter 10: running.

**Caution before calling any of this a record:** the wiki table is fourteen years old. A third
helper is checking the literature since 2008 for larger bipartite graphs in these cells.

## 16:00. The check against the world, and Morgan's call

**The bipartite graphs are not records.** The third helper read the literature since 2008 and found
that the wiki table is stale in most open cells. A public project (Doga Ozden with Claude Code,
github.com/dogaozden/degree-diameter, created 10 October 2026, with a live tracker) holds larger
bipartite graphs, and the helper rebuilt ten of them from its data and checked them: valid.

| cell | wiki (2012) | best public (Oct-Nov 2026) | here today | verdict |
|---|---|---|---|---|
| (3,7) | 168 | 168 | 168 rebuilt | tie; nobody has beaten it |
| (3,8) | 256 | 288 | 264 | short |
| (3,9) | 506 | 506 | nothing above 506 (8 short at 510) | stands |
| (3,10) | 800 | 810 | 810 | tie, and in the same group (C3 x He3), found independently |
| (4,5) | 160 | 162 | 162 | tie |
| (5,5) | 336 | 384 | 352 | short |

What this is worth: the bipartite mode works (it reaches every known optimum for diameters 3 to 6
and rediscovered two of the October graphs from scratch within minutes), but it produced nothing
new. **"Above the table" was not "above the world".** The caution written at 15:29, before the
literature check came back, is the reason nothing was overclaimed. For the video this is the most
useful ten minutes of the afternoon: the score (the checker) said PASS, the table said record, and
both were true and still not enough.

Where the ladders stopped (`search/ladder.py`, a mechanical version of the outer loop: try every shape
in the next window of sizes, move up on success, stop when a whole window fails): (4,5) at 162
(6 short at 164, 4 short at 168); (5,5) at 352 (nothing in
353 to 361); (3,10) at 810 (2 short at 816, 4 short at 812 and 820). Calibration in the family the
tracker describes for its 288 (4 classes over Z3^2 x| Z8, bipartite base): 27 short on three seeds,
so its graph is not in the family `-A` searches (its two sides probably come from the group, not
from the base graph). Not pursued.

**Other exploration that afternoon, all with honest zeros:**

- *Linear codes* (`../linear-codes/`): the quasi-twisted search ties the table in most cells it
  reaches and never beats it for GF(7) k = 6, 7, 8 and GF(8) k = 7 (about 100 ties, about 390
  one-to-three below, no record). The table already sits at this family's ceiling there.
- *Vertex-symmetric digraphs* (`search/cayley_dig.c`): every 2-generator Cayley digraph on every
  split metacyclic group of order 172 to 1100, exhaustively: 15,463 groups, 3.04 billion pairs of
  generators. Best orders: none at diameter 8 (table 171), 253 at diameter 9 (table 336), 410 at
  diameter 10 (table 504), 737 at diameter 11 (ties the table's entry, in the same group
  Z67 x| Z11). On small orders it reproduces the table's 6, 10, 20, 27 and 171. So this family
  explains several table entries and cannot beat any of them in that range.
- *Near misses in the main table* (R2): (8,3) at 255: 6 to 12 short on four seeds; (3,7) at 216:
  6 short; nothing converted.

**16:00, Morgan:** "If it's looking sketch, we can save our current progress and then double down on
verifying that 624 is a novel result." It was, so: every exploratory search was stopped at 16:02,
everything is committed, and the rest of the afternoon goes to the one result that is real.

## 16:05. Doubling down on the 624-vertex graph

**An outside check** (`verify/outside_check.py`, run with NetworkX 3.2.1 and igraph 1.0.0 in a local
environment; neither library is ours). From the files alone:

| | 624-vertex graph | control: the published 600-vertex record |
|---|---|---|
| vertices, edges | 624, 936 | 600, 900 |
| degrees | all 3 | all 3 |
| diameter (NetworkX / igraph) | 9 / 9 | 9 / 9 |
| radius | 9 | 9 |
| girth | 10 | 11 |
| mean distance | 6.985924 | 6.932888 |
| bipartite | no | no |
| automorphisms (BLISS) | 48 | 60 |

The control matters: the outside libraries agree with the table about the old record, and with our
own programs about both graphs (48 symmetries had only been measured by our own `find_group.py`).
The graph rebuilt by `construct.py` has the identical edge set.

**New fact: the three graphs are one graph.** The graphs found by seeds 42, 43 and 48 are
isomorphic to each other (igraph). Three independent runs from different random starts ended at the
same graph, in different disguises. So it is fair to call it *the* 624-vertex graph of this family,
and the write-up should say "found three times", not "three graphs".

**Novelty.** A fourth helper has been asked to try to refute the claim that 600 is the largest
known: the keeper's table and contributor list again, Wikipedia's current revision, every public
output of this year's contributors, Exoo's and Conder's own pages, arXiv, Zenodo, GitHub, the
censuses of symmetric cubic graphs, and the proved upper bounds. Result to be recorded below.

**16:30. The full bipartite picture, for whoever comes back to it.** The helper compiled every cell
(degrees 3 to 16, diameters 3 to 10) into `data/bipartite_best_known_2026-11-17.tsv`: the wiki value,
the best value public anywhere, its source and date, and the construction where given. Of the 83
open cells, the ones where nothing public beats the old wiki value are (3,7) 168, (3,9) 506,
(4,8) 2,184 and (4,9) 4,970 (plus four degree-10-to-16 cells at diameter 8 whose wiki values are
disputed). Those four are the bipartite cells that resisted this year's searches, the same kind of
cell as (3,9) in the main table was, and so the right targets if this is picked up again.

The helper also reports, as a by-product and not re-verified here: taking the bipartite double cover
of five graphs published in the *general* table gives bipartite graphs larger than anything listed
for (16,3), (12,5), (13,5), (14,5) and (15,5). If that holds it is an observation about other
people's graphs, not a search result of ours.

**16:45. Novelty: not refuted.** The helper read the keeper's table at 16:40 (byte-identical to the
11:46 copy; that day's only change was (9,4): 1773 to 1775), its diameter-9 description page
("Exoo_600 ... Voltage graph"), Wikipedia's 13 November revision (600), three public lists of open
targets (600; one gives a proved upper limit of 1,528), the repositories and deposits of this year's
contributors (no degree 3, diameter 9 graph; cubic work stops at diameters 7 and 8), Exoo's own page
and file, the complete lists of symmetric cubic graphs (largest of diameter at most 9: 546), the cubic
cage records (620 and 702 vertices have diameter 10), and arXiv, Zenodo, GitHub and the web for
anything from 601 up. Nothing. The full table of sources is in `results/d3_k9_n624/README.md`.

Two things from that search to act on:

- **It is a race.** The cell is a named target: one public repository sets agents the task
  "(3,9): construct at least 601 vertices", and several benchmarks list it as open. Submitting is
  Morgan's step, and sooner is safer.
- The best proved upper limit is reported as 1,528, not the Moore bound 1,534 (two theorems exclude
  small defects). Corrected in the teaching guide; not checked at the source.

## Where things stand at 17:00

- **One result, now checked as far as it can be from here:** 624 vertices, degree 3, diameter 9.
  Five independent programs agree on the graph; the three successful seeds found the same graph; a
  dedicated search could not find anything public above 600. Draft note, files and checksums are in
  `results/d3_k9_n624/`. Not submitted.
- **No second record.** Bipartite graphs tie or fall short of the public state of the art; codes tie
  their table; metacyclic Cayley digraphs do not beat theirs; the main table's other near misses did
  not convert, and three more were closed exactly.
- **Nothing is running.** Everything is committed.
- **Tools built today that will outlast the day:** `lift.c` (now with a bipartite mode), `exhaust.c`,
  `tri3.c` (exact answers for 3 classes at diameter 3), `ladder.py`, `cayley_dig.c`,
  `verify/outside_check.py`, and in `../linear-codes/` a code search with its own checker.
