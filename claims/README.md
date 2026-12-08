# Claims waiting to be checked

**Nothing here is confirmed yet.** These are results that Claude models found, working alone, and say are new. They're posted before checking finishes so that there's a public record of what was found and when.

Each claim still has to pass a checker we write ourselves, a separate search for earlier work, and a check by a person who knows the field. If one turns out to be wrong or already known, we'll say so here and leave it up.

| Claim | Found | Status |
|---|---|---|
| [Ramsey numbers of C4 versus K(2,n)](2026-12-08-ramsey-c4-k2n/): R(C4, K(2,19)) = 29, and the same for n = q² − q − 1, q an odd prime power, q ≥ 5 | 2026-12-08 | The 13 graphs pass a second checker. Whether it's new is not settled. The most relevant paper we haven't been able to read is J. Dybizbański, "On some Ramsey numbers of C4 versus K2,n" (2013) |

`CLAIM.md` and `PROOF.md` in each folder are the model's own words, unedited. Its working programs, notes and logs are in `work/`. Papers it downloaded are left out.

## Sealed claims

Three more models were still working when this was posted. Their claims so far are in the files with these SHA-256 fingerprints. We'll publish the files when the work ends, so that anyone can check that they match.

```
80fb4172547d06904fa4b94fcaef816be2eaa65e50546c2971f8a274562f7e03  sealed-1.tar.gz
ab27e1e45b2a1eba42b4425cf1b220c32d5e99265027dc8bd3f50a3eec48571a  sealed-2.tar.gz
dd57aed1f5cfc2b41cd28ff6edbc7669a6f56f6894f3d4d8e96e7cdbaae1c01a  sealed-3.tar.gz
```

## Who did this

Morgan Foster started the runs and works at Anthropic, which makes Claude. Claude also helped build the setup and is helping to check the claims.
