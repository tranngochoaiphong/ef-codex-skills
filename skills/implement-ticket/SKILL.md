---
name: implement-ticket
description: "Implement an Eventleaf ticket from its refinement brief, record a baseline and verification evidence, and obtain an independent branch review before handoff."
---

# Implement a ticket

The solution has no test project. The checks written here are the test for the ticket, and the stable regression suite in `D:\Phong\Jolly Tech\jollytechnologies\Eventleaf.Tests` guards everything around it (rules in "Test suite" in `.agents/project.md`; it is never edited to make a run pass). The order matters: spec, then checks, then code, then evidence. Never skip ahead because the change looks small; a one-line change caused the 5.1 feedback incident.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- **Performance**: write for the largest event from the start: one query instead of one per row, paging and projection for lists and exports, no navigation property in a loop, timeouts on outbound calls. Measure any new list, report or export on the largest local event.
- **Quality**: the change matches the spec (Section E), the conventions in `.agents/rules/`, and the sibling feature's guards.
- **Stability**: every failure path logs with ids and shows a message that matches what happened; double submit, refresh and thread retries do not charge, register or send twice; old rows and old app builds still work.
- **No patches**: when a check fails or a fix is needed, fix the cause, then re-run the whole verification from the beginning (build, every `_Verify.sql` check, every UI check, `ef-reviewer` on the whole branch), never only the check that failed. When a fix needs another fix on top of it, stop, re-think the design and tell Phong instead of stacking patches.
- **Implementation**: each method, query and view is written complete the first time (guards, null and empty cases, paging, logging, error message), not as a happy path to be hardened later. Before writing, read the whole sibling feature and every caller of what you change, so the design is right before the first line.
- **Commit plan**: every commit builds, runs and passes its own checks on its own; none relies on a later "fix" or "cleanup" commit. Run the full verification before suggesting each commit. A commit that turns out wrong is redone, not followed by a corrective commit on top (unless it was already pushed; then say so to Phong).
- **Changing a function, signature, query or approach midway**: stop and treat it as a new design, not an edit.
  1. Tell Phong what changes and why, and update the brief (Section E or the chat brief) first.
  2. Grep every caller and reader of the old version (server, views, JS, threads, API, reports, exports) and update all of them in the same pass.
  3. Re-plan the remaining commits; commits already made that the change touches are redone, not patched by a follow-up.
  4. Re-run everything from the start: build, every `_Verify.sql` check, every UI check (the whole peer-test plan), the impact questions for the whole change, and `ef-reviewer` on the whole branch.

## Human logic, not AI logic

Phong's rule (2026-10-28), after the manager found AI-assisted code nobody had understood: code is written and checked the way a careful human developer would, and Phong must be able to explain every line he commits. "It builds and the AI says it looks fine" is never evidence.

- **Understand before writing**: read the sibling feature and the data first, and say in plain words what the new code will do before writing it. If Codex cannot explain why a line is needed, the line does not go in.
- **Names a human can read**: follow "Code a human can read" in `.agents/rules/csharp.md` (and the naming line in `javascript.md`). A teammate must see what each variable holds and what each query returns from the code alone.
- **Tidy first, then change behaviour** (Kent Beck, *Tidy First?*; Fowler, *Refactoring*): when the code the ticket must change is hard to read (`x`/`g`/`data` names, one huge query or condition), the first commit only renames and extracts named steps, with no behaviour change, and is verified like any other (build, `_Verify.sql`, UI checks unchanged). The behaviour change follows in its own commit. Tidy only the code the ticket touches. This is a planned commit before the change, not a "cleanup" after it.
- **Walkthrough before the commit message** (step 5): Phong reads it and must agree with every line of it.

The manager (2026-11-12): small PRs exist so damage from anyone using AI is easy to find and contain, not to encourage AI; a careful person does not trust a calculator that is mostly correct, even for one addition. So:

- **Mostly correct is wrong**: no line is trusted because it builds or because Codex wrote it. Each line is proven by a check that ran (UI step, `SELECT` with a row count, a value read back after reload) or by the sibling code it copies. A line that cannot be proven either way is removed or raised with Phong, not suggested.
- **Small PR, one concern**: one PR carries one reviewable change. When it nears the team's file limit or a second concern appears, split it into its own PR (ELO-4676 phase 4 for Inputmask); never squeeze more into a PR because the code was quick to generate.
- **Write it the way the team already does**: before adding a helper, a validation or a UI behaviour, grep how the app already does the same job and copy that pattern. A new mechanism next to an existing one is a finding the reviewer will make (ELO-4676: a custom clamp function for number boxes, where Inputmask with `min`/`max` is used on 56 views; Jonathon asked for Inputmask).
- **No AI-style text in code**: no explanatory comments, banners or rationale in the code unless the surrounding code has the same kind of comment; the PR description carries the why (Phong removed each such comment in ELO-4676).
- **Least code that does the job**: no extra message variants, branches, options or fallbacks beyond the request; when a reviewer or Phong asks for less, take the smaller diff.
- **No faked completion** (agent-kit, 2026-11-12): never make a step look done with a stub, a hard-coded value, a `catch` that returns success, a default that hides a missing value, or a check loosened until it passes. What is not built or not working is reported as such.

## Status words (agent-kit, 2026-11-12)

Four levels of "done", never mixed; every report, pass/fail table and commit suggestion says which level it has reached:

1. **Code written**: the change is in the working tree and builds.
2. **Verified**: every check for it ran now and passed (UI step seen, `SELECT` with its row count, value read back after reload).
3. **Accepted**: Phong has looked and agreed.
4. **Released**: merged and deployed. Codex never claims this level.

- Each check in a pass/fail table is `PASS` (ran now, result observed), `FAIL`, or `NOT_RUN` with the reason (no sign-in, no test data, LocalDB down, needs staging). `NOT_RUN` is never counted as passed and never left out of the table.
- `STALE` is a `PASS` from before the last change to the code, the check file or the runner: it counts as `NOT_RUN` until it runs again. The table comes from `python .agents/tools/verify/verify.py status --markdown`, never typed by hand (Evidence runner below).
- Reading the code is not evidence that it runs: "per code" findings stay at level 1 until a check runs.
- Never write "done", "fixed" or "works" without the level: "code written, 3 PASS, 1 NOT_RUN (needs staging Stripe)".

## Evidence runner (Phong, 2026-11-15)

The session that writes the code does not grade it. `.agents/tools/verify/verify.py` runs the real checks, keeps the raw output under `<Sprint>\<ID>_Evidence\`, records what ran on which content of the working tree (a git tree id that ignores staging and the build's email-view copies), and works PASS / FAIL out of the raw output again every time `status` runs.

- `verify.py build` (restore, then build `Debug|x64`; PASS needs exit code 0 and `0 Error(s)`), `verify.py sql` (the ticket's `_Verify.sql`, refused when it contains anything that writes, run inside a transaction that is rolled back), `verify.py ui --plan "<plan.json>"` (runs `peertest.py`; PASS needs every plan step in a `results.json` written by this run, all `PASS`).
- `verify.py status --markdown` is the pass/fail table; `status --gate` exits 0 PASS, 1 FAIL (a check failed or evidence was edited), 2 BLOCKED (missing, `NOT_RUN`, `STALE`, or an expectation changed after the red run).
- A check that cannot run is recorded with its reason: `verify.py not-run manual:staging-stripe --reason "needs staging Stripe keys"`. It stays `NOT_RUN` in the table.
- What it does not prove: anything the checks do not ask, the meaning of the ticket, and anything the reviewer and Phong must still read. It is not a security boundary: the ledger can be rewritten by anyone with a shell, and the hash chain only makes that visible.

## Debugging (agent-kit, 2026-11-12)

When something fails (build error, wrong value, 500, a peer-test step):

1. Start from the most specific signal: the exact error text, stack trace line, failing `SELECT` row, network response or Elastic log entry, not from where the bug "probably" is.
2. Write the hypothesis in one line and the check that would prove or disprove it, then run that check. Code that merely matches the symptom (a method with the right name, a recent commit in the area) is not the cause until a check shows it is.
3. One change per attempt, then re-run the failing check. When the failure is unchanged and there is no new hypothesis, stop repeating: change approach (read the sibling that works, compare data, add a temporary local log line and remove it after) or tell Phong what was tried and what is still unknown. After two failed attempts on the same point, say so (see Session and context in `.agents/project.md`).
4. Never reset or edit data, restart services, clear caches or install tools to make a failure go away without Phong's OK; a flaky check is a finding, not something to retry until green.
5. Report the cause as `file:line` with the check that proved it, then fix the cause, never only the symptom.

## 1. Spec before code

1. Find the refinement pack: `D:\Phong\Jolly Tech\Development\*\<TICKET-ID>_Refinement_*.html` (newest). Section E (Implementation brief) is the spec: stay inside its Scope, reuse what it names, respect every Don't, and check each commit against its Done when. Section A is the plan, Section D the peer testing, Section F the commit plan.
2. No pack, or no Section E: write a short brief in chat first (Scope in/out, Reuse with `File.cs:line`, up to 5 Don'ts, Done when per step) and wait for Phong's OK before editing any file.
3. When the code shows the brief is wrong, stop and say so; do not silently code around it.

## 2. Verification first

Before the first code edit, write `D:\Phong\Jolly Tech\Development\{Sprint}\<TICKET-ID>_Verify.sql` from the ticket, the plan and the peer testing instructions, never from the code:

- read-only checks against `(LocalDB)\JollyCloud` / `Jolly.Eventleaf.Database`, each headed by a comment naming the plan item, and each a result set with exactly the columns `CheckId, Expected, Actual`, so the runner compares them instead of anyone reading the output:
  ```sql
  -- plan 2b: after Hide on photo 31, it is stored as hidden
  SELECT 'plan-2b' AS CheckId, '1' AS Expected, COUNT(*) AS Actual
  FROM EventPhotos WHERE EventId = 3023 AND EventPhotoId = 31 AND IsVisible = 0;
  ```
  `Expected` is a value (`0`, `Approved`, `NULL`) or a comparison (`>= 1`, `<> 0`). Write each check so it always returns one row (`COUNT(*)`, `MAX(...)`, not a `GROUP BY` that can return nothing; a check result set without rows fails). Cover the negative case and an event created before the change. Rows Phong wants to look at stay as plain `SELECT`s; they are logged and do not count;
- a comment block of UI checks: screen path, action, what must show (one line each, peer-testing style), covering the negative case and an event created before the change.

Run the checks once before coding: `python .agents/tools/verify/verify.py sql --red`. This is the red baseline, and it is recorded once:

- `RED_OK`: at least one check fails before the change, as it must. Checks that already pass are listed; they only guard against regressions and prove nothing about the change.
- `RED_PROVES_NOTHING`: every check already passes; rewrite them before coding.
- `RED_ERROR`: the file does not run yet (often a column the ticket adds); fine, but later changes to `Expected` are only visible with `verify.py diff-red`.
- A second `--red` is refused. `--reset-red --reason` only after Phong agrees the old baseline was wrong; the reset is shown in `status` for good.

"Server is not found" means LocalDB is stopped: ask Phong to run `..\start-eventleaf-services.bat` (non-elevated).

Then pick the existing cases from `Eventleaf.Tests` (run from its root):

- The ticket's own cases: its row in `traceability.md`, run with `npm run test:ui -- --grep @ELO-xxxx` and `npm run test:api -- --tags=ELO-xxxx`.
- The regression set: every domain the change touches (`npm run test:ui -- --grep @domain-<name>`, the matching `bruno/<domain>` flows), plus `npm run test:smoke`. List them in the brief with the reason for each domain.
- Run them once before the first edit as the baseline. A case that already fails or skips before the change is noted with its reason; it is not the ticket's to fix.
- A case whose expected result the ticket changes on purpose is named in the brief (ID, spec line, old vs new expected, ticket line). It is edited only after Phong agrees in chat, never as part of making the run green.

## 3. Code, one commit's worth at a time

Follow the commit plan (Section F) when there is one. After each commit's worth of work:

1. Build: `python .agents/tools/verify/verify.py build` (the whole solution, restore first).
2. Run the checks again with `verify.py sql`, and walk the UI checks on https://localhost:44300: preferably with `verify.py ui --plan "<plan.json>"`, which runs `.agents/tools/peer-test/peertest.py` (Edge, a screenshot per step; `peertest.py --login-only` first, with the local organizer test account) and records the result; otherwise in the browser pane, recorded as `verify.py not-run ui:<name> --reason "walked by hand in the browser pane, see screenshots"` so it never shows as a runner PASS.
3. Run the `Eventleaf.Tests` cases picked in step 2 again. A case that passed in the baseline and fails now is a regression in the code: fix the code, never the test. `verify.py` does not record these runs yet, so put each run's command, its `passed / failed / skipped` line and the report path (`reports/html`) under the table; skipped cases are `NOT_RUN` with their reason.
4. Report the table from `verify.py status --markdown` and the level reached. A failing check is fixed in the code, never by editing the expected result. When the spec really changed and an `Expected` must change, `status` shows `EXPECTATION_CHANGED` until Phong agrees in chat; then record his words: `verify.py accept-expectation-change --reason "Phong: <his words>"`. Never record it on your own.

## 4. Before saying the ticket is done

1. `verify.py status --gate` is `PASS` on the final content, or the report names every check that is not a fresh `PASS` and why.
2. Diff re-read against the request: nothing added that was not asked for, no ticket numbers, BOM/CRLF intact.
3. Self-review in a fresh context: give an independent, read-only Codex reviewer the ticket ID and the instructions in `.agents/reviewers/ef-reviewer.md`. If an independent reviewer is unavailable, report that check as NOT_RUN; never grade your own diff in the session that wrote it. Give it the ticket ID and paths only, not your pass/fail table or a summary of what works: it reads `verify.py status` and the code itself. After fixing its findings, re-run `build`, `sql`, `ui` and the `Eventleaf.Tests` cases (the fix makes the evidence `STALE`), then the reviewer again. Re-check each must-fix against the code, fix the confirmed ones, re-run the reviewer, and list should-fix and convention findings for Phong. Logic misses (a guard the sibling code has, such as `IsPublished`; a search or filter that behaves differently from the sibling report) come first.
4. Own it: for each change give 2-3 short "why" lines (what it does, why it is safe, what was checked) for Phong to rewrite in his own words in the PR description, plus the questions a reviewer is likely to ask with the answer and the `file:line` that proves it.

## 5. Commit gate

Walkthrough first (Simon Willison: never commit code you could not explain to someone else). Before any commit message, write in chat, for each method, query and script the commit adds or changes, in plain words and without code jargon:

- what it does, in one sentence (a query: which rows, filtered by what, sorted how, e.g. "registered attendees of this event who checked in to at least one session, newest first");
- what each non-obvious variable holds;
- why it is written this way (which sibling it follows, which guard it copies) and what happens on the empty, null and largest-event cases;
- for a query, the number of rows it returns on a real local event, from a `SELECT` run now.

When Phong disagrees with or cannot follow a line of the walkthrough, the code changes (rename, split, simplify), never only the explanation. Then:

- Never `git commit` yourself. A commit message (`ELO-xxxx: <what changed, past tense>`, no `Co-Authored-By`) is suggested only together with the `verify.py status --markdown` table for that content and its gate line. When the gate is `BLOCKED` (a check could not run: no sign-in, no test data), the table shows `NOT_RUN` with the reason, and the suggestion says "not verified: <checks>". When it is `FAIL`, no commit message is suggested.
- When Phong commits before the table exists, say so once, name the checks still open, and run them as soon as they can run.
