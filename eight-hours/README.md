# Eight hours in the truth mines

`run.py` gives each Claude model a fixed amount of time in its own fresh sandbox and keeps everything it did. `DESIGN.md` says why. **Morgan decides when anything runs.**

## Test it without a model

    python3 run.py claude-haiku-5-5 quick slow --minutes 3 --test

All three start together. The stand-in pretends to work, run out of credits, hit a usage limit and crash. Then the first should end with "went quiet", `quick` with "finished" and `slow` with "time". It takes about four minutes. To test an extension, add `--extend` and use the IDs it printed:

    python3 run.py --extend ID ID --minutes 2

Clean up afterward, as described below.

## Sign in, once

Morgan does this in her own Terminal window, not inside Claude Code, so the token never appears in a conversation.

    claude setup-token
    mkdir -p ~/.config/eight-hours
    read -rs "t?Paste the token: " && (umask 077; print -r "CLAUDE_CODE_OAUTH_TOKEN=$t" > ~/.config/eight-hours/token.env); unset t

## The sandbox

Each run gets a small virtual machine with 3 cores and 16 GB, made by Docker's `sbx`. To set it up once:

    brew install docker/tap/sbx
    sbx login
    sbx policy init allow-all
    sbx settings set ssh.agentForwardingEnabled false
    sbx settings set browser.enabled false
    sbx settings set model.server.enabled false
    sbx daemon restart

The last three settings matter. By default a sandbox can use this Mac's SSH keys and open pages in its browser. `run.py` refuses to start if they're on. It also blocks this Mac, the home network, Tailscale and other AI services, and deletes the guide for agents that `sbx` puts in the sandbox. The real sign-in stays on the Mac.

Before the clock starts, the model is asked to use each tool once (`tool-check.jsonl`). If one fails, the run doesn't begin.

## Rehearsals, 2026-12-07

All on Haiku, and none of them count. For a useful rehearsal, start a normal eight-hour run and stop it with Ctrl-C. When Haiku was told it had 15 minutes, it gave up after 30 seconds.

- [x] The sign-in works, on the plan and not an API key.
- [x] Every response came from the model we asked for.
- [x] Our cost agrees with Claude Code's.
- [x] The model can't see who Morgan is. We asked Haiku to look.
- [x] The model can't read the sign-in token. It only ever has a fake one.
- [x] It can run long jobs in the background and wait for them.
- [x] `--resume` and `--extend` pick up the same conversation.
- [x] Four real runs at once work.
- [x] Paid usage credits aren't available on the account, so a limit should pause a run and not bill Morgan. Check again if that changes.
- [ ] A real usage limit pauses the run. Only the stand-in has tested this.

## Pilot, when Morgan says so

    caffeinate -i python3 run.py all

That's one of each model, all starting together. Four runs at 3 cores each fill the laptop's 12 fast cores.

## When usage or credits run out

Nothing is lost. The clock and everything in the sandbox stop, and the terminal says `PAUSED` and why. A small test message goes out every 5 minutes. Once Claude answers, after a reset, a top-up or a new sign-in, the run goes on by itself. It waits as long as it has to. Each pause is listed in `run.json`.

If you stopped it with Ctrl-C, or the laptop restarted, finish the time it had left:

    caffeinate -i python3 run.py --resume ID ID

This is still the same eight hours, not an extension. If the clock got it wrong, set the time yourself with `--minutes`, for example `--resume ID --minutes 90`. `run.json` records that too.

## More time

    caffeinate -i python3 run.py --extend ID ID

Each run gets 4 more hours in the same conversation, with the same files. Programs it left running are gone, and it's told so. `asks_for_more` in `run.json` says whether the model asked, and `submission/MORE-TIME.md` says why. You can extend a run more than once.

## What a run leaves

`runs/ID/run.json` has the settings, every round, the cost so far and how each stage ended. `round-NNN.jsonl` is the transcript. `stage-1/` is the model's whole folder when its first time ended, `stage-2/` after one extension, and so on.

## Backup

`runs/` is its own private git repo, so transcripts and scratch work never mix with the code. When a run ends, `run.py` commits it there, and it's copied to a private backup. What's public is posted separately, in `runs/` at the top of this repository. A run still going isn't backed up. Stand-in runs aren't either.

A run is limited to 2 GB, and to 50 MB for any file outside `submission`. Anything left out is listed in `not-backed-up.txt` and stays on the laptop. If the sign-in token turns up in a file, nothing is committed and the terminal says so. To try again by hand:

    python3 backup.py ID

## Cleaning up

The stopped sandbox stays, so that the run can be extended. Once it won't be, remove it. Everything in `runs/` stays.

    sbx rm -f eh-ID && rm -r /Users/Shared/eight-hours/ID
