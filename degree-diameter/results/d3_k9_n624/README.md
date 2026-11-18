# A graph with 624 vertices, maximum degree 3 and diameter 9

Found 2026-11-17 (11:46 PST) in this repository. The table of largest known graphs listed 600 for
degree 3, diameter 9 when we checked it that day at 11:46 PST (entry by G. Exoo, communicated 28 January
2008). The Moore bound for this cell is 1534.

**Status: verified here five ways (three checkers of our own, and two outside libraries), not yet
submitted to the record keeper.** Until Francesc Comellas (who maintains the table) has checked it,
treat it as a claim.

## The graph

- 624 vertices, 936 edges, every vertex has degree exactly 3, diameter 9, girth 10, mean distance 6.986.
- Its automorphism group has order exactly 48 (it is the group G below, moving every vertex), so there are
  13 classes of 48 vertices. Computed with `search/find_group.py`, and confirmed by igraph (BLISS).
- It is not bipartite and not vertex-transitive.
- Three search runs from different random seeds (42, 43, 48) each produced a 624-vertex graph. They are
  isomorphic: one graph, found three times.

## The construction (all of it)

Let G be the group of order 48 with elements (u, v), u in Z_16, v in Z_3, and product

    (u, v) * (u', v') = (u + u' mod 16,  v * 2^u' + v' mod 3)

(so G is Z_3 extended by Z_16, with Z_16 acting on Z_3 by inversion; in the notation of the table's
description pages it is a semidirect product of Z_16 and Z_3).

The vertices are the pairs (i, x) with i in {0, ..., 12} and x in G. For each row (i, j, s) below, join
(i, x) to (j, x * s) for every x in G:

    (0,10,(6,1))  (0,1,(4,2))   (0,5,(9,0))   (1,11,(10,1)) (1,9,(2,0))
    (2,3,(15,0))  (2,12,(6,0))  (2,8,(14,1))  (3,9,(11,2))  (3,12,(3,1))
    (4,7,(15,2))  (4,11,(15,1)) (4,7,(4,0))   (5,6,(3,0))   (5,8,(7,2))
    (6,10,(1,2))  (6,7,(6,1))   (8,11,(7,1))  (9,12,(11,2))
    (10,10,(8,0))

The last row joins (10, x) to (10, x * (8,0)); (8,0) is the only element of order 2 in G, so that row
is a perfect matching inside class 10. In the language of voltage graphs: a lift of a 13-vertex cubic
base graph (19 links and one semi-edge) with voltages in G.

`construct.py` builds the edge list from exactly this description and nothing else:

    python3 construct.py > graph_d3_k9_n624.edges

## Files

| file | what |
|---|---|
| `graph_d3_k9_n624.edges` | the graph, one edge per line, vertices numbered 48*i + 3*u + v |
| `graph_d3_k9_n624.adjacency.txt` | the same graph as 624 lines, line i listing the three neighbours of vertex i (numbered from 0): the layout of the 600-vertex file on the table's own pages |
| `construct.py` | standalone construction script (no dependencies) |
| `as_found_by_search.edges`, `.how` | the file the search wrote, with the exact command, seed and code commit |
| `search_state.txt` | the search's internal description of the same graph |
| `second_solution_seed43.edges`, `third_solution_seed48.edges` | the outputs of the two other successful seeds: the same graph with different vertex names (isomorphic, checked with igraph) |
| `outside_check.txt` | the output of `verify/outside_check.py` (NetworkX and igraph) on this graph and on the published 600-vertex record |

SHA-256 of the two graph files, so that a copy can be identified:

    c5ffad7a8b26fb57c0cf68230242976dea58df95b6165c24c2d357a6b1ecf4d2  graph_d3_k9_n624.edges
    a30b656f1d66f9d0f83021be125bb43ea1d0087b0031ba44c3b771ca0693f88e  graph_d3_k9_n624.adjacency.txt

## How to check it yourself

From `degree-diameter/` (two levels up from this file):

    cc -O2 -o verify/verify verify/verify.c
    ./verify/verify -f edges results/d3_k9_n624/graph_d3_k9_n624.edges -d 3 -k 9 -n 624
    python3 verify/verify.py edges results/d3_k9_n624/graph_d3_k9_n624.edges
    python3 verify/verify_matrix.py results/d3_k9_n624/graph_d3_k9_n624.edges

Three checkers, written separately (plain breadth-first search in C; sets and a queue in Python; no
search at all, just repeated "what can my neighbours reach" on big integers). All three report
624 vertices, maximum degree 3, diameter 9. The same three confirm the published 600-vertex graph, and
the first two reproduce nine other published records (`verify/check_baselines.sh`).

The file written by the search and the file written by `construct.py` contain the same 936 edges.

A check with libraries this project did not write (NetworkX and igraph):

    python3 -m venv ../.venv && ../.venv/bin/pip install networkx igraph      # once
    ../.venv/bin/python verify/outside_check.py

Both libraries report 624 vertices, 936 edges, every degree 3, connected, diameter 9; igraph adds girth
10, mean distance 6.985924 and exactly 48 automorphisms. The same script measures the published
600-vertex record as a control (600 vertices, degree 3, diameter 9, girth 11, 60 automorphisms).

## How it was found

`search/lift.c` (build with `-DGEN`), group `meta:3,16,2`, 13 base vertices, seed 42, 324 CPU-seconds
on a laptop, code at commit `edebf78`. The story of how we got to that family is in `../../NOTES.md`.
Eight seeds (41 to 48) were run for 9 CPU-minutes each: three (42, 43, 48) reached a 624-vertex graph,
and all three reached the same graph up to renaming; the other five ended one orbit of pairs short.

## Is it new? (checked 2026-11-17, 16:03 to 16:45 PST)

A separate search was asked to do one thing: refute the claim that 600 is the largest known graph of
maximum degree 3 and diameter 9. Verdict: **not refuted.**

| source | what it shows for degree 3, diameter 9 |
|---|---|
| Comellas's table (the record keeper), read at 11:46 and at 16:40 PST | 600, "Geoffrey Exoo ... January 28, 2008"; the two reads are byte-identical; the page did change that day, in another cell ((9,4): 1773 to 1775) |
| its description page for diameter 9 | "Exoo_600 ... Voltage graph"; no new degree 3 file in its directory |
| Wikipedia's table, revision of 13 November 2026 | 600 (it gives the year as 2010); the degree 3 row changed only at diameter 7 since 14 October |
| Combinatorics Wiki | 600 (general), 506 (bipartite), 506 (Cayley) |
| three public lists that track this cell as an open target (Quantavane, Leaps in Bounds, and one more) | 600; one records a proved upper limit of 1,528 |
| repositories and Zenodo deposits of the 2026 contributors (Bhakar, Mizuno, Yugeswardeenoo, Rajiv, Ozden) | no degree 3, diameter 9 graph; their cubic work stops at diameters 7 and 8; the bipartite project reports 506 "not broken yet" |
| Exoo's own page and his 600-vertex file | 600 vertices, cubic, diameter 9 |
| complete lists of symmetric cubic graphs | largest of diameter at most 9: vertex-transitive 546, Cayley 506, arc-transitive 364 |
| cubic record graphs from the cage tables | 620 and 702 vertices have diameter 10; none of diameter 9 or less above 272 |
| arXiv, Zenodo, GitHub and web searches, including the numbers 602 to 700 | nothing |

Consistent with the graph itself: it is not vertex-transitive (13 classes) and not bipartite, so it
could not have been in any of those complete lists.

Not checkable from outside: the keeper's inbox (his page says entries may take a few days),
unpublished work, the text inside some PDF deposits, anything behind a login.

**This is time-sensitive.** The cell is a named target elsewhere: one public repository (August 2026)
sets AI agents the task "(3,9): construct at least 601 vertices", and several benchmarks list it as
open. This year's entries in the same table came from several people within weeks of each other.

The best proved upper limit is reported as 1,528 (the Moore bound 1,534 less 6, from two theorems that
exclude small defects); taken from two trackers and not checked at the source. 624 is far below it.

## Draft note to the record keeper (for Morgan to edit and send; nothing has been sent)

> Subject: New (3,9) graph with 624 vertices
>
> Dear Professor Comellas,
>
> I would like to submit a graph for your table of largest known (degree, diameter) graphs:
> maximum degree 3, diameter 9, 624 vertices (the table currently lists 600).
>
> It is a lift of a 13-vertex cubic base graph (19 links and one semi-edge) over the group
> Z_3 x| Z_16 of order 48, with Z_16 acting on Z_3 by inversion. The graph is cubic, has 936 edges and
> girth 10, and its automorphism group is exactly that group of order 48, with 13 vertex classes of
> size 48.
>
> Attached: the graph as a neighbour list in the layout of the 600-vertex file on your pages (624
> lines, line i lists the neighbours of vertex i, numbered from 0), the same graph as an edge list,
> and a short script that rebuilds it from the 20 voltage assignments. [or: all at LINK]
>
> I have checked it with five independent programs: three breadth-first-search checkers written for
> this project, and the NetworkX and igraph libraries. All give 624 vertices, degree 3 at every
> vertex, diameter 9.
>
> It was found on 17 November 2026 by a computer search I ran with the assistance of Claude
> (Anthropic). [Credit line as you prefer it to appear.]
>
> Thank you for maintaining the table.
>
> Morgan Foster

Attachments for that note, all in this folder: `graph_d3_k9_n624.adjacency.txt`,
`graph_d3_k9_n624.edges`, `construct.py`.
