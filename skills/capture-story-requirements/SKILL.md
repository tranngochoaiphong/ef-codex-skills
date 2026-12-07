---
name: capture-story-requirements
description: "Capture or refresh exported Eventleaf tickets in the local story catalogue and resolve conflicting requirements by sprint order."
---

# Capture story requirements

Turns ticket exports into catalogue entries for `.claude/skills/story-requirements/references/`, without silently rewriting what an earlier release agreed.

The catalogue is shared with Claude and Codex does not edit `.claude/` (AGENTS.md rule 9). So this skill writes nothing into the catalogue: every new entry, trim, `Superseded by` / `Supersedes` line, `LAST_CAPTURED.md` update, Layout line and `release-notes.md` change goes into one proposal file, `D:\Phong\Jolly Tech\Development\{Sprint name}\Capture_<first ID>_proposal.md`, one block per edit with the target file, the exact old text (or "new entry") and the exact new text. Phong applies it. This skill is self-contained: it reads the catalogue files as plain data and does its own conflict analysis. The one rule it relies on is stated here: when two entries describe the same behaviour differently, the entry from the newest sprint wins, and the older entry is trimmed so it no longer states the out-of-date behaviour (Phong's standing decision, 2026-09-29).

Capture like a senior BA who knows the next person to read the entry will build or test against it: record the behaviour that actually shipped (comments beat the description), the settings and paths it applies to and the ones explicitly excluded, the reversals agreed (undo, cancel, check out), and which clients it covers (admin, Attendee Portal, Guide app, Check-in app). An entry that says "attendee must be checked in" without saying *ever* or *currently*, and through which paths, is how two later features end up disagreeing.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- **Quality**: every entry is complete (story, acceptance and peer-test cases, PRs, code touchpoints) and checked against the code that shipped, not only the ticket text.
- **Stability of the catalogue**: no two entries may contradict each other after an edit.
- Record performance and stability expectations the ticket or its comments state (largest event, timeouts, retries) in the entry.
- **No patches**: after adding or changing any entry, run the conflict check over the whole catalogue again, not only the entries you touched.

## Chat title

When the export covers a single ticket, rename the chat to `<ticket ID> <summary exactly as in Jira, tags included>`, e.g. `ELG-451 (IMP)(SOC2) Add 2FA support`, using `set_session_title` with `session_id: "self"`. For several tickets, use a short topic instead, e.g. `Sprint 5.1 story capture`.

## Rule that overrides everything else

**On conflict the newest sprint always wins, and knowledge that is out of date is removed** (Phong's standing decision, 2026-09-29 — no need to ask per conflict). Concretely:
- **Newest sprint** decides, not capture order and not the ticket number: order by Jira `Sprint` (e.g. ELO Sprint 5.1 > ELO Sprint 5.0 > ELO Sprint 4.14 > ELO 4.13); a ticket with no sprint uses its latest `Fix versions`; when sprint and fix version disagree (hotfix tagged to an older version, several fix versions), the sprint wins; two stories in the same sprint → the later `Resolved` date / later merged PR wins. A 4.x ticket captured today never overrides a 5.x entry; the 4.x entry is written already trimmed.
- In the older entry, delete the sentences that state the old behaviour and put one line in their place: `Superseded by ELO-xxxx (release)` (whole behaviour replaced) or `Superseded in part by ELO-xxxx (release) — <what changed>`. Keep the entry itself (ID, title, what still holds) so the story ID stays findable.
- In the newer entry add `Supersedes ELO-yyyy (release) — <what>`.
- **Inside one ticket** (Phong, 2026-11-20): the Peer Testing Instructions and the latest comments win over the description and over earlier comments or mockups (ELO-4421: the early mock said a photo opens in a new tab, Peer Testing and the code use a modal). When the latest comment changes a case the Peer Testing still states (ELO-4652 override defaults), the latest comment wins if the code agrees; say so in the entry.
- Facts about the codebase (script folders, file names, flags) are checked against the repo; when the catalogue and the code disagree, the code wins and the entry is corrected.
- The final message lists every conflict and every edit made to an existing entry, even if the answer is "none".

## Inputs

- One or more ticket exports. Jira **CSV** (all fields): repeated headers (`Comment`, `Fix versions`, `Sprint`, link columns) break `Import-Csv` — read with Python `csv.reader`, group columns by header name, and write one text file per issue key with Summary, Type, Status, Fix versions, Sprint, links, Description, Peer/QA Testing Instructions and all comments; drop the `Custom field (Development)` JSON, the boilerplate "Testing Requirements" and "Automation for Jira" comments. Tickets can carry credentials (test IdPs, sandboxes) — never copy them. Jira PDFs export fine with `pypdf` (`PdfReader(f).pages[i].extract_text()`); write the text to the scratchpad, one file per story ID, and read those. Screenshots inside the PDF are not needed unless the text refers to them for the agreed behaviour.
- The release the tickets belong to (Jira `Fix versions` / `Sprint` field; ask only if it is missing from every ticket).
- Session title: once the exports are read, rename this chat session with `mcp__ccd_session_mgmt__set_session_title` (`session_id: "self"`; load it via ToolSearch if deferred). One ticket → `<TICKET-ID> <ticket title>` (title exactly as on the ticket); several → `Capture <ID>, <ID>, ...` (first five IDs, then `+n more`). If the tool is unavailable or the rename is declined, carry on without it.
- Optionally a release-note PR number or link.

## Steps

0. **Start from the marker** — read `.claude/skills/story-requirements/references/LAST_CAPTURED.md` for the latest sprint captured and the tickets already read; at the end of the run, propose its update with the new latest sprint, the last ticket update date and the ticket list.

1. **Extract per ticket** — ID, title, type, priority/severity/business value, status at export, assignee, PR numbers (grep `git log master --grep="ELO[- ]*NNNN"` since the previous release), reporters/testers, Description, every Peer/QA Testing Instruction, and **all comments**. Comments matter more than the description: the agreed behaviour is usually decided there (scope cut, wording, "by design", follow-up tickets created).
2. **Distil the shipped behaviour** — write in the catalogue voice ("Certificate button is disabled until…"), not the wishlist voice. Record: agreed scope and what was explicitly excluded, acceptance/peer-test cases, "known / accepted" items, follow-up tickets created from testing, and code touchpoints from `git show --stat` of the merged PRs. Keep the `Type · Release · Status · PR · Assignee` line; `Status` is the ticket state at capture, say so.
3. **Conflict check (before writing anything into an old file)** — for each new story, search every existing `.claude/skills/story-requirements/references/elo-sprint-*.md` for overlap:
   - same story ID (re-export of a ticket already captured),
   - story IDs the new ticket links to (clones, relates, duplicates, "supersedes"),
   - the same screen / page / report / email / API endpoint / setting name,
   - the same files in a `Code` line.
   For each overlap decide which of three it is:
   - **Extension** — new adds behaviour, old still true as written. Cross-link both ways; no user decision needed.
   - **Same-ID refresh** — same ticket, newer export. Diff the two; list what changed (status, new issues, scope change). If only status/testers changed, update in place. If the agreed behaviour changed, treat as a conflict.
   - **Conflict** — old says X, new says Y for the same thing (a filter removed, a default changed, a message reworded, a rule reversed, an option renamed, a flow rerouted). Quote both, then resolve by sprint order as in the rule above.
4. **Write the entries** into the proposal, for the release's file (a new `elo-sprint-<ver>.md` starts from the previous file's header; propose its line for the Layout list in `.claude/skills/story-requirements/SKILL.md`, newest first, so readers find it). Apply the conflict resolutions: trim the older entry and add the `Superseded by` / `Supersedes` lines; add one-line cross-links for Extensions. A ticket closed without being built still gets a short entry saying so and what shipped instead — refinement needs to know it was asked before.
5. **Release note** — if a release-note PR is given or found (`git log --grep="release note"`), copy the merged wording verbatim into the proposal for `release-notes.md` with the PR number, author, approver, merge date and the line-to-story mapping; list which stories were deliberately left out. Never paraphrase and never invent wording; if no PR exists, write a short "not yet approved" stub.
6. **Report** (final message) — the proposal file's path, then the format below. Phong can still overrule any single resolution; if he does, apply exactly that.

## Conflict report format

One line per conflict, in a list, newest sprint's entry first. Each line names both story IDs and sprints, quotes the two sentences that disagreed, says what the practical difference is, and states what was done to the older entry (trimmed + `Superseded by`, or corrected against the code). If there are none, say "No conflicts with existing entries" explicitly.

Example:

- **ELO-4657 (5.1) vs ELO-2710 (4.x)** — old: "Reminder can be limited to people registered after a date"; new: "Registration Date Range is disabled with 'This option is now legacy…'". The filter can no longer be set on new reminders. Done: ELO-2710's filter description removed, replaced by "Superseded by ELO-4657 (5.1) — Registration Date filter is legacy/read-only".

## What not to do

- Do not merge two releases' entries into one "current" entry — one entry per story per release.
- Do not edit an older entry silently; every trim is listed in the report.
- Do not let an older sprint override a newer one because it was captured later.
- Do not carry ticket numbers into any customer-facing wording copied into `release-notes.md`.
- Do not skip the report because the batch is large; a table of "no overlap" stories is fine, the conflicts still get their own lines.
