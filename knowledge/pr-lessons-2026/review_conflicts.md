## Conflicts with existing rules

### 1. Wrapping call arguments, and operator placement
- **A (existing rule):** `.agents/rules/csharp.md:15`: "A call either fits on one line or puts every argument on its own line. Do not wrap only the last argument" (Dmitrii Zaraev, PR 4842 ELO-4683, 2026-09-29). The csharp bucket backs it with PRs 4463, 4815, 4842 and 4045, where Dmitrii Zaraev asked and the author complied.
- **B (review bucket, kept-by-design):** Jonathon Fischer, the solution owner, says the only enforced layout rule is one parameter per line in method **signatures**. Long call argument lists may be grouped, and operator placement is not a rule either, so reviewers must not ask for them as required changes. Sources: PR 4512 ELO-4578, 2026-06-30, thread 21767 (raised by Dmitrii); PR 4521 ELO-4571, 2026-07-06, thread 21885 (raised by Dmitrii). The csharp bucket adds PR 4636 ELO-4597, 2026-08-04: leading vs trailing `&&` is personal preference. That conflicts with the "leading operator" requests that were fixed in PRs 3987, 4165 and 4095.
- **Why it is not auto-resolved:** B was explicitly kept-by-design. A came later (2026-09-29), but it is an author complying with a request, not a team decision overriding Jonathon.
- **Recommendation:** Keep `csharp.md:15` as a write-time habit (cheap on new lines), but mark it non-blocking: a reviewer may mention it and must not hold approval for it. Do not adopt a leading-operator rule. Confirm with Jonathon, or raise it at the conventions discussion Sandeep asked for (PR 4786).

### 2. Fix nits now vs do not send nits back to the author
- **A (existing):** `ef-coding-conventions` says: "Fix reviewer comments on new lines right away rather than deferring to a later refactor." The source is Dmitrii Zaraev, PR 4786 ELO-4657, 2026-09-16.
- **B (review bucket, kept-by-design):** Sandeep Jolly says not to block PRs on personal-preference nits. A refactor that really matters is made on a branch off the PR, not sent back to the author (PR 4392 ELO-4557, 2026-06-11). Small enhancement ideas go to a branch off the PR or a future ticket (PR 4544 ELO-4075, 2026-07-13).
- **Recommendation:** Both can stand, from different sides. The author fixes cheap style points on lines the PR adds. The reviewer does not block approval on them and moves larger ideas to a branch or ticket. If you agree, add one clarifying sentence to `ef-coding-conventions`. I wrote B into the new bullet "Scope stays with the ticket" without changing A.

## Open items (not fixed in the PR)

### 3. RestrictAccessAttribute skips the event-ownership check for cloud users (security gap)
- PR 4853 ELO-4421, 2026-10-05, thread 24647 (Lam Nguyen; Phong Tran). `RestrictAccessAttribute` skips the eventId-vs-customerId check when `CanLoggedInCloudUserAccessCustomer` is true (for example CloudSales assigned to the customer). Customer actions keep `DoesEventExist` (already a rule in `rules/csharp.md:28`), but any action without it is exposed. The gap was "recorded for a separate ticket".
- Related, from the csharp bucket: PR 4690 ELO-4360, 2026-08-18 (Lam Nguyen, not fixed). `[RestrictAccess]` does not check child ids in the route (`surveyId`) against the event.
- **Recommendation:** Open the ticket now if it does not exist yet. Until then, every Customer-area review checks for `DoesEventExist(customerId, eventId)` and for child-id ownership.

### 4. Threads copies of shared front-end files and email templates drift
- PR 4198 ELO-4357, 2026-04-28, thread 19870 (Lam Nguyen raised, Brett Changus agreed). Threads has its own copies of `Scripts/bootstrap-modal.js` and the shared CSS/JS, and the copy was deferred. **Checked on master today:** `Jolly.Eventleaf.Threads/Scripts/bootstrap-modal.js` still differs from `Jolly.Eventleaf/Scripts/bootstrap-modal.js`.
- PR 4796 ELO-4672, 2026-09-11, thread 23990 (Phong Tran; Lam Nguyen). The build-copy fix for email templates was applied to `Jolly.Eventleaf.Api` only; Threads, which sends most emails, was deferred until more regression testing is done.
- **Recommendation:** One follow-up ticket for Threads parity, covering both the modal JS/SCSS and the email template copy, with a regression pass on Threads-sent emails.

### 5. Taxpayer verification transitions leave no audit trail
- PR 4360 ELO-4525, 2026-05-21, thread 20506 (Lam Nguyen; Jonathon Fischer). Only Confirm writes a `TaxpayerInfoLogs` row; cancel, verify, reject and unverify do not. **Checked on master today:** `TaxpayerInfoController.cs:96` is the only `AddTaxpayerInfoLog` call.
- **Recommendation:** Ask Sandeep whether finance needs an audit row for each transition. If yes, raise a ticket.

### 6. Several registrants in one registration can pick the same single booth (suspected bug)
- PR 4580 ELO-4600, 2026-07-21, thread 22375 (Lam Nguyen; Sandeep Jolly). The ticket over-limit fix was not applied to booths, so two registrants in one registration can select the same single booth.
- **Recommendation:** Repro in the UI (one registration, two registrants, a floor with one free booth). If it reproduces, raise a bug.

### 7. Release test should run Pre, then Post, then Rollback
- PR 4751, 2026-09-01, thread 23571 (Dmitrii Zaraev; Phong Tran). Drops now run in Post, so the release checklist should run Pre, then Post, then Rollback on the test server and confirm the previous release still runs.
- **Recommendation:** Add it to `ProductRelease/` release checklist. That is your file, so you decide.

### 8. Sql-Test-Deploy.yml vs Sql-Live-Deploy.yml parity
- PR 4722, 2026-08-27, thread 23370 (Lam Nguyen; Phong Tran). The live pipeline was missing files that the test pipeline had been updated with; this was deferred. **Checked today:** a grep of the `.sql` / `.ps1` / `.dacpac` names both files reference shows no difference, but stages and parameters were not compared.
- **Recommendation:** A manual side-by-side diff of the two pipelines before the next live SQL deploy. If they match, close the item.

### 9. Replaced helper left without callers
- PR 4541 ELO-4587, 2026-07-08, thread 22005 (Dmitrii Zaraev; Sandeep Jolly). `SelectTypesForFeePayments` was replaced but not deleted. **Checked on master today:** `Helpers/TransactionLambdaHelper.cs:252` still defines it and nothing calls it.
- **Recommendation:** Delete it in the next cleanup PR. The rule itself is already covered by "dead code" in `pr-code-review`.

### 10. PublicApiDatabaseHelper: similar error pattern not fixed, methods possibly unused
- PR 4698 ELO-3415, 2026-08-19, thread 23099 (Dmitrii Zaraev; Phong Tran). The error-message fix was not applied to a similar method, which also looks unused.
- **Recommendation:** Check for callers. Delete the method if unused, otherwise apply the same fix (it would come under "Fix every copy").

### 11. Sponsors without a sponsorship level (null `EventSponsorshipLevelsId`)
- PR 3890, 2026-02-25, thread 17904 (Sandeep Jolly; roman.y). Sandeep expected `GetNumberOfSponsorsForSponsorshipLevel` / `MoveSponsorInLevel` to fail for a null level. **Checked today:** both take `int? sponsorshipLevelId` (`Helpers/Database/EventSponsors.cs:1038`, `:1848`), so a crash is unlikely, but the null-level ordering was never confirmed.
- **Recommendation:** Run a UI check (import sponsors without a level and check their order). Low priority.

### 12. Do not approve while Jira comment items are open
- PR 3648 ELO-4377, 2026-01-09, thread 16575 (Jonathon Fischer). Approval was held until the Jira items were resolved; the lesson is marked not-fixed.
- **Recommendation:** Decide whether this becomes a process rule next to "Where findings go" (PR 4408). I did not write it as a rule.

## Checked and closed (no action)

- PR 4068 ELO-4402, 2026-04-09, thread 18981 (Jonathon Fischer; observed in the final diff, never raised): the embed guard could never take the deny branch. On master, `UrlManager.IsRequestFromAllowedEmbedHost` (`Helpers/UrlManager.cs:1581`) returns `false` for an empty allowed host, a missing referrer and a mismatch, so deny is reachable. The bug was fixed by later PRs.
- PR 4815 ELO-4666, 2026-09-19, thread 24270 (Dmitrii Zaraev): new EventSessions columns had no visible Pre script. On master, `Deploy Queries Library/5.1/Pre/ELO-4666-01-AddEmailOptionsToEventSessions.sql` and `01-AddSelfCheckInFieldsToEventSessions.sql` exist.
- PR 4688 ELO-4368, 2026-08-17, thread 22998 (Lam Nguyen): `RemoveConstraintsAndDropColumn` was missing in local DBs. It is now in the SSDT project (`dbo\StoredProcedures\RemoveConstraintsAndDropColumn.sql`, sqlproj line 622).
