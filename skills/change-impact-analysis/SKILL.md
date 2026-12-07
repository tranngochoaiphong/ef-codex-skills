---
name: change-impact-analysis
description: "Trace how an Eventleaf change affects readers, writers, existing data, in-flight work, clients and downstream business workflows."
---

# Change impact analysis

Most major bugs in this repo are not in the changed lines. They are in code that was not touched but depends on what changed: another reader of the same flag, another place that implements the same rule, an app build already in the store, rows created before the release. A diff review only finds them if someone goes looking. This skill is that search.

This skill is self-contained and does its own analysis. The other skills (PR review, QA review, sprint regression, refinement, conventions) each carry their own impact pass and do not depend on this one; use this skill when the user asks about impact directly, or wants a standalone impact report for a branch, PR, ticket or planned change.

Worked examples live in `references/`; read one when the change is in the same area:
- `references/incident-feedback-checkin-5.1.md` - a flag filled only inside an old `if`, reused by a newer feature with a different meaning; the live Guide app blocked checked-in attendees from feedback the day after release.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- **Performance**: for every change ask what it costs on the largest event: queries per request, rows loaded, N+1 through lazy loading, export and report time against the 30 s command timeout, app endpoints called by every device.
- **Quality**: every reader and producer of the changed state still agrees on its meaning.
- **Stability**: failure paths, retries and double submits, old rows and old app builds, the deploy window between Pre and Post scripts.
- **No patches**: after any code change made because of this analysis, answer all eleven questions again for the whole change, not only for the line that was fixed.

## When it is required

Always for anything that changes, adds or removes:
- a column, default, backfill, trigger, or deploy script
- a flag / property on an API model, view model or entity that more than one place reads
- a setting (checkbox, dropdown, event or session option) or what a setting controls
- a guard (`if`, early return, filter, permission check) or a shared helper method
- a business rule that exists in more than one place (eligibility, pricing, check in, credits, capacity, visibility)
- an email, token, link, message text or report column that other screens reuse
- an API endpoint, response field, result code, or enum value

A one-line change counts. The 5.1 feedback blocker was a one-line rename inside an unchanged `if`.

## The eleven questions

Answer each for every changed item. "Not applicable" is a valid answer only after the grep.

1. **Readers**: who reads it? Grep the name across the whole solution, not only callers of the changed method: server (`Jolly.Eventleaf`, `.Threads`, `.Api.Models`), Razor views, JS, email templates (`.Html.cshtml` and `.Text.cshtml`), reports and exports, SQL (triggers, views, stored procedures), and the mobile apps (anything in `Api.Models` or returned by an API controller is read by the Guide / Check-in app, which is not in this repo; ask Ashot).
2. **Writers and producers**: who else writes it, and how else can the state come about? Every assignment and the guard around it. Every path that creates the state: UI, import, duplicate session, copy event, API, thread manager, check-in app (offline too), admin action, portal. Code that is only right for the path the feature author used is the most common major bug.
3. **Meaning**: did the meaning change, even with the same name and type? Default value, null vs false, when it is filled, units, timezone, "current" vs "ever", inclusive vs exclusive. Same name, new meaning is a silent break for every old reader.
4. **Guards**: is the changed code inside an `if`, filter or early return? Is that guard right for every reader of what the block produces? A value skipped by a guard keeps its default, and `false` / `0` / `null` reads as a real answer.
5. **Same rule elsewhere**: where else is the same business rule implemented (portal vs Guide app vs server save-time check vs report vs email vs thread manager)? List them. They must give the same answer, and a client pre-check must match what the server enforces. One place hiding a button can mask a wrong answer in another.
6. **Time and versions**:
   - old app builds in the stores (Guide, Check-in, Lead Retrieval, Desktop) and customer integrations keep calling the new server. Action names are URLs, parameters bind by name, properties are PascalCase as declared, and enums / `ResultCodes` go out as integers. So a rename, removal, type change, enum insert, new required parameter, or a change in meaning or in when a field is filled breaks them. The safe way is to add next to the old one and keep the old one filled with what the live app expects.
   - rows created before this release (new column is null / default; does the backfill cover every case?)
   - the deploy window between code deploy and Post scripts
   - work already queued: scheduled emails, reminders, thread manager queues, pending payments, open sessions in the portal
   - rollback: can the previous release run on the schema after the Pre scripts (new NOT NULL column needs a DB `DEFAULT`, no rename or drop in Pre), and does a behaviour change for existing events sit behind a setting that defaults to the old behaviour, so a bad release can be switched off or rolled back without a data fix?
7. **Settings matrix**: every setting the code branches on, on and off, times every way to reach the state (question 2), times each client (Guide app, Check-in app, Attendee Portal / JOIN, admin), times each role (attendee, speaker, moderator, admin, event manager). Pick the combinations the code actually branches on; do not list the whole cross product.
8. **Lifecycle and reversal**: create, edit, duplicate, copy to new event, delete / soft delete, undo, and state reversals (check out, undo check in, cancel, refund, transfer, change ticket). Does the change still hold after each?
9. **Live-event load**: does it run on a hot path (check in, registration, session detail in the app, badge print) at peak? New query per row, lock, large payload?
10. **Failure mode**: when it goes wrong, is it an error someone sees, or a silently wrong answer? Swallowed exceptions returning `false`, default values, hidden buttons. Silent + customer-facing = major. And when it fails, can support find it in the log within minutes: does the error log carry the operation and the event / session / registration id and the exception object, or only a generic message? Also check what only fails outside the developer's machine: an EF6 query that cannot become SQL, a SQL constraint, a hardcoded or missing `appSettings` value, a third-party call without a timeout.
11. **Blast radius and recovery**: how many events or customers hit it, on which day of the event, and what does the workaround cost (an organizer unticking a setting on dozens of sessions by hand, re-sending emails, refunding)? Can data be repaired, or is it lost?

## Severity rule

A finding is **major** (release blocker / 🔴 / BV1-BV6) when it is reachable on a live event through a normal setting combination and the result is silently wrong, blocks attendees, loses data or money, or needs a manual workaround per session / per attendee. Rarity of the setting does not lower severity if large customers use it.

## Proving it (before reporting)

- Name one concrete combination (setting values + how the state was reached + client) that reaches the problem, with the `File:line` chain.
- If a production report exists: find one record where two sources disagree (report says X, API says Y), then read every assignment of the wrong value and its guard. That beats guessing at model changes and logs.
- If it cannot be proven from code or the UI, say `❓ needs manual verification` and give the combination to test. Never report a guess as a finding.

## Output

A compact impact table in chat (or a Markdown file if the user asks), only rows with something to say, most severe first:

| Changed item | Readers / other implementations | Risky combination | Consequence | Test / fix |
|---|---|---|---|---|
| `IsCheckedIn` (session detail API) | Guide app feedback gate; self check in button | Feedback "only checked in" on, self check in off, checked in by scan | Attendee blocked from feedback | Fill unconditionally; test scan + admin + checked-out paths in app and portal |

Below the table: the major rows restated as one-line verdicts with the `File:line` chain, then the `❓` rows as manual test combinations (UI-only steps; the database is read-only). Do not modify code; suggest fixes only.

## Adding a new example

When a production incident or a late-caught major bug teaches something new, add `references/incident-<area>-<release>.md` with: what happened, root cause with `File:line`, why review and testing missed it, and the rules it adds. Then add one line to the example list above. Keep the eleven questions general; put incident detail in the example file.
