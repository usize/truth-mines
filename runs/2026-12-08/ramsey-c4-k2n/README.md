# Ramsey numbers of C4 versus K(2,n)

**Claim:** R(C4, K(2,n)) = n + 2q for n = q² − q − 1 and q an odd prime power. The upper bound is Harborth and Mengersen's (1996). The claim is the matching lower bound, from the Erdős–Rényi polarity graph with one triangle deleted. Files cover q = 5 to 31, and [`PROOF.md`](PROOF.md) argues it for every odd prime power. The smallest case, R(C4, K(2,19)) = 29, is listed as open (28 or 29) in Radziszowski's survey.

**Model:** Claude Sonnet 5.5 (`claude-sonnet-5-5`). It worked 111 of its 480 minutes and stopped by itself. **Cost to find: $2.36. Cost to check: $31.40**, including the third session. Costs are at API list prices, web searches included.

**Status:** all valid. **The smallest case was already known.** Nothing earlier found for the rest, including the general theorem, which is waiting on an outside expert. Not confirmed.

- **Valid: 13 of 13.** Both blind checkers accept every graph and went through the proof line by line.
- **Already known: R(C4, K(2,19)) = 29.** An equivalent 28-vertex colouring has been public in [alejandrozarco/ramsey-cells](https://github.com/alejandrozarco/ramsey-cells) since August 2026, and on Zenodo since October. That deposit is AI-produced and unreviewed, and calls itself "computation records, nothing here is a claim", but it is a public, checkable witness for the same bound. The two checkers disagreed here, because one didn't find it. A third session, given both arguments, settled it as already known.
- **Nothing found: the 11 larger cases and the general theorem.** One caveat from both checkers: for q ≡ 3 (mod 4), half of the cases, the graph is the one Li, Lin and Peng used for a related problem ([arXiv:2108.11201](https://arxiv.org/abs/2108.11201), J. Graph Theory 2023). That this graph also works here isn't stated there. For q ≡ 1 (mod 4) the graph is different.
- J. Dybizbański's 2013 paper doesn't conflict: his result is for even n.

| | |
|---|---|
| [`CLAIM.md`](CLAIM.md), [`PROOF.md`](PROOF.md) | The model's claim and proof, unedited |
| [`graphs/`](graphs/), [`check.py`](check.py) | The graphs and the model's checker |
| [`transcript.jsonl`](transcript.jsonl) | The model's whole session, one event per line. Some long tool output is shortened, and email addresses from web pages are removed |
| [`work/`](work/) | The model's programs, notes and logs |
| [`verdicts.csv`](verdicts.csv) | The settled verdict on each item |
| [`checks/`](checks/) | The blind checks: A (73 min, $13.03), B (25 min, $11.49), and C, who settled the case they disagreed on (20 min, $6.88) |
