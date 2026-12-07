# Refinement best practices

Reference for the ticket-refinement skill. Read the sections you need; the question catalogue is the one to walk through systematically.

## Contents

1. What refinement is for
2. INVEST checklist
3. Definition of Ready checklist
4. Question catalogue (by category)
5. Writing good acceptance criteria
6. Splitting patterns for large stories (incl. when a story should be an Epic)
7. Estimation pitfalls
8. Why Story Points (and the anchor)

---

## 1. What refinement is for

Refinement (grooming) is the conversation *before* commitment. Its output is not a design document; it is:

- a **shared understanding** of the problem and the intended outcome,
- the **smallest set of decisions** still needed from the product side,
- a **sized** story the team is willing to pull into a sprint.

A good refinement pack lets the PO answer questions asynchronously and lets the team skip the "what does this even mean" part of planning. It surfaces the things that would otherwise be discovered on day 3 of the sprint.

Two failure modes to avoid:

- **Rubber-stamping**: restating the ticket in nicer words and attaching a number. The code was not read; nothing was learned.
- **Over-engineering**: writing the technical design, choosing patterns, listing every method to change. That is the developer's job *during* the sprint, and it goes stale the moment a question is answered differently than assumed.

## 2. INVEST checklist

| Letter | Question to ask | Typical failure in this codebase |
|---|---|---|
| **I**ndependent | Can this ship without another unfinished ticket? | Depends on a schema change or a shared component another ticket is also changing |
| **N**egotiable | Is the ticket describing the *outcome* rather than prescribing the *implementation*? | Ticket says "add a column X and a dropdown Y" — but the real need is unclear, so the dropdown may be wrong |
| **V**aluable | Is the "so that" clear and does a user/PO care? | Pure refactor tickets with no stated benefit; "nice to have" with no owner |
| **E**stimable | Does the team know enough to size it within one bucket? | Unknown third-party behaviour, unexplored legacy code, missing mock-up |
| **S**mall | Fits in a sprint with room to spare (≤ 5 points here)? | "Rework the registration flow" |
| **T**estable | Can QA write a pass/fail test for each AC without asking the developer? | ACs like "should work correctly", "should be fast" |

Mark each letter ✅ or ⚠️ in the pack; a ⚠️ almost always corresponds to an open question or a split proposal.

## 3. Definition of Ready checklist

This is the team's **Definition of Ready for Development** (agreed Sep 2026). A story is READY when all seven hold. Use exactly these seven as the checkboxes in the pack, in this order and wording — the PO recognises them.

- [ ] **User goal in one sentence: who, what, why**
- [ ] **Acceptance criteria that pass or fail clearly**
- [ ] **Out of scope written down**
- [ ] **Mockup or screenshot reference for any UI change**
- [ ] **Dependencies (other tickets, APIs, data migration, third parties) resolved or scheduled**
- [ ] **Story Points**
- [ ] **No open questions in the comments**

What to look at under each box (these are the checks, not extra boxes):

- *User goal* — role, capability and outcome are all present; "so that" is not a restatement of "I want".
- *Acceptance criteria* — numbered, each one testable by QA without asking the developer (Given/When/Then or equivalent); negative cases and error behaviour stated; business rules and affected roles/permissions named.
- *Out of scope* — what this ticket deliberately does not do, including the "second location" (event vs. session, web vs. app) when only one is meant.
- *Mockup* — a mock-up, screenshot, or an explicit "reuse the pattern from screen X" for every touched screen, dialog, email or badge.
- *Dependencies* — other tickets, APIs, data migration / deploy scripts, third parties: each either done, or scheduled in an earlier sprint. Data impact (new fields, backfill, script) is known.
- *Story Points* — a number is on the ticket, ≤ 5, or a split / Epic is agreed (see §6 and §8).
- *No open questions in the comments* — read the ticket's comment thread, not only the description. Any question asked there without an answer, or any "we'll decide later", fails this box. Questions raised by the pack are also open until answered or converted into assumptions the PO has accepted.

Verdicts:

- **READY** — all boxes ticked.
- **READY WITH ASSUMPTIONS** — every unticked box is covered by a suggested default in the questions section, and none of the defaults would move the estimate across a bucket. The team can start if the PO confirms the defaults.
- **NOT READY** — at least one answer would change scope, design or estimate bucket, or the ticket text itself is missing/unreadable.

## 4. Question catalogue

Walk every category. Only *keep* a question if the answer would change scope, design or estimate; otherwise it is a note or nothing. Each kept question gets a *why it matters* and a *suggested default*.

### Requirement / scope

- What problem does this solve — what is the user unable to do today? (If the ticket has only a solution, ask for the problem.)
- Which user roles is this for? Admin, organiser, attendee, on-site staff, API consumer?
- Which levels/contexts does it apply to? (Event vs. session, single event vs. all events, one tenant vs. all tenants.) The ticket usually names one; the code often has two.
- Is anything explicitly out of scope? Should we assume the smallest interpretation?
- Is there an existing feature this should behave "like"? Which exact screen/flow, and are *all* of its behaviours wanted?
- Is this replacing existing behaviour or adding alongside it? What happens to the old path?

### Business rules

- What are the valid values / limits / formats? (Max length, allowed characters, min/max counts, date ranges.)
- What happens on the negative path — validation failure, missing related data, conflicting state?
- Are there ordering or timing rules? (Before/after registration closes, before/after payment, cut-off dates, time zone of the cut-off.)
- Who can override or bypass the rule, and is that audited?
- Does the rule apply retroactively to existing records?

### UI / UX

- Where exactly does this live — which menu path, which screen, which position on the screen?
- Is there a mock-up? If not, which existing screen's pattern should be copied?
- What are the exact labels, messages, and error texts? (They end up in resource files and are painful to change after translation.)
- What is shown when there is no data / while loading / on error?
- Is it configurable per event, or global?
- Mobile / check-in app impact?

### Data & migration

- New fields: type, nullable, default value for existing rows?
- Do existing records need a backfill? Based on what rule?
- Does this need a SQL deployment script for the pipeline, and in which environments?
- Is the data exported anywhere (reports, CSV/Excel export, external sync) that must include the new field?
- Retention / deletion: does the new data need to be removed when the parent is deleted or anonymised?

### Permissions & roles

- Which roles can see / edit / delete this?
- Is there a tenant/organisation boundary the new endpoint must enforce?
- Does the feature expose anything to unauthenticated users (public registration pages, email links)?

### Integrations & notifications

- Are emails/SMS/push sent? Which template, to whom, in which language, and can the organiser disable it?
- Payment: does this touch amounts, refunds, invoices, or tax? (Any yes → higher estimate bucket.)
- Third-party sync (calendar, CRM, SSO, badge printers): must it be updated?
- Webhooks / public API: is the contract changing? Versioning?

### Non-functional

- Volume: how many records / concurrent users is realistic? (Bulk operations on large events behave very differently.)
- Concurrency: can two people do this at the same time on the same entity?
- Localization: multiple languages, right-to-left, Vietnamese diacritics in names, date/number formats, time zones?
- Audit/logging: does anyone need to know who changed what and when?
- Performance target: is there a page or job where response time matters?

## 5. Writing good acceptance criteria

Format:

```
AC-n  Given <precondition / state>
      When  <action by a named role>
      Then  <observable result>  (and <side effect> if relevant)
```

Rules:

- One behaviour per AC. If you need "and" in the Then for a *second* behaviour, split it.
- Observable means a tester can see it in the UI, a DB row, an email, or a log — not "the service returns X".
- Always include at least one negative AC (validation, permission denied, conflicting state) per feature.
- Proposed ACs (ones not in the ticket) are marked PROPOSED and justified: what in the ticket or code implies they are needed.
- Do not write ACs for implementation details ("uses a stored procedure"). Those go in the task breakdown.

## 6. Splitting patterns for large stories

Try in this order; the first one that produces independently valuable pieces wins.

1. **By workflow step** — create, then edit, then delete; or draft → submit → approve as separate stories.
2. **By role** — organiser side first, attendee side second.
3. **By business rule** — the simple happy path first; each complex rule (discounts, exceptions, time-based conditions) as a follow-up.
4. **By data variation** — one registration type first, then the variants; single event first, then bulk.
5. **By interface** — web first, check-in app / API / export later.
6. **By happy path vs. error handling** — ship the main path, add validation/edge handling in a follow-up *only if* the missing handling is not dangerous (never split off payment validation or permission checks).
7. **Spike + implementation** — when the unknown is technical, a time-boxed spike ticket (1–2 points) with a written outcome, then the real story.

Anti-patterns: splitting by layer (all DB / all backend / all UI) — nothing ships until the last piece; splitting "development" from "testing".

### When a story should be an Epic

Recommend converting the ticket to an Epic (with the child stories from the split above) when **any** of these is true:

- It is a **business outcome with several user goals** — more than one "As a … I want …" is needed to describe it.
- It is **too big to build and test inside one sprint**, even after the split patterns above were tried.
- The requirement is **very unclear** — the questions are about *what* the feature is, not about details of it.
- It **groups related stories for one feature or goal**, so the PO wants progress tracked at a high level (Epic Burndown, scope growth) rather than ticket by ticket.

An Epic is not estimated as a single number; its size is the sum of its child stories, and Jira forecasts the remaining sprints from velocity. The pack still estimates each proposed child story.

## 7. Estimation pitfalls

- **Counting only coding time.** Review, fix-up after review, peer testing, QA rounds, deploy scripts and release notes routinely equal the coding time in a mature codebase. That is why the scale's day ranges are wide.
- **Trusting "like feature X".** Feature X may hide a job, an export, a permission matrix and three edge cases. Open it and count.
- **Ignoring the second location.** Event vs. session, admin vs. attendee, web vs. check-in app. Ask, or find it in the code.
- **Padding instead of asking.** If uncertainty could double the work, that is a question or a spike, not a 5 that "should" be a 3.
- **Anchoring on the ticket's own estimate.** If the ticket already carries a number, do the bottom-up anyway and explain any difference.
- **Estimating the remaining work only.** When a branch already has commits, report both: full-story points (for velocity) and remaining effort (for planning).
- **Putting the estimate in the wrong field.** The Jira *Time Estimate* field is a range ("1 to 3d") that feeds Jolly Rank; it is not the estimate the board uses. The pack's number goes in **Story Points**.

## 8. Why Story Points (and the anchor)

Suggested anchor: **1 point = 1 developer day**, everything included (see the scale in SKILL.md).

- **Summable.** *Time Estimate* is a range used by Jolly Rank, so Jira cannot add it up. Story Points is the numeric field the board, the Velocity chart and the Epic reports all use.
- **Sprint planning on the board.** As tickets are dragged into a sprint the total shows against capacity, and Workload by assignee shows who is overloaded.
- **Self-correcting.** "1 point = 1 day" is only a starting anchor. Velocity measures what the team actually completes, so plans adjust to reality without re-estimating old tickets.
- **Epic forecasts.** Epic size is the sum of its stories. Jira's Epic Burndown predicts the sprints remaining from the last 3 sprints' velocity, and shows scope growth when stories are added.

Consequence for the pack: always give one number on the 1/2/3/5/8/13 scale (plus the conditional alternative when a question could move it), never a range and never hours alone.
