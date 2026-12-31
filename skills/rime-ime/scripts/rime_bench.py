"""Re-test Weasel/rime-ice candidate quality on the owner's own typing, without touching the live input method.

Copies %APPDATA%\\Rime to a temp folder, loads Weasel's rime.dll there, types test inputs and checks whether the
first candidate is exactly what the owner wrote. Test sets:
  personal - Chinese segments from the owner's Copilot chat messages (~/.copilot/session-store.db)
  terms    - config/term_cases.tsv (work and tech terms)
Report + history (local only, contains the owner's own text): %LOCALAPPDATA%\\rime_bench\\
Usage: python rime_bench.py            (needs: pip install pypinyin)
"""
import csv
import ctypes as C
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import winreg
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
USER = Path(os.environ["APPDATA"]) / "Rime"
OUT = Path(os.environ["LOCALAPPDATA"]) / "rime_bench"
STORE = Path.home() / ".copilot" / "session-store.db"


class Traits(C.Structure):
    _fields_ = [("data_size", C.c_int), ("shared_data_dir", C.c_char_p), ("user_data_dir", C.c_char_p),
                ("distribution_name", C.c_char_p), ("distribution_code_name", C.c_char_p),
                ("distribution_version", C.c_char_p), ("app_name", C.c_char_p),
                ("modules", C.c_void_p), ("min_log_level", C.c_int), ("log_dir", C.c_char_p),
                ("prebuilt_data_dir", C.c_char_p), ("staging_dir", C.c_char_p)]


class Composition(C.Structure):
    _fields_ = [("length", C.c_int), ("cursor_pos", C.c_int), ("sel_start", C.c_int),
                ("sel_end", C.c_int), ("preedit", C.c_char_p)]


class Candidate(C.Structure):
    _fields_ = [("text", C.c_char_p), ("comment", C.c_char_p), ("reserved", C.c_void_p)]


class Menu(C.Structure):
    _fields_ = [("page_size", C.c_int), ("page_no", C.c_int), ("is_last_page", C.c_int),
                ("highlighted_candidate_index", C.c_int), ("num_candidates", C.c_int),
                ("candidates", C.POINTER(Candidate)), ("select_keys", C.c_char_p)]


class Context(C.Structure):
    _fields_ = [("data_size", C.c_int), ("composition", Composition), ("menu", Menu),
                ("commit_text_preview", C.c_char_p), ("select_labels", C.c_void_p)]


def weasel_root():
    for view in (winreg.KEY_WOW64_32KEY, winreg.KEY_WOW64_64KEY):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Rime\Weasel", 0, winreg.KEY_READ | view) as k:
                return Path(winreg.QueryValueEx(k, "WeaselRoot")[0])
        except OSError:
            pass
    sys.exit("Weasel not installed")


def copy_user_dir(dst):
    def copy(src, d):
        try:
            if src.endswith(".gram"):
                os.link(src, d)  # 380 MB model: hard link instead of copy
            else:
                shutil.copy2(src, d)
        except OSError:
            pass  # files locked by the running Weasel (LOCK, logs) are not needed
    shutil.copytree(USER, dst, ignore=shutil.ignore_patterns("build", "sync", "LOCK", "*.bak-*"), copy_function=copy)


def personal_cases():
    from pypinyin import lazy_pinyin
    if not STORE.exists():
        return []
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    seen, cases = set(), []
    for (m,) in con.execute("select user_message from turns where user_message is not null"):
        m = re.sub(r"<[^>]+>.*?</[^>]+>", "", m, flags=re.S)
        for s in re.split(r"[^\u4e00-\u9fff]+", m):
            if 2 <= len(s) <= 14 and s not in seen:
                seen.add(s)
                cases.append(("".join(lazy_pinyin(s)).replace("ü", "v"), s))
    return cases


def term_cases():
    rows = (l.rstrip("\n").split("\t") for l in open(SKILL / "config" / "term_cases.tsv", encoding="utf-8"))
    return [(r[1], r[0]) for r in rows if len(r) == 2 and not r[0].startswith("#")]


def run(user_dir, sets):
    root = weasel_root()
    rime = C.CDLL(str(root / "rime.dll"))
    rime.RimeCreateSession.restype = C.c_size_t
    rime.RimeSelectSchema.argtypes = [C.c_size_t, C.c_char_p]
    rime.RimeSimulateKeySequence.argtypes = [C.c_size_t, C.c_char_p]
    rime.RimeGetContext.argtypes = [C.c_size_t, C.POINTER(Context)]
    rime.RimeFreeContext.argtypes = [C.POINTER(Context)]
    rime.RimeClearComposition.argtypes = [C.c_size_t]
    rime.RimeDestroySession.argtypes = [C.c_size_t]
    t = Traits()
    t.data_size = C.sizeof(Traits) - C.sizeof(C.c_int)
    t.shared_data_dir = str(root / "data").encode()
    t.user_data_dir = str(user_dir).encode()
    t.distribution_name = t.distribution_code_name = t.app_name = b"rime.bench"
    t.distribution_version = b"1"
    t.min_log_level = 2
    t.log_dir = b""  # empty = no log files (they stay locked until the process exits)
    rime.RimeSetup(C.byref(t))
    rime.RimeInitialize(C.byref(t))
    if rime.RimeStartMaintenance(1):
        rime.RimeJoinMaintenanceThread()
    sid = rime.RimeCreateSession()
    rime.RimeSelectSchema(sid, b"rime_ice")
    results = {}
    for name, cases in sets.items():
        res = []
        for keys, expected in cases:
            rime.RimeClearComposition(sid)
            rime.RimeSimulateKeySequence(sid, keys.encode())
            ctx = Context()
            ctx.data_size = C.sizeof(Context) - C.sizeof(C.c_int)
            cands = []
            if rime.RimeGetContext(sid, C.byref(ctx)):
                cands = [ctx.menu.candidates[i].text.decode() for i in range(ctx.menu.num_candidates)]
                rime.RimeFreeContext(C.byref(ctx))
            res.append({"keys": keys, "expected": expected, "top": cands[:3],
                        "rank": cands.index(expected) + 1 if expected in cands else None})
        results[name] = res
    rime.RimeDestroySession(sid)
    rime.RimeFinalize()
    return results


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sets = {"personal": personal_cases(), "terms": term_cases()}
    with tempfile.TemporaryDirectory(prefix="rime_bench_", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp) / "Rime"
        copy_user_dir(work)
        results = run(work, sets)

    today = dt.date.today().isoformat()
    hist = OUT / "history.csv"
    prev = {}
    if hist.exists():
        for row in csv.DictReader(open(hist, encoding="utf-8")):
            prev[row["set"]] = row
    lines = [f"# Rime candidate re-test {today}", "", "| set | cases | top-1 | top-1 % | previous |", "|---|---|---|---|---|"]
    new_rows = []
    for name, res in results.items():
        n, top1 = len(res), sum(r["rank"] == 1 for r in res)
        pct = round(100 * top1 / n, 1) if n else 0
        p = prev.get(name)
        lines.append(f"| {name} | {n} | {top1} | {pct} | {p['top1_pct'] + ' % (' + p['date'] + ')' if p else '-'} |")
        new_rows.append({"date": today, "set": name, "cases": n, "top1": top1, "top1_pct": pct})
    for name, res in results.items():
        lines += ["", f"## Misses: {name}", "", "| wanted | got (top 3) | rank |", "|---|---|---|"]
        lines += [f"| {r['expected']} | {' / '.join(r['top'])} | {r['rank'] or '-'} |" for r in res if r["rank"] != 1]
    report = OUT / f"report-{today}.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    new = not hist.exists()
    with open(hist, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "set", "cases", "top1", "top1_pct"])
        if new:
            w.writeheader()
        w.writerows(new_rows)
    print("\n".join(lines[:4 + len(results)]))
    print(f"\nreport: {report}")
    json.dump(results, open(OUT / f"results-{today}.json", "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
