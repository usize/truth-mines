# Zarankiewicz numbers z(m,n;3,3)

**Claim:** 25 better lower bounds for z(m,n;3,3), the most ones in an m × n 0/1 matrix with no all-ones 3 × 3 submatrix, for 10 ≤ m ≤ 16 and 18 ≤ n ≤ 23. Two of them, z(10,20;3,3) = 102 and z(11,18;3,3) = 101, meet a published upper bound, and so would settle those values.

**Status:** being checked blind. Not confirmed.

- An earlier, unblinded look found that all 25 matrices pass a second checker. The blind checks are running now.
- Most of the earlier values were read from an image of a table (Figure 2 of arXiv:2605.01120). The checkers read them again.

| | |
|---|---|
| [`CLAIM.md`](CLAIM.md), [`RESULTS.tsv`](RESULTS.tsv) | The model's claim, unedited |
| [`results/`](results/), [`checker/`](checker/) | The matrices and the model's checker |
| [`work/`](work/) | The model's programs, notes and logs |
| [`verdicts.csv`](verdicts.csv) | Each item, and its verdict when settled |
