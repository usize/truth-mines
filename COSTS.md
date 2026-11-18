# What this cost

Token usage for the whole working day of 17 November 2026 (07:46 to 17:39 Pacific time): the main session
and the four research helpers it started. The counts come from the session logs, one entry per model
response, and are priced at public list prices.

**Total: $212.35 through 17:39, about $215 for the day** once the last minutes of packaging are included.
Finding the graph itself, from the first message to the moment the 624-vertex graph passed the checker,
cost **$48.89**.

This is what the same usage would cost through the API at list prices. An account on a subscription plan
is not billed per token, so the amount actually paid may differ.

## By what the tokens were spent on

| purpose | cost |
|---|---|
| Finding the graph: choosing the problem, building the checker and the search, sixteen rounds of trying and measuring | $48.89 |
| Verifying it the same day: three checkers, the write-up, attempts to go further, two outside libraries, and a helper asked to refute its novelty | $44.82 |
| Explaining it: a teaching guide, the public explainer page, this table, packaging | $22.37 |
| Trying the same method on other record tables (no second result): the main session and three research helpers | $96.28 |
| **Total** | **$212.35** |

## By time of day

Token counts in millions (M) or thousands (k). "Responses" are model responses, each usually ending in a
tool call or a message.

| when | what | responses | cache writes | cache reads | output | cost |
|---|---|---|---|---|---|---|
| 07:46 to 11:46 | choosing the problem, building the tools, finding the graph | 152 | 0.77 M | 89.6 M | 465 k | $48.89 |
| 11:46 to 13:43 | verifying it, writing it up, trying to push further | 58 | 0.10 M | 50.9 M | 74 k | $14.72 |
| 13:43 to 14:10 | teaching guide | 27 | 0.27 M | 8.2 M | 121 k | $10.73 |
| 14:10 to 16:00 | trying the method on other tables | 84 | 0.29 M | 36.5 M | 219 k | $20.66 |
| | research helper: survey of other record tables | 97 | 0.48 M | 26.7 M | 151 k | $16.16 |
| | research helper: neighbouring graph tables | 165 | 0.60 M | 60.0 M | 231 k | $27.28 |
| | research helper: the state of the art for bipartite graphs | 179 | 0.75 M | 72.6 M | 254 k | $32.18 |
| 16:00 to 16:58 | outside check, saving | 26 | 0.06 M | 15.5 M | 49 k | $6.07 |
| | research helper: trying to refute the novelty of the result | 180 | 0.54 M | 66.6 M | 133 k | $24.03 |
| 16:58 to 17:39 | public explainer page, this table, packaging | 30 | 0.18 M | 21.6 M | 112 k | $11.64 |
| **total** | | **998** | **4.03 M** | **448.2 M** | **1.81 M** | **$212.35** |

## By kind of token

| kind | tokens | price per million | cost | share |
|---|---|---|---|---|
| cache reads (the conversation so far, re-read on every response) | 448.2 M | $0.20 | $89.65 | 42% |
| output (including the model's reasoning) | 1.81 M | $40.00 | $72.38 | 34% |
| cache writes, one-hour lifetime (main session) | 1.66 M | $16.00 | $26.59 | 13% |
| cache writes, five-minute lifetime (helpers) | 2.37 M | $10.00 | $23.72 | 11% |
| input that was not cached | 2,008 | $8.00 | $0.02 | 0% |

One model served every response in the logs. The prices are its list prices in November 2026.

## What is not in these numbers

- 36 web searches made by the research helpers (about $0.36 at $10 per thousand) and the small-model
  calls behind 56 page fetches (cents). The logs do not record usage for either.
- The last few minutes of the session, after this table was written.
- Computing time. All searching ran on one laptop: 907 logged search jobs, about 51 processor-hours.
  No cloud computing was used.

## How to reproduce the table

```
python3 tools/token_cost.py MAIN_SESSION.jsonl HELPER_1.jsonl HELPER_2.jsonl HELPER_3.jsonl HELPER_4.jsonl \
    --price=MODEL_NAME_AS_LOGGED=8,40,0.20,10,16 \
    --phases="07:00=1,11:46=2,13:43=3,14:10=4,16:00=5,16:58=6" --tz-offset=-8
```

The script reads only the usage counters, model names and timestamps in the logs, never the text. A
response logged in several pieces is counted once.
