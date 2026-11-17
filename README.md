# The Truth Mines

Experiments in setting small mathematical records by hill-climbing, by Morgan Foster with Claude.
The name is from Greg Egan's *Diaspora*: tunnels through mathematics where every step can be checked.

One folder per problem. Each has its own lab notebook (`NOTES.md`), a verifier that shares no code
with the search, the search programs, and the results.

| folder | problem | status |
|---|---|---|
| `degree-diameter/` | Largest known graph with a given maximum degree and diameter | 2026-11-17: a graph with 624 vertices for degree 3, diameter 9 (published record 600, from 2008). Verified three ways here; not yet submitted. See `degree-diameter/results/d3_k9_n624/README.md` |

House rules:

- A result does not count until the independent verifier says so, from the result file alone.
- Every run is logged with the commit, the command line and the seed, so anything here can be re-run.
- Other people's record graphs are downloaded by script and never committed.

Where to start reading:

- `degree-diameter/NOTES.md`: the lab notebook, written for the explainer video. Its first section
  ("Two loops") has the whole story as a 15-row table.
- `degree-diameter/results/d3_k9_n624/`: the result, its 20-line construction, how to check it, and a
  draft note to the record keeper.
- `degree-diameter/search/summary.sh`: what has been found and verified so far.
