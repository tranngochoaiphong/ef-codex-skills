---
name: business-knowledge
description: "Look up Eventleaf business decisions and their PR and ticket evidence when explaining product behavior or assessing a proposed change."
---

# Eventleaf business knowledge

`.claude/skills/business-knowledge/references/business-rules-from-prs.md` (shared with Claude, read-only for Codex) holds the product rules the team settled in review threads, grouped by product area. Every bullet carries its trace tag: who raised it (idea), who implemented it (PR author), PR, ticket and date.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- Before a rule decides an answer, confirm it still holds in the code on `origin/master`; a rule the code no longer follows is reported, not repeated.
- A product rule that would hurt performance (a full-event query on a hot page) or stability (a step that can fail silently) is flagged together with the rule.
- **No patches**: when one bullet in an area turns out wrong, re-read and re-verify the whole product-area section, then update it in one pass.

## How to use

1. Grep `.claude/skills/business-knowledge/references/business-rules-from-prs.md` for the screen, setting, report or flow in question and read the whole product-area section it sits in.
2. Also check the story catalogue (`.claude/skills/story-requirements/references/elo-sprint-*.md`) for the ticket ids involved. The catalogue holds what each ticket agreed; this file holds what review threads decided on top of it. When they disagree, the newer sprint / later PR wins; inside one ticket, its Peer Testing Instructions and latest comments win over the description (Phong, 2026-11-20); `.claude/knowledge/pr-lessons-2026/business_conflicts.md` lists the known disagreements still waiting for Phong.
3. When Phong questions a rule, open `.claude/knowledge/pr-lessons-2026/business_log.md`, find the row by PR and thread, and quote the original comment's cause and what the fix did. Read the code on `origin/master` before saying it still holds.
4. Quote the trace tag whenever a rule decides an answer, so the decision can be traced back to the person and PR.

## Keeping it current

New business decisions from later PRs go into the matching product-area section with the same trace tag; a decision that reverses an older bullet replaces it and notes `Supersedes: PR <n> (<person>, <date>)`. Only after Phong has decided. Codex does not edit `.claude/` (AGENTS.md rule 9): write the proposed bullet, its section and its trace tag in chat, and Phong applies it.
