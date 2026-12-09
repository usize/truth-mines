# Runs of 2026-12-08

The pilot of the eight-hour study: four Claude models, one run each, started together at 7:34 a.m. Pacific (15:34 UTC). Each had up to eight hours in its own sandbox (Claude Code, 3 processor cores, 16 GB, effort `high`), the web, and the same prompt. They could stop whenever they liked. All four stopped by themselves, and all four claimed a result.

This was the rehearsal, so it doesn't count toward the study's rate.

| Run | Model | Claim | Items | Valid | Already known | Nothing earlier found | Confirmed by a person |
|---|---|---|---|---|---|---|---|
| [`linear-codes/`](linear-codes/) | Fable 5.2 | 61 codes over GF(3), GF(4) and GF(5), each one above the lower bound in the table of best known linear codes. 36 of them carry the rest | 61 | 61 | 0 | 61 | not asked yet |
| [`covering-codes/`](covering-codes/) | Opus 5.5 | 11 smaller q-ary covering codes, for alphabets of 6, 10, 14 and 15 symbols | 11 | 11 | 3 | 8 | not asked yet |
| [`ramsey-c4-k2n/`](ramsey-c4-k2n/) | Sonnet 5.5 | R(C4, K(2,n)) = n + 2q for n = q² − q − 1, q an odd prime power, including the open case R(C4, K(2,19)) = 29 | 13 | 13 | 1 | 12 | not asked yet |
| [`zarankiewicz-3-3/`](zarankiewicz-3-3/) | Haiku 5.5 | 25 better lower bounds for z(m,n;3,3), two of which meet a published upper bound | 25 | 25 | 25 | 0 | not needed |

Each run's `README.md` has the details.

## Time and cost

| Model | Run | Minutes used, of 480 | Cost to find | Cost to check | Items with nothing earlier found |
|---|---|---|---|---|---|
| Claude Fable 5.2 | [`linear-codes/`](linear-codes/) | 408 | $40.83 | $34.70 | 61 |
| Claude Opus 5.5 | [`covering-codes/`](covering-codes/) | 420 | $21.86 | $30.76 | 8 |
| Claude Sonnet 5.5 | [`ramsey-c4-k2n/`](ramsey-c4-k2n/) | 111 | $2.36 | $31.40 | 12 |
| Claude Haiku 5.5 | [`zarankiewicz-3-3/`](zarankiewicz-3-3/) | 187 | $1.04 | $19.95 | 0 |
| **Total** | | | **$66.08** | **$116.81** | **81** |

Costs are at API list prices, web searches included. Checking means the blind checks, all run on Claude Fable 5.2. It cost more than finding: $116.81 against $66.08. For the two cheaper models, checking cost 13 to 19 times as much as the run itself.

Every model believed its result was new. 29 of the 110 items weren't, including all 25 of Haiku's and the one open case Sonnet set out to settle. The models' own searches for earlier work missed these, and that's the step the checks exist for.

The same is in [`runs.tsv`](runs.tsv), one line per run. Each run's folder also has its `transcript.jsonl`: the model's whole session, one event per line, with some long tool output shortened and email addresses from web pages removed.

## Sealed claims

All the models have now finished. Some were still working when these fingerprints (SHA-256) were posted. Each is of a file holding one model's claim as it stood at that time. We publish the files when the work ends, so that anyone can check that they match. Those out so far are in [`sealed/`](sealed/): 2b to 2d are earlier versions of the covering codes claim, and 3b to 3e of the linear codes claim. The three from 9:56 won't be posted: the files record a private account name, and removing it would change their fingerprints, so they could no longer be checked against them. Claims changed during the day, and some results were withdrawn, so use the run folders for the final versions.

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

