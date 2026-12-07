---
name: ef-coding-conventions
description: "Apply Eventleaf team conventions when implementing or reviewing C#, EF/SQL, Razor, JavaScript or SCSS changes."
---

# ef coding conventions

These rules come from real PR review threads on this repo (PR 4786 / ELO-4657, two review rounds; PR 4797 / ELO-4594, reviewed by Phong Tran, Lam Nguyen, Dmitrii Zaraev, answered by Jonathon Fischer; PR 4815 / ELO-4666, reviewed by Jonathon Fischer and Lam Nguyen; PR 4186 / ELO-4342, Manager's fix-up of the palette conversion; PR 4842 / ELO-4683, reviewed by Lam Nguyen and Dmitrii Zaraev; PR 4845 / ELO-4623, reviewed by Dmitrii Zaraev, Jonathon Fischer and Lam Nguyen; PR 4853 / ELO-4421, reviewed by Dmitrii Zaraev and Jonathon Fischer). Each one cost a review round trip once. Applying them while writing saves the reviewer from repeating them, and reviewers on this team do repeat them: "since these are new lines, they might as well be changed right away".

Two ways to use this file:

- **Implementing**: the checklist rules load on their own when a matching file is opened or edited. Before committing, re-read the rule files that match the diff (table below) against it.
- **Reviewing**: Read every rule file whose paths match the changed files (for a whole PR, read all seven), walk the diff against them and report every miss with `file:line`. For conventions, only new or changed lines count; old code that breaks a style rule is left alone unless the change touches it. For correctness the scope is wider: untouched code that reads, produces or re-implements what the diff changed is in scope (see the impact pass in `api-contracts.md`).

Conventions are low priority (Manager rates them P5). Apply them quietly and spend the review effort on correctness, load and failure behaviour. Never argue a convention inside a PR thread; note it for a later conventions discussion.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- Correctness, performance (queries, loops, large events) and stability (error handling, logging, retries) findings come before any convention finding; a clean-looking diff that is slow or fragile is not done.
- **No patches**: after fixes for review comments, walk the whole branch diff against every matching rule file again from the first file, not only the lines that changed.

## Where the checklist lives

The rules are split by the files they apply to, in `.agents/rules/` of this repo. They are the single source: add or change a rule there, not here.

| File | Loads for | Sections |
|---|---|---|
| `.agents/rules/csharp.md` | `**/*.cs` | Signatures and calls, expressions, PDF generation, entry points and redirects, loops and merges, thread managers and transactions, production reality (real-stack run, fast-written mistakes, blast radius, debuggable failures) |
| `.agents/rules/api-contracts.md` | `Jolly.Eventleaf.Api.Models/**`, `Jolly.Eventleaf.Api/**`, `*ApiV*Controller.cs`, `Helpers/ApiDatabaseHelpers/**` | Impact pass, backward compatibility, shared flags |
| `.agents/rules/emails.md` | `Helpers/EmailSender.cs`, `**/Areas/Email/**`, `**/ThreadManagers/**` | Send return values, branding `eventId`, HTML/Text parity, payment dates |
| `.agents/rules/database.md` | `Jolly.Eventleaf.Database.Sql/**`, `Jolly.Eventleaf.Database.Models/**`, `Helpers/Database/**` | Table design, Deploy Queries Library, triggers, EDMX |
| `.agents/rules/razor-views.md` | `**/*.cshtml` | Form ids, wording, discontinued settings, hidden fields, InlineEditor, reuse of existing UI patterns |
| `.agents/rules/javascript.md` | `**/Scripts/**/*.js`, `**/*.cshtml` | Form id consts, `const`, `.on()`, scoped selectors, WebGrid callback, options objects, Summernote flags |
| `.agents/rules/scss.md` | `**/*.scss`, `**/Content/**/*.css` | Palette mapping by meaning, red stays red, rebuild compiled CSS |

When a PR review adds a new convention, put it in the matching rule file (reactive rule workflow: fix once, never again). Only after Phong has decided it: a comment he has not settled, or one that contradicts an existing rule, is recorded as open ("open point from PR nnnn") and the conflict is shown to him, never resolved by editing the rule.

## Process

- After merging master into a feature branch, build every project (Models, Sql, Web, Threads) before committing. Git can merge cleanly and still leave the build broken. Fetch, merge, resolve, re-read the files both sides changed for semantic clashes, build the whole `EventleafOnline.sln` (Debug|x64), revert email views the build copied into the Api project, and push the merge commit on its own before any code commit.
- Self-review the whole branch diff against every matching rule file before the PR is pushed, not after the reviewers comment. PR 4853 (ELO-4421) collected 16 comments on about 500 lines; most were conventions already typical for this team, and two were logic the sibling code already showed (`IsPublished` on activity counts, `StartsWith` search). Compare each new method, count and search with its closest sibling (`EventAppUsers` for a new app report) before pushing.
- Fix reviewer comments on new lines right away rather than deferring to a later refactor.
- Before opening the PR, read the ticket Description sentence by sentence and tick each one off against the diff. "When the transactions are found, there should be a button to download the Confirmation PDF" was a whole feature the first push of PR 4797 did not have; Lam found it by reading the ticket, not the code.
- A review comment that says "Not used" names the member: "`CardholderName` is not used". Once the property is deleted the thread no longer points at anything, and the next reader cannot tell what was removed (Jonathon). Same for "duplicate", "typo", "missing": quote the thing.
- Keep the last "cleanup" commit as small as the name says. Rewriting a working `InsertMessages` call into a `||` one-liner in a "minor cleanup" commit is how PR 4797 lost the admin emails after the reviewers had already approved the send logic.
- When a review asks to move code, keep behaviour identical and say so in the reply.
- When a reviewer asks "what is X used for?" on a new parameter or property, put the answer in an XML doc on it, then reply. The next reader of the code will ask the same question.
- Reviewers compare JOIN and Attendee code against the Web project ("is this handled the same way as Web?", "in Web it is handled via authorization filter"). Mirror the Web mechanism and name the counterpart (`LogInEmailViewModel.ReturnUrl`, `GetPostSignInRedirect`) in the reply.
- Editing files from a script must keep the file's BOM and CRLF; most `.cs` files carry both. Check with `git diff` that the first line and the line endings did not change.
- A test email must be built with the same inputs as the real send (the reminder's session id for the session feedback and certificate links), otherwise the organizer previews different links than attendees receive.

## Review output

When reviewing, report in this shape, most important first:

```
[C#] /Helpers/EmailSender.cs:2696  bare literal, use convertHtmlToPlainText: true
[DB] Deploy Queries Library/5.1/Pre/ELO-4666-01-....sql:1  two tables in one Pre script, split
```

Prefix with the section name, give the exact line, and state the fix in a few words. Findings about correctness (wrong query, missing null check, lost functionality) go above convention findings.
