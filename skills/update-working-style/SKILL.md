---
name: update-working-style
description: Use when the owner states a new lasting preference about how the AI should work ("以后都…", "记住这个习惯", "add this to my working style", "from now on …"), asks to change or show the working style, or asks to publish a new release of it ("发布工作方法", "release working style"), to update/install it from the release ("更新我的工作方法", "安装我的工作方法"), or to merge changes from another machine ("合并工作方法"). Edits profile.md at its source, re-installs it, and on the main machine builds a new release.
---

# Update my working style

Part of the owner's portable working style. One source (`profile.md`), installed copies on each machine, and a release folder for machines without the data repo.

## 1. Find where you are

Read the header line of `~/.copilot/copilot-instructions.md`: `<!-- source: <path>\profile.md | version: <v> -->`.

| `<path>` contains | You are on | Edit |
|---|---|---|
| no `VERSION` file (data repo folder `10_knowledge\ai_agents\my_working_style`) | **main machine** (source) | `profile.md` there |
| a `VERSION` file (release folder / unzipped release) | **other machine** | `profile.md` in the release folder, and log the change in `pending_changes.md` there |

## 2. Decide whether it is lasting

Lasting = applies to future work in general ("always", "from now on", a rule about format, tone, safety, tools). One-off instructions for the current task are **not** added. If unsure, ask once.

## 3. Edit

- Put the rule in the matching section of `profile.md` (language, answer shape, truthfulness, verification, ambition, permissions, writing, environment, lazy automation, sessions). Rewrite an existing rule rather than adding a contradicting one. One or two lines, actionable.
- Update `_Last updated`.
- If the rule matters for ChatGPT, update the blocks in `chatgpt_custom_instructions.md` (each ≤ 1,500 chars).
- Never write confidential data (client/member names, credentials, internal hostnames, DSNs) into the working style — it travels to other machines.
- Store the rule with the memory tool too (if available).

## 4. Install and (main machine only) release

- Run `install_user_instructions.ps1` in the folder you edited, then `-Check` (must be `up to date`, ChatGPT fields `(ok)`).
- **Main machine:** run `build_release.ps1 -Notes "<one line: what changed>"`. It pulls the release repo (GitHub `earlSagrada/ai_working_style`, private), scans for confidential data, writes the release folder and a zip, then commits, tags `v<version>` and pushes. Commit the source change in the data repo.
- **Other machine:** append to `pending_changes.md`: `- YYYY-MM-DD | section | rule`. If the folder is a git clone: `git add -A; git commit -m "Pending: <rule>"; git push`. Tell the owner the main machine will pick it up at its next release ("合并工作方法": merge each pending rule into the source profile.md, delete the merged lines in the release folder, then build).
- **"更新我的工作方法"** on any machine with a clone: `git pull --ff-only` in the release folder, then the installer.

## 5. Report (Chinese)

What changed (quote the new rule), where, version, whether ChatGPT needs a manual paste, and "新对话生效".
