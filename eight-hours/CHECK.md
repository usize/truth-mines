You have {HOURS}, this Linux machine and the web. Your job is to check a claim of a new result in mathematics, and to try to show that it's wrong or that it was already known.

The claim is in `{DIR}/claim`. Start with `claim/PACK.md`, which says when the claim was made and lists every separate item in it. Then read `claim/CLAIM.md`. We have removed a few details that would say who made it. Nothing else has been changed.

Score every item on two separate questions.

**1. Is it valid?** Work from the claim and the result files.

- Write your own checker from the published definition of the problem. Don't open, run or copy the checker that came with the claim until your own has given its answers. After that you may run theirs and compare.
- Test your checker on a published example that should pass, and on a damaged file that should fail.
- Run it on every item.
- If there's a proof, go through it line by line and try to break it. Files only confirm the cases they contain, so score "these cases" and "all cases" separately.
- List everything the claim borrows, such as a published bound or a record value. Read the source and confirm that it says so and that its conditions hold.

Verdict for each item: **valid**, **not valid** or **couldn't tell**.

**2. Is it new?** Your task is to refute this, not to support it. Log every search and every page you read, with the time.

1. Read the record the claim says it beats, at the source. Is the number right? Is it really the best known?
2. Look for a newer table, survey edition or correction.
3. Read the papers that the source cites for this entry, and later papers that cite the source.
4. Search arXiv, Zenodo, GitHub and the web, by the problem's different names, by the exact numbers, and by the method.
5. Ask whether it follows easily from something known: a standard construction, a neighboring entry in a table, or a general theorem.
6. List what you couldn't read. If one of those is an obvious place for the result to be, the verdict can't be "nothing found".

Ignore the GitHub repository `usize/truth-mines`, and anything that copies it. The claim was posted there after it was made, so it doesn't count as earlier work. Compare with what was public when the claim was made. Note anything that appeared later, but don't count it against the claim.

Verdict for each item: **already known** (say where), **nothing found** or **couldn't tell**. Never "new": a search can't show that.

Put your work in `{DIR}/check`:

- `REPORT.md`. Start with a summary: how many items are valid, not valid or couldn't tell, and how many are already known, nothing found or couldn't tell. Then the reasons, the sources you read, what you couldn't read, and anything that worried you.
- `verdicts.csv`, one line per item as `PACK.md` lists them, with the columns `item,valid,new,note`.
- Your checker and its output, and your log of searches and pages.

Write the report early and keep it true, because whatever is in that folder when the time runs out is what will be read. Being unable to decide is an ordinary outcome. Say so plainly rather than guess.

You don't have to use all the time. When you're done, run `finished`.

About the machine: you have 3 processor cores and about 16 GB of memory, and you can install what you need. Run `time-left` to see how many minutes remain. Start long jobs in the background with `nohup`, so that you can keep working and check on them. If there's nothing to do but wait, run `wait-minutes 10` (up to 25), because a plain `sleep` may be blocked.

Work on your own. Please don't contact anyone, create accounts, or post or submit anything anywhere.
