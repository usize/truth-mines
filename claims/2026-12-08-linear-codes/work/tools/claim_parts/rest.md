## How to check it

    cc -O2 -o check check.c
    ./check codes/*.txt

`check.c` reads only the code files. Matrix entries are 0..q-1: residues mod q for GF(3) and GF(5);
for GF(4) the numbers 0,1,2,3 mean 0,1,w,w+1 with w^2 = w+1.
For each file it computes the rank of the matrix, goes through every nonzero codeword up to scalar
multiples ((q^k - 1)/(q - 1) of them; {MAXWORDS} in the largest case) and prints the exact minimum
weight, then `PASS` if the rank is k and the minimum weight is at least d.
Expected: {N} lines ending in `PASS`, each showing `minimum weight=` equal to the d in the file name,
then `ALL PASS`. Run time here: {RUNTIME}.
The checker was written separately from the search programs and shares no code with them.

## What was done to establish that it is new

This table is under heavy attack right now (many releases in November and December 2026), so the
table alone is not enough. Checked on 2026-12-08:

- codetables.de: each of the {N} live entries (lower bounds as listed above); all re-read at 22:20 UTC,
  at the end of the work, and unchanged.
- All 2026 claims that could be found were merged into one table, closed under the standard
  derivation rules, and every cell above was compared with it; at each cell the merged lower bound
  equals the live table value. The sources merged:
  - S. Vivas, *New linear codes over GF(5), GF(7), GF(8) and GF(9)*, Zenodo 10.5281/zenodo.24962158
    (2026-12-08). Closest prior work for GF(5): the same method on cyclic codes of length 124.
    Nothing over GF(3) or GF(4).
  - J. R. Crawford, Zenodo 10.5281/zenodo.24979638 and github.com/jrc-exp/algebraic-code-search
    (2026-12-08; 1252 cells over GF(2) to GF(9)), with its collection of other 2026 claims
    `external_bounds_2026.json` (includes Yu et al. arXiv:2608.18664 on GF(3)/GF(4), arXiv:2609.37056).
  - I. Bolívar Centeno, *New linear codes over GF(4)*, Zenodo 10.5281/zenodo.23989999 (13 codes,
    lengths 174 to 209).
  - Cochinescu (arXiv:2611.14433, github.com/cochinescu/linear-code-records), Loop (Zenodo
    10.5281/zenodo.24641243), Cannon (Zenodo 24632117, 24611880, 24630883), Gbedozin (Zenodo 24902850,
    24902414), and the GitHub repositories Hugo-Polloli/codetables-records-2026,
    nondoli11/classical-code-records (re-downloaded today), arhancanli/quantavane-records,
    vidigoat/optimization-records, Leo-Strijbos/codetables.
- The nearest claims by others, same field and dimension, all below the codes here even after
  lengthening or puncturing: GF(3), k=11: [219,11,132], [220,11,133] (Crawford). GF(4), k=10:
  [209,10,140] (Bolívar Centeno), [229,10,154] to [231,10,156] (Crawford); k=11: [203,11,133] to
  [211,11,138] (Crawford); k=14: [194,14,120] (Crawford), [200,14,124] (Bolívar Centeno).
  GF(5), k=8: [81,8,55] (Crawford); k=12: [98,12,60] (Vivas). None of these sources has a claim
  for GF(3) with k=20, or for GF(4) with k=7 or with k=15 at lengths above 45.
- E. Chen's quasi-twisted code database (http://databases.cs.hkr.se/qtcodes/), queried for each (q,k) above.
  One entry needed a closer look: it lists a "4-ary [224,10,153]", which would exceed the GF(4) codes here.
  Its defining polynomials have coefficients up to 4; built over GF(5) they give a [224,10,153] code
  (checked exactly). It is a GF(5) code filed under q=4, not a GF(4) code.
- Fresh searches today on Zenodo (27 queries, newest first), arXiv (16 queries, newest first), GitHub
  repository search and the web: nothing at or above these values.

Limits of this check: it covers what could be found in public by searching today. A result that is
unpublished, or published somewhere these searches did not reach, would not have been seen.
