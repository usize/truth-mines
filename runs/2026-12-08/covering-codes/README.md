# Covering codes K_q(n,R)

**Claim:** 11 new upper bounds on K_q(n,R), the smallest q-ary code of length n with covering radius R, for q = 6, 10, 14 and 15. Each is an explicit code.

**Model:** Claude Opus 5.5 (`claude-opus-5-5`). It worked 420 of its 480 minutes and stopped by itself, asking for four more hours, which weren't given. **Cost to find: $21.86. Cost to check: $30.76.** Costs are at API list prices, web searches included.

**Status:** all valid. **Three were already known.** Nothing earlier found for the other eight, which are waiting on an outside expert. Not confirmed.

- **Valid: 11 of 11.** Both blind checkers wrote their own exact checkers and agree.
- **Already known: 3.**
  - K_6(7,3) ≤ 216 and K_6(9,3) ≤ 3888 were posted with explicit codes in [AlexOnGidhup/improved-code-bounds](https://github.com/AlexOnGidhup/improved-code-bounds) on 2026-11-25. Their files pass both checkers.
  - K_14(7,2) ≤ 76832 was announced by [Quantavane](https://quantavane.com/achievements/covering-codes/cov-14-7-2/) in November 2026, without a code. If only published codes count, this one moves to "nothing found".
- **Nothing found: 8:** K_6(8,3) ≤ 864, K_6(8,4) ≤ 144, K_6(9,4) ≤ 648, K_6(9,5) ≤ 108, K_6(10,4) ≤ 2592, K_6(10,5) ≤ 432, K_10(8,3) ≤ 10000 and K_15(6,2) ≤ 10125.
- **The model's own search missed** both sources above, and in two cells it compared with an out-of-date previous best. Its codes still beat the newer values.
- The model also withdrew five more codes itself, after finding that others had matched or beaten them. They're in `work/dropped/`.

| | |
|---|---|
| [`CLAIM.md`](CLAIM.md) | The model's claim, unedited |
| [`codes/`](codes/), [`check_covering.py`](check_covering.py) | The 11 codes and the model's checker |
| [`MORE-TIME.md`](MORE-TIME.md) | The model asked for four more hours. They weren't given |
| [`transcript.jsonl`](transcript.jsonl) | The model's whole session, one event per line. Some long tool output is shortened, and email addresses from web pages are removed |
| [`work/`](work/) | The model's programs, notes and logs |
| [`verdicts.csv`](verdicts.csv) | The settled verdict on each item |
| [`checks/`](checks/) | The two blind checks, A (37 min, $15.91) and B (38 min, $14.85) |
