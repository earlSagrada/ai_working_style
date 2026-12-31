"""Recurring routines that must not depend on the owner's memory. Run at "收工" or on "到期检查".

Prints one line per routine: DUE / ok / n.a., with what to run. Read-only.
"""
import csv
import datetime as dt
import os
import subprocess

HOME = os.path.expanduser("~")
TODAY = dt.date.today()


def last_date(csv_path, column="date"):
    if not os.path.exists(csv_path):
        return None
    dates = [(r.get(column) or "")[:10] for r in csv.DictReader(open(csv_path, encoding="utf-8"))]
    dates = [d for d in dates if d]
    return dt.date.fromisoformat(max(dates)) if dates else None


def routine(name, last, every_days, how):
    if last is None:
        print(f"DUE   {name}: never run -> {how}")
        return
    nxt = last + dt.timedelta(days=every_days)
    state = "DUE  " if nxt <= TODAY else "ok   "
    print(f"{state} {name}: last {last}, next {nxt} -> {how}")


def source_folder():
    """Folder the installed profile came from (release clone or main source)."""
    p = os.path.join(HOME, ".copilot", "copilot-instructions.md")
    if not os.path.exists(p):
        return None
    for line in open(p, encoding="utf-8").readlines()[:3]:
        if "source:" in line:
            return os.path.dirname(line.split("source:")[1].split("|")[0].strip())
    return None


routine("Working-style review (monthly)",
        last_date(os.path.join(HOME, ".copilot", "working-style-reviews", "history.csv")), 30,
        'skill review-working-style ("复盘工作方法")')

rime = os.path.join(os.environ.get("APPDATA", ""), "Rime")
if os.path.isdir(rime):
    routine("Rime input method re-test (every 2 weeks)",
            last_date(os.path.join(os.environ.get("LOCALAPPDATA", ""), "rime_bench", "history.csv")), 14,
            'skill rime-ime: python ~/.copilot/skills/rime-ime/scripts/rime_bench.py ("复测输入法")')
else:
    print("n.a.  Rime input method re-test: Weasel not set up on this machine")

src = source_folder()
if src and os.path.exists(os.path.join(src, "VERSION")):
    pending = [l for l in open(os.path.join(src, "pending_changes.md"), encoding="utf-8") if l.startswith("- 20")]
    st = subprocess.run(["git", "-C", src, "status", "--porcelain", "--branch"], capture_output=True, text=True).stdout
    head, *rest = st.splitlines() or [""]
    dirty = [l for l in rest if l.strip()]
    ahead = "ahead" in head
    if dirty or ahead:
        print(f"DUE   Working-style changes on this machine not pushed ({len(dirty)} changed file(s), ahead={ahead})"
              f" -> commit + push in {src}")
    else:
        print(f"ok    Working-style release folder pushed; {len(pending)} pending line(s) wait for the main machine"
              ' ("合并工作方法" there runs merge_pending.ps1)')
elif src:
    print('n.a.  Main machine: before "发布工作方法", run merge_pending.ps1 from the release clone')
