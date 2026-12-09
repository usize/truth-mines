# The Truth Mines

Experiments in setting small mathematical records by hill-climbing, by Morgan Foster with Claude.
Hill-climbing here means the whole loop, not only a program: try an approach, measure it against a score
that cannot be argued with, keep what helped, change what did not. The name is from Greg Egan's
*Diaspora*: tunnels through mathematics where every step can be checked.

The short version of the story is on Morgan's blog: [The Truth Mines](https://usize.github.io/blog/2026/december/the-truth-mines).

## The result so far

**A graph with 624 vertices, maximum degree 3 and diameter 9.** The [table of largest known
graphs](https://web.mat.upc.edu/francesc.comellas/delta-d/table_degree_diameter.html) had
listed 600 for that degree and diameter since January 2008 (G. Exoo).

Status on 7 December 2026: **confirmed, and in the table.** Francesc Comellas, who keeps the table, verified
the graph independently and updated the entry. Before that, the graph had been checked by five independent programs
(three written for this project, plus NetworkX and igraph), and a search of public sources had found nothing
larger.

| start here | what it is |
|---|---|
| [The explainer](https://usize.github.io/truth-mines/docs/) (`docs/`) | An interactive explainer in two voices, plain language and for mathematicians. It rebuilds the graph from its 20 rules and checks it in your browser. |
| `degree-diameter/results/d3_k9_n624/` | The result on one page: construction, files, how to check it, what was done to test whether it is new. |
| `degree-diameter/NOTES.md` | The lab notebook, written as the work happened, dead ends included. Its first section tells the whole story as a 16-row table. |
| `COSTS.md` | What the day cost in tokens, at list prices. |

## Folders

| folder | problem | status |
|---|---|---|
| `degree-diameter/` | Largest known graph with a given maximum degree and diameter | 2026-11-17: the 624-vertex graph above. The same afternoon: bipartite graphs that tie or fall short of the public state of the art, and exact negative results in several other cells. No second record. |
| `linear-codes/` | Best known minimum distance of linear codes over small fields (codetables.de) | 2026-11-17: a search and an independent checker, built and calibrated. The search ties the table and does not beat it in the regions tried. No result. |
| `runs/` | Results found by Claude models working alone, one folder per date and run, with the blind checks of each claim. `runs/index.tsv` lists every item claimed | Posted before checking, as a dated record. None is confirmed as new yet. |
| `docs/` | The explainer page | Plain HTML, CSS and JavaScript, no dependencies. `node docs/js/test-core.js` checks its arithmetic against the repository. |
| `tools/` | Small helpers | `token_cost.py` adds up token usage from session logs; `hide-email.sh` rewrites the author address in the history. |

## House rules

- A result does not count until the independent verifier says so, from the result file alone.
- "Above the table" is not "new": before the word record is used, the claim is checked against everything
  public, not only against the table (learned on 2026-11-17, the hard way but in time).
- Every run is logged with the code version, the command line and the seed, so anything here can be re-run.
- Other people's record graphs and tables are downloaded by script and never committed.

## Checking the result

```
cd degree-diameter
cc -O2 -o verify/verify verify/verify.c
./verify/verify -f edges results/d3_k9_n624/graph_d3_k9_n624.edges -d 3 -k 9 -n 624
python3 verify/verify.py edges results/d3_k9_n624/graph_d3_k9_n624.edges
python3 results/d3_k9_n624/construct.py > rebuilt.edges      # the graph again, from its 20 rules alone
```

Or open the explainer page and press "Check it in this browser".

## License

The code and the graphs are [Apache 2.0](LICENSE). The writing (the READMEs, the notebook and the explainer) is
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): credit Morgan Foster and link to this repository.
