#!/usr/bin/env python3
"""Add up the token usage recorded in Claude Code session logs and price it at list prices.

Usage: token_cost.py MAIN_SESSION.jsonl [HELPER_TRANSCRIPT.jsonl ...] --price NAME=in,out,read,write5m,write1h
                     [--phases "HH:MM=label,..."] [--tz-offset -8]

Reads only the usage counters, model names and timestamps of each response (never the text). A response
that was logged in several pieces is counted once (by its message id, keeping the largest counters).
Prices are per million tokens and come from the command line; a response whose model has no --price is
reported as unpriced, and the model names found in the logs are printed so that nothing is priced by guesswork.
"""
import json, sys, datetime, collections

# Prices are given on the command line, one --price per model name as it appears in the logs:
#   --price NAME=input,output,cache_read,cache_write_5m,cache_write_1h     (dollars per million tokens)
PRICES = {}
WEB_SEARCH = 10.00 / 1000          # dollars per web search request, when the logs record any


def price_for(model):
    for k, v in PRICES.items():
        if model.startswith(k):
            return v
    return None


def read(path):
    """message id -> record, for every assistant response with usage counters in one log file"""
    out = {}
    for line in open(path, errors="replace"):
        try:
            e = json.loads(line)
        except Exception:
            continue
        m = e.get("message") if isinstance(e, dict) else None
        if not isinstance(m, dict) or m.get("role") != "assistant" or not isinstance(m.get("usage"), dict):
            continue
        u, mid = m["usage"], m.get("id") or e.get("uuid")
        cc = u.get("cache_creation") or {}
        rec = {
            "model": m.get("model", "?"), "t": e.get("timestamp", ""),
            "in": u.get("input_tokens", 0) or 0, "out": u.get("output_tokens", 0) or 0,
            "read": u.get("cache_read_input_tokens", 0) or 0,
            "w5": cc.get("ephemeral_5m_input_tokens", 0) or 0, "w1h": cc.get("ephemeral_1h_input_tokens", 0) or 0,
            "wtotal": u.get("cache_creation_input_tokens", 0) or 0,
            "search": (u.get("server_tool_use") or {}).get("web_search_requests", 0) or 0,
            "sidechain": bool(e.get("isSidechain")),
        }
        if rec["w5"] + rec["w1h"] == 0 and rec["wtotal"]:
            rec["w5"] = rec["wtotal"]                       # no breakdown logged: price at the 5-minute rate
        old = out.get(mid)
        if old is None or rec["out"] >= old["out"]:
            out[mid] = rec
    return out


def cost(r):
    p = price_for(r["model"])
    if p is None:
        return None
    return (r["in"] * p[0] + r["out"] * p[1] + r["read"] * p[2] + r["w5"] * p[3] + r["w1h"] * p[4]) / 1e6 + r["search"] * WEB_SEARCH


def total(records):
    t = collections.Counter()
    for r in records:
        for k in ("in", "out", "read", "w5", "w1h", "search"):
            t[k] += r[k]
        c = cost(r)
        if c is None:
            t["unpriced"] += 1
        else:
            t["cost"] += c
        t["n"] += 1
    return t


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--price="):
            name, _, nums = a[len("--price="):].partition("=")
            PRICES[name] = tuple(float(x) for x in nums.split(","))
    opt = {a.split("=", 1)[0]: (a.split("=", 1)[1] if "=" in a else "") for a in sys.argv[1:] if a.startswith("--") and not a.startswith("--price=")}
    off = datetime.timedelta(hours=float(opt.get("--tz-offset", "-8")))
    main_recs = read(args[0])
    helpers = [(p, read(p)) for p in args[1:]]
    seen = set(main_recs)
    rows = []
    recs = [r for r in main_recs.values() if not r["sidechain"]]
    side = [r for r in main_recs.values() if r["sidechain"]]
    phases = [x.split("=", 1) for x in opt.get("--phases", "").split(",") if "=" in x]
    def local(r):
        return datetime.datetime.fromisoformat(r["t"].replace("Z", "+00:00")).replace(tzinfo=None) + off if r["t"] else None
    if phases:
        day0 = min(local(r) for r in recs if r["t"]).date()
        bounds = []
        for hm, label in phases:
            h, m = map(int, hm.split(":")); bounds.append((datetime.datetime.combine(day0, datetime.time(h % 24, m)) + datetime.timedelta(days=h // 24), label))
        for i, (start, label) in enumerate(bounds):
            end = bounds[i + 1][0] if i + 1 < len(bounds) else datetime.datetime.max
            rows.append((label, total([r for r in recs if r["t"] and start <= local(r) < end])))
    else:
        rows.append(("main session", total(recs)))
    if side:
        rows.append(("helper responses logged inside the main file", total(side)))
    for p, d in helpers:
        fresh = [r for k, r in d.items() if k not in seen]
        seen.update(d)
        rows.append((p.split("/")[-1], total(fresh)))
    models = collections.Counter(r["model"] for r in main_recs.values())
    for _, d in helpers:
        models.update(r["model"] for r in d.values())
    ts = sorted(local(r) for r in recs if r["t"])
    print("models seen (responses):", dict(models))
    print("main session spans", ts[0], "to", ts[-1], "(local time)")
    hdr = ("part", "responses", "input", "cache write 5m", "cache write 1h", "cache read", "output", "searches", "cost $")
    print("\t".join(hdr))
    grand = collections.Counter()
    for label, t in rows:
        grand.update(t)
        print("\t".join([label, str(t["n"]), str(t["in"]), str(t["w5"]), str(t["w1h"]), str(t["read"]), str(t["out"]), str(t["search"]), f"{t['cost']:.2f}" + (f" (+{t['unpriced']} unpriced)" if t["unpriced"] else "")]))
    print("\t".join(["TOTAL", str(grand["n"]), str(grand["in"]), str(grand["w5"]), str(grand["w1h"]), str(grand["read"]), str(grand["out"]), str(grand["search"]), f"{grand['cost']:.2f}"]))


main()
