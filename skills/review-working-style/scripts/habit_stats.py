"""Measure answer habits and owner corrections from local Copilot transcripts (the "backward pass" input).

Reads ~/.copilot/session-state/<id>/events.jsonl (the cloud session store has no turn text).
Writes ~/.copilot/working-style-reviews/review-<date>.md and appends one row to history.csv.
Local only: the report quotes the owner's own messages.

    python habit_stats.py                 # since the last review (or the last 30 days)
    python habit_stats.py --since 2026-12-23
"""
import argparse
import collections
import csv
import datetime as dt
import glob
import json
import os
import re

HOME = os.path.expanduser("~")
LOGS = os.path.join(HOME, ".copilot", "session-state", "*", "events.jsonl")
OUT = os.path.join(HOME, ".copilot", "working-style-reviews")
CONF = re.compile(r"置信度[^高中低\n]{0,20}([高中低])")
# Owner messages that push back on the previous answer.
CORRECTION = re.compile(r"不对|错了|没有?解决|还是(?:不|没|需要)|又出现|又是|为什么(?:只|没|不|要|会)|不是我|请取消|不止|我以为|看不懂|不懂|没告诉我|没有内容")


def turns():
    for path in glob.glob(LOGS):
        cur = None
        for line in open(path, encoding="utf-8"):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            t, d = e.get("type"), e.get("data", {})
            if t == "user.message":
                if cur:
                    yield cur
                cur = {"ts": e["timestamp"][:10], "user": d.get("content", ""), "msgs": [], "final": ""}
            elif cur is None:
                continue
            elif t == "assistant.message" and (d.get("content") or "").strip():
                cur["msgs"].append(d["content"])
            elif t == "session.task_complete":
                cur["final"] = (cur["msgs"][-1] if cur["msgs"] else "") + "\n" + (d.get("summary") or "")
        if cur:
            yield cur


def collect(since):
    rows, seen = [], set()
    for r in turns():
        if r["ts"] < since or r["user"].startswith("<side") or not r["user"].strip():
            continue
        r["final"] = r["final"] or (r["msgs"][-1] if r["msgs"] else "")
        key = (r["ts"], r["user"][:200])  # forked sessions repeat the same turns
        if not r["final"] or key in seen:
            continue
        seen.add(key)
        m = CONF.search(r["final"])
        r["conf"] = m.group(1) if m else "-"
        rows.append(r)
    rows.sort(key=lambda r: r["ts"])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    hist = os.path.join(OUT, "history.csv")
    since = a.since
    if not since and os.path.exists(hist):
        old = list(csv.DictReader(open(hist, encoding="utf-8")))
        today = [r for r in old if r["date"] == dt.date.today().isoformat()]
        earlier = [r for r in old if r["date"] != dt.date.today().isoformat()]
        since = today[-1]["since"] if today else (earlier[-1]["date"] if earlier else None)
    since = since or (dt.date.today() - dt.timedelta(days=30)).isoformat()
    rows = collect(since)
    n = len(rows)
    if not n:
        print(f"No turns since {since}.")
        return
    lens = sorted(len(r["final"]) for r in rows)
    has = lambda p: sum(bool(re.search(p, r["final"])) for r in rows)
    conf = collections.Counter(r["conf"] for r in rows)
    short_ask = [r for r in rows if len(r["user"]) < 40]
    short_long = sum(len(r["final"]) > 800 for r in short_ask)
    corrections = [(prev, r) for prev, r in zip(rows, rows[1:]) if CORRECTION.search(r["user"][:400])]
    high_then_corrected = [(p, r) for p, r in corrections if p["conf"] == "高"]
    m = {
        "date": dt.date.today().isoformat(), "since": since, "answers": n,
        "median_len": lens[n // 2], "p90_len": lens[int(n * 0.9)],
        "plantuml_pct": round(100 * has("plantuml") / n), "unverified_pct": round(100 * has("未验证") / n),
        "decisions_pct": round(100 * has("替你做的决定") / n), "handoff_pct": round(100 * has("你需要做的") / n),
        "conf_high": conf["高"], "conf_mid": conf["中"], "conf_low": conf["低"],
        "short_ask_long_answer": f"{short_long}/{len(short_ask)}",
        "corrections": len(corrections), "high_then_corrected": len(high_then_corrected),
    }
    old = list(csv.DictReader(open(hist, encoding="utf-8"))) if os.path.exists(hist) else []
    with open(hist, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(m), extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows([r for r in old if r.get("date") != m["date"]] + [m])
    table = ["| metric | value |", "|---|---|"] + [f"| {k} | {v} |" for k, v in m.items() if k not in ("date", "since")]
    lines = [f"# Working-style review {m['date']} (turns since {since})", ""] + table
    lines += ["", "## Owner corrections (loss signal; a rule change needs the same pattern in >= 2 sessions)", ""]
    for p, r in corrections:
        lines.append(f"- {r['ts']} after answer with 置信度 {p['conf']}: {r['user'][:160].replace(chr(10), ' ')}")
    lines += ["", "## 高 then corrected (calibration misses, check each by hand)", ""]
    lines += [f"- {r['ts']}: {r['user'][:160].replace(chr(10), ' ')}" for _, r in high_then_corrected] or ["- none"]
    report = os.path.join(OUT, f"review-{m['date']}.md")
    open(report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(table))
    print(f"\n{len(corrections)} correction(s), {len(high_then_corrected)} after 高; report: {report}")


if __name__ == "__main__":
    main()
