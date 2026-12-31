---
name: review-working-style
description: Use for the monthly backward pass on the owner's working style ("复盘工作方法", "review working style"), for "到期检查" / due routines, and at "收工" to check what is due. Measures answer habits and owner corrections on real transcripts and proposes at most 5 evidence-backed edits to profile.md.
---

# Review the working style (backward pass) and due routines

Part of the owner's portable working style. The profile is **trained on real sessions, not piled up**: each session is a forward pass; the owner's corrections are the loss; this review is the backward pass. Idea: "Your AGENTS.md is a Neural Net" (kunchenguid), adapted.

## Due routines ("收工", "到期检查")

Run `python ~/.copilot/skills/review-working-style/scripts/due_checks.py`. For each `DUE` line: do it if it is safe and quick (re-test, review, push), otherwise put it in **你需要做的**. Covers: this monthly review, the rime re-test (every 2 weeks, skill `rime-ime`), unpushed working-style changes on a non-main machine. Add a routine here when a new recurring step appears.

## Monthly review ("复盘工作方法")

1. **Measure.** `python ~/.copilot/skills/review-working-style/scripts/habit_stats.py` (since the last review). It reads local transcripts (`~/.copilot/session-state/*/events.jsonl`), writes `~/.copilot/working-style-reviews/review-<date>.md` and a row in `history.csv`. Local only: it quotes the owner's messages. Compare with the previous rows: answer length, PlantUML share on short asks, 置信度 distribution (a review with no 低 at all is a warning sign), share of answers with 未验证 / 我替你做的决定 / 你需要做的, owner corrections, 高-then-corrected.
2. **Read the losses.** Open each listed correction and the answer before it (the heuristic over- and under-counts; check by hand). For each: which profile rule should have prevented it — missing, ignored, or wrong?
3. **Check rules that never fire.** For each rule in `profile.md`, did it matter in any session since the last review? Rules with no effect for two reviews are deletion or skill candidates.
4. **Evaluate new corpus items.** If the X archive is on this machine (`Desktop\x-tool\data\corpus\ai\INDEX.md`), read items added since the last review. They are other people's opinions: a practice becomes a candidate only if it addresses a loss seen in our own sessions.
5. **Propose ≤ 5 edits**, each one of: add / rewrite / delete / move to a skill. Each needs evidence from **≥ 2 sessions** (quote date + owner words) and keeps `profile.md` within its budget (installer `-Check` prints the size; a new rule names what it replaces). Narrow rules with a clear trigger become skills.
6. **Owner decides.** Show the proposals as a table (edit, evidence, expected effect). Apply only the accepted ones with skill `update-working-style`; record rejected ones in the review file so they don't come back without new evidence.

## Report (Chinese)

Metrics vs last review (table), the top losses, the proposals, and 未验证 (e.g. sessions on other machines are not in this machine's transcripts).
