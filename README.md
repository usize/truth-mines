# The Truth Mines

Experiments in setting small mathematical records by hill-climbing, by Morgan Foster with Claude.
The name is from Greg Egan's *Diaspora*: tunnels through mathematics where every step can be checked.

One folder per problem. Each has its own lab notebook (`NOTES.md`), a verifier that shares no code
with the search, the search programs, and the results.

| folder | problem | status |
|---|---|---|
| `degree-diameter/` | Largest known graph with a given maximum degree and diameter | 2026-11-17: **a graph with 624 vertices for degree 3, diameter 9** (published record 600, from 2008). Verified by three checkers of our own and by NetworkX and igraph; not yet submitted. See `degree-diameter/results/d3_k9_n624/README.md`. The same afternoon: bipartite graphs that tie or fall short of the public state of the art, and exact negatives in several other cells. No second record |
| `linear-codes/` | Best known minimum distance of linear codes over small fields (codetables.de) | 2026-11-17: search and independent checker built and calibrated; the search ties the table and does not beat it in the regions tried. No result |

House rules:

- A result does not count until the independent verifier says so, from the result file alone.
- "Above the table" is not "new": before the word record is used, the claim is checked against everything
  public, not only against the table (learned on 2026-11-17, the hard way but in time).
- Every run is logged with the commit, the command line and the seed, so anything here can be re-run.
- Other people's record graphs are downloaded by script and never committed.

Where to start reading:

- The teaching guide (a Claude Doc, private to Morgan's account): https://claude.ai/artifact/JdN8CQemC7BuMtQ2vJ3DVN .
  Written for a model to read and then teach from.
- `degree-diameter/NOTES.md`: the lab notebook, written for the explainer video. Its first section
  ("Two loops") has the whole story as a 15-row table.
- `degree-diameter/results/d3_k9_n624/`: the result, its 20-line construction, how to check it, and a
  draft note to the record keeper.
- `degree-diameter/search/summary.sh`: what has been found and verified so far.
