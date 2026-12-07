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
