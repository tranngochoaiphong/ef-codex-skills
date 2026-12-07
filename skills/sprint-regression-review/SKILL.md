---
name: sprint-regression-review
description: "Reconstruct the tickets in an Eventleaf sprint, plan regression tests and assess release blockers against business impact."
---

# Sprint Regression Review

Analyze everything that changed in the current sprint (the whole sprint branch, not a single PR), reconstruct the sprint's task list from code + tickets, generate a regression test suite, and rank findings so release blockers surface first. The final verdict is explicit: **GO** or **NO-GO**, with evidence.

This skill is strictly read-only. Never modify files (running the `Eventleaf.Tests` suite in Step 4 is the one allowed write: its own reports and `e2e-` test data), never switch branches, never push, never comment on PRs or work items. All git reading happens through `fetch`, `diff`, `log`, and `show`.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- A performance regression (a page, report, export or app endpoint that became slower or heavier on a large event) or a stability regression (new failure path, silent failure, retry that can double charge or double send) is a release blocker candidate, ranked with functional bugs.
- **No patches**: when new commits land on the sprint branch, rebuild the whole analysis (task map, regression suite, blockers) from the new diff, not only the new commits.

## Inputs

- **Sprint scope** (required, but usually inferable): the sprint/release branch and the baseline it will be compared against. If not stated, infer and confirm (see Step 1).
- **Sprint task list** (optional but valuable): Azure DevOps work items, a sprint backlog export, ticket PDFs, or a pasted list. Attached files in the chat are the task list by default - read them fully, do not ask the user to retype them.
- If neither branch names nor tasks are provided, reconstruct both from the repo (Step 1-2) and show the user what you found before deep analysis.

## Step 1: Establish the sprint diff (read-only)

The sprint diff is everything that will ship: sprint branch vs. the last released state.

```bash
git fetch --all --prune                          # read-only, refresh refs
git branch -r                                    # find candidates: release/*, sprint/*, develop, main/master
git tag --sort=-creatordate | head               # last release tag is often the true baseline
```

Baseline priority: (1) the branch/tag the user names, (2) the latest release tag, (3) `origin/main` or `origin/master`. If two candidates are plausible (e.g. both a tag and master), ask - a wrong baseline invalidates the whole review.

```bash
BASE=$(git merge-base origin/<baseline> origin/<sprint-branch>)
git diff --stat $BASE origin/<sprint-branch>     # overview: files + churn
git log --oneline --no-merges $BASE..origin/<sprint-branch>   # every commit in the sprint
git log --merges $BASE..origin/<sprint-branch>   # merged PRs
```

Read the full content of heavily-changed files with `git show origin/<sprint-branch>:path/to/File.cs` - regressions hide in the unchanged code the diff now interacts with (callers, shared services, base classes, DB access), not in the hunks themselves.

## Step 2: Reconstruct the sprint task list

Build the definitive list of what this sprint contains. Sources, merged and deduplicated:

1. **Provided tickets/backlog** (attached files, pasted text, `az boards` if the CLI is available and authenticated - read-only queries only).
2. **Commit and merge messages**: extract work item IDs and PR numbers (`#1234`, `AB#1234`, `PROJ-123`, "Merged PR 456: ...").
3. **The diff itself**: clusters of related changes with no matching task.

Output a task table - this is a required deliverable even if the user only asked for tests:

| Task | Source | Code (files/PRs) | Status |
|------|--------|------------------|--------|
| AB#1234 Export attendees CSV | backlog + commits | `ExportService.cs`, PR 456 | code found |
| AB#1240 Fix VAT rounding | backlog only | - | ⚠️ NO CODE - not implemented or merged elsewhere |
| (untracked) Refactor of `EmailSender` | diff only | 14 files | ⚠️ UNREQUESTED - regression risk, needs extra coverage |

Tasks with no code and code with no task are both findings. An untracked wide refactor is a top regression-risk driver: it gets its own regression cases regardless of any ticket.

## Step 3: Regression impact analysis

For each task/change cluster, map the blast radius before writing tests:

- **Direct**: the feature the task implements.
- **Callers**: untouched code that calls changed methods (`grep -rn "MethodName("` on the sprint-branch content). Changed signatures, changed return semantics, changed exceptions.
- **Shared surfaces**: DB schema/migrations, serialization contracts, config/feature flags, shared components, background jobs, API contracts consumed by other clients (mobile app, integrations).
- **Cross-task interference**: two sprint tasks touching the same file/table - test their combination, not just each alone.

Then go beyond the diff as the release owner would. This skill does its own analysis; it does not rely on any other skill's output. The 5.1 release shipped a one-line rename inside an old `if` (`IsCheckedIn` filled only when self check in was on); the live Guide app then blocked checked-in attendees from session feedback on a large event on the first working day, and every session had to be edited by hand. The diff looked harmless, so these questions are mandatory for each change cluster:

1. **Readers**: every place across the solution that reads what changed (server, `.Threads`, `Api.Models` read by the store apps, views, JS, HTML and Text email templates, reports, exports, SQL triggers/views), not only callers of changed methods.
2. **Writers and other producers**: every assignment and its guard; every other way the same state comes about (UI, import, duplicate session, copy to new event, API, thread manager, Check-in app scan / offline, admin, portal).
3. **Meaning**: same name, different meaning, default, null vs false, when it is filled, "currently" vs "ever", timezone.
4. **Guards**: changed code inside an `if` puts the guard in scope; a skipped branch leaves a default that reads as a real answer.
5. **Same rule elsewhere**: portal vs Guide app vs server save-time check vs reports vs emails vs threads must agree.
6. **Time and versions**: live store app builds against this server; rows created before the release (new columns null/default, backfill coverage); the window between code deploy and Post scripts; queued emails, reminders, thread work.
7. **Settings matrix**: each setting the code branches on, on and off, × each way the state is reached × each client × each role (only combinations the code branches on).
8. **Lifecycle**: duplicate, copy to new event, delete, undo, cancel, refund, transfer, check out.
9. **Live-event load and failure mode**: hot paths at peak (check in, registration, session detail in the app, badge print); silently wrong vs visible error; blast radius and the organizer's workaround cost.

10. **API backward compatibility**: diff every contract the sprint touched between baseline and sprint branch. That covers `Jolly.Eventleaf.Api.Models`, `*ApiV*Controller` (Guide v4, Check-in v1, Lead Retrieval v2, Desktop v1; the method name is the URL), the `Jolly.Eventleaf.Api` project (customer integrations, attribute routes), and helpers that fill API models. List each renamed or removed action / parameter / property, each type or nullability change, each enum insert or reorder (enums and `ResultCodes` serialize as integers), each new result code, and each field whose fill condition or meaning changed. For every item, name the released client that reads it and what that client does. Any item where a released client gets a wrong answer, a blocked flow or a crash on a live event is a release blocker. Add an RT case that runs the released store build of each affected app against the sprint server, plus a replayed request for public / authorized API changes.

Each non-trivial answer becomes an RT case (`REG` or `XT`); anything reachable on a live event through a normal setting combination that silently blocks attendees, loses data or money, or needs a per-session workaround is a release-blocker candidate. The happy path through the feature's own flow is never enough.

Probe systematically with the edge-case checklist: null/empty/whitespace inputs; deleted or missing related entities; permission/role reachability; concurrency (double-submit, two admins, job racing UI); transaction integrity (partial save when a later step throws); localization (Vietnamese diacritics, long strings, timezone/culture in dates); idempotency of payment/registration retries; file handling (wrong extension, oversized, unknown merge fields); state transitions mid-wizard; migration behavior on existing production-shaped data.

Then walk every new line of the sprint through the mistakes that pass a build and a developer's own test but fail in production: a LINQ query EF6 cannot translate (`NotSupportedException` on first run); an insert that breaks a NOT NULL column, column length, unique index or FK only SQL Server enforces; `.First()` / `.Max()` on an empty sequence; `.Result` / `.Wait()` in a request, `async void`, fire-and-forget `Task.Run` for an email or save; a navigation property read per row on a large event; a new outbound HTTP call without a timeout; a `catch` returning a default without `ex.LogException()`; a hardcoded URL, e-mail, key or environment value; a retry or double submit that charges, registers or sends twice. The developer's peer test ran on their own data and shares their assumptions; a passing peer test is not evidence for any of these.

## Step 4: Generate the regression test suite

Three layers. Always produce A and B; C only for gaps no existing case covers.

**A. Existing automated suite** - the stable test cases in `D:\Phong\Jolly Tech\jollytechnologies\Eventleaf.Tests` (Playwright UI + Bruno API) come first. From `traceability.md`, list the cases of every sprint ticket (`@ELO-xxxx`) and of every domain the sprint touches. When the sprint build runs locally, run them from that folder (`npm run test:all`, or per domain `npm run test:ui -- --grep @domain-<name>` and the matching Bruno flows) and report `passed / failed / skipped` per domain with the report path. A case that fails is observed evidence and a blocker candidate, ranked on the BV ladder; a skipped case is `❓ not run` with its reason. Running the suite is allowed (it creates its own `e2e-<runId>` data through the UI and writes only its `reports/` and `test-results/` folders); editing it is not: never change, skip or loosen a case to get a green run. A case the sprint changes on purpose is listed in Section E with ID, old vs new expected and the ticket line, for Phong to approve ("Test suite" in `.agents/project.md`). Sprint build not running locally: say so in the verdict strip, and the suite counts as not run.

**B. Manual regression cases** - the tester-ready core. Every case must be reproducible by clicking through the UI, never "call the API with X". Strict card format:

- Id `RT-n`, title, and a chip: scope (`NEW` = new feature verification, `REG` = regression on existing behavior, `XT` = cross-task interaction).
- Navigation step as a `>` chain from the top-level menu, bolding menu names and quoting UI labels exactly: `Event > REGISTRATION STEPS > Create / Edit "Registration Type" > Confirmation Email`.
- One action per step; final step is `**Expected:**` with the observable UI result (plus DB/email side-effect if relevant).
- Cases the code shows will FAIL additionally state `**Actual per code:**` with the causal chain and code refs, title written as the consequence ("Certificate is permanently unobtainable when..." not "test feedback edge case").
- Every verdict cites code evidence as `File.cs:123` plus the mechanism. No verdict without evidence - if code can't confirm, mark `❓ needs manual verification` instead of guessing.
- Steps are UI-only. The database is read-only in a case: `SELECT` to look up an id or observe a side effect is fine; never `UPDATE`/`INSERT`/`DELETE`, backdate rows, flip flags, or hack config to manufacture state. If the state is unreachable through the UI locally, say so and name where it is reachable (staging with sandbox processor).

Prioritize: (1) release-blocker candidates, (2) untracked/refactored areas, (3) cross-task interactions, (4) per-task happy paths. Do not pad with speculation - a checklist item the code handles correctly is at most one line under PASS.

**C. New automated cases (proposed, not applied)** - for the highest-value RT cases no existing `Eventleaf.Tests` case covers, draft a spec in that repo's `specs/_TEMPLATE.md` format (next free ID from `traceability.md`, domain, tickets, steps, expected). Deliver them in the report only; nothing is written into `Eventleaf.Tests` until Phong approves.

## Step 5: Release-blocker hunt and verdict

Rank every FAIL/risk finding on the BV ladder, highest first:

| Rank | Category |
|------|----------|
| BV1 | Wrong expectation from requirement (code does not do what the task says) |
| BV2 | Unhandled exception that takes down a page or the app service |
| BV3 | Security: authz bypass, injection, IDOR, data exposure |
| BV4 | Payment processing fails or double-charges |
| BV5 | Registration data lost or written incorrectly |
| BV6 | Check-in app cannot check anyone in during a live event |
| BV7 | Concurrency: deadlock under load, race conditions |

Plus sprint-level blockers the ladder doesn't capture: destructive/irreversible DB migration without rollback, a Pre script the previous release cannot run on (new NOT NULL column without a DB `DEFAULT`, a rename, a drop in Pre), so the app cannot be rolled back after deploy; missing config/secret for the new feature in the release environment; a behaviour change that switches on for every live event at deploy with no setting to turn it off, on a hot path (check in, registration, badge print, session detail in the app); breaking change to an API contract a shipped client depends on (including a field that keeps its name but is now filled differently, or never filled in some setting combination). Anything BV1-BV6 or in this list that the code confirms = **release blocker**.

**Verdict rules**: NO-GO if any confirmed release blocker exists - name the specific blockers and the minimum fix set to flip to GO. GO if none - say so plainly and list the residual `❓` items to verify manually before shipping. Never a vague "mostly fine".

## Step 6: Report

Single self-contained deliverable saved to `D:\Phong\Jolly Tech\Development\<Sprint folder name>\Sprint_<version>_Regression_<MonDD>.html` (or `.md` if the user prefers markdown), never inside the repo:

- **Sprint folder name**: the reviewed sprint's folder (e.g. `ELO Sprint 5.2`); reuse an existing folder with a slightly different name instead of creating a second one, create it if missing.
- **File name**: `<version>` from the sprint name (`5.2`), `<MonDD>` today's date as a 3-letter English month plus the day with no leading zero (`Oct6`). If the file already exists, append `_2`, `_3`; never overwrite a previous report.

Reply in chat with the file path as a link and nothing else. Structure:

1. **Masthead**: sprint name, branch, baseline (tag/sha), commits count, files changed; standfirst = one-sentence verdict naming the headline risk.
2. **Verdict strip**: GO / NO-GO + counters (tasks total / with code / no code / untracked; Eventleaf.Tests passed / failed / skipped or "not run"; RT cases pass-expected / fail-expected / needs-verification; blockers).
3. **Section A - Sprint task map** (the Step 2 table).
4. **Section B - Release blockers** (BV-sorted, code evidence, minimum fix set).
5. **Section C - Regression suite** (RT cards, blocker-linked cases first).
6. **Section D - Automated suite**: the Eventleaf.Tests run per domain (command, counts, report path, each failed case with ID and the blocker it links to), then the proposed new cases (if produced).
7. **Section E - Notes**: unrequested changes, reformat noise (`git diff -w` incantation), deploy/config dependencies, pre-existing gaps worth confirming.
8. **Footer**: baseline sha, head sha, date reviewed.

Write plain, clean, self-contained HTML with inline CSS (readable in light and dark, no external assets). Do not depend on another skill's template or earlier report files.
