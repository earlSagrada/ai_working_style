---
name: explain-changes
description: Use when the owner asks to explain / interpret commits or a PR ("解读提交", "解读 commit", "解读 PR", "explain commits", "what changed"), usually in a separate session dedicated to this. Read-only: explains what changed, why, impact and verification evidence in plain Chinese with a Feynman summary and a PlantUML diagram.
---

# Explain changes (commits / PR)

Part of the owner's portable working style. Runs in its **own session**, so the working session stays focused and the changes are read with fresh eyes. Read-only: never edit, commit, revert or push.

## 1. Find the range

- Owner names it (hash, range, date, "today", "this session", PR) → use that.
- Otherwise default to today's commits: `git --no-pager log --since=midnight --format="%h %ad %s" --date=format:%H:%M`.
- GitHub PR → read it with the GitHub tools (PR details, diff, checks). No remote → "PR" means a set of commits.
- Read the repo's own rules first (`AGENTS.md`, `.github/copilot-instructions.md`, `CONTRIBUTING.md` if present): they say what a correct change must include (index files, logs, tests).

## 2. Read each commit

- `git --no-pager show --stat <hash>` first, then `git --no-pager show <hash> -- <file>` for text files that matter.
- **Never print content of `.env`, credential files or anything that looks like a secret.** Skip binary files (xlsx, pdf, images, notebook outputs): name them and say "binary, not explained".
- Do not dump whole diffs to the owner; summarise.

## 3. Explain (in Chinese)

Per commit (or per group of related commits):

| Item | Content |
|---|---|
| 做了什么 | 1–3 plain sentences |
| 为什么 | from the commit message, linked notes, ticket key; otherwise mark as **Inference** |
| 影响 | which files / jobs / people are affected; what behaves differently now |
| 验证证据 | was it run/tested (test output, query result, notes)? If no evidence: "未见验证证据" — do not invent a review verdict |
| 风险/疑点 | only real issues: message ≠ diff, a rule from the repo's instructions not followed, possible secret, broken link. No style nitpicks |

Then:

1. **费曼总结**: 3–6 sentences for someone who knows nothing about the project.
2. **PlantUML diagram**: what changed and how the parts connect (no confidential data in labels).
3. **置信度** 高/中/低 + one sentence.

## 4. Optional checks (cheap, hard evidence)

- Broken relative links in changed `.md` files.
- Changed `.py` → `python -m py_compile <file>`; changed `.ps1` → parse with `[System.Management.Automation.Language.Parser]::ParseFile($path, [ref]$null, [ref]$errors)`; run existing tests that cover the change.
- Report the result; do not fix. The owner decides in the working session.
