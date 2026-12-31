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
- **Budget: `profile.md` ≤ 8,000 characters** (installer `-Check` prints the size). A new rule names what it replaces, shortens or moves to a skill. Narrow rules with a clear trigger (one domain, one tool) go into a skill instead (e.g. `work-context`, `rime-ime`).
- Update `_Last updated`.
- If the rule matters for ChatGPT, update the blocks in `chatgpt_custom_instructions.md` (each ≤ 1,500 chars). ChatGPT has no skills: keep the essentials of skill-only rules there.
- Never write confidential data (client/member names, credentials, internal hostnames, DSNs) into the working style — it travels to other machines.
- Do **not** also store the rule with the memory tool: the profile is installed on every machine, and duplicates drift apart. Memory is for facts that are not in the profile.

## 4. Install and (main machine only) release

- Run `install_user_instructions.ps1` in the folder you edited, then `-Check` (must be `up to date`, profile within budget, ChatGPT fields `(ok)`).
- **Main machine, "合并工作方法" (always before a release):** in the release clone (GitHub `earlSagrada/ai_working_style`) run `merge_pending.ps1 -Source <data repo>\10_knowledge\ai_agents\my_working_style` (dry run), then with `-Apply`. It pulls, copies new skills and files changed only on other machines into the source, and lists conflicts (changed on both sides) with a diff command — merge those by hand. Then merge each line of `pending_changes.md` into the source, delete the merged lines there, and commit.
- **Main machine, "发布工作方法":** merge first (above), then `build_release.ps1 -Notes "<one line: what changed>"`. It pulls the release repo, scans for confidential data, writes the release folder and a zip, then commits, tags `v<version>` and pushes. Commit the source change in the data repo.
- **Other machine:** append to `pending_changes.md`: `- YYYY-MM-DD | section | rule`. If the folder is a git clone: `git add -A; git commit -m "Pending: <rule>"; git push`. The main machine picks it up with `merge_pending.ps1` at its next release.
- **"更新我的工作方法"** on any machine with a clone: `git pull --ff-only` in the release folder, then the installer.
- **"安装我的工作方法":** run the installer of the folder at hand, then tell the owner to start a new chat. On the data repo machine, if the profile is not in your context at session start, do the same.

## 5. Report (Chinese)

What changed (quote the new rule), where, version, whether ChatGPT needs a manual paste, and "新对话生效".
