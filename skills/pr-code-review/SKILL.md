---
name: pr-code-review
description: "Review an Eventleaf PR locally, anchor findings to changed lines and check the supplied ticket requirements."
---

# PR Code Review

Review the changes a PR introduces and report findings. Strictly read-only.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- Performance (queries per request, N+1, large events, exports and reports against timeouts), quality (requirements, sibling parity) and stability (failure paths, retries, old rows, old app builds) findings are ranked above every convention finding.
- **No patches**: when the PR gets new pushes, review the whole PR again against the merge-base, not only the new commits; earlier findings are re-checked against the current code.

## Chat title

Rename the chat to `PR review <number>`, e.g. `PR review 4836`, using `set_session_title` with `session_id: "self"`. If the PR comes with a ticket, use the ticket title instead: `<ticket ID> <summary exactly as in Jira, tags included>`.

## Inputs

- **PR reference** (required): number/ID or URL. If missing or ambiguous (several remotes), ask; never guess.
- **Task description** (optional): ticket or intent, inline or attached in the chat. Any file attached with the PR is the task description: read it fully, extract requirements and acceptance criteria, verify the PR meets them. Do not ask the user to retype it.
- **Session title**: once the ticket (or, without one, the PR) is read, rename this chat session with `mcp__ccd_session_mgmt__set_session_title` (`session_id: "self"`; load it via ToolSearch if deferred) to `<TICKET-ID> <ticket title>` (title exactly as on the ticket), or `PR <id> <PR title>` when there is no ticket. If the tool is unavailable or the rename is declined, carry on without it.

## Hard constraints

- **Never modify files.** Suggest fixes in the report only, even if asked to "just fix it": say the skill is review-only and let the user decide separately. The report is the chat reply (Step 4); this skill writes no files.
- **Never checkout, switch, stash, merge, rebase, or create worktrees.** Read only via `git fetch`, `git diff`, `git show`.
- **No commits, pushes, PR comments, votes, or any remote write.** Fetching is the only network operation.
- **Review only the PR's changes.** Untouched code is out of scope unless a changed line breaks it (changed signature, changed shared behavior). That is in scope.

## Step 1: Fetch the PR (read-only)

Detect the host from the URL or `git remote -v`.

GitHub:
```bash
git fetch origin pull/<N>/head:refs/remotes/origin/pr-review-<N>
```
`gh pr view <N> --json title,body,baseRefName` gives title, description, target.

Azure DevOps:
```bash
git fetch origin refs/pull/<ID>/head:refs/remotes/origin/pr-review-<ID>
```
If that ref is missing (common), get the source and target branches read-only and fetch the source branch under the same review ref:
```bash
az repos pr show --id <ID> --org <org-url> --query "{title:title,source:sourceRefName,target:targetRefName,desc:description}" -o json
git fetch origin <source-branch>:refs/remotes/origin/pr-review-<ID>
```
Also fetch the target branch so the merge-base is current.

When `az` says "Please run 'az login'", do not log in. Use the Git credential the repo already has (read-only REST GETs, the token never printed or written to a file):
```bash
C=$(printf 'protocol=https\nhost=dev.azure.com\npath=jollytechnologies/Eventleaf/_git/Eventleaf\n\n' | git credential fill)
U=$(echo "$C" | sed -n 's/^username=//p'); P=$(echo "$C" | sed -n 's/^password=//p')
B="https://dev.azure.com/jollytechnologies/Eventleaf/_apis/git/repositories/Eventleaf/pullRequests/<ID>"
curl -s -u "$U:$P" "$B?api-version=7.1" -o <scratch>/pr.json
curl -s -u "$U:$P" "$B/threads?api-version=7.1" -o <scratch>/threads.json
```
Run it from Git Bash; piping the same text through PowerShell adds CRLF and `git credential` refuses it ("missing protocol field"). Parse the JSON in PowerShell with `ConvertFrom-Json`.

**Unresolved comments** ("check unresolved comments on PR n"): the threads whose `status` is `active` or `pending` and not `isDeleted`. Threads without a status are system messages (votes, pushes); `fixed`, `closed`, `wontFix`, `byDesign` are resolved. For each one report the thread id, `threadContext.filePath` and `rightFileStart.line` (empty for a PR-level comment), author and text, then read the line in the PR head and say what the code shows. Test files reviewers attach (`.../pullRequests/<ID>/attachments/<name>`) download with the same `curl -u`; keep them in scratch and use them as the repro.

## Step 2: Diff against the merge-base

Never diff against the target tip; commits that landed after the PR branched would pollute the review.
```bash
BASE=$(git merge-base origin/<target> refs/remotes/origin/pr-review-<N>)
git diff $BASE refs/remotes/origin/pr-review-<N> --stat
git diff $BASE refs/remotes/origin/pr-review-<N> -- . ':!*.edmx' ':!*.csproj' ':!*.sqlproj'
git show refs/remotes/origin/pr-review-<N>:path/File.cs   # full file for context
```
When a ticket is given, write the AC list and the edge cases you expect from the ticket alone **before** reading the diff, and keep them in scratch. Expectations formed after reading the code tend to confirm what the code does.

Read the enclosing method of every non-trivial hunk; a hunk alone hides bugs the method makes obvious. Grep the PR head for callers of anything renamed, removed, or re-signatured.

## Step 3: Review

Review as the senior engineer who will be paged when this breaks on a live event. The question is not "are these lines right" but "what in production behaves differently after this merges". This skill does its own analysis end to end; it does not rely on any other skill's output. Check each changed area in this order:

1. **Task coverage**: missing or partial acceptance criteria, scope creep.
2. **Bugs**: logic, off-by-one, inverted condition, races, disposal. Walk every new line through the mistakes fast-written code makes on this stack:
   - `null` and empty: `.First()` / `.Single()` / `.Max()` on an empty sequence, `FirstOrDefault()` read unchecked, a helper returning `null` vs an empty list.
   - EF6 at run time: a LINQ query that cannot become SQL (C# helper, `string.Format`, `.ToString()`, `DateTime.Date` inside `Where` / `Select`) compiles and then throws `NotSupportedException` on the first request; an insert missing a NOT NULL column or exceeding a column length fails only in SQL Server.
   - Async: `.Result` / `.Wait()` in an MVC or Web API request (deadlock on the ASP.NET context), `async void`, fire-and-forget `Task.Run` for work that must happen (lost on app pool recycle).
   - N+1: a navigation property read inside a loop (lazy loading is on), a query per row.
   - A new outbound HTTP call without a timeout, or `new HttpClient()` per call.
   - Swallowed exception: a `catch` returning `false` / `null` / empty without `ex.LogException()`.
   - Hardcoded configuration: URL, host, e-mail, key, processor id or environment name in code instead of `appSettings`.
   - Idempotency: double submit, refresh after POST, or a thread manager retry after a crash that charges, registers or sends twice.
3. **Edge cases**: empty, null, zero/negative, timezone/culture, concurrency, large input, failure paths.
4. **Breaking impact**: changed signatures, shared behavior, schema or serialization contracts that existing callers rely on. A removed UI item or token that other screens still use counts.
5. **Security**: injection, missing authorization on new endpoints, secrets, unvalidated input across trust boundaries.
6. **Performance**: N+1, queries in loops, missing pagination, sync-over-async.
7. **Deploy and rollback**: does the previous release still run on the schema after the Pre scripts (a new NOT NULL column without a DB `DEFAULT`, a rename, a drop in Pre)? Does a behaviour change for existing events sit behind a setting that defaults to the old behaviour, or does it switch on for every live event at deploy? Is every new `appSettings` key listed per environment, and what does the page do when it is missing?
8. **Debuggability**: when the new code fails in production, can the log be traced back to the row? A catch or error log names the operation and the ids (`eventId`, `sessionId`, `registrationId`) and logs the exception object, not only `ex.Message`; the message the user sees matches what happened.
9. **Readability, as a human reviewer** (Phong, 2026-10-28: review by human logic, not AI logic; the manager's complaint was AI-reviewed code where "humans will need meaningful names to figure out what different variables represent"). Read each new method as a teammate who has never seen it.
   - For every new or changed query, write one plain sentence of what it returns and check it against data where possible (a read-only `SELECT` on a local event, with the row count). Never write "query looks good" or "looks correct" without that sentence; a query that cannot be stated in one sentence is a finding.
   - A name whose content cannot be told without reading around it (`x`/`g`/`y` in multi-step queries, `data`, `result`, `list`, `temp`, anonymous members `A`/`B`, tuples leaving the method, magic literals) is a Should fix with the suggested name. Rules: "Code a human can read" in `.agents/rules/csharp.md`.
   - A chain or condition you had to work out step by step should be split into named steps; name them.
   - "Mostly correct" is wrong (the manager, 2026-11-12: small PRs exist to find and contain damage from AI use). A new helper or mechanism where the app already has a pattern for the same job (grep and name the usages), comments the surrounding code does not have, extra branches or messages nobody asked for, and a PR carrying more than one concern are each a Should fix.
   Duplication, dead code and misleading comments are low severity. No formatter-level nitpicks.
10. **No task IDs in code**: flag any comment, SQL script, or identifier that embeds a ticket number (e.g. `// ELO-1234`, `-- SDEV-99: ...`). The commit and PR carry the ticket; the code should explain *why*, not *which ticket*. Existing ones the PR does not touch are out of scope.

11. **What reviewers on this team keep catching**: walk the diff through `references/review-checks-from-prs.md` (46 checks learned from 190 PRs since January 2026: server re-checks UI preconditions, guards fail closed, posted money and limits recomputed, anti-forgery on state-changing POSTs, a new field reaching save/validate/export, guard parity across GET/POST/import, copied lines with the wrong constant, ...) and the "Learned from PR reviews" section of every `.agents/rules/*.md` file that matches a changed file. When a finding repeats one of them, quote its trace tag (person, PR) so the author sees it was raised before.

For SQL deploy scripts that re-create or ALTER a trigger, diff the body against `dbo/Tables/*.sql`; a stale copy silently drops a cascade. Recommend only syntax and APIs the project's target framework supports.

## Step 3a: Impact beyond the diff

Most major bugs here are not in the changed lines but in untouched code that depends on them. PR 4800 renamed one call inside an old `if`; the guard (fill `IsCheckedIn` only when self check in is on) was wrong for a newer reader (Guide app feedback gate) and blocked checked-in attendees on live events the day after release. Review passed because nobody read the guard.

For every changed column, flag / property, setting, guard, shared helper, business rule, message, and API field, answer these and grep the PR head to do it:

1. **Readers**: who reads it across the whole solution: server, `.Threads`, `Api.Models` (read by the Guide / Check-in apps, which are not in this repo), views, JS, `.Html` and `.Text` email templates, reports and exports, SQL triggers/views. Not only callers of the changed method.
2. **Writers and other producers**: every assignment and the `if` around it; every other way the same state comes about (UI, import, duplicate session, copy to new event, API, thread manager, Check-in app scan / offline, admin, portal). Code that only works for the path its author tested is the most common major bug.
3. **Meaning**: same name, different meaning? Default, null vs false, when it is filled, "currently" vs "ever", timezone, inclusive/exclusive.
4. **Guards**: a hunk inside an `if`, filter or early return puts the guard in scope. Is the guard right for every reader? A skipped branch leaves a default that reads as a real answer.
5. **Same rule elsewhere**: where else is this business rule implemented (portal vs app vs server save-time check vs report vs email vs thread manager)? Do they agree after the PR? A client pre-check stricter or looser than the server check is a bug.
6. **Time and versions**: live store app builds calling the new server; rows created before the release (null / default in new columns, backfill coverage); the window between code deploy and Post scripts; queued emails, reminders and thread manager work.
7. **Settings matrix**: each setting the code branches on, on and off, × each way the state is reached × each client × each role. Keep only combinations the code actually branches on.
8. **Lifecycle**: duplicate, copy to new event, delete / soft delete, undo, cancel, refund, transfer, check out. New `EventSessions` / `Events` columns belong in `DuplicateEventSession` and `CopySessionsFromOldEventToNewEvent`.
9. **Failure mode and blast radius**: loud error or silently wrong answer? How many events hit it, and what does the organizer's workaround cost?

Severity: reachable on a live event through a normal setting combination and silently wrong, blocking attendees, losing data or money, or needing a per-session / per-attendee workaround → 🔴, even when the changed line itself is correct. Put a short impact table (changed item · other readers/implementations · risky combination · consequence) at the top of the Findings when any row is non-trivial.

## Step 3a-2: Backward compatibility of anything a shipped client sees

Run this whenever the diff touches `Jolly.Eventleaf.Api.Models`, an `*ApiV*Controller` (Guide v4, Check-in v1, Lead Retrieval v2, Desktop v1), the `Jolly.Eventleaf.Api` project (customer integrations), `App_Start/WebApiConfig.cs`, or a helper whose result lands in an API model (`GuideApiDatabaseHelper` and friends). Store apps and customer integrations keep calling the new server for months, so review against the **released** client, not the next build.

Facts that decide what breaks here: conventional routes are `api/<app>/<ver>/{action}`, so the C# method name is the URL; simple parameters bind by name from the query string and take part in action selection; Newtonsoft writes PascalCase property names as declared; enums (including `ResultCodes`) go out as integers with implicit numbering; a property missing from the response reaches the app as its default.

Flag as breaking:
- Renamed or removed action, parameter, request property or response property (including nested models), or a new required parameter.
- Changed type, nullability, null vs empty list, date kind or time zone.
- An enum member inserted, removed or reordered (numbers shift); a new `ResultCodes` value returned to an app that does not know it.
- Same name with a new meaning or a new condition for when it is filled: a guard, early return, or `catch` returning a default. This is the dangerous kind because nothing looks renamed (5.1: `IsCheckedIn` filled only when self check in was on).
- Stricter validation or authorization on an existing action that an old app cannot satisfy.
- A model shared by several endpoints changed for one of them (`git grep` the model name).

Safe: new optional properties, new actions, optional parameters whose default keeps old behaviour, enum members appended at the end (if the app tolerates unknown values).

For each breaking item, write what the released client does with the new response (screen, branch, what the user sees). If the app code is not in the repo, turn it into a precise question for the app developer. Expect the fix to be "add next to the old one, keep the old one filled with what the live app expects, mark it `// X was replaced by Y; kept for app versions before n`, and put the field mapping in the PR description". A live-event client getting a wrong answer, a blocked flow or a crash is 🔴.

Repo-specific correctness checks that belong in every review: an id loaded from a public URL is verified against the event (`GetRegistration(eventId, registrationId)`); a helper that can return `null` is checked before `.Value` / `.First()` / property reads; `sent = sent || Send(...)` short-circuits and skips the send; check-in log queries filter `CheckInDate != null`; `returnUrl` redirects use `Url.IsLocalUrl`; `Send...Email` returns what `InsertMessage(s)` returned; HTML and Text email twins carry the same facts; Pre deploy scripts are add-only and idempotent, drops go in Post, cascade trigger ALTERs for new objects go in Pre; InlineEditor forms post every field (a field not rendered must be posted via `HiddenFor` or it is overwritten with its default). Style conventions are low priority: report them briefly under 🔵 and spend the effort on correctness.

## Step 3b: Verify every finding before it goes in the report

A wrong finding costs more than a missed one: the author has to disprove it, and the rest of the review loses credibility. Before writing the report, re-check each finding against the PR head, not against memory of the diff. Drop or downgrade anything that does not survive.

- **"This breaks a caller / page / link"**: prove the caller is reachable. Follow the chain all the way up: does the action or method that renders the caller still exist and is it uncommented? Is the page linked from a menu, a route, or another live view? Grep for `//////`, `//`, `/* */` around the caller's own entry point. A reference from a view whose action was already dead on master is not a regression; it is at most dead-code cleanup (🔵, scope creep).
- **"Unrelated code removed"**: check `git log -S` or the merge-base to see whether the removal is the PR's or was already on master and only appears as diff context.
- **"Runs a query per iteration"**: confirm the argument really is loop-invariant (which variable is passed, not which one you expect) and, if the data could vary per row, say what the correct per-row fix is instead.
- **"Unreachable branch / dead property"**: grep the PR head for every reader, including views, JS, and email templates, before calling it dead.
- **"Null / crash path"**: name the concrete input that reaches it. If you cannot name one, it is 🔵 at most.
- **Severity**: rate by what the user actually experiences on the PR head. Something that cannot be triggered from any live entry point is never 🔴.
- **"It builds" / "the author tested it"**: neither is evidence that a query, an insert or a page works. A build does not run EF translation or SQL constraints, and checks written by the author of the code share its assumptions. Say which real run would confirm or clear the finding.

If a check needs a build or a run you cannot do read-only, say so in the finding instead of asserting the outcome.

## Step 4: Report in chat

The report is the chat reply itself, in markdown. Write no file (no HTML, no markdown file, nothing in the sprint folder) unless Phong asks for one in that request (Phong, 2026-10-13).

**Language: Vietnamese** (Phong, 2026-11-10). Write every explanation in Vietnamese: the summary line, impact table, finding headings and bodies, Repro, Fix, "Checked and not an issue", task coverage and the closing line. No English translation alongside. Keep in English only what must match the code or the app: identifiers, file paths, `file:line`, code snippets, SQL, UI labels, setting keys and error messages as they appear. Section labels can be Vietnamese too (Ảnh hưởng ngoài diff, Phát hiện, Đã kiểm tra – không phải lỗi, Độ phủ yêu cầu); severity words become Phải sửa / Nên sửa / Cân nhắc.

Shape, in this order:

1. One line: what was reviewed (`PR 4845 <title>` or `commit 5564d81 <message>`, branch, files changed) and the counts, e.g. **1 Must fix · 2 Should fix · 3 Consider**.
2. **Impact beyond the diff**: only when a row is non-trivial, as a short table (`#`, changed item, other readers / implementations, risky combination, consequence); otherwise one line "No impact outside the changed code."
3. **Findings**, ordered Must fix (🔴), Should fix (🟠), Consider (🔵). Each finding is a heading `### F1 🔴 One-line claim` followed by:
   - `file:line` from the PR head (range for multi-line, the insertion point for something missing), as a clickable markdown link;
   - what is wrong and why it matters, with the concrete input that reaches it;
   - **Repro** (UI-only, optional) as a click path;
   - **Fix**: the concrete change, with a short code snippet when useful.
4. **Checked and not an issue**: one bullet per suspicion that was verified and dropped, with the proof in one line.
5. **Task coverage**: only when a task or ticket was provided, as a table (requirement, Covered / Missing / Partly, where or why).
6. One closing line: what still needs a real run to confirm (build, page, query), if anything.

No verdict paragraph and no "what is good" section unless asked. No findings at all: say so in one line and list what was checked.

Rules: `file:line` is mandatory in every finding. One finding per issue. Severity by consequence, not effort: a one-character data-corruption bug is Must fix. If the PR is clean, say so; do not invent findings.

**Reproduction steps are UI-only.** When a finding comes with repro steps, every step is something a tester clicks or types in the app. The database is read-only in a repro: a `SELECT` to look up an id or to observe a side effect is fine; never suggest `UPDATE`, `INSERT`, `DELETE`, backdating rows, flipping flags, or any config/DB hack to manufacture the state. If the state cannot be reached through the UI on the local setup (external processor id, month-end job, live PayPal), say so explicitly, name the environment where it can (staging with the sandbox processor), and prove the finding from code instead: the exact query or branch, plus evidence that the data shape exists in production (another query or page that reads it).

## Cleanup (only if asked)

```bash
git update-ref -d refs/remotes/origin/pr-review-<N>
```
