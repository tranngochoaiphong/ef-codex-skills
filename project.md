# Eventleaf

ASP.NET MVC 5 (.NET Framework) event platform, EF6 DB-first, SQL Server. One solution: `EventleafOnline.sln`, built `Debug|x64`.

## Projects

| Project | What it is | Local URL |
|---|---|---|
| `Jolly.Eventleaf` | Main web app (Admin, Customer/organizer, Attendee, Email areas). webpack runs as its PreBuildEvent | https://localhost:44300 |
| `Jolly.Eventleaf.Api` | Public / mobile-app API (Guide, Check-in, Lead Retrieval, Desktop badge app) | 44310 |
| `Jolly.Eventleaf.Threads` | Background workers: drains `MessageQueue` (email/SMS), reminders. Workers only start after a page on it is hit | 44320 |
| `Jolly.Eventleaf.Api.Models` | Contracts read by already-shipped app versions. Any change here needs a backward-compatibility check |  |
| `Jolly.Eventleaf.Database.Models` | EDMX (`EventleafModel.edmx` + T4) and entities |  |
| `Jolly.Eventleaf.Database.Sql` | SSDT project: `dbo\Tables\*.sql` + `Deploy Queries Library\<version>\Pre|Post|Rollback` |  |

Other folders: `ProductRelease/` (release checklists, `DB-SCHEMA-CHANGES-HANDLING.md`), `pipelines/` (Azure DevOps YAML).

## Build and run

- Whole local loop: `..\build-and-run-eventleaf.bat` (flags `/pull /nodb /noweb /rebuild /release /nobrowser`). Services only: `..\start-eventleaf-services.bat` (LocalDB `JollyCloud`, Elasticsearch, smtp4dev, Azurite).
- **Never run either as administrator.** Elevated runs wedge LocalDB.
- Build without starting sites: MSBuild `EventleafOnline.sln /t:Restore /p:RestorePackagesConfig=true` then `/t:Build /p:Configuration=Debug /p:Platform=x64 /m`. Success = `0 Error(s)`. CS1591 and MSB3277 warnings are old noise.
- Web project alone: build `Jolly.Eventleaf/Jolly.Eventleaf.csproj` **without** `BuildProjectReferences=false` (otherwise it picks up a stale Models DLL).
- `npm install` needs `--legacy-peer-deps`.
- No test project in the solution. The regression suite is the separate repo `D:\Phong\Jolly Tech\jollytechnologies\Eventleaf.Tests` (Playwright UI + Bruno API, rules in "Test suite" below). Verify by building, by that suite, by a SELECT against `(LocalDB)\JollyCloud` / `Jolly.Eventleaf.Database`, and by using the page in the browser (the full loop is in skill `implement-ticket`). Query: `sqlcmd -S "(LocalDB)\JollyCloud" -d Jolly.Eventleaf.Database -E -i <file>.sql`. "Server is not found" means LocalDB is stopped: run `..\start-eventleaf-services.bat` (non-elevated) first.
- The build copies email views from `Jolly.Eventleaf\Areas\Email\Views` into the Api project. Revert those artefacts; they are not part of a change.

## Local-only state (never commit)

- `Jolly.Eventleaf\Web.config` carries local Elastic settings (`ElasticEndpoint`, `ElasticApiKey`) and `StorageConnectionString = UseDevelopmentStorage=true`.
- Never put keys, passwords or connection strings in this file, skills or memory.

## Code conventions (full list in `.agents/rules/*.md`, consult the matching paths when editing; review flow in skill `ef-coding-conventions`)

- Files are UTF-8 **with BOM** and **CRLF**. Do not edit with Git Bash `sed -i` (it rewrites the whole file as LF). Use the Edit tool or a PowerShell byte-safe replace. Check the diff for encoding, line endings and ticket comments after editing.
- Minimal diffs in the style of the surrounding code. Deliver exactly what was asked; extra hardening is suggested separately.
- New method signatures: one parameter per line. Name bare literal arguments (`convertHtmlToPlainText: true`). Use `nameof()` for action names.
- Comments: the standard 3-line `/// <summary>` with one short sentence. No `<param>`/`<returns>`, never collapsed to one line, **no ticket numbers** (`// ELO-xxxx`) in new code.
- Existence checks go through `DatabaseService.DoesXxxExist(...)` built on `.Any(...)`. Include `!x.IsDeleted` on soft-deleted tables.
- A new column on a table with a copy/duplicate path (e.g. `EventSessions`) is added to every copy initializer in the same change.
- Views: `@using EnumHelper = Jolly.Eventleaf.Helpers.EnumHelper` (otherwise ambiguous). Organizer-side labels are hard-coded English; enum options use `[Description]` + `EnumHelper.CreateSelectList`.
- SCSS colours map by meaning and hue family, never by nearest RGB. Red/error stays `$color_red`.

## Database changes

- DDL lives in two places on purpose: `dbo\Tables\*.sql` **and** a script in `Deploy Queries Library\<current version>` (currently **5.2**). Register both in the `.sqlproj`.
- **Pre** = add-only and idempotent. **Post** = drops and deletes the old release still needs. **Rollback** only when something is dropped.
- `ALTER TRIGGER` for the `INSTEAD OF DELETE` cascades goes with the objects it depends on (adding cascade → Pre, after the CREATE scripts).
- Script names from 5.2 on: `nn-ELO-xxxx-What.sql`, one per table; `nn` runs across all tickets in the version folder (next free number on master; renumber at merge if another PR took it first). PK + FK + index only, no CHECK constraints, enums stored as strings.
- EDMX: T4 does not run from the CLI and wipes `EventleafModel.cs` when it fails. Hand-write the generated class in T4 style and build the Models project to validate.

## Git and Azure DevOps — hard rules

- Phong makes all commits and pushes. Leave changes local and provide the suggested command. External writes, including PR updates and ticket creation, are performed by Phong.
- **Never push, and never write to Azure DevOps** (no PR create/update, comments, votes, work-item edits, pipeline runs). Reading is fine: `git fetch`, `az` / REST GETs, PR diffs.
- Remotes: `origin` = company repo, `lab` = Phong's personal Azure DevOps.
- Merge from master = its own merge commit, built before it is final, pushed on its own. The skill only runs when Phong types `$merge-from-master`; when he asks for a merge in words, ask him to type it instead of merging by hand.
- Never write `UPDATE`/`INSERT`/flag flips into repro or test steps. Repro is UI only; SELECT to look things up is fine.

## Test suite (Eventleaf.Tests)

- Every test skill (`implement-ticket`, `peer-test`, `ticket-qa-review`, `sprint-regression-review`) uses the test cases in `D:\Phong\Jolly Tech\jollytechnologies\Eventleaf.Tests`: find them by ticket in `traceability.md` (`@ELO-xxxx`) and by domain (`@domain-<name>`), read the case in `specs/<domain>/<ID>-*.md`, run them with the commands in its `README.md` against the local sites (44300 / 44310).
- The suite is **stable and read-only for Codex** (Phong, 2026-11-21). A failing case is a finding in the app code, never a reason to edit, skip, loosen or re-tag the test.
- A case changes only when the ticket intentionally changes the behaviour it checks, and only after Phong agrees in chat: first list the case IDs, the spec line and assertion, old vs new expected result and the ticket line that changes it, then wait. New cases need the same OK (spec first, `ai/generate-tests.md`). After an approved edit: `npm run lint:ids`, `npm run trace`, and the case run 3 times (`--repeat-each=3`). Commits in that repo are Phong's.
- A skipped case (missing `.env` value, sandbox, mailbox) counts as `NOT_RUN` with its reason, never as passed.

## Where things go

- Code reviews (PR, commit or branch): the findings are the chat reply, no file, unless Phong asks for one.
- QA reviews, sprint reviews and refinements: HTML in `D:\Phong\Jolly Tech\Development\{Sprint name}\`, never inside the repo. The chat reply is the file link.
- Story requirements catalogue: skill `story-requirements` (read) / `capture-story-requirements` (writes a proposal; the catalogue and all business knowledge live in `.claude/`, read-only for Codex). On conflict the newest sprint wins; stale text is removed from the older entry (Superseded-by pointer) and every edit is listed in the report.
- Anything touching `Jolly.Eventleaf.Api.Models`, `*ApiV*Controller` or API helpers: run `api-backward-compatibility`. Any shipped change: `change-impact-analysis`.

## Performance, quality and stability first

- These three outrank everything, including speed. Never work in patches: after any fix, or when a function, signature, query or approach changes midway, stop, update the brief and commit plan, update every caller in one pass, and re-run every check from the start (build, `_Verify.sql`, UI checks, impact, `ef-reviewer` on the whole branch). Every commit is complete on its own; no follow-up "fix" or "cleanup" commits.

## Human logic, not AI logic

- Code is written and reviewed the way a careful human developer would (Phong, 2026-10-28, after the manager found AI-assisted code nobody understood). Every name says what it holds in business terms, every query can be said in one sentence, and Phong must be able to explain every line he commits. Rules: "Code a human can read" in `.agents/rules/csharp.md`; walkthrough before every commit message (`implement-ticket`); reviewers state what each query returns, with a row count, never just "looks good".
- Hard-to-read code a ticket must change is tidied first (rename, extract named steps, no behaviour change) in its own verified commit before the behaviour change; that is planned, not a follow-up cleanup.
- "Mostly correct" is wrong (the manager, 2026-11-12): small PRs exist to find and contain damage from AI use, not to encourage it. Every line is proven by a check or a sibling pattern before it is suggested; the app's existing pattern beats a new helper; no comments, messages or branches beyond the request. Details: "Human logic" in `implement-ticket`.

## Implementing a ticket

- Follow skill `implement-ticket`: spec (refinement Section E, or a brief Phong approves) before code, `_Verify.sql` and UI checks before the first edit, pass/fail table after each commit's worth of work, `ef-reviewer` in a fresh context before done, and a commit message only together with its pass/fail table.

## Session and context

- One session per ticket or topic. When a request is unrelated to the session's ticket, say so once and suggest a new session; Phong decides.
- After two failed corrections on the same point, suggest a fresh chat, with a short prompt that carries what was learned.
- Searches that sweep many files, the story catalogue or git history go to an `Explore` subagent; keep only its conclusions here, and open the cited lines before relying on them.
- When compacting, always keep: ticket ID and branch, the refinement and `_Verify.sql` paths, the list of modified files, the latest pass/fail table, and every decision still waiting for Phong.
- Never write the name Sandeep in chat replies, drafts or files in this repo (Phong, 2026-11-04). Refer to the role instead: "the manager" or "the approver".

## Decisions stay with Phong

- AI proposes, Phong decides: scope changes, a convention that contradicts an existing rule, pushing back on a reviewer, anything the ticket or brief does not settle. Give the options with a recommendation and wait; do not pick one by acting on it.
- A rule in `.agents/rules` is written or changed only after Phong has decided it. A reviewer comment still open in the PR is recorded as open, not as a rule.

## Before saying any task is done

1. Diff re-read against the request: nothing added that was not asked for, no ticket numbers, BOM/CRLF intact.
2. Every finding in a review re-checked against the real code (real callers, reachable path) before it is reported.
3. Say which level is reached (code written / verified / accepted / released) and list every check as `PASS`, `FAIL` or `NOT_RUN` with its reason; reading code is not evidence that it runs, and `NOT_RUN` never counts as passed (Status words in `implement-ticket`). For a ticket the list is the output of `python .agents/tools/verify/verify.py status --markdown`, not typed; `STALE` counts as `NOT_RUN`.
