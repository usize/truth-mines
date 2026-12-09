# Would four more hours help?

Probably yes, but only for a few more cells of the same kind, not a different result.

The last two hours produced three of the cells (K_14(7,2), K_15(6,2), K_10(8,3)) by a cheap exact test. It asks
whether 2 or 3 cosets of ker H cover Z_q^n, for a random homomorphism H: Z_q^n → Z_m1 × ... × Z_mr (m_j | q).
The test takes seconds to a minute per cell and group, and the yield was 3 hits in about 700 tests.

About 700 (cell, group, |D|) tests were run. Not yet run, for lack of time: the rest of `work/runs/mq2.txt`
(1739 tests, of which 278 were run as `mq3.txt`), namely:
- mixed groups for q = 8, 12, 16, 18, 20 with Z_4/Z_8/Z_9 factors;
- groups of 3e5–1.2e6 elements;
- cells with a smaller ball-to-group ratio.

Four hours on 3 cores would cover most of this list. A K=4 version (exhaustive over the last two elements
after SA for the others) would also be worth trying on the near misses. These include K_6(10,3), which got to
about 20 uncovered syndromes at |D|=14, r=6.
