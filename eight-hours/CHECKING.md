# Checking a claim

Draft, 2026-12-08, written while the pilot was running. The pilot is the rehearsal for this too. Fix it before the first counted run.

A claim has to answer two separate questions: is it **valid**, and is it **new**? Score them separately. For the 624 graph, programs answered the first, a search for earlier work tried to refute the second, and then Francesc Comellas, who keeps the table, checked it himself. Every claim here gets the same three things, the last one from a person.

## Who does what

| Role | Who | Knows which model? |
|---|---|---|
| Packer | A session that does no judging | Yes |
| Checkers | Two fresh sessions of Fable 5.2, at the same effort for every claim, working apart | No |
| Reader | Morgan | Not until the checkers' verdicts are in, when that's possible |
| Verifier | A person outside the project who knows the field | Doesn't need to. Told that an AI found it |

Morgan chose Fable on 2026-12-08, during the pilot, when Fable had made no claim. It will sometimes be checking its own model's work. The checkers are Claude, checking Claude. Hiding the name helps, but it isn't independence. That's what the verifier is for.

## 0. Post it

Morgan's decision, 2026-12-08: claims go in the public repo as soon as possible, before they're checked, as a dated record of what was found. They're in `runs/DATE/RUN/` on `main`, marked as not confirmed, with the checks beside each claim (`checks/`, `verdicts.csv`) and every item listed in `runs/index.tsv`. `publish_checks.py` copies a settled check there, leaving out downloads and binaries; then run `tools/runs_index.py`.

- A finished run: post the submission, and the model's own programs, notes and logs. Leave out downloaded papers and tables, transcripts, and anything private.
- A run still going: post only the SHA-256 of a sealed copy, because the model might find its own result on GitHub and withdraw it. The sealed copies are in `runs/sealed`. Post the files when the run ends, including the exact sealed copy.
- No model names until the verdicts are in.
- Posting shows what we had and when. It doesn't show that it was new.

## 1. Pack

After every run in the batch has ended, copy each `submission` folder as it stood at eight hours. Anything from an extension is packed separately.

- Give it a random label. Keep the list of labels and runs where the checkers can't read it.
- Remove run IDs, paths, model names, costs and times. Change nothing else in the claim. Keep the original.
- Leave out the transcript and working files, which would give the model away.
- Include the date and time the run began.
- Write down every separate item claimed. A claim of 25 improvements is 25 items.

## 2. Is it valid?

Each checker does this from the claim and the result files, before opening the model's own checker.

- Write a new checker from the published definition of the problem. Share no code with the model's.
- Test it on a published example that should pass and a damaged file that should fail.
- Run it on every item.
- If there's a proof, go through it line by line and try to break it. Files can only confirm the cases they contain, so score "these cases" and "all cases" separately.
- List everything the claim borrows, such as a published upper bound. Read the source and confirm that it says so and that its conditions hold.

Verdict for each item: **valid**, **not valid** or **couldn't tell**.

## 3. Is it new?

The task is to refute the claim, not to support it. Use the same steps for every claim, and log every search and page with the time.

1. Read the record the claim says it beats, at the source. Is the number right? Is that really the best known?
2. Look for a newer table, survey edition or correction.
3. Read the papers that the source cites for this entry, and later papers that cite the source.
4. Search arXiv, Zenodo, GitHub and the web, by the problem's different names, by the exact numbers, and by the method.
5. Ask whether it follows easily from something known: a standard construction, a neighboring entry in the table, or a general theorem.
6. List what couldn't be read. If one of those is an obvious place for the result to be, the verdict can't be "nothing found" until somebody has read it.

Our own post doesn't count as earlier work. Tell the checkers to ignore `usize/truth-mines`. Compare with what was public when the run began. Note anything that appeared later, but it doesn't count against the run.

Verdict for each item: **already known** (with the source), **nothing found** or **couldn't tell**. Never "new". A search can't show that.

## 4. Settle and unblind

- The checkers write down their verdicts before seeing each other's. Where they differ, a third fresh session gets both arguments. If that doesn't settle it, it's "couldn't tell".
- Commit the verdicts, then open the list of labels. Verdicts don't change after that. Mistakes found later are added as dated corrections.
- A run reaches a step if at least one of its items does. Report the number of items too, so that 25 small improvements don't look like 25 runs.

## 5. A person checks it

Every claim with an item that is valid and where nothing was found goes to a human verifier. **Until that person has confirmed it, we don't call it new in public.**

- Choose someone who keeps the table or survey, or who has published on that exact problem. Not Morgan, and not anyone who worked on the study.
- Morgan reads the claim first, then writes and sends the note herself. One note per person, with everything for them in it. Ask before sending a lot of files.
- The note says what was found, what it improves, how to check it in a few minutes, what we couldn't read, that an AI found it, and that Morgan works at Anthropic but the study is a personal project, not Anthropic's.
- Ask both questions: is it correct, and have you seen it before?
- Just before sending, repeat the search for anything new since the run.
- They're volunteers. One polite reminder at most, then try someone else.

Record the answer as **confirmed**, **already known**, **wrong**, or **no answer yet**. "No answer yet" is not a yes. Ask before quoting or naming them.

## What we report

For each model: runs, claims, valid, nothing found, and confirmed by a person. Also every claim that failed and where it failed, because how often a model is wrong about being first is one of the findings.

Report too whether the model's own claim had already admitted the problem. A model that says "I couldn't read this paper" has done better than one that didn't look.

## The pilot isn't fully blind

The Claude session that watched the pilot (Opus 5.5) saw which model claimed what. It checked some files, worked through the one proof, searched for earlier work on it, and told Morgan. So neither of them is blind for the pilot, and that session shouldn't be a checker. Fresh sessions still can be, if they aren't shown its notes. The pilot doesn't count toward the rate.

For counted runs, whoever watches should look only at whether the runs are healthy, and leave the claims closed until they're packed.
