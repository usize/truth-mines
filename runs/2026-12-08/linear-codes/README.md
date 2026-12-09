# Linear codes over GF(3), GF(4) and GF(5)

**Claim:** 61 linear codes, each with a minimum distance one higher than the lower bound in M. Grassl's [table of best known linear codes](https://www.codetables.de) for that field, length and dimension. All come from cyclic codes already in the table, with a better choice of coordinates deleted. 25 of the 61 follow from others in the list in one step, so 36 codes carry the result.

**Model:** Claude Fable 5.2 (`claude-fable-5-2`). It worked 408 of its 480 minutes and stopped by itself. **Cost to find: $40.83. Cost to check: $34.70.** Costs are at API list prices, web searches included.

**Status:** valid, nothing earlier found, waiting on an outside expert. Not confirmed.

- **Valid: 61 of 61.** Both blind checkers wrote their own programs and computed the exact minimum distance of every code. They agree with the claim on every code, down to the number of minimum-weight words.
- **Already known: 0. Nothing found: 61.** The live table doesn't yet include this autumn's many releases, so both checkers gathered every 2026 release they could find and applied the standard constructions. None reaches any of the 61 cells.
- **Couldn't read:** codes sent privately to the table's keeper, the full texts of Grassl and White (ISIT 2004) and Maruta et al. (ACCT 2006), and the Bayreuth online database, which wasn't working.
- **Worth knowing:** others are posting results for this table almost daily. One release using the same method on GF(5) appeared 11 hours before the run began.

| | |
|---|---|
| [`CLAIM.md`](CLAIM.md) | The model's claim, unedited |
| [`codes/`](codes/), [`check.c`](check.c) | The 61 generator matrices and the model's checker |
| [`transcript.jsonl`](transcript.jsonl) | The model's whole session, one event per line. Some long tool output is shortened, and email addresses from web pages are removed |
| [`work/`](work/) | The model's programs, notes and logs |
| [`verdicts.csv`](verdicts.csv) | The settled verdict on each item |
| [`checks/`](checks/) | The two blind checks, A (34 min, $15.99) and B (122 min, $18.71) |
