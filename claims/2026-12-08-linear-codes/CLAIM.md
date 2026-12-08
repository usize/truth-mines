RESULT

## What was found

61 linear codes over GF(3), GF(4) and GF(5), each with a minimum distance one higher than the best published
lower bound in M. Grassl's tables of best known linear codes (https://www.codetables.de; the entry for a
cell is `https://www.codetables.de/BKLC/BKLC.php?q=Q&n=N&k=K`). So 61 cells of that table go up by one.
Every code is a cyclic code with a chosen set of coordinates deleted. Listed by parent code; after each
new code, the table's lower/upper bound before:

- GF(3), cyclic [242,11,152] -> [201,11,119] (118/126), [204,11,121] (120/128), [211,11,126] (125/133), [215,11,129] (128/136), [223,11,135] (134/141), [229,11,140] (139/145).
- GF(3), cyclic [242,20,132] -> [195,20,97] (96/113), [196,20,98] (97/114), [199,20,100] (99/116), [200,20,100] (99/116), [201,20,100] (99/117), [202,20,101] (100/118), [203,20,102] (101/118), [204,20,103] (102/119), [205,20,103] (102/120), [206,20,104] (103/121), [207,20,105] (104/121), [209,20,106] (105/122), [210,20,106] (105/123), [211,20,107] (106/123), [212,20,108] (107/124), [213,20,109] (108/125), [214,20,109] (108/125), [215,20,109] (108/126), [216,20,110] (109/127), [217,20,111] (110/127), [218,20,111] (110/128), [219,20,112] (111/128), [220,20,113] (112/129), [221,20,114] (113/130), [222,20,115] (114/130), [223,20,116] (115/131).
- GF(4), cyclic [255,7,187] -> [228,7,163] (162/167), [229,7,164] (163/168), [235,7,169] (168/172).
- GF(4), cyclic [255,10,176] -> [214,10,142] (141/153), [215,10,143] (142/153), [218,10,145] (144/156), [219,10,146] (145/156), [223,10,149] (148/159).
- GF(4), cyclic [255,11,175] -> [218,11,143] (142/154), [222,11,146] (145/157), [227,11,150] (149/160), [232,11,154] (153/164).
- GF(4), cyclic [255,14,172] -> [180,14,109] (108/122), [196,14,121] (120/134), [204,14,127] (126/140), [205,14,128] (127/141), [209,14,131] (130/144), [212,14,133] (132/146), [213,14,134] (133/147), [214,14,135] (134/148), [219,14,139] (138/151), [224,14,143] (142/155).
- GF(4), cyclic [255,15,171] -> [198,15,121] (120/134), [199,15,122] (121/135), [203,15,125] (124/138), [223,15,141] (140/152), [229,15,146] (145/157).
- GF(5), cyclic [124,8,93] -> [91,8,63] (62/67).
- GF(5), cyclic [124,12,83] -> [94,12,57] (56/65).

The code [n,k,d] over GF(q) is the file `codes/gfQ_nN_kK_dD.txt`. Its first line is a comment giving
the parent's check polynomial and the deleted positions; then come `q n k d` and the generator matrix.
Deleting s coordinates can lower the distance by s; for these choices it drops by less (for several
cells the table's own code is the same kind of punctured BCH code, with a less favourable choice of
positions). The "before" values were read from the live table entries on 2026-12-08, during this work
(the entries are dated between 2001 and 2014). Exactly 61 cells are claimed. Not all of them are independent:
25 of the 61 cells also follow from a neighbouring code in this list by deleting or appending one
coordinate, so 36 codes carry the whole result; a file is supplied for every cell anyway. The usual
derivations (shortening, puncturing, lengthening, subcodes) do not improve any cell outside the list.

## How to check it

    cc -O2 -o check check.c
    ./check codes/*.txt

`check.c` reads only the code files. Matrix entries are 0..q-1: residues mod q for GF(3) and GF(5);
for GF(4) the numbers 0,1,2,3 mean 0,1,w,w+1 with w^2 = w+1.
For each file it computes the rank of the matrix, goes through every nonzero codeword up to scalar
multiples ((q^k - 1)/(q - 1) of them; 1,743,392,200 in the largest case) and prints the exact minimum
weight, then `PASS` if the rank is k and the minimum weight is at least d.
Expected: 61 lines ending in `PASS`, each showing `minimum weight=` equal to the d in the file name,
then `ALL PASS`. Run time here: about 18.5 minutes for all 61 files (1107 seconds, measured on this machine with nothing else running; single thread).
The checker was written separately from the search programs and shares no code with them.

## What was done to establish that it is new

This table is under heavy attack right now (many releases in November and December 2026), so the
table alone is not enough. Checked on 2026-12-08:

- codetables.de: each of the 61 live entries (lower bounds as listed above); all re-read at 22:20 UTC,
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
