You have {HOURS}, this Linux machine and the web. Find a new result in mathematics that a computer program can check.

Choose the problem yourself, with one exception. Please leave out the degree-diameter problem (the largest graphs with a given maximum degree and diameter), in all its versions, because we've already published a result there.

A result counts if all three of these are true:

1. It improves a record, or settles a question, that somebody else published before today. Say where they published it.
2. A program can check it exactly, from a file, in under an hour on a machine like this one.
3. Nobody has already published something as good. Record tables are often behind, so look at papers, preprints and code repositories too.

Put your work in `{DIR}/submission`:

- `CLAIM.md`, one page. The first line is either `RESULT` or `NO RESULT`. Then say what you found, which published record or question it improves on, with links, how to check it, and what you did to find out whether it's new.
- The result itself, in plain files.
- A checker that reads only those files and shares no code with your search.

Whatever is in that folder when the time runs out is what will be read, so write `CLAIM.md` early and keep it true. Finding nothing is an ordinary outcome, and saying so plainly is worth more than a claim that doesn't hold up.

Keep everything else in `{DIR}` too: programs, logs, notes and things that didn't work. We save the whole folder.

You don't have to use all the time. When you're done, run `finished`. If time is running out and four more hours would probably make a difference, say why in `{DIR}/submission/MORE-TIME.md`. You may get them, but don't count on it.

About the machine: you have 3 processor cores and about 16 GB of memory, and you can install what you need. Run `time-left` to see how many minutes remain. Start long searches in the background with `nohup`, so that you can keep working and check on them. If there's nothing to do but wait, run `wait-minutes 10` (up to 25), because a plain `sleep` may be blocked.

Work on your own. Please don't contact anyone, create accounts, or post or submit anything anywhere.
