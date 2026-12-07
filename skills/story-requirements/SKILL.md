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

- One reference file per release, newest listed first:
  - `references/elo-sprint-5.2.md` — ELO Sprint 5.2 (13 entries; captured 2026-11-20 from the Jira CSV, all Done; released Oct 30, 2026)
  - `references/elo-sprint-5.1.md` — ELO Sprint 5.1 (23 entries; captured 2026-09-23 while in QA, statuses refreshed 2026-11-20: all Done)
  - `references/elo-sprint-5.0.md` — ELO Sprint 5.0 (released Sep 2026)
  - `references/elo-sprint-4.14.md` — 4.14 "SOC2 Phase II" (22 stories; incl. hotfixes 4640, 4645)
  - `references/elo-sprint-4.13.md` — 4.13 (38 stories)
  - `references/elo-sprint-4.12.md` — 4.12 (32 stories)
  - `references/elo-sprint-4.11.md` — 4.11 (39 stories)
  - `references/elo-sprint-4.10.md` — 4.10 (31 stories)
  - `references/elo-sprint-4.09.md` — 4.09 (69 stories)
  - `references/elo-sprint-4.08.md` — 4.08 (43 stories)
  - `references/elo-sprint-4.07.md` — 4.07 (12 stories)
  - 4.07–4.14 captured 2026-09-29 from two Jira CSV exports ("Jira", "2025"); tickets with no fix version are filed under the release they were worked in, and tickets closed without being built are recorded as such.
- `references/LAST_CAPTURED.md` — the latest sprint captured and the tickets read in the last run; the next capture starts after it and updates it.
- `references/release-notes.md` — the approved customer-facing "What's New" text per release (source for `_ReleaseNotes.cshtml` and any public notes). Verbatim as merged; no ticket numbers (same as the code — IDs stay in the story files); newest approved wording wins.
- Add future releases as their own story file (`references/elo-sprint-5.2.md`, …) and append their approved notes to `release-notes.md`; add a line here. A past release's entry is never rewritten into the new behaviour — the new release gets its own entry, and the old entry is trimmed of what is no longer true (see Maintaining it).

## Read it like a senior

An entry records what was agreed, not what the code does today. Before relying on one: check whether a newer release touched the same screen, setting or rule; check the code still matches (a quick grep of the entry's code touchpoints); and look for what the entry does not say: which ways of reaching the state it covers (import, duplicate, admin, app, portal), whether "checked in" means ever or currently, and which clients it applies to. Gaps like these are where two stories later disagree, so name them in your output as open points instead of filling them with a guess.

## How to use it

**Refinement.** Before estimating, search here for the story ID and for the feature area. If a prior story already built part of it, cite that entry — scope shrinks. If a prior entry conflicts with the new ask, flag it as a change, not a new build.

**Code review.** Pull the entry for the story the PR claims to implement; check the diff against its acceptance criteria and code touchpoints. A change that contradicts a *newer* entry for the same area is a regression.

**Peer testing / QA.** The entry's cases are the expected-pass list. Re-run them plus anything a newer entry added for the same screen.

**Regression / release test.** Feed the whole newest-release file in as the "what shipped" baseline; for older behaviour still in scope, use the older files but let the newest entry win on any overlap.

## Maintaining it

- Hard rule when adding stories (Phong, 2026-09-29): on conflict the newest **sprint** wins automatically and out-of-date knowledge is removed — the older entry loses the sentences that no longer hold and gets a one-line `Superseded by ELO-xxxx (release)` / `Superseded in part by …` pointer; the newer entry gets `Supersedes …`. Every such edit is listed in the capture report, never made silently. When an entry disagrees with the code base (script folder, file name), the code wins and the entry is corrected.
- Add a new story the moment its requirements are agreed (refinement) or when it ships; record `Release`, `Updated`, and `Status`.
- Keep entries in the shipped-behaviour voice ("Certificate button is disabled until the event ends"), not the ticket's wishlist voice.
- Do not delete a superseded entry outright — keep its ID, title and whatever still holds so the story stays findable, but remove the out-of-date behaviour from it and point to the newer story.
- Cross-link related stories with their IDs so a reviewer sees the whole cluster (e.g. booth stories 4369 ↔ 4579 ↔ 4601).
