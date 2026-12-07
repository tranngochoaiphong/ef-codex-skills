# Decisions waiting for Phong (from PR lessons 2026)

Nothing below is applied to the rules yet. Decide each item; then the matching rule file or catalogue entry is updated.


---

# csharp

# C# bucket: conflicts, open items, suspected bugs

## A. Conflicts with existing rules (need Phong's decision)

### A1. try / catch in controller actions that return JSON
- **A (existing, csharp.md "Expressions")**: new controller actions and their private methods have no `try` / `catch`; `AiHandleErrorAttribute` logs and shows the error page (Dmitrii Zaraev, PR 4853 ELO-4421, 2026-10-05; also PR 4716, 4045, 4028).
- **B (lesson, kept-by-design)**: keep `try` / `catch` in actions that return `Json(new { success, errorMessage })`, because the global handler renders an HTML error page an AJAX caller cannot read (Dmitrii Zaraev raised, Lam Nguyen kept it; PR 4716 ELO-4579 t23270, 2026-08-24). Related: PR 4721 t23356 (Dmitrii, 2026-08-25) requires every JSON error path to return JSON.
- **Recommendation**: add an explicit exception to the existing rule: an action whose caller expects JSON keeps one `try` / `catch` that logs with `ex.LogException(Request)` and returns `Json(new { success = false, errorMessage = UntranslatedStrings.ErrorDataFetch })`. Otherwise B and PR 4721 cannot both hold.

### A2. Rationale comments
- **A (existing, csharp.md)**: comments are one informational line, "No rationale ... Rationale goes in the PR description" (Phong, ELO-4623).
- **B (lessons)**: when an obvious API is replaced for a platform reason, add a short comment saying why, or a later cleanup reverts it (`File.WriteAllBytes` instead of `Image.Save` on Azure; Brett Changus, PR 4006 ELO-4506 t18546, 2026-03-19). PR 4390 ELO-4533 t20807 (Lam Nguyen, Sandeep Jolly, 2026-05-22) also wrapped the DEBUG-only fallback "with an explanation".
- **Recommendation**: allow one exception: a one-line "why" comment when the obvious code would break (platform workaround, `#if DEBUG` fallback). Everything else stays in the PR description.

### A3. Empty `<param>` / `<returns>` tags
- **A (existing, csharp.md)**: no `<param>` / `<returns>` tags; in an existing block, empty tags already there stay as they are (Phong, PR 4845, 2026-09-30).
- **B (lesson)**: do not leave empty `<param>` / `<returns>` tags on public methods; fill them or remove them (Dmitrii Zaraev, fixed by Lam Nguyen by filling all of them on `AzureAdHelper.GetAzureAdToken`; PR 4388 ELO-4543 t21207, 2026-06-05).
- **Recommendation**: keep A (newer, Phong's decision). B adds nothing for new methods, which have no tags anyway. Only open question: should a new method generated with empty tags have them deleted? A already implies yes.

### A4. `IsNullOrEmpty` in validation attributes
- **A (existing, csharp.md)**: validate user-typed text with `string.IsNullOrWhiteSpace` (Dmitrii Zaraev, PR 4797 ELO-4594, 2026-09-15).
- **B (lesson, kept-by-design)**: inside a validation attribute leave empty/whitespace to `[Required]`; `JollyDefaultModelBinder` trims posted strings, so `IsNullOrEmpty` after trimming is enough (Dmitrii raised, Lam Nguyen kept with a comment; `AccountPasswordAttribute`, PR 4583 ELO-3765 t22409, 2026-07-30). Verified: `Jolly.Eventleaf/CustomModelBinders/JollyDefaultModelBinder.cs:16` does `stringValue.Trim()`.
- **Recommendation**: keep A (later, and it "doesn't hurt"). Add a note that A also applies inside validators, because the trimming binder does not run for values set outside model binding.

### A5. Removing old ticket-number comments from touched code
- **A (existing, csharp.md + .agents/project.md)**: no ticket numbers in new comments; "Older code carries them". Minimal diffs.
- **B (lesson)**: remove old ticket comments (`// SDEV-1358`) from code you touch (Dmitrii Zaraev, fixed by Lam Nguyen; PR 4045 ELO-4503 t18901, 2026-04-07).
- **Recommendation**: remove one only on a line the change already edits; do not sweep a file for them.

### A6. Claim about `EventleafAuthorizeAttribute` (corrected in rule S12)
- **Lesson (kept-by-design)**: a POST may take a view model instead of `int customerId` because "`EventleafAuthorizeAttribute` reads CustomerId from the bound view model" (Phong Tran raised, Jonathon Fischer answered; PR 4728 ELO-4514 t23383, 2026-08-26).
- **Code**: `Helpers/EventleafAuthorizeAttribute.cs:97-110` (`GetParameterValue`) only reads an action parameter literally named `customerId`. With a view model it gets 0 and returns at line 29-34, so it runs no customer check. What actually reads `CustomerId` from the model is `RestrictAccessAttribute` via `FilterHelper.GetParameterIntValue` → `GetPropertyValueFromScalarOrSimpleClassParam`. `PaymentSettingsController` has `[RestrictAccess]` at class level (line 28), so `ConfirmRemoveBillToAccount(RemoveBillToAccountViewModel)` is still checked, with the same cloud-user gap as in csharp.md.
- **Recommendation**: rule S12 is written with the corrected mechanism. Phong should decide whether the rule should say "and `RestrictAccess` must be on the controller" (current draft) or forbid view-model-only POSTs in Customer controllers.

## B. Disagreements without a decision

### B1. Leading vs trailing `&&` / `||` when wrapping conditions
- **A**: put `&&` / `||` at the start of continuation lines (Lam Nguyen, fixed by Dmitrii Zaraev; PR 3987 ELO-4377 t18479, 2026-03-18; PR 4165 ELO-4536 t19688, 2026-04-22).
- **B (later, kept-by-design)**: leading vs trailing is personal preference; do not enforce it or change existing blocks (Jonathon Fischer; PR 4636 ELO-4597 t22712, 2026-08-04).
- **Recommendation**: no rule. If Phong wants one: leading operators on new lines only, existing blocks untouched.

## C. Resolved by "later PR wins" (for trace, no action)

- Try / catch on one-line helpers: Lam Nguyen asked to remove it from `RegistrationHelper.IsRegistration*` enum comparisons (PR 3934 t18272, 2026-04-13); Jonathon Fischer asked for it on `EmailHelper.AreEmailsEqual` in the same PR (t19128) and again on trivial helpers in PR 4781 (2026-09-09) and PR 4800 (2026-09-17). Later wins; csharp.md already says every helper gets one. The `IsRegistration*` methods are still without try/catch; leave them (old code).
- Null check for "truly exceptional" nulls in controllers: Dmitrii Zaraev kept none (PR 4028 ELO-4470 t18679, 2026-03-26); later PR 4082 (2026-04-07) and PR 4853 (2026-10-05) require the null check + `ShowErrorPage(DataFetchError)`. Later wins; covered.
- Enum placement: PR 4703 (Jonathon Fischer, 2026-08-24) enums above the static class in the helper file; PR 4800 (Dmitrii Zaraev, 2026-09-17) each class and enum in its own file. Later wins (rule N9).

## D. Open items (not fixed in their PR)

1. **SurveyController child ids not scoped to the event (suspected bug, still in code).** Lam Nguyen, PR 4690 ELO-4360 t23018, 2026-08-18: acknowledged, not changed. Verified: `Areas/Customer/Controllers/SurveyController.cs` `CancelSurvey` (409-410), `CloseSurvey` (474-475), `ToggleSurveyState` (269) call `DatabaseService.GetSurvey(surveyId)` and only compare `SurveyId`, never `EventId == eventId`. A user of customer A with a valid `customerId`/`eventId` can act on customer B's survey. The rule is already in csharp.md (child ids scoped to the event). **Recommendation**: separate ticket, add an event-scoped `GetSurvey(eventId, surveyId)` or `DoesSurveyExist(eventId, surveyId)`.
2. **POSTs without anti-forgery validation.** `TaxpayerInfoController.UploadTaxpayerIdProofDocument` (line 131) and `RemoveTaxpayerIdProofDocument` (line 178) have `[HttpPost]` without `[ValidateAntiForgeryToken]` (PR 4360, "broke them"); chargeback modals (PR 4564) and React `ExhibitionFloorDesigner` posts (PR 4721) likewise. **Recommendation**: one ticket to send the token as a request header for `$.post` / React / upload calls and validate it; until then rule S10 (no token rendered if not validated).
3. **Mixed argument layout still in `Controllers/DesktopApiV1Controller.cs:26-28, 48-50`** (`LogHelper.LogSignIn(SignInType.Api, SignInLevel.Customer,` then named `outcome:` then two positional args). Dmitrii Zaraev, PR 3895 ELO-4300 t18080, 2026-03-04, not fixed. Rule exists; fix when the file is next touched.
4. **Currency presets inline in `PaymentSettingsController`** (which currencies support the Eventleaf processor) should be a named method/constant in `SubscriptionHelper`/`Constants` like `IsGuideAppAllowed`. Dmitrii Zaraev, PR 4093 ELO-4480 t19172, 2026-04-14, thread left active. **Recommendation**: accept as a rule ("named presets live in SubscriptionHelper/Constants") if Phong agrees.
5. **Boolean setting name `AppSettingsHelper.EnableCloudAdminSetup()`** should read as a question (`IsCloudAdminSetupEnabled`). Dmitrii Zaraev, PR 4603 ELO-4605 t22498, 2026-07-25, not changed (still `EnableCloudAdminSetup` in `Helpers/AppSettingsHelper.cs:65`). Rule N1 covers new code.
6. **Stripe `RawJObject` is `[Obsolete]`**; new code should use `RawJsonElement`. Dmitrii Zaraev, PR 4635 ELO-4610 t22721, 2026-08-05, deferred to another ticket. Still 5 uses in `Helpers/Payment/Stripe/StripeHelper.cs`.
7. **Commented-out block in `Areas/Admin/Controllers/MoneyController.cs`**: Dmitrii Zaraev asked to delete it (git keeps history) or say why it stays; Jonathon Fischer left it (PR 4797 ELO-4594 t24097, 2026-09-15). **Recommendation**: rule "delete unused code instead of commenting it out" if Phong agrees; not verified which block is still there.
8. **`Url` vs `RelativeUrl` property naming** (Dmitrii Zaraev, PR 4144 ELO-4479 t19676) and **try/catch in new `UrlManager` methods** (t19677), both left open in 2026-04-23. Master now has `UrlManager.GetProposalSubmissionRelativeUrl` with try/catch and `GetProposalSubmissionUrl` building on it (`Helpers/UrlManager.cs:771-789`), so both look done later. Candidate rule: `XUrl` absolute, `XRelativeUrl` relative.
9. **Divide by zero in `ElasticLogSearchService`** (Sandeep Jolly, PR 4394 ELO-4544 t21359, 2026-06-11, not fixed in that PR). Now guarded: `Helpers/LogSearch/ElasticLogSearchService.cs:502` checks `size > 0`. Closed.

## E. Dropped lessons
- PR 4095 t19748 (`TypographyHeadingsFontSize` as `int`): fix unclear. `DesignViewModel.TypographyHeadingsFontSize` is still `string` (`Areas/Customer/Models/DesignViewModel.cs:101`); server-side validation (rule S4) is the guard. Possible follow-up if Phong wants numeric typing.
- PR 4392 t20872 (Salesforce `AddToCampaign` check): fix unclear in the digest; the check exists in `Helpers/CrmHelpers/SalesforceHelper.cs:309`. Too specific for a rule.
- PR 4692 t23033 and PR 4695 t23442: pipeline YAML (maintenance actions, SQL scale-up tiers), not C#; belong in a pipelines note.


---

# database

# Database bucket: conflicts, open items, suspected issues

## Conflicts with the existing written process / rules

### 1. Backfill in Pre or after publish
- **A (lesson, kept-by-design):** PR 4462 ELO-4532, 2026-07-14, thread 21411. Jonathon Fischer argued a backfill belongs in POST-PUBLISH; Sandeep Jolly (owner) kept adding tables/columns **and the backfill** in PRE-PUBLISH, so the new app and the script never write the new columns at the same time. Also PR 4462 thread 21431 (Sandeep): "copy data immediately before and after publishing".
- **B (existing):** `ProductRelease/DB-SCHEMA-CHANGES-HANDLING.md`, Release B: "After deploying Rn: Copy/backfill existing data from Cn-1 to Cn". `.agents/project.md`: "Pre = add-only and idempotent". The doc was reworked later (PR 4688, 2026-08-17, and PR 4751, 2026-09-01) and still says after deploy. Master practice agrees with B: `5.1/Post/01-BackfillSelfCheckInFieldsOnEventSessions.sql`.
- **Recommendation:** keep B (backfill after publish, in Post) as the rule; add a note that a backfill of brand-new columns the old code never reads may also run in Pre, and a rename copy runs before and after publish. Phong to decide whether to write that exception.

### 2. Where Rollback scripts live
- **A:** PR 4598 ELO-4482, 2026-08-25, thread 23248 (Lam Nguyen raised, Jonathon Fischer rule) and PR 4688 ELO-4368, 2026-08-17, thread 23044 (Dmitrii Zaraev raised, Jonathon Fischer): Rollback scripts go in the **previous** version's folder (`4.14/Rollback`, plus `PRE-ROLLBACK-TODO.txt`).
- **B (later, kept-by-design):** PR 4751, 2026-09-01, thread 23559 (Lam Nguyen raised, Phong Tran solution): Rollback scripts go in the **same** version folder as the drop (`5.0/Rollback`), one pipeline folder input; "team agreed and DB-SCHEMA-CHANGES-HANDLING.md already says so".
- Per SYNTH rules the later lesson is kept-by-design, so not written as a rule. Evidence: master has `Deploy Queries Library/5.0/Rollback/01..03-ReAdd*.sql`; the doc says the release that drops Cn-1 "must include a Rollback query".
- **Recommendation:** adopt B as a rule in `database.md` ("Rollback scripts sit in `<version>/Rollback` of the release that drops; no TODO file").

### 3. Ownership check for a lookup by id
- **A (lesson, kept-by-design):** PR 4721 ELO-4369, 2026-08-25, thread 23358 (Dmitrii Zaraev raised, Jonathon Fischer): a lookup returning a non-sensitive label (booth name by `exhibitionFloorBoothId`, `Helpers/Database/ExhibitionFloors.cs`) needs no customerId/eventId check.
- **B (existing, newer):** `.agents/rules/csharp.md` line 28 (Phong decided 03/Oct/2026, PR 4853): "Any other id from the URL (`postId`, `registrationId`, …) is unknown to the filter and is still loaded scoped to the event". Line 27: public Attendee/JOIN actions load by `(eventId, id)`.
- **Recommendation:** keep B for any id that comes from the URL; A only for internal lookups whose id comes from data already scoped. Not written as a rule.

### 4. Orphan cleanup UPDATE before a new FK: which folder
- **A (lesson):** PR 3949 ELO-4488, 2026-03-10, thread 18197 (Lam Nguyen; fixed by Sandeep Jolly): the `UPDATE RegistrationTypes SET PermissionContactListId = NULL ...` cleanup ran as a **pre-deploy** script, before the FK is created.
- **B (existing):** `.agents/project.md` "Pre = add-only and idempotent"; DB-SCHEMA doc "ALL drop and delete queries MUST run as Post-publish". An UPDATE of existing data is neither add-only nor a drop/delete.
- The rule "clean orphans before the FK" is written (rules file, Data correctness). Only the folder is open.
- **Recommendation:** allow it in Pre in the same script, right before `ADD CONSTRAINT` (it must precede the FK, and nulling ids of deleted lists cannot break the old release). Add this as an explicit exception in `database.md` if Phong agrees.

### 5. PRE-PUBLISH-TODO.txt lessons are obsolete
- **A:** PR 4204 (2026-04-28, Sandeep Jolly): list every new script in the folder's `PRE-PUBLISH-TODO.txt`; PR 4590 (2026-07-22, Jonathon Fischer): put the environment-specific step last; PR 4688 (2026-08-17, Sandeep Jolly): every schema step notes its script in PRE-PUBLISH-TODO / PRE-ROLLBACK-TODO.
- **B (later):** PR 4722 (2026-08-27, Lam Nguyen / Phong Tran): scripts run name-sorted from `Pre` / `Post` / `Rollback` folders by the pipeline; folders 5.0, 5.1, 5.2 on master have no TODO files. Current DB-SCHEMA doc does not mention TODO files.
- **Recommendation:** drop the TODO lessons (done: logged as dropped). Nothing to write.

## Open items (not fixed)

### 6. Partial insert left behind in AutoAddExhibitionFloorExhibitorToEvent (suspected bug, still in code)
- PR 4417 ELO-4462, 2026-07-17, thread 21343. Lam Nguyen: `RevertUnsavedChangesMadeForEntityModel` only undoes changes not yet saved; `AutoAddExhibitionFloorExhibitorToEvent` calls `SaveChanges` per step, so a failure at `EventExhibitors` leaves a new `Booth` row. Dmitrii Zaraev only added a revert for `LeadsAppUsersForExhibitor`; limitation accepted.
- Still present: `Jolly.Eventleaf/Helpers/Database/Orders.cs` lines ~365-367 revert `EventExhibitor`, `Booth`, `LeadsAppUsersForExhibitor` after earlier saves.
- **Recommendation:** separate ticket: wrap the auto-add in one transaction (or one `SaveChanges`), then roll back on failure.

### 7. Old self check-in columns on EventSessions without a removal plan in code
- PR 4800 ELO-4476, 2026-09-17, thread 24211. Sandeep Jolly: when `AllowSelfCheckIn` replaces `GuideAppAllowSelfCheckIn`, group the old properties with a comment naming the release that removes them, stop referencing next release, drop the one after. Follow-up ticket created; no comment added (fixed by Lam Nguyen: not-fixed).
- **Recommendation:** check the follow-up ticket is in the 5.2/5.3 backlog; whether a "removed in release X" comment becomes a rule is Phong's call (it touches generated EDMX classes, where a comment is lost on regeneration).

### 8. Event settings to an XML field instead of new Events columns
- PR 4521 ELO-4571, 2026-07-06, thread 21889. Dmitrii Zaraev: settings never used in SQL conditions or grids (notify-after-registration options) belong in a settings XML field, grouped logically. Agreed; separate Jira issue to be created (Jonathon Fischer); not done in the PR.
- Already covered in principle by `database.md` line 14 (settings bag never queried on can be an XML column like `Events.GameSettings`). Open part: the refactor ticket itself.

## Suspected issues found while checking (not from a lesson)

### 9. Script names on master do not follow the 5.1+ naming rule
- `database.md` line 16 and `.agents/project.md`: from 5.1 scripts are `ELO-xxxx-nn-What.sql`. Master has `5.1/Pre/01-AddSelfCheckInFieldsToEventSessions.sql`, `5.1/Post/01-BackfillSelfCheckInFieldsOnEventSessions.sql`, `5.2/Pre/01-ELO-4465-AddSelfCheckInWindowFieldsToEventSessions.sql` (PR 4851) and `5.2/Pre/AddSingleSignOnLoginOptionColumnsToCustomers.sql` (PR 4856, no number, no ticket). The runner sorts by name, so order within 5.2/Pre is alphabetical across tickets.
- **Recommendation:** no change to the rule; mention to the team that new 5.2 scripts follow `ELO-xxxx-nn-`, and check the 5.2 Pre order does not matter between these two scripts.
- **Decided (Phong, 03/Nov/2026):** superseded. Lam asked on the ELO-4384 PR for `nn-ELO-xxxx-What.sql` with `nn` running across tickets in the version folder, as master 5.2 already does (`03-ELO-4465-…`, `05-ELO-4615-…`). Rule changed in `database.md` and `.agents/project.md`.


---

# api_emails

## 1. Conflict with existing rule: changing an action's response model in place

- **A (existing):** `.agents/rules/api-contracts.md` "When the shape must change, add a new action or controller version instead of changing an existing contract." Same in `skills/api-backward-compatibility/SKILL.md` ("Version when the shape must change: a new action name or a new controller version").
- **B (PR 4851, ELO-4465, 2026-10-06, thread 24579, kept-by-design):** `GuideApiV4Controller.SelfCheckInForSession` / `SelfCheckOutForSession` now return `SessionSelfCheckInApiResult` on the same endpoint. Jonathon Fischer raised it as a break; Brett Changus answered that the break came from an unpublished local database, and the real old app only showed a generic error; Lam Nguyen kept the change. Lesson: test the claim against the shipped app with the DB published; a response-model change that keeps `ResultCode` semantics can stay on the same endpoint.
- **Recommendation:** do not drop the existing rule. Refine it: a new response class is allowed on the same action only when the JSON the old app reads is unchanged (same property names, types, null vs `[]`, and `ResultCode` meaning, new properties only added), verified with the released store build against a published database; otherwise add a new action. Also add "publish the local DB before calling an API change breaking" to the skill's Test section. Phong decides.

## 2. Open item (not fixed): app-facing failure text built in the event language

- **What:** PR 4851 (ELO-4465, 2026-10-06, thread 24579). Jonathon Fischer: failures the app shows to the user should come back as a code/enum the app turns into text in its own selected language; the self check-in window error is currently a server string in the event language. Lam Nguyen kept the message; app ticket ELG-462 created.
- **Existing files:** nothing on this. It also pulls against the new "generic `ResultCodes`, specific text in `ErrorMessage`" bullet (PR 4705, Brett Changus, 2026-08-19), which relies on server text.
- **Recommendation:** keep it out of the rules until ELG-462 ships. Then decide whether self check-in window failures get a code in the response data (not a new `ResultCodes` value, per PR 4703/4705), and record which text the server should send to app versions before ELG-462.

## 3. Suspected bug still in code: taxpayer verification email guard checks the wrong setting

- **What:** PR 4360 (ELO-4525, 2026-05-21, thread 20488). Lam Nguyen asked for a null/empty check on the recipient; Jonathon Fischer added it, but on the wrong property. Checked today: `Jolly.Eventleaf/Helpers/EmailSender.cs:8316` `SendTaxpayerVerificationRequestEmailToCloud` returns early when `CloudAdminSubscriptionEmail` is empty, while line 8327 sends to `CloudAdminApprovalEmail`.
- **Effect:** if `CloudAdminApprovalEmail` is empty and the subscription address is set, a message with an empty recipient is queued; if only the subscription address is empty, the cloud team never gets the request.
- **Recommendation:** one-line fix (guard `CloudAdminApprovalEmail`, as the other cloud-admin emails at lines 2724, 2781, 4471, 5072, 8217 do), as a separate small ticket. The rule bullet "Guard the recipient property" is written; Phong decides on the fix.

## 4. Note (no decision needed): `GeneralError` for new code vs old codes on refactors

- PR 4703 (Brett Changus, 2026-08-24): prefer `GeneralError` and keep business state out of `ResultCodes`. PR 4800 (Dmitrii Zaraev raised, Jonathon Fischer solution, 2026-09-17): a refactored Guide self check in/out maps `NotAllowed` back to `InvalidCode`, not `GeneralError`, because shipped apps rely on it. Not opposite advice: new actions follow PR 4703, existing actions keep the code the live app already receives (covered by api-contracts.md). Listed only so nobody "cleans up" `ToResultCode` to `GeneralError`.


---

# frontend

# Frontend: conflicts, open items, suspected bugs

## Conflicts with existing rules

### C1. Hex colour with no fitting variable: keep raw hex, or add a new variable?
- **Existing (`scss.md`, from PR 4134 / PR 4186, ELO-4342, Sandeep Jolly):** "Stay in the same hue family ... If nothing in the family fits, keep the raw hex and say so in the PR."
- **New (PR 4463 ELO-4305, 2026-06-25, Dmitrii Zaraev, fixed by Lam Nguyen, thread 21697):** "Use existing SCSS colour variables (`$color_brand_blue`) instead of hex literals like `#48c5fe`; add a new variable if none fits." Backed by PR 4827 ELO-4663 (2026-09-19, Dmitrii, thread 24280): colour variables belong in `_variables.scss`.
- The new rules file only carries the uncontested part (use existing variables, variables live in `_variables.scss`). The "add a new variable" half is left out.
- **Recommendation:** both can hold. The existing rule is about bulk conversion of old hex values; Dmitrii's is about new code. Proposed wording: "New code: use a variable; if none fits, add one to `_variables.scss` named by meaning. Bulk conversion of old code: if nothing in the same hue family fits, keep the raw hex and list it in the PR." Needs Phong's decision because it changes `scss.md`.

## Disagreements between lessons

### D1. `text-left` or `text-start`?
- **PR 3804 ELO-4357 (2026-03-05, Brett Changus, fixed by roman.y, thread 17358):** in Bootstrap 5 markup replace `text-left` with `text-start` (`text-right` with `text-end`).
- **PR 3945 ELO-4299 (2026-03-11, later, Brett Changus, fixed by roman.y, threads 18203/18209):** "add a modifier (Bootstrap `text-left`)", fix "markup uses `text-left`".
- The later PR's point was "reuse a utility class instead of a new SCSS rule", not the class name; the class name looks incidental (ELO-4299 may have branched before the BS5 work landed).
- **Recommendation:** keep `text-start` (written as a rule) and treat PR 3945's `text-left` as an outdated example. Worth a quick grep for `text-left` / `text-right` left in views after the BS5 migration.

## Decided by reviewers, but against an objection (confirm before relying on them)

### K1. Modal close button id "even if unused"
- **PR 4645 ELO-4613 (2026-08-04, thread 22751):** Dmitrii Zaraev said `DeleteNoSessionPollsCloseButton` is unused; Jonathon Fischer kept it as "the team habit" (kept-by-design).
- Sits awkwardly next to the existing `razor-views.md` rule that hidden fields / properties nobody reads are "Not used" comments waiting to happen (Lam).
- Written as a rule combined with PR 4564 (close by own id, never `$('.btn-close').click()`). **Recommendation:** keep; an id on the close button is what makes the "close by id" rule possible.

### K2. Password scripts in `~/bundles/commonHelpers`
- **PR 4583 ELO-3765 (2026-07-30, thread 22540):** Dmitrii suggested a separate bundle for pages with password inputs; Lam kept commonHelpers (about 50 pages and modals).
- **PR 4827 ELO-4663 (2026-09-19, thread 24280):** Jonathon asked to move `password-toggle.js` out; kept, reviewer agreed.
- Written as a rule (small idempotent scripts used on many pages go into commonHelpers). **Recommendation:** keep; two reviewers raised it and both accepted the answer.

## Open items (not fixed)

### O1. Auto-init WebGrid action dropdowns (PR 4247 ELO-4555, 2026-05-01, Lam Nguyen, thread 20066)
- Lam: initialize `addWebgridDropDownMethods` automatically for every `.webGrid` inside `webgrid.js` instead of a per-view call that is easy to forget. Left for "the Bootstrap upgrade ticket".
- Still manual today: 35 files under `Jolly.Eventleaf/Areas` call it. The rule written meanwhile is "every grid with an action dropdown calls it".
- **Recommendation:** a small separate ticket; then replace the per-view rule.

### O2. Sentence case for organizer labels on the design screens (PR 4248 ELO-4236, 2026-05-01, Jonathon Fischer, thread 20090)
- Jonathon: "Text color", not "Text Color". Not fixed; `_HeaderSectionNew.cshtml` no longer exists, but `Areas/Customer/Views/Design/_PageDesignSectionBanner.cshtml` still has `Background Color` (line 24) and `ColorLabel = "Text Color"` (lines 284-332).
- **Recommendation:** decide whether sentence case is a general organizer-UI rule (then add it to `razor-views.md` next to the "Check in" wording rules) or design-screen only.

### O3. Repeated "delivery is not guaranteed" note (PR 4783 ELO-4668, 2026-09-07, Dmitrii Zaraev, thread 23759)
- Dmitrii: move the repeated customer-facing sentence into an `UntranslatedStrings` constant. Not changed.
- Still literal in 4 views: `CheckInApp/CheckInAppOptions.cshtml:130`, `MobileNotifications/Index.cshtml:71`, `Registrations/SendTextMessageToRegistrants.cshtml:83`, `RegistrationSettings/Index.cshtml:1203` (SMS vs Notification wording).
- Not a conflict with the "one-off English stays literal in the view" rule (PR 4045): that is about single-use strings. **Recommendation:** accept as a rule "a sentence repeated in several views goes into one `UntranslatedStrings` constant", or drop it.

## Suspected leftovers in code (old code, rule applies to new lines)

- `$(".btn-close").click()` is used in 108 `.cshtml` files under `Jolly.Eventleaf/Areas` (e.g. `Admin/Views/Money/ConfirmPayout.cshtml:25`). PR 4564 (Dmitrii) says it clicks every close button on the page, a real bug when a modal opens over a drawer. Not a sweep candidate on its own; fix when a file is touched.
- `Areas/Admin/Views/Money/AdjustTransaction.cshtml:85` `@Html.HiddenFor(m => m.EventName);` renders a stray `;` (rule from PR 4476).
- Checked and already fixed in current code: `organizationUrlId` duplicates (PR 4393), the `?`/`&` separator in `OrganizationPage.cshtml` `generateLinkCode` (PR 4393), success div in `ClearEngagementScoresAfterDisable.cshtml:118` (PR 4476).


---

# review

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


---

# business

## Conflicts with the story catalogue

Catalogue path: `D:\Phong\Jolly Tech\jollytechnologies_working\Eventleaf\.agents\skills\story-requirements\references\`. Where origin/master (5a4ff0f02, 2026-10-06) was checked, the result is noted. Nothing in the catalogue was edited.

### C1 — Delete Check In Record dialog (ELO-4395)
- **Catalogue** `elo-sprint-4.11.md`, entry ELO-4395: "Delete Check-In Record — This action will permanently remove the record. Are you sure you want to continue? ☐ Yes, delete this record [Delete]" (Delete enabled by the checkbox).
- **PR 3641 (2026-01-09)**: Jonathon Fischer asked for the title "Delete Check In Record", the message "This log entry will be permanently removed. Are you sure that you want to continue?" and the checkbox "I understand, and would like to delete this log". Lam Nguyen kept DELETE always enabled, with the checkbox enforced by validation; Dmitrii Zaraev had raised this, and it stayed by design for consistency.
- **origin/master**: matches the PR (`DeleteCheckInLog.cshtml` lines 9/54/61; the submit button has no disabled state). The success message still reads "Check-In record deleted" (hyphen).
- **Recommendation**: the PR wins. Update the catalogue wording and the "enabled by checkbox" note. Decide whether the success text loses its hyphen too.

### C2 — Import on the Starter plan (ELO-4292)
- **Catalogue** `elo-sprint-4.11.md`, entry ELO-4292: "limits 100 on Starter, 1000 otherwise".
- **PR 3819 (2026-02-20)**, idea Sandeep Jolly, fixed by Dmitrii Zaraev: import (proposals and registrations) is not allowed on Starter; Basic and higher may import; the Starter-specific limit was removed.
- **origin/master**: `SubscriptionHelper.IsProposalImportAllowed` returns false for Starter and is checked in GET and POST (`SubmissionGroupController` lines 2466/2509). Catalogue `elo-sprint-4.08.md` ELO-4252 also says "import was already blocked on Starter".
- **Recommendation**: the PR wins. Replace "100 on Starter" in ELO-4292 with "not available on Starter (upgrade message); 1000 on Basic+". Rule written.

### C3 — Taxpayer verification request recipient (ELO-4525) + suspected bug
- **Catalogue** `elo-sprint-4.13.md`, entry ELO-4525: the request email "goes to the Cloud Admin Subscription Emails address".
- **PR 4360 (2026-05-21)**: Lam Nguyen raised it; Sandeep Jolly said it should follow the event-in-review pattern; Jonathon Fischer set the recipient to `CloudAdminApprovalEmail`.
- **origin/master**: `EmailSender.SendTaxpayerVerificationRequestEmailToCloud` (around line 8315) **returns early when `CloudAdminSubscriptionEmail` is empty but sends to `CloudAdminApprovalEmail`**. When only the approval address is configured, nothing is sent. When only the subscription address is configured, the message has an empty recipient.
- **Recommendation**: the PR wins on the recipient (rule written). Fix the guard to check `CloudAdminApprovalEmail` (a small separate bug ticket) and correct the catalogue text.

### C4 — Host email after Add Guest (ELO-4505)
- **Catalogue** `elo-sprint-4.13.md`, entry ELO-4505: "Host email always has Payment Summary and Payment History … free-only guest → Payment History 'None' and Summary zeros".
- **PR 4260 (2026-05-25)**: Jonathon Fischer asked to remove the "Payment Summary" order-difference block (a new guest has no original order); Dmitrii Zaraev removed it.
- **origin/master**: `SendEmailForAddGuestSummaryToAttendee` builds the added-guest names with subtotals and the Manage Guests button, and merges Payment History **only when `isPaidEvent`**. There is no Payment Summary block.
- **Recommendation**: the PR wins. Correct the catalogue. Ask whether a free-only guest on a *paid* event should still show history "None" (the code shows history whenever the event is paid).

### C5 — Discontinued reminder options wording (ELO-4657)
- **Catalogue** `elo-sprint-5.1.md`, entry ELO-4657: "This option is now legacy and can no longer be changed. Duplicate the reminder to send without it."
- **PR 4786 (2026-09-16)**: Lam Nguyen raised that "legacy" means little to customers; Jonathon Fischer's solution was disabled controls with "*This option has been discontinued and can no longer be changed." plus the alternative (fixed by Phong Tran).
- **origin/master**: `UpdateReminder.cshtml` lines 342/363 use "discontinued" (invited option: "…Use invitations to contact people that have not registered."; date option: "…Duplicate the reminder to send without it.").
- **Recommendation**: the PR wins. Update the catalogue quote.

### C6 — Session feedback reminder label (ELO-4666)
- **Catalogue** `elo-sprint-5.1.md`, entry ELO-4666: Feedback > "Remind attendee to provide feedback when they check in".
- **PR 4815 (2026-09-19)**: Jonathon Fischer asked for "Send an email to remind the attendee to provide feedback when they check in" (fixed by Phong Tran). origin/master `UpdateEventSession.cshtml` line 1219 has the new label.
- **Recommendation**: the PR wins. Update the catalogue label.

### C7 — Calendar link tag filter (ELO-4564)
- **Catalogue** `elo-sprint-4.13.md`, entry ELO-4564: "choose a tag in 'Filter by Tags' → link shows only events with that tag".
- **PR 4393 (2026-06-09)**: Lam Nguyen asked for multiple tags; Sandeep Jolly changed `OrganizationController.Index` to `string[] tags` with a multi-select (confirmed on origin/master, line 19).
- **Recommendation**: the PR wins. Update the catalogue to "one or more tags".

### C8 — Transactions report for cloud roles (ELO-4447)
- **Catalogue** `elo-sprint-4.11.md`, entry ELO-4447 matrix: Manager — "**Transactions report hidden**".
- **PR 3786 (2026-02-18)**: Sandeep Jolly removed the role filter, so the customer-area Transactions report is listed for every cloud user, including Support. origin/master `HtmlHelperExtension.cs` has no cloud-role check.
- **Recommendation**: probably two different reports (Cloud > Money > Transactions vs the customer-area Transactions report). Clarify the catalogue line to say which one is hidden for Manager. If it means the customer-area report, origin/master contradicts the catalogue and Phong should decide.

### C9 — Pay Now / Make Payment for cancelled registrations (ELO-4433)
- **Catalogue** `elo-sprint-4.12.md`, entry ELO-4433: "Cancelled: opens regardless of mode (balance / Transaction History / Pay Now visible)", "[Pay Now] also shown for cancelled registrations".
- **PR 3934 (2026-04-13)**: Lam Nguyen asked to hide **Make Payment for cancelled guests** in the host's guest list but keep their balance. origin/master `ManageRegistration/Index.cshtml` line 164 has `guest.ShowMakePayment && !guest.IsCancelled`, while the host's own link (line 45) has no cancelled check.
- **Recommendation**: not a strict contradiction (page-level Pay Now vs guest row), but the behaviour is inconsistent: a cancelled host can pay while a cancelled guest row cannot. Phong to decide whether that is intended, then note it in ELO-4433.

### C10 — "Sold out" vs "None Left" (ELO-4597 / PR 4262)
- **Catalogue** `elo-sprint-4.14.md`, entry ELO-4597: "At the limit the event page shows Sold out".
- **PR 4262 (2026-05-04, no ticket)**: Jonathon Fischer asked that the `SoldOut` string read "None Left" (it fits free events); Sandeep Jolly changed it. origin/master `strings.resx` line 1375 = "None Left".
- **Recommendation**: the PR wins on wording (the catalogue is from a later sprint but describes the state, not the text). Change the catalogue to "shows None Left (sold-out state)".

### C11 — Customize Badge on a locked event (ELO-4621)
- **Catalogue** `elo-sprint-4.14.md`, entry ELO-4621: "Ended event: note at the top, everything disabled incl. Access Code".
- **PR 4672 (2026-08-11)**: Lam Nguyen reported Customize Badge was not disabled; Jonathon Fischer kept it enabled **by design** (badges can still be edited via Registration Steps > Badging after the event; viewing helps reuse). On origin/master the `OverrideEventBadgeDesignLink` has no server-side disabled state.
- **Recommendation**: keep the PR decision (rule written) and add "except Customize Badge (by design)" to ELO-4621. PR 4586 (ELO-4318, 2026-08-17) disables the guest-type Customize Badge when "Use custom badge design" is unchecked. That does not conflict, but check that the locked-event exception holds on guest types too.

### C12 — Who verifies taxpayer info (ELO-4525 → ELO-4619), resolved
- **PR 4360 (2026-05-21)**, Sandeep Jolly / Jonathon Fischer: Verify/Unverify/Reject for Cloud Manager and Cloud Accountant (not only Admin).
- **Catalogue** `elo-sprint-4.14.md` ELO-4619 (PR 4642, newer): Supervisor, Manager, Accountant and Admin.
- **Resolution**: the catalogue is newer and wins. No rule written; logged as covered.

### C13 — Cloud users' route into Join (ELO-4224), dropped
- **PR 3910 (2026-03-04)**, Jonathon Fischer: a button on Event > Engagement for cloud supervisor+ to open Join. The status was unclear and no such button was found on origin/master.
- **Catalogue** `elo-sprint-4.11.md` ELO-4224: the agreed route is via the Customer-area user menu > [switch] > Attendee Portal; there is no event search inside Join.
- **Resolution**: the catalogue stands. Lesson dropped.

## Open items (not fixed / undecided)

- **O1 — Pay Later amount owed in registration emails** (PR 3987, ELO-4377/ELO-4505, 2026-03-18; Lam Nguyen raised, Jonathon Fischer solution, not fixed). For Pay Later the payment section was skipped entirely, hiding the amount owed. The work was deferred to ELO-4505, which only reworked the Add Guest host email. Recommendation: check the normal registration/guest confirmation for a Pay Later order on a paid event. If the amount due is missing, open a bug.
- **O2 — Mass operations on large events** (PR 4476, ELO-4464, 2026-06-23; Lam Nguyen / Sandeep Jolly). Score recalculation for about 10,000 attendees takes about 2 minutes. Sandeep prefers letting the organizer choose a range (1–500, 1–1000) over a background thread; deferred until it becomes a problem.
- **O3 — Speaker sign-up link/code as merge tokens** (PR 4463, ELO-4305, 2026-06-25; Jonathon Fischer). Open question to the owner, not implemented. Fits the deferred "4.17" list in ELO-4305.
- **O4 — Polls on a published-then-unpublished event** (PR 4645, ELO-4613, 2026-08-04; Lam Nguyen). Deleting sessions checks only "is published", so polls with responses can be deleted after unpublishing. Follow-up ELO-4614 (catalogue lists it as deferred).
- **O5 — Calendar link with a tag that no longer exists** (PR 4393, ELO-4564, 2026-06-09; Lam Nguyen). It currently falls back to all events; an empty "no events" list may be expected. Needs Sandeep's decision.
- **O6 — PDF agenda without sessions** (PR 4512, ELO-4578, 2026-06-30; Lam Nguyen). The Agenda section is hidden when the event has no sessions, even with an uploaded PDF. The catalogue has this as "Noted at capture"; no ticket.
- **O7 — Zero padding replaced by the default** (PR 4095, ELO-4236, 2026-04-28; Lam Nguyen). A saved "0 0 0 0" was rewritten to "0 30 0 30"; the fix was not visible in the PR diff. Recommendation: retest on origin/master.
- **O8 — Self check-in window message in the Guide app** (PR 4851, ELO-4465, 2026-10-06; Brett Changus). Old apps show a generic error; needs app ticket ELG-462.
- **O9 — Remaining silent redirects to the Registration page** (PR 4192, ELO-4545, 2026-04-29; Sandeep Jolly). An unverifiable attendee session should show the expired/general error page. The hotfix did not cover every redirect; the catalogue records Sandeep's request, but the remaining paths are not confirmed fixed.
- **O10 — Copy button for generated links / prominent primary actions** (PR 4266, ELO-4402, 2026-05-05; Lam Nguyen). UI suggestion; outcome unknown.

---

# Run 2026-11-20 (PRs closed 2026-10-06 to 2026-11-17)

Nothing below is applied to the rules yet.

- **D1 (resolved 2026-11-20 by Phong's rule: Peer Testing and latest comments win).** ELO-4712 Peer Testing requires the new public string in all locales and QA checked them; the latest practice (PR 5008) translates in the PR. The business rule was updated. Original item: **Translating new strings in the PR.** Existing rule (business rules, Wording): developers add English only; translations are made after the wording is final (Jonathon Fischer, PR 4928 ELO-4712 t25177, 2026-10-22). Dmitrii Zaraev asked for all locales in PR 4994 ELO-4702 t25855 and PR 4917 t25698; the author translated in PR 5008. **Recommendation**: keep the existing rule and answer such comments with it.
- **D2. Comments explaining non-obvious code** (adds to csharp A2). Dmitrii Zaraev, PR 5026 ELO-4676 t26071: comment what an override of the jQuery validator changes. Lam Nguyen, PR 4905 ELO-4615 t25031: comment why there are two `ToList()` calls (Jonathon Fischer preferred two named variables, now [N19]). **Recommendation**: decide A2; if accepted, the same one-line "why" exception covers JS.
- **D3. Open: 0 as unlimited in plan limits** (PR 4966, Lam Nguyen t25532, active). A 0 limit for SMS, email or API would show "0" in `SubscriptionAutoRenewFailedEmail`. Needs a ticket decision.
- **D4. Open: speaker grid Profile Request column width** (PR 4917 ELO-4702 t25396, active). Jonathon Fischer asks for a fixed, smaller width; the manager approved as is.
- **D5. Old import formats.** Session and exhibitor imports dropped the old format (PR 4956 ELO-4708 t25564); the speaker import kept an old-header fallback (PR 4917 t25399). Decide whether old formats get a fallback.
- **D6. `OrderBy` after `Select`** (PR 4950 ELO-4384 t25377). Phong Tran noted that sorting first is needed when the sort column is not projected. Decide whether the new database.md Style bullet gets that exception.
- **D7. Open: decrypt helper result vs wiki** (PR 4997 ELO-4716 t25849, active). The wiki says empty string, the code returns null. Fix one of them.
