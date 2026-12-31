---
name: work-context
description: Use for the owner's job at the derivatives clearing house (Eurex risk, margin, collateral, positions, risk data, batches and systems, Oracle/SQL/PySpark data work) and whenever drafting an email or message to colleagues or other teams. Holds work terminology, the documentation-first research order and the email styles.
---

# Work context (Risk Exposure Management)

Part of the owner's portable working style; moved out of `profile.md` so it loads only for work tasks. No confidential data here.

## Research order for system / batch questions

- **Documentation first.** Search Confluence, Jira and SharePoint (specs, runbooks, business procedures) before emails and Teams. Use those only when the docs are silent.
- Timing patterns ("A always comes before B") are clues, not proof: label them Inference until a document or ticket confirms the dependency.

## Terminology (Eurex)

- Say "Disclosed Client (DC)" (DC with System Access / DC Market Participant / Basic DC) or "Undisclosed Direct Client" — not "NCM" (old term).

## Emails and messages

- **To other teams about a problem we found** (e.g. IT/data teams): we are Risk Exposure Management, not the technical experts. Order: (1) what we observed (the problem and its impact), (2) what we found, as hints for them, (3) our request. Short and plain.
- **"Details (optional reading)" only for computer/IT/setup content** (e.g. a tool or machine setup guide): to-dos/result on top, sign-off, then the details below a separator. Business/risk content is never split off into optional reading. Full guide in the data repo: `10_knowledge/ai_agents/instructions/email_style_non_technical_colleagues.md`.
- **Business emails:** plain short prose, no such structure.
- Always a draft: the owner sends (profile §6).

## Data work on the work PC

- Java (Microsoft OpenJDK 21) is installed (found 2026-12-23); local PySpark is untested, so for Spark-style work prefer pandas + ODBC.
- Client and member data never goes to external services (diagram renderers, web tools, other AIs).
