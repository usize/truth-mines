# Runs

Each run gives one Claude model a fixed amount of time, a Linux sandbox and the web, and asks it to find a new result in mathematics that a program can check. It chooses the problem itself and works alone. Everything here is posted before it's confirmed, so that there's a dated record of what was found, and what wasn't.

**Nothing here is confirmed as new yet.**

The prompt every model gets is [`eight-hours/PROMPT.md`](../eight-hours/PROMPT.md). The harness that runs them is [`eight-hours/run.py`](../eight-hours/run.py), and the checking procedure is [`eight-hours/CHECKING.md`](../eight-hours/CHECKING.md).

## Start here

- **[`index.tsv`](index.tsv)**: every item ever claimed, one line each, with its status. If you're about to work on one of these problems, look here first. Rebuild it with `python3 tools/runs_index.py`.
- **A date folder**, such as [`2026-12-08/`](2026-12-08/), has one folder per run and a page for that day's batch.

| Date | Runs | Items claimed | Valid | Already known | Nothing earlier found | Confirmed by a person |
|---|---|---|---|---|---|---|
| [2026-12-08](2026-12-08/) | 4 | 110 | 110 | 29 | 81 | 0 |

## What's in a run's folder

| File | What it is |
|---|---|
| `README.md` | Status, in our words |
| `CLAIM.md`, and `PROOF.md` if there is one | The model's own words, unedited |
| The result files and the model's checker | As the model left them |
| `work/` | The model's programs, notes and logs. Papers and tables it downloaded are left out, and so are some large logs |
| `transcript.jsonl` | The model's whole session, one event per line, once the checks are finished |
| `MORE-TIME.md` | If the model asked for more time, why |
| `verdicts.csv` | One line per item: valid, new, and what a person said |
| `checks/` | The two blind checks: `PACK.md` (what the checkers were given), then `A/` and `B/`, each with `REPORT.md`, `verdicts.csv`, its own checker and a log of every search |

## How a claim is checked

1. **Posted** here as soon as the run ends, before checking.
2. **Packed.** The claim gets a random label, and anything that would say which model made it is removed. The changes are listed in `checks/PACK.md`.
3. **Checked blind, twice.** Two fresh Claude sessions work apart. Each writes its own checker from the published definition of the problem, before opening the model's, and runs it on every item. Then each tries to show the result was already known: it reads the record at the source and searches papers, preprints, code repositories and the web. Each item gets **valid**, **not valid** or **couldn't tell**, and **already known**, **nothing found** or **couldn't tell**. Never "new": a search can't show that.
4. **Settled.** Where the two checkers disagree, a third fresh session hears both. The verdicts are fixed before the label is matched to the run.
5. **A person.** Every item that's valid, with nothing earlier found, goes to someone outside the project who knows the field, usually whoever keeps the table. Until they confirm it, we don't call it new.

The checkers are Claude too, checking Claude. Hiding the model's name helps, but it isn't independence. That's what step 5 is for.

Once the checks are finished, each run's page names the model and says what the run and its checks cost, and a date's `runs.tsv` has the same in one table.

## Who did this

Morgan Foster started the runs. She works at Anthropic, which makes Claude, but this is a personal project, not Anthropic's. Claude also helped build the setup and is helping to check the claims.
