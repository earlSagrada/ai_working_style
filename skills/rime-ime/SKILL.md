---
name: rime-ime
description: Use when the owner wants to set up, check, tune or re-test the Chinese input method Weasel (小狼毫) / rime-ice (雾凇拼音) — e.g. new machine setup ("装输入法", "设置小狼毫", "setup Rime"), the bi-weekly re-test ("检查输入法", "复测输入法"), candidates are wrong or a work term is missing ("候选词不对", "加词"), or a question about Microsoft Pinyin. Contains the config, an idempotent setup script, a re-test script and lessons learned.
---

# Weasel / rime-ice input method (setup, re-test, tuning)

Part of the owner's portable working style. Goal: the right word is the **first** candidate as often as possible, offline, without sending typed text anywhere.

## What the setup is (and why)

| Piece | File | Why |
|---|---|---|
| Weasel 0.18 + rime-ice (full pinyin `rime_ice`, plus double pinyin schemas) | installed by Weasel installer / `setup_rime.ps1` | open-source, offline, scriptable |
| Grammar model `wanxiang-lts-zh-hans.gram` (~380 MB, librime-octagram) | `%APPDATA%\Rime\` | ranks candidates by context; biggest win |
| Patch: grammar + work dictionary | `config/rime_ice.custom.yaml` → `rime_ice.custom.yaml` and each `double_pinyin*.custom.yaml` | official rime-ice grammar recipe values + `translator/dictionary: rime_ice.plus` |
| Upgrade-safe dictionary `rime_ice.plus` | `config/rime_ice.plus.dict.yaml` | imports `work_terms` first, then all rime-ice tables; survives rime-ice updates |
| Work and tech terms | `config/work_terms.dict.yaml` | terms missing from rime-ice or where the owner's history prefers one homophone |
| 9 candidates per page | `menu/page_size: 9` in `default.custom.yaml` | owner's preference |

Measured 2026-12-31 (first candidate exactly right), on the owner's own chat text: 70 % → 83 % (grammar model) → 84 % (work terms). Public tweet sample: 52 % → 70 %. Key latency unchanged (median 0.8 ms).

## New machine (or repair)

1. Owner to-do (admin): install Weasel from https://github.com/rime/weasel/releases.
2. `pip install pypinyin` (only needed for the re-test).
3. Run `scripts/setup_rime.ps1` (from the installed skill folder `~/.copilot/skills/rime-ime/`). It installs rime-ice into `%APPDATA%\Rime` if missing, downloads the grammar model, writes the config (backing up any differing file as `*.bak-<date>`), deploys and verifies. Re-runnable; `-Check` only verifies.
4. Run the re-test once (below) to get the machine's baseline.

## Re-test (every two weeks, or after any change / rime-ice update)

Nobody needs to remember the date: `due_checks.py` (skill `review-working-style`, run at "收工" / "到期检查") reads `history.csv` below and reports when the re-test is due.

`python scripts/rime_bench.py` → prints a table and writes `%LOCALAPPDATA%\rime_bench\report-<date>.md`, `history.csv`, `results-<date>.json`. These are **local only**: they contain the owner's own typed text.

Report to the owner: top-1 % per set vs previous run; if a set dropped by more than 2 points, investigate (rime-ice update? config lost? run `setup_rime.ps1 -Check`). From the misses, propose new `work_terms` entries **only** with evidence (see rules). Do not change the live config without the owner's OK.

## Adding a term

Line format in `work_terms.dict.yaml`: `word<TAB>pin yin syllables<TAB>weight`. Look up the competitor's weight in `%APPDATA%\Rime\cn_dicts\*.dict.yaml` and set just above it (or below, to only make it available as 2nd). Add the test case to `config/term_cases.tsv`. Test on a copy (the re-test script already uses a copy), then copy to `%APPDATA%\Rime\` (or re-run `setup_rime.ps1`) and redeploy. Commit the skill change in the `ai_working_style` repo.

Rules for what goes in:
- Boost a homophone only if the owner's own text clearly prefers it (e.g. 分支 4:0 分值, 收工 3:0 手工, 连上 3:0 脸上).
- Add terms that are missing or lose to rare/nonsense words (行权 lost to 姓全, 数据血缘 to 数据学院).
- Do **not** force a term above a common everyday word (视图/试图, 解密/揭秘, 主键/逐渐): it hurts normal writing; Rime learns after one pick.
- 再/在, 他/它, 的/得/地 errors are left to the grammar model and self-learning.

## Lessons learned

- **Never experiment on the live config.** Copy `%APPDATA%\Rime` (skip `build`, `sync`, `LOCK`) and load Weasel's own `rime.dll` via ctypes (`RimeSetup/Initialize/StartMaintenance/SimulateKeySequence/GetContext`); the copy deploys itself. Hard-link the `.gram` instead of copying.
- **Benchmark with the owner's own text**, not invented sentences: Chinese segments from `~/.copilot/session-store.db` (user messages), pinyin via pypinyin. Count wins **and** losses, not only the net score. Some "misses" are the owner's own typos or pypinyin polyphone errors (重连 = chong lian).
- `WeaselDeployer.exe /deploy` always deploys the real user folder (ignores an overridden `APPDATA`) and returns before the build finishes: wait ~60 s, then verify `build\<schema>.schema.yaml`.
- librime keeps log files open until the process exits: set `log_dir` to an empty string in the test harness.
- robocopy retries locked files forever by default: always `/R:0 /W:0`.
- A dictionary named `rime_ice.<something>` keeps using the existing `rime_ice.userdb` (learned history is kept); verified: no new userdb appeared.
- In `import_tables` the topmost table wins for duplicate entries, so `work_terms` goes first.
- Do not patch `rime_ice.dict.yaml` or schema files directly: rime-ice updates overwrite them. Use `*.custom.yaml` and the `rime_ice.plus` dictionary.
- **Cloud AI for candidates (e.g. Jev, seen in bookmarks 2026-09) was rejected:** 0.07–1.5 s per call vs a few ms needed per key, and it would send every keystroke context (client/member data) to an external service. The local grammar model solves the same problem.
- **Microsoft Pinyin:** no plugin API. Self-learning, dynamic ranking, EUDP and extra domain lexicons are already on (`HKCU\Software\Microsoft\InputMethod\Settings\CHS`). Keep "Cloud Candidate" off (sends input to Microsoft). Use Weasel as the main IME.

## Undo

Delete `rime_ice.custom.yaml` and the `double_pinyin*.custom.yaml` files (or only their `translator/dictionary` line to drop just the work terms), remove `menu/page_size` from `default.custom.yaml`, then Weasel tray menu → 重新部署.
