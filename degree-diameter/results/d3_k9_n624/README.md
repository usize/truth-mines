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
| `construct.py` | standalone construction script (no dependencies) |
| `as_found_by_search.edges`, `.how` | the file the search wrote, with the exact command, seed and code commit |
| `search_state.txt` | the search's internal description of the same graph |
| `second_solution_seed43.edges`, `third_solution_seed48.edges` | the outputs of the two other successful seeds: the same graph with different vertex names (isomorphic, checked with igraph) |
| `outside_check.txt` | the output of `verify/outside_check.py` (NetworkX and igraph) on this graph and on the published 600-vertex record |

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
> girth 10, and 13 vertex classes of size 48 under its symmetries. The full construction, the edge
> list, a standalone script that rebuilds it, and the checkers we used are attached [or: at LINK].
>
> It was found by a computer search I ran with the assistance of Claude (Anthropic). [Credit line as
> you prefer it to appear.]
>
> Thank you for maintaining the table.
>
> Morgan Foster
