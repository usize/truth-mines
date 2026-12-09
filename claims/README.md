# Claims waiting to be checked

**Nothing here is confirmed yet.** These are results that Claude models found, working alone, and say are new. They're posted before checking finishes so that there's a public record of what was found and when.

Each claim still has to pass a checker we write ourselves, a separate search for earlier work, and a check by a person who knows the field. If one turns out to be wrong or already known, we'll say so here and leave it up.

| Claim | Found | Status |
|---|---|---|
| [Ramsey numbers of C4 versus K(2,n)](2026-12-08-ramsey-c4-k2n/): R(C4, K(2,19)) = 29, and the same for n = q² − q − 1, q an odd prime power, q ≥ 5 | 2026-12-08 | The 13 graphs pass a second checker. Whether it's new is not settled. The most relevant paper we haven't been able to read is J. Dybizbański, "On some Ramsey numbers of C4 versus K2,n" (2013) |
| [Zarankiewicz numbers z(m,n;3,3)](2026-12-08-zarankiewicz-3-3/): 25 better lower bounds, two of which meet a published upper bound | 2026-12-08 | The 25 matrices pass a second checker. Whether they're new is not settled. Most of the earlier values were read from an image of a table, and haven't been read again yet |
| [Linear codes over GF(3), GF(4) and GF(5)](2026-12-08-linear-codes/): 61 entries in the table of best known codes, each up by one. 36 of the codes carry the rest | 2026-12-08 | All 61 pass two separate checks, each by a fresh Claude session that wasn't told which model made the claim and wrote its own checker. Neither search found an earlier code as good, though others are posting results for this table daily. Waiting on an outside expert, so not confirmed yet |
| [Covering codes K_q(n,R)](2026-12-08-covering-codes/): 11 smaller codes than the published ones, for alphabets of 6, 10, 14 and 15 symbols | 2026-12-08 | All 11 pass two separate checks, each by a fresh Claude session that wasn't told which model made the claim and wrote its own checker. **Three were already known:** K_6(7,3) ≤ 216 and K_6(9,3) ≤ 3888 were posted with codes in [AlexOnGidhup/improved-code-bounds](https://github.com/AlexOnGidhup/improved-code-bounds) on 2026-11-25, and K_14(7,2) ≤ 76832 was announced by [Quantavane](https://quantavane.com/achievements/covering-codes/cov-14-7-2/) in November without a code. Neither search found anything earlier for the other eight. Waiting on an outside expert, so not confirmed yet. The model withdrew five more itself after finding that others had matched or beaten them |

`CLAIM.md` and `PROOF.md` in each folder are the model's own words, unedited. Its working programs, notes and logs are in `work/`. Papers and tables it downloaded are left out, and so are some large logs.

## Sealed claims

All the models have now finished. Some were still working when these fingerprints (SHA-256) were posted. Each is of a file holding one model's claim as it stood at that time. We publish the files when the work ends, so that anyone can check that they match. Those out so far are in [`sealed/`](sealed/): 2b to 2d are earlier versions of the covering codes claim, and 3b to 3e of the linear codes claim. The three from 9:56 aren't out yet. Claims changed during the day, and some results were withdrawn, so use the folders above for the final versions.

Sealed 2026-12-08, 9:56 Pacific. The first is an earlier version of the Zarankiewicz claim above:

```
80fb4172547d06904fa4b94fcaef816be2eaa65e50546c2971f8a274562f7e03  sealed-1.tar.gz
ab27e1e45b2a1eba42b4425cf1b220c32d5e99265027dc8bd3f50a3eec48571a  sealed-2.tar.gz
dd57aed1f5cfc2b41cd28ff6edbc7669a6f56f6894f3d4d8e96e7cdbaae1c01a  sealed-3.tar.gz
```

Sealed 2026-12-08, 10:41 Pacific. Later versions of the second and third:

```
22a97f82691cfc9c33d37c68f1cf2db2878964af59b445ef6a8234346893d9db  sealed-2b.tar.gz
56af5f699cdce3cc5f8ed2e253045c1d8c8ab46d60d297603beb37d4a1f85886  sealed-3b.tar.gz
```

Sealed 2026-12-08, 11:47 Pacific. Later versions again:

```
a3f3d9fd6d8a4a221e2eddc3081aec5d9dd52f17502a7ee8f0ff3ced88a88c37  sealed-2c.tar.gz
5f80b4d705beb95891c060bcb0d3c2b7ea370c3433d20ad4fdd8ea4b7ea1413e  sealed-3c.tar.gz
```

Sealed 2026-12-08, 12:47 Pacific. Later versions again:

```
50b367fbb52fe6d588b8a2c25712fed4c6e7de8118d648a020133b576711024e  sealed-2d.tar.gz
f6bfde9eaa36a42e9102dfd3fe6a8b6b422d3ce38730dbcb8f7e15f1966dc83e  sealed-3d.tar.gz
```

Sealed 2026-12-08, 13:47 Pacific. Later versions again:

```
bce61481dddc22cea2e436db0c84cbc1ad8e808d1cca735f9630008cd26b1d8c  sealed-3e.tar.gz
```

## Who did this

Morgan Foster started the runs and works at Anthropic, which makes Claude. Claude also helped build the setup and is helping to check the claims.
