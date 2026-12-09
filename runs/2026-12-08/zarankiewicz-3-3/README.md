# Zarankiewicz numbers z(m,n;3,3)

**Claim:** 25 better lower bounds for z(m,n;3,3), the most ones in an m × n 0/1 matrix with no all-ones 3 × 3 submatrix, for 10 ≤ m ≤ 16 and 18 ≤ n ≤ 23. Two of them, z(10,20;3,3) = 102 and z(11,18;3,3) = 101, meet a published upper bound, and so would settle those values.

**Model:** Claude Haiku 5.5 (`claude-haiku-5-5`). It worked 187 of its 480 minutes and stopped by itself. **Cost to find: $1.04. Cost to check: $19.95.** Costs are at API list prices, web searches included.

**Status: all 25 valid, and all 25 already known.** Both blind checkers found this on their own.

- **Valid: 25 of 25.** Every matrix is correct, and the two exact values hold with the borrowed upper bounds.
- **Already known: 25 of 25.** Every value was public, with matrices, before the run:
  - z(10,20;3,3) = 102 and z(11,18;3,3) = 101 are exact values in Tan's 2022 table (arXiv:2203.02283, Table 3). The claim says it couldn't parse that table. The paper it used as its baseline marks both cells "previously established".
  - All 25 have a matrix at least as good in [joaoamaro70/zarankiewicz](https://github.com/joaoamaro70/zarankiewicz) (October 2026). In four cells that repository already had a higher value: 15 × 22 (150), 15 × 23 (156), 16 × 22 (158) and 16 × 23 (163).
  - Three also have exact values in [dfield/finite-zarankiewicz-closures](https://github.com/dfield/finite-zarankiewicz-closures) (July 2026).
- The model's matrices aren't copies of the earlier ones. It's an independent rediscovery.

| | |
|---|---|
| [`CLAIM.md`](CLAIM.md), [`RESULTS.tsv`](RESULTS.tsv) | The model's claim, unedited |
| [`results/`](results/), [`checker/`](checker/) | The matrices and the model's checker |
| [`transcript.jsonl`](transcript.jsonl) | The model's whole session, one event per line. Some long tool output is shortened, and email addresses from web pages are removed |
| [`work/`](work/) | The model's programs, notes and logs |
| [`verdicts.csv`](verdicts.csv) | The settled verdict on each item |
| [`checks/`](checks/) | The two blind checks, A (52 min, $13.38) and B (10 min, $6.57) |
