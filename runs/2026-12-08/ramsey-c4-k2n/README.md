# Ramsey numbers of C4 versus K(2,n)

**Claim:** R(C4, K(2,n)) = n + 2q for n = q² − q − 1 and q an odd prime power. The upper bound is Harborth and Mengersen's (1996). The claim is the matching lower bound, from the Erdős–Rényi polarity graph with one triangle deleted. Files cover q = 5 to 31, and [`PROOF.md`](PROOF.md) argues it for every odd prime power. The smallest case, R(C4, K(2,19)) = 29, is listed as open (28 or 29) in Radziszowski's survey.

**Status:** being checked blind. Not confirmed.

- An earlier, unblinded look found that all 13 graphs pass a second checker and that the proof holds up. The blind checks are running now.
- The most relevant paper not yet read is J. Dybizbański, "On some Ramsey numbers of C4 versus K2,n" (2013).

| | |
|---|---|
| [`CLAIM.md`](CLAIM.md), [`PROOF.md`](PROOF.md) | The model's claim and proof, unedited |
| [`graphs/`](graphs/), [`check.py`](check.py) | The graphs and the model's checker |
| [`work/`](work/) | The model's programs, notes and logs |
| [`verdicts.csv`](verdicts.csv) | Each item, and its verdict when settled |
