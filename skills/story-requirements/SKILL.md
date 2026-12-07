---
name: story-requirements
description: "Look up shipped Eventleaf acceptance criteria, peer tests and superseded requirements by ticket ID, sprint or feature."
---

# Story Requirements Catalogue

The single place the team's agreed requirements live after a ticket ships, so they survive the ticket system and can be reused for refinement, review, peer testing and regression without re-reading every PDF.

Each entry is keyed by **story ID** and records what was *agreed and shipped* — the acceptance criteria and peer/QA test cases as they were at release time, plus the code touchpoints and any deferred follow-ups. This is a record of intent, not a live spec: it is only as current as its `Updated` date.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- When an entry decides an answer, check it against the current code; quality of the answer matters more than speed.
- Entries that state performance or stability expectations (largest event, timeouts, retries) are part of the acceptance, not optional notes.
- **No patches**: when one entry is found outdated, re-read the whole story area for the same drift before answering.

## The conflict rule (most important)

Requirements evolve. The same screen or behaviour can be specified by an early story and then changed by a later one. **When two entries conflict, the entry from the newest sprint wins** (Jira `Sprint`; no sprint → latest fix version; same sprint → later resolved/merged). Inside one ticket, the Peer Testing Instructions and the latest comments win over the description (Phong, 2026-11-20). Every entry carries its `Release`/sprint and `Updated` date exactly so this can be decided. When you rely on an entry, check whether a later sprint touched the same area and defer to it; note the supersession in your output.

## Layout

The catalogue is shared with Claude and lives in `.claude/skills/story-requirements/references/`; Codex reads it there and never edits it (AGENTS.md rule 9). The list of files, newest first, is the "Layout" section of `.claude/skills/story-requirements/SKILL.md`:

- `elo-sprint-<version>.md` — one story file per release.
- `LAST_CAPTURED.md` — the latest sprint captured and the tickets read in the last run.
- `release-notes.md` — the approved customer-facing "What's New" text per release (source for `_ReleaseNotes.cshtml` and any public notes). Verbatim as merged; no ticket numbers; newest approved wording wins.

## Read it like a senior

An entry records what was agreed, not what the code does today. Before relying on one: check whether a newer release touched the same screen, setting or rule; check the code still matches (a quick grep of the entry's code touchpoints); and look for what the entry does not say: which ways of reaching the state it covers (import, duplicate, admin, app, portal), whether "checked in" means ever or currently, and which clients it applies to. Gaps like these are where two stories later disagree, so name them in your output as open points instead of filling them with a guess.

## How to use it

**Refinement.** Before estimating, search here for the story ID and for the feature area. If a prior story already built part of it, cite that entry — scope shrinks. If a prior entry conflicts with the new ask, flag it as a change, not a new build.

**Code review.** Pull the entry for the story the PR claims to implement; check the diff against its acceptance criteria and code touchpoints. A change that contradicts a *newer* entry for the same area is a regression.

**Peer testing / QA.** The entry's cases are the expected-pass list. Re-run them plus anything a newer entry added for the same screen.

**Regression / release test.** Feed the whole newest-release file in as the "what shipped" baseline; for older behaviour still in scope, use the older files but let the newest entry win on any overlap.

## Maintaining it

Codex does not edit the catalogue; new entries and trims go through `capture-story-requirements`, which writes them as a proposal for Phong. The rules the catalogue follows:

- Hard rule when adding stories (Phong, 2026-09-29): on conflict the newest **sprint** wins automatically and out-of-date knowledge is removed — the older entry loses the sentences that no longer hold and gets a one-line `Superseded by ELO-xxxx (release)` / `Superseded in part by …` pointer; the newer entry gets `Supersedes …`. Every such edit is listed in the capture report, never made silently. When an entry disagrees with the code base (script folder, file name), the code wins and the entry is corrected.
- Add a new story the moment its requirements are agreed (refinement) or when it ships; record `Release`, `Updated`, and `Status`.
- Keep entries in the shipped-behaviour voice ("Certificate button is disabled until the event ends"), not the ticket's wishlist voice.
- Do not delete a superseded entry outright — keep its ID, title and whatever still holds so the story stays findable, but remove the out-of-date behaviour from it and point to the newer story.
- Cross-link related stories with their IDs so a reviewer sees the whole cluster (e.g. booth stories 4369 ↔ 4579 ↔ 4601).
