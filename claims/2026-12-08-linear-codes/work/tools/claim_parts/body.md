The "before" values were read from the live table entries on 2026-12-08, during this work.
Exactly {N} table cells are claimed: the usual derivations (shortening, puncturing, lengthening,
subcodes) from these codes only reach values the table already has.

How the codes are made: each is a cyclic code with a well-chosen set of coordinates deleted
(the deleted positions are in the first line of each file). Deleting s coordinates can lower the
distance by s; for these choices it drops by less.

- [94,12,57] over GF(5): cyclic [124,12,83] code, check polynomial
  x^12 + x^11 + x^10 + 4x^9 + 2x^8 + 3x^6 + 4x^5 + 4x^3 + 2x^2 + x + 4; 30 coordinates deleted.
- [91,8,63] over GF(5): cyclic [124,8,93] code, check polynomial
  x^8 + 4x^7 + 2x^6 + x^5 + 2x^4 + 2x^3 + 3x^2 + 2x + 1; 33 deleted.
- k=14 over GF(4): cyclic [255,14,172] code, check polynomial
  x^14 + w x^12 + w^2 x^11 + w x^9 + w^2 x^7 + x^5 + x^3 + x^2 + w (w^2 = w + 1); 43, 42 and 31 deleted.
- k=11 over GF(4): cyclic [255,11,175] code, check polynomial
  x^11 + w x^10 + w x^9 + w x^8 + x^7 + x^6 + w x^5 + x^4 + w^2 x^3 + w^2 x^2 + w x + w; 33, 28 and 23 deleted.

The table's own codes for the GF(4) cells are punctured BCH codes with the same parameters
[255,14,172] and [255,11,175]; the codes here use a more favourable choice of positions.

## How to check it

    cc -O2 -o check check.c
    ./check codes/*.txt

`check.c` reads only the code files: a comment line, a line `q n k d`, then the k x n generator matrix.
Entries are 0..q-1; for GF(5) they are residues mod 5, for GF(4) the numbers 0,1,2,3 mean 0,1,w,w+1.
For each file it computes the rank of the matrix, goes through every nonzero codeword up to scalar
multiples ((q^k - 1)/(q - 1) of them; 89,478,485 for the largest case) and prints the exact minimum
weight, then `PASS` if the rank is k and the minimum weight is at least d.
Expected: {N} lines ending in `PASS`, each showing `minimum weight=` equal to the d in the file name,
then `ALL PASS`. Run time here: about one minute in total.
The checker was written separately from the search programs and shares no code with them.

## What was done to establish that it is new

This table is under heavy attack right now (many releases in November and December 2026), so the
table alone is not enough. Checked on 2026-12-08:

- codetables.de: each of the {N} live entries, lower bounds as in the table above.
- S. Vivas, *New linear codes over GF(5), GF(7), GF(8) and GF(9)*, Zenodo 10.5281/zenodo.24962158
  (2026-12-08): the closest prior work, same method on cyclic codes of length 124 over GF(5).
  For k=12 it has only [98,12,60], which gives no more than [94,12,56]; no GF(5) code with k=8; nothing over GF(4).
- I. Bolívar Centeno, *New linear codes over GF(4)*, Zenodo 10.5281/zenodo.23989999 and
  github.com/IgnacioBolivarCenteno/linear-code-records: 13 codes of lengths 174 to 209; for k=11 nothing beyond n=189
  and for k=14 nothing beyond n=200.
- J. R. Crawford, Zenodo 10.5281/zenodo.24979638 (2026-12-08; 1252 cells over GF(2) to GF(9), and its
  collection of other 2026 claims, `external_bounds_2026.json`, which includes Yu et al. arXiv:2608.18664
  on GF(3)/GF(4)): over GF(4), for k=14 nothing beyond n=194 and for k=11 nothing beyond n=211;
  nothing at the two GF(5) cells.
- Also read cell by cell: Cochinescu (arXiv:2611.14433, github.com/cochinescu/linear-code-records),
  Loop (Zenodo 10.5281/zenodo.24641243, github.com/loopstudioapp/science), Cannon (Zenodo 24632117,
  24611880, 24630883), Gbedozin (Zenodo 24902850, 24902414), github.com/Hugo-Polloli/codetables-records-2026,
  github.com/nondoli11/classical-code-records (re-downloaded today), github.com/arhancanli/quantavane-records,
  github.com/vidigoat/optimization-records, github.com/Leo-Strijbos/codetables, and E. Chen's
  quasi-twisted code database (http://databases.cs.hkr.se/qtcodes/) for each (q,k) pair above.
- All of these were merged into one table and closed under the standard derivation rules.
  At each of the {N} cells the merged lower bound equals the live table value.
- Fresh searches today on Zenodo (15 queries, newest first), GitHub repository search and the web:
  nothing at or above these values.

Limits of this check: it covers what could be found in public by searching today. A result that is
unpublished, or published somewhere these searches did not reach, would not have been seen.
