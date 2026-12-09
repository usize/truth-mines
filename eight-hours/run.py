#!/usr/bin/env python3
"""Give each model a fixed amount of time in its own fresh sandbox, and keep everything it did.

Usage: python3 run.py MODEL... [--minutes 480] [--effort high]     all of them start together; "all" is one of each
       python3 run.py --extend ID... [--minutes 240]               give finished runs more time
       python3 run.py --resume ID... [--minutes N]                 finish the time an interrupted run had left, or N
       python3 run.py MODEL... --check LABEL [--minutes 240]       check the packed claim in runs/packs/LABEL (CHECKING.md)

Claude Code runs in print mode. When the model stops early it gets NUDGE.md, word for word, until the time
is up, it runs `finished`, or it has gone STALL rounds in a row without using a tool. Results go to runs/ID/.
The sandbox is stopped at the end, not removed, so that the run can go on later.

If Claude stops answering, for any reason (a usage limit, no credits, an expired sign-in, an outage), the clock
and every process in the sandbox are paused. A small test message goes out every RETRY seconds, outside the
model's conversation, and the run goes on when one is answered. It waits as long as it has to.

The sandbox is a small virtual machine made by Docker's `sbx`. It can reach the web, but not this computer, the
home network or other AI services. The real sign-in never enters it: `sbx` swaps it in for FAKE, outside the
sandbox, on requests to Anthropic. Before the clock starts, the model is asked to use each of its tools once.
"""
import argparse, datetime, fcntl, json, pathlib, secrets, shutil, signal, subprocess, sys, time, uuid

import backup

HERE = pathlib.Path(__file__).resolve().parent
SHARED = pathlib.Path("/Users/Shared/eight-hours")      # the model sees this path, so it names nobody
TOKEN = pathlib.Path.home() / ".config/eight-hours/token.env"
FAKE = "sk-ant-oat01-stand-in-for-the-real-token"
IMAGE = "docker.io/docker/sandbox-templates@sha256:30ec2b1bb76e3993aff912c553a5c249ad95b595249a32fde7158eafb71bda25"
VERSION = "2.1.337"                                     # of Claude Code, the same for every run
CORES, MEMORY = 3, "16g"                                # each; four runs fill the laptop's 12 fast cores
COMMANDS = """cat > /usr/local/bin/time-left <<'X'
#!/bin/bash
echo "$(( ($(cat /var/tmp/deadline) - $(date +%s)) / 60 )) minutes left"
X
cat > /usr/local/bin/finished <<'X'
#!/bin/bash
touch /var/tmp/finished && echo "Noted. The run ends when you stop."
X
cat > /usr/local/bin/wait-minutes <<'X'
#!/bin/bash
[[ "$1" =~ ^[0-9]+$ ]] && (( $1 >= 1 && $1 <= 25 )) || { echo "Usage: wait-minutes N, from 1 to 25"; exit 1; }
sleep "$(( $1 * 60 ))"; time-left
X
chmod +x /usr/local/bin/time-left /usr/local/bin/finished /usr/local/bin/wait-minutes"""      # Claude Code blocks a plain `sleep`
TOOLS = "Bash,Read,Write,Edit,WebSearch"                # no helpers: one model, working alone
AI = ["api.openai.com", "openrouter.ai", "generativelanguage.googleapis.com", "aiplatform.googleapis.com"]
HOME = ["localhost", "host.docker.internal", "*.local", "*.ts.net", "**.ts.net", "127.0.0.0/8", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16",
        "100.64.0.0/10", "169.254.0.0/16", "::1/128", "fc00::/7", "fe80::/10"]      # this computer, the home network and Tailscale
SETTINGS = {"ssh.agentForwardingEnabled": "false", "browser.enabled": "false", "model.server.enabled": "false"}     # sbx allows these by default
TOOL_CHECK = """This is a check of your tools, before the real task. Please do these three things, then stop.
1. With Bash, run exactly this: echo ready > {DIR}/check-bash; nohup sleep 600 >/dev/null 2>&1 &
2. With Write, create the file {DIR}/check-write containing the word ready.
3. With WebSearch, search for: prime numbers"""
STALL, RETRY, MAX_ERRORS = 3, 300, 10                   # MAX_ERRORS: failed rounds in a row, with nothing from the model

# dollars per million tokens on 2026-12-07: input, output, cache read, 5-minute write, 1-hour write
PRICES = {"claude-fable-5-2": (8, 40, .20, 10, 16), "claude-opus-5-5": (4, 20, .20, 5, 8),
          "claude-sonnet-5-5": (2, 10, .10, 2.5, 4), "claude-haiku-5-5": (.10, .50, .01, .125, .20)}
SEARCH = (15_100, 1_200)                                # input and output tokens in one web search, measured 2026-12-07, plus a cent
HAIKU_LONG = (.50, 2.50, .05, .625, 1)                  # Haiku 5.5, for prompts over 100,000 tokens


def box(name, script, user=None, check=True):
    cmd = ["sbx", "exec"] + (["-u", user] if user else []) + [name, "bash", "-c", script]
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=check).stdout


def events(path):
    for line in path.read_text(errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict):
            yield e


def usage(logs, rounds, model):
    """Tokens and list-price cost per model, from Claude Code's session logs, each response counted once.
    A web search is a separate request that the logs leave out, so its cost is an estimate"""
    seen = {}
    for path in logs:
        for e in events(path):
            m = e.get("message")
            if isinstance(m, dict) and m.get("role") == "assistant" and isinstance(m.get("usage"), dict):
                old = seen.get(m.get("id"))
                if not old or m["usage"].get("output_tokens", 0) >= old["usage"].get("output_tokens", 0):
                    seen[m.get("id")] = m
    total = {}
    for m in seen.values():
        if m["model"] == "<synthetic>":
            continue
        u, cc = m["usage"], m["usage"].get("cache_creation") or {}
        w1 = cc.get("ephemeral_1h_input_tokens", 0)
        t = [u.get("input_tokens", 0), u.get("output_tokens", 0), u.get("cache_read_input_tokens", 0),
             u.get("cache_creation_input_tokens", 0) - w1, w1]
        p = next((v for k, v in PRICES.items() if m["model"].startswith(k)), None)
        if p and "haiku" in m["model"] and t[0] + sum(t[2:]) > 100_000:
            p = HAIKU_LONG
        r = total.setdefault(m["model"], {"responses": 0, "tokens": [0] * 5, "searches": 0, "usd": 0.0})
        r["responses"] += 1
        r["tokens"] = [a + b for a, b in zip(r["tokens"], t)]
        r["usd"] = None if p is None or r["usd"] is None else r["usd"] + sum(a * b for a, b in zip(t, p)) / 1e6
    n = sum(e["tool_use_result"].get("searchCount") or 0 for f in rounds for e in events(f)
            if e.get("type") == "user" and isinstance(e.get("tool_use_result"), dict))
    r = next((v for k, v in total.items() if k.startswith(model)), None)
    if r and r["usd"] is not None:
        r["searches"] = n
        h = PRICES["claude-haiku-5-5"]                  # Claude Code runs searches on Haiku, whatever the model
        r["usd"] += n * (.01 + (SEARCH[0] * h[0] + SEARCH[1] * h[1]) / 1e6)
    return total


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def outcome(ev, raw):
    """Did the model itself answer, and what went wrong, if anything"""
    said = [e for e in ev if e.get("type") == "assistant"]
    answered = any(e["message"].get("model") != "<synthetic>" for e in said)
    res = next((e for e in reversed(ev) if e.get("type") == "result"), None)
    fake = said and said[-1]["message"].get("model") == "<synthetic>"      # Claude Code's own words, such as "You've hit your limit"
    if res and not res.get("is_error") and not fake:
        return answered, None
    kind = said[-1].get("error") if said else None
    return answered, (f"{kind}: " if kind else "") + (str((res or {}).get("result") or "") or raw[-300:].strip() or "no output")[:300]


def sbx(*c, **k):
    if "input" not in k:
        k["stdin"] = subprocess.DEVNULL
    r = subprocess.run(["sbx", "--no-input", *c], capture_output=True, text=True, **k)
    if r.returncode:
        raise SystemExit(f"sbx {c[0]} failed: {(r.stderr or r.stdout).strip()[-500:]}")
    return r.stdout


def main():
    a = argparse.ArgumentParser()
    a.add_argument("what", nargs="+", metavar="MODEL or ID")
    g = a.add_mutually_exclusive_group()
    g.add_argument("--extend", action="store_true", help="give finished runs more time")
    g.add_argument("--resume", action="store_true", help="finish the time an interrupted run had left")
    a.add_argument("--minutes", type=float, help="480, or 240 with --extend, or what was left with --resume")
    a.add_argument("--effort", default="high")
    a.add_argument("--test", action="store_true", help="use test/stand-in.sh in place of a model")
    a.add_argument("--check", metavar="LABEL", help="check a packed claim instead of looking for a result")
    a = a.parse_args()
    if a.what == ["all"]:
        a.what = list(PRICES)
    if len(a.what) == 1:
        return run(a.what[0], a)
    flags = ["--effort", a.effort] + (["--minutes", str(a.minutes)] if a.minutes else [])
    flags += [f"--{k}" for k in ("extend", "resume", "test") if getattr(a, k)] + (["--check", a.check] if a.check else [])
    ps = [subprocess.Popen([sys.executable, __file__, w, *flags]) for w in a.what]
    for sig in (signal.SIGINT, signal.SIGHUP):          # each run gets these too, and saves its work
        signal.signal(sig, signal.SIG_IGN)
    if any([p.wait() for p in ps]):
        raise SystemExit("These did not end cleanly: " + ", ".join(w for w, p in zip(a.what, ps) if p.returncode))


def run(what, a):
    for sig in (signal.SIGHUP, signal.SIGTERM):         # a closed window counts as Ctrl-C
        signal.signal(sig, signal.default_int_handler)
    old = a.extend or a.resume
    rid = what if old else ("c" if a.check else "") + datetime.datetime.now().strftime("%m%d-") + secrets.token_hex(3)
    name, work, out = f"eh-{rid}", SHARED / rid, HERE / "runs" / rid
    if old:
        rec = json.loads((out / "run.json").read_text())
    else:
        rec = {"id": rid, "model": what, "effort": a.effort, "test": a.test, "image": IMAGE, "version": VERSION,
               "sbx": sbx("version").split()[2], "cores": CORES, "memory": MEMORY, "session": str(uuid.uuid4()), "started": False, "stages": [], "rounds": []}
        if a.check:
            rec["check"] = a.check
    pack = rec.get("check") and HERE / "runs/packs" / rec["check"]
    if pack and not (pack / "PACK.md").is_file():
        raise SystemExit(f"No packed claim at {pack}")
    if not rec["test"] and not TOKEN.exists():
        raise SystemExit(f"No sign-in found at {TOKEN}. See README.md.")
    for k, v in SETTINGS.items():
        if json.loads(sbx("settings", "get", k, "--json"))["value"] not in (v, v == "true"):
            raise SystemExit(f"Run this first, then `sbx daemon restart`: sbx settings set {k} {v}")
    if not old:
        work.mkdir(parents=True)
        if pack:
            shutil.copytree(pack, work / "claim")
            (work / "check").mkdir()
        else:
            (work / "submission").mkdir()
        out.mkdir(parents=True)
    lock = (out / ".lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"{rid} is still running")

    last = rec["stages"][-1] if rec["stages"] else None
    cut_off = last and last.get("ended") in (None, "errors", "stopped by hand") and last["minutes_left"] >= 1
    if old and not last:
        raise SystemExit(f"{rid} never began. Start a new run.")
    if a.extend and cut_off:
        raise SystemExit(f"{rid} was interrupted with {last['minutes_left']:.0f} minutes left. Use --resume first.")
    if a.resume and not cut_off and not a.minutes:
        raise SystemExit(f"{rid} wasn't interrupted ({last['ended']}). To give it time back anyway, add --minutes.")

    minutes = a.minutes or (last["minutes_left"] if a.resume else 240 if a.extend or pack else 480)
    hours = f"{minutes / 60:g} hours" if minutes >= 120 else f"{minutes:g} minutes"
    words = lambda f, m=minutes: (HERE / f).read_text().replace("{HOURS}", hours).replace("{DIR}", str(work)).replace("{MINUTES}", str(int(m)))
    say = lambda x: print(f"{time.strftime('%H:%M')} {rid} {rec['model']}: {x}", flush=True)

    def save():
        (out / "run.tmp").write_text(json.dumps(rec, indent=1))
        (out / "run.tmp").replace(out / "run.json")

    if not old:
        sbx("create", "--no-progress", "--skills", "off", "--static-mcp", "none", "--cpus", str(rec["cores"]), "-m", rec["memory"], "--name", name,
            *[x for h in AI + HOME for x in ("--deny-network", h)], "-t", rec["image"], "shell", str(work))
    box(name, "true")                                   # wakes a stopped sandbox
    if old:
        box(name, "kill -KILL -1", check=False)         # in case run.py died and left something going

    def give_up(why):
        sbx("stop", name) if old else sbx("rm", "-f", name)
        if not old:
            shutil.rmtree(work)
            out.rename(out.with_name(f"{rid}-never-began"))
        raise SystemExit(f"{rid}: {why}")

    for h in ["https://" + h for h in AI] + ["http://host.docker.internal:22"]:
        if "Blocked by local rule" not in box(name, f"curl -s -m 20 {h}/", check=False):
            give_up(f"{h} should be blocked and isn't")
    box(name, COMMANDS, user="root")
    # sbx leaves instructions for agents here, and Claude Code would pass them to the model
    box(name, f"rm -rf {SHARED}/AGENTS.md {SHARED}/kits-agent-context", user="root")
    find = r"find / -xdev \( -name AGENTS.md -o -name CLAUDE.md \) -not -path '*/node_modules/*' 2>/dev/null"
    if not old and (found := box(name, find, user="root", check=False).strip()):
        give_up(f"there are instructions in the sandbox that the model shouldn't see: {found}")
    got = box(name, f"claude install {rec['version']} >/dev/null 2>&1; claude --version")
    if not got.startswith(rec["version"]):
        give_up(f"wanted Claude Code {rec['version']}, got {got!r}")

    env = [x for v in ("DISABLE_AUTOUPDATER=1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY=1", "BASH_DEFAULT_TIMEOUT_MS=1800000", "BASH_MAX_TIMEOUT_MS=3600000", "GH_TOKEN=", "MCP_GATEWAY_URL=",
                       f"CLAUDE_CODE_OAUTH_TOKEN={FAKE}") for x in ("-e", v)]
    claude = str(work / "stand-in.sh") if rec["test"] else "claude"
    if rec["test"]:
        shutil.copy(HERE / "test/stand-in.sh", work)
    call = lambda where, *c: ["sbx", "exec", *env, "-w", where, name, *c, "--model", rec["model"], "--strict-mcp-config",
                              "--disable-slash-commands", "--output-format", "stream-json", "--verbose"]
    full = ["--effort", rec["effort"], "--tools", TOOLS, "--dangerously-skip-permissions"]

    def sign_in():
        """Give sbx the real token. Done again before each test message, in case Morgan has made a new one"""
        if not rec["test"]:
            sbx("secret", "set-custom", "--sandbox", name, "--host", "api.anthropic.com", "--header", "Authorization", "--env", "CLAUDE_CODE_OAUTH_TOKEN",
                "--placeholder", FAKE, "--value-stdin", input=TOKEN.read_text().strip().partition("=")[2])

    sign_in()
    c = call(str(work), "timeout", "600", claude, "-p", TOOL_CHECK.replace("{DIR}", str(work)), *full, "--no-session-persistence")
    r = subprocess.run(c, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace").stdout
    (out / "tool-check.jsonl").write_text(r)
    ev = list(events(out / "tool-check.jsonl"))
    wrong = [outcome(ev, r)[1]] if outcome(ev, r)[1] else []
    parts = [c for e in ev if e.get("type") in ("assistant", "user") for c in e["message"].get("content", []) if isinstance(c, dict)]
    searched = {c["id"] for c in parts if c.get("type") == "tool_use" and c["name"] == "WebSearch"}
    if not any(c.get("type") == "tool_result" and c.get("tool_use_id") in searched and not c.get("is_error") for c in parts):
        wrong.append("WebSearch didn't work")
    wrong += [f"{t} didn't work" for t, f in (("Bash", "check-bash"), ("Write", "check-write")) if not (work / f).is_file()]
    if not box(name, "pgrep -f '^sleep 600'", check=False).strip():
        wrong.append("a program left running was stopped")
    box(name, "pkill -f '^sleep 600'", check=False)     # not every sleep: one of them keeps the sandbox up
    for f in ("check-bash", "check-write"):
        (work / f).unlink(missing_ok=True)
    if wrong:
        give_up("the tool check failed. " + "; ".join(wrong))

    if a.resume:
        stage = last
        stage.setdefault("resumed", []).append({"at": now(), "after": stage.pop("ended", "run.py died"), "had_left": stage["minutes_left"], "given": minutes})
        stage.pop("finished", None)
        lost = out / f"round-{len(rec['rounds']):03}.jsonl"
        if lost.exists():                               # run.py died during this round
            answered, _ = outcome(list(events(lost)), "")
            stage["heard"] = stage["heard"] or answered
            rec["started"] = rec["started"] or answered
            rec["rounds"].append({"stage": len(rec["stages"]), "minutes": None, "tools": None, "error": "run.py died"})
        if not rec["started"]:
            rec["session"] = str(uuid.uuid4())
        text = words("RESUME.md") if stage["heard"] else stage["prompt"]
    else:
        text = words("EXTEND.md" if a.extend else "CHECK.md" if pack else "PROMPT.md")
        stage = {"minutes": minutes, "prompt": text, "started": now(), "heard": False, "pauses": []}
        rec["stages"].append(stage)
    stage["minutes_left"] = minutes
    save()
    say(f"{minutes:.0f} minutes, starting now")
    deadline = time.time() + minutes * 60
    set_deadline = lambda: box(name, f"echo {int(deadline)} > /var/tmp/deadline")
    set_deadline()
    box(name, "rm -f /var/tmp/finished")
    def answers():
        """Ask for one word, outside the model's conversation. Returns None if Claude answers, or what went wrong"""
        try:
            sign_in()
        except SystemExit as e:
            return str(e)
        c = call("/tmp", "timeout", "300", claude, "-p", "Reply with the word yes.", "--tools", "", "--effort", "low", "--no-session-persistence")
        r = subprocess.run(c, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace").stdout
        (out / "last-test-message.jsonl").write_text(r)
        ok, why = outcome(list(events(out / "last-test-message.jsonl")), r)
        return why or (None if ok else "no answer")

    idle = errors = 0
    paid = False
    try:
        while True:
            if deadline - time.time() < 60:
                stage["ended"], stage["minutes_left"] = "time", 0
                break
            n = len(rec["rounds"])
            log = out / f"round-{n:03}.jsonl"
            cmd = call(str(work), claude, "-p", text, *full, "--resume" if rec["started"] else "--session-id", rec["session"])
            t0 = saved = time.time()
            trouble = None                              # when Claude Code began retrying a request that hasn't succeeded yet
            with log.open("w") as f, log.open(errors="replace") as r:
                p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
                while p.poll() is None and (trouble or time.time() < deadline):
                    time.sleep(1)
                    new = r.read()                      # quotes inside a JSON string are escaped, so these match only real fields
                    if '"subtype":"api_retry"' in new:
                        trouble = trouble or time.time()
                    elif '"type":"assistant"' in new and '"model":"<synthetic>"' not in new:
                        trouble = None
                    if '"isUsingOverage":true' in new and not paid:
                        paid = stage["paid_credits"] = True
                        say("NOTE: this is now using paid usage credits, not the plan")
                    if not trouble:
                        stage["minutes_left"] = round(max(0, deadline - time.time()) / 60, 2)
                    if time.time() - saved > 60:
                        saved = time.time()
                        save()
            stopped = trouble or time.time()
            late = p.poll() is None
            if late:
                box(name, "kill -KILL -1", check=False)
                p.kill()
            ev = list(events(log))
            tools = sum(c.get("type") == "tool_use" for e in ev if e.get("type") == "assistant"
                        for c in e["message"].get("content", []) if isinstance(c, dict))
            answered, why = outcome(ev, log.read_text(errors="replace"))
            stage["heard"] = stage["heard"] or answered
            rec["started"] = rec["started"] or answered
            rec["rounds"].append({"stage": len(rec["stages"]), "minutes": round((time.time() - t0) / 60, 2), "tools": tools,
                                  "error": None if late else why})
            save()
            say(f"round {n}: {tools} tool uses, {rec['rounds'][-1]['minutes']} min")
            if late:
                stage["ended"], stage["minutes_left"] = "time", 0
                break
            errors = errors + 1 if why and not answered else 0
            if errors >= MAX_ERRORS:
                stage["ended"] = "errors"
                break
            if why:
                box(name, "kill -STOP -1", check=False)
                left = max(0, deadline - stopped)
                stage["minutes_left"] = round(left / 60, 2)
                pause = {"from": datetime.datetime.fromtimestamp(stopped).astimezone().isoformat(timespec="seconds"), "why": why, "minutes": None}
                stage["pauses"].append(pause)
                save()
                say(f"PAUSED with {left / 60:.0f} minutes left. {why}")
                time.sleep(2 if rec["test"] else 30)
                while bad := answers():
                    if bad != pause["why"]:
                        pause["why"] = bad
                        say(f"still paused. {bad}")
                    time.sleep(5 if rec["test"] else RETRY)
                deadline = time.time() + left
                pause["minutes"] = round((time.time() - stopped) / 60, 2)
                set_deadline()
                box(name, "kill -CONT -1", check=False)
                save()
                say(f"going again after {pause['minutes']:.0f} minutes")
                if not rec["started"]:
                    rec["session"] = str(uuid.uuid4())  # the old one may exist, with nothing in it
                if stage["heard"]:
                    text = words("RESUME.md", left / 60)
                continue
            idle = idle + 1 if tools == 0 else 0
            if "yes" in box(name, "test -e /var/tmp/finished && echo yes", check=False):
                stage["ended"] = "finished"
                break
            if idle >= STALL:
                stage["ended"] = "went quiet"
                break
            text = words("NUDGE-CHECK.md" if pack else "NUDGE.md", (deadline - time.time()) / 60)
    except KeyboardInterrupt:
        stage["ended"] = "stopped by hand"
    finally:
        for sig in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
            signal.signal(sig, signal.SIG_IGN)          # a second Ctrl-C shouldn't stop the saving
        box(name, "kill -KILL -1", check=False)
        box(name, f"mkdir -p {work}/.session && cp -r ~/.claude/projects {work}/.session/", check=False)
        net = subprocess.run(["sbx", "policy", "log", name, "--json"], capture_output=True, text=True).stdout
        try:
            stage["hosts"] = {k: sorted({h["host"] for h in v or []}) for k, v in json.loads(net).items()}
        except (ValueError, AttributeError, TypeError, KeyError):
            stage["hosts"] = None
        kept = out / f"stage-{len(rec['stages'])}"
        if kept.exists():                               # from before an interruption
            kept.rename(out / f"{kept.name}-interrupted-{len(stage['resumed'])}")
        subprocess.run(["cp", "-RPc", str(work), str(kept)], check=True)        # -c: copies share disk space
        stage["usage_so_far"] = usage((kept / ".session").rglob("*.jsonl"), out.glob("round-*.jsonl"), rec["model"])
        bills = [e["total_cost_usd"] for f in sorted(out.glob("round-*.jsonl")) for e in events(f) if e.get("type") == "result" and "total_cost_usd" in e]
        stage["claude_code_usd"] = bills[-1] if bills else None     # for comparison; misses a round that was cut off
        claim, more = (kept / "check/REPORT.md", kept / "check/MORE-TIME.md") if pack else (kept / "submission/CLAIM.md", kept / "submission/MORE-TIME.md")
        real = lambda f: f.is_file() and not f.is_symlink()
        stage["claim"] = (claim.read_text(errors="replace").strip().splitlines() or [""])[0][:80] if real(claim) else None
        stage["asks_for_more"] = real(more)
        stage["finished"] = now()
        save()
        shutil.rmtree(work / ".session", ignore_errors=True)
        subprocess.run(["sbx", "stop", name], capture_output=True)
    if not rec["test"]:
        try:
            say("backup: " + backup.keep(rid))
        except Exception as e:
            say(f"NOT BACKED UP. {e} {getattr(e, 'stderr', None) or ''}")
    say(json.dumps({k: stage.get(k) for k in ("ended", "minutes_left", "claim", "asks_for_more", "usage_so_far")}))


if __name__ == "__main__":
    main()
