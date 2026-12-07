# ELO Sprint 5.0 — Story Requirements

Release: 5.0 · Baseline 4.14 (`Deployed-08-12-2026`) → master · Updated 2026-09-29 (Jira CSV re-export: no behaviour change; Post/Rollback script locations corrected; links to 4.x stories added) · Source: sprint 5.0 ticket PDFs + code review.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Within 5.0, entries reflect shipped behaviour after peer testing.

---

## ELO-3415 — API: Update actions return the real error reason
- **Type** Bug · **Release** 5.0 · **Status** shipped · PR 4698
- **Story** Add Contact returned field + reason on invalid data, but Update Contact/Registration returned only `"Invalid Parameter"`. Update actions must return the specific reason like Add does.
- **Acceptance / cases** For Update Contact, Add Registration, Update Registration: invalid email format, required field missing, field length over max (First/Last 50, Email 255, MobilePhone 50, ShortText 2000), invalid date field, invalid registrationManagerEmail, unknown registrationTypeId, non-existent contact/list/event/registration → response names the field and reason, not a bare "Invalid Parameter".
- **Code** `Api/Controllers/PublicApiKey/ContactsController.cs`, `RegistrationsController.cs`; helper `PublicApiHelper.GetErrorMessageForApiResult`.
- **Follow-ups** ELO-4639 (remaining bare "Invalid Parameter" cases + the 3.10 "erases field on bad date" case) — deferred, not in 5.0.

## ELO-3505 — Public API checks that API access is allowed
- **Type** Bug · **Release** 5.0 · **Status** shipped · PR 4700
- **Story** API keys kept working after a customer's subscription ended / API access was turned off. Every public API call must verify access is allowed.
- **Acceptance / cases** Ultimate customer with "Enable API access" on + valid key → 200. Cloud admin unchecks "Enable API access" → next call 400 "API access is not available". Cloud admin sets Plan Expiration Date in the past (expired) → 400 "API access is not available".
- **Code** `Api/Helpers/Filters/PublicApiKeyAuthorizationAttribute.cs` (checks `SubscriptionHelper.IsPublicApiAccessEnabled` + `subscription.IsExpired()`); `Helpers/Database/Customers.cs::IsPublicApiAccessEnabled` (`EnablePublicApiAccess`).
- **Release note / risk** Legacy key holders with `EnablePublicApiAccess = 0` get cut off at deploy — check that column on Live before releasing.

## ELO-3571 — Registration end date matches Event end date at 12pm / 12am
- **Type** Bug · **Release** 5.0 · **Status** shipped · PRs 4689, 4727
- **Story** Setting registration dates to "Event End Date" when the event ends at 12:00 PM showed 12:00 AM; also "00:00 AM" shown instead of "12:00 AM" for midnight.
- **Acceptance / cases** Event start/end at 12:00 PM → these seven surfaces show correct time: Event list column, REGISTRATION STEPS > Settings > Registration Dates (End Registration On), Speaker/Exhibitor/Sponsor Self-Service "Last Date To Update Profile", Registration Option "Last Date Available For Selection", Discount Code Expiration Date. Midnight shows "12:00 AM", never "00:00 AM". Discount dialog shows event-timezone time, not UTC.
- **Code** `Scripts/OptionalDateTimePicker.js` (`getMeridiem`: `hour < 12 ? AM : PM`; `get12Hour` coerces string hour); `Views/.../EditDiscountCode.cshtml`.
- **Follow-ups** ELO-4651 — date errors when event end is moved before registration end (pre-existing) — deferred.

## ELO-4318 — Override badge design for guest registration types
- **Type** Improvement · **Release** 5.0 · **Status** shipped · PR 4586
- **Story** ELO-4049 added per-reg-type badge override for standard types; add the same UI for **guest** registration types.
- **Acceptance / cases** For both standard and guest types, across four combinations (override off/on × custom design empty/existing): printed badges match the type's "Use custom badge design" flag (custom when on, event-level default when off). "Use custom badge design" saves/loads. CUSTOM BADGE button enabled only when UNLOCK + Use-custom are both checked (or Use-custom checked and UNLOCK absent). Preview updates on checkbox change and after saving the designer (old & new designers, switching between them). Badge Printing section disabled when the red UNLOCK checkbox is checked. Guest type list reachable both directly and via Reg types > Guests > Manage; guest UNLOCK independent of parent drawer's.
- **Code** guest reg-type views, badge designer view models.
- **Related** ELO-4579 (booth exhibitor name), ELO-4369 (booth report) share the reg-type/booth area.
- **Related** ELO-4394 (4.09 reg-type custom badge preview = print).

## ELO-4360 — [Generate Test PDF] on every Word-to-PDF location
- **Type** Task · **Release** 5.0 · **Status** shipped · PR 4690
- **Story** Word-doc-with-tokens → PDF is offered in 6 places but the test-generate button existed only for Session Attendance Certificate. Offer it consistently.
- **Acceptance / cases** In all six locations — Session Attendance Certificate; Payment > Alternative Payment > Attach invoice; Settings > Confirmation Email > custom PDF; Reg Type > Confirmation Email > custom PDF; Event Survey > completion certificate; General Survey > completion certificate — the test button appears (wording fits context), downloads a PDF with correct filename, wordings, images, and pasted tokens. Button enables/disables with the enabling checkbox(es), Browse/Clear, and event state. After selecting a docx, Clear, then reload → the enabling checkbox is OFF.
- **Code** survey / payment / confirmation-email views.
- **Related** ELO-4276 (4.09 EarnedCredits token), ELO-4399 (4.10 test button disabled while the certificate is off).

## ELO-4368 — Remove OnlyShowExhibitorNamesOfSameTicket flag + column
- **Type** Task · **Release** 5.0 · **Status** shipped · PR 4688
- **Story** Code using `Ticket.OnlyShowExhibitorNamesOfSameTicket` was commented out in ELO-4366; remove the dead commented code and drop the column.
- **Acceptance / cases** Sanity check editing a registration option — nothing broken. Column dropped by a 5.0 **Post** script; re-add script in 5.0 **Rollback**. Commented blocks removed from `ExhibitionFloors.cs`.
- **Code** `Helpers/Database/ExhibitionFloors.cs`; `5.0/Post/01-DeleteOnlyShowExhibitorNamesOfSameTicketFromTickets.sql`, `5.0/Rollback/01-ReAddOnlyShowExhibitorNamesOfSameTicketToTickets.sql`.
- **Process note** The "run rollback on Test and re-check the prior release" checklist step came from this ticket (ELO-4627, 4.14); current checklist order is ELO-4653 (5.1).
- **Completes** ELO-4366 (4.09 checkbox removed, code commented).

## ELO-4369 — Registrations-by-Booth report: Change Booth + View Registration Summary
- **Type** Task · **Release** 5.0 · **Status** shipped · PR 4721
- **Story** Changing an exhibitor's booth required a long Manage-Registration path. Add an action menu (…) per row on the Registrations - by - Booth report.
- **Acceptance / cases** (…) menu offers Change Booth, View Registration Summary, View Booth Map. Change Booth shows the interactive booth map limited to the booth type and available spaces; selecting updates the report row. If another attendee takes the booth meanwhile, "already selected" message; pick another → updates. Booth link and View Booth Map show the map with the correct booth. Changing booth via Manage Registration while the report is open (not refreshed) → map reflects new booth, report still shows old until refreshed.
- **Code** `Areas/Customer/Controllers/ReportsController.cs`, `ChangeBoothForRegistrant.cshtml`, `EventHelper.GetActionButtonForRegistrationsByExhibitionFloorBooths`.
- **Known/accepted** Change Booth shows the currently-selected booth as "AVAILABLE" until clicked — left as-is by design.
- **Related** ELO-4579 (edit exhibitor name, same report), ELO-4601 (booth overbooking).
- **Extends** ELO-4391 (4.12 booth link shows the map).

## ELO-4413 — Attendance certificate availability options
- **Type** Task (IMP/RQ) · **Release** 5.0 · **Status** shipped · PRs 4703 + follow-up
- **Story** Certificate was downloadable as soon as an attendee checked in. Add control over when it becomes available, at session and event level.
- **Acceptance / cases** Session Attendance Certificate has a "Certificate available" dropdown: **Immediately**, **After session ends**, **After event ends**, **After selected date** (renamed from "On selected date" to match the others). Dropdown disabled until the certificate checkbox is on. Plus a checkbox **"Not available until feedback has been provided"** — disabled with a hint when the session has no feedback; the hint's [Feedback] link scrolls to the Feedback section; unchecking "Allow session feedback" unchecks it live. Event level (Registration Steps > Check-In) has the same "Certificate available" settings (no feedback option — events have no feedback). On Join, the certificate button is disabled with the matching message (Available after event ends / after session ends / on <date> / after feedback is provided) and downloads once conditions are met. All time comparisons are UTC; the "on date" message renders in the event timezone.
- **Code** `Helpers/AttendanceCertificateHelper.cs` (`AttendanceCertificateAvailabilityOption`, `...AvailabilityStatus`), `Areas/Join/Controllers/EventController.cs`, Guide API models `AttendanceCertificateApiModel`/`...ListItemApiModel` (added `Status` + `AvailableOnUtc`; kept `IsCheckedIn` for old apps).
- **Follow-ups** ELG-452 (friendly certificate message in Guide app), ELO-4643 (Join header caches event end date), ELO-4641 (fixed here) — the app needs a coordinated update for the friendly message. Extended by ELO-4666 (5.1): certificate email on check-in, only when availability is Immediately.
- **Extends** ELO-4293 (4.09 event certificate + credit tokens), ELO-4404 (4.10 button always shown, 'Not Checked In'), ELO-4409 (4.10 certificates page).

## ELO-4428 — Add-to-calendar links don't pass content via URL param
- **Type** Improvement · **Release** 5.0 · **Status** shipped · PR 4543
- **Story** Calendar links encoded the whole VCALENDAR into a URL param to internal actions, tripping firewalls. Generate the content inside each provider action; pass only `eId` (+ `vsId`/`rId` for sessions).
- **Acceptance / cases** Confirmation email + registration confirmation page: all five calendar links (iCalendar, Google, Outlook, Outlook.com, Yahoo) work at event level and per virtual session; iCalendar/Outlook download an .ics with correct data and working back-links; Google/Outlook.com/Yahoo open the provider with correct data.
- **Code** `Areas/Attendee/Controllers/AttendeeController.cs` (`AddToAppleiCalendar`/`AddToOutlookCalendar`/`AddToGoogleCalendar`/`AddToOutlookComCalendar`/`AddToYahooCalendar` now take `eId, vsId, rId`), `Helpers/Email/VirtualSessionEmailHelper.cs`, `MailMergeHelper`.
- **Regression risk (RT-1)** The old dispatcher `AddToCalendar(eId, calendar)` and the content-encoded params were removed. iCalendar/Outlook links inside emails sent **before** 5.0 point at the renamed actions without `eId` → generic error page after deploy (no yellow screen — see cross-cutting note). Consider a back-compat fallback accepting the old `...ContentEncoded` param, or accept the breakage; measure real click rate in IIS logs before deciding.
- **Follow-ups** ELO-4638 (moving provider links off URLs-in-URLs) — deferred.
- **Related** ELO-4548 (4.12 hover links on the confirmation screen), ELO-4479 (4.12 relative URLs / absolute links in emails).

## ELO-4473 — Follow-up after Elastic logging: remove SQL logging
- **Type** Task · **Release** 5.0 · **Status** shipped · PR 4682
- **Story** After Elastic logging was added, remove the SQL log tables and the SQL/Elastic source picker; keep Elastic (+ local file log for dev).
- **Acceptance / cases** Cloud manager/admin > Log: no SQL/Elastic source option; Email/SMS/Sign-In/System logs all read from Elastic. Local dev writes a dated file under `/logs`. Plan-usage counters (`GetEffectivePlanLimitUnitsSpent`) read `Daily*Totals`, not the dropped log tables.
- **Code** `Helpers/LogHelper.cs`, `Helpers/LogSearch/*` (SqlLogSearchService deleted), `NLog.config`/`NLog.Local.config`; `DropSqlLogTables.sql` in **5.0/Post** (post-publish, irreversible — drops EmailLog/SmsLog/Log/SignInLog and rewrites DELETE_Customers/DELETE_Events triggers).
- **Deploy risk (B-4)** Post-publish drop is one-way; run only after release accepted. Production needs Elastic reachable — no SQL fallback remains.
- **Supersedes** ELO-4460 (4.11 SQL/Elastic source picker) and the "log tables kept as fallback" note of ELO-4532 (4.13, which moved plan-usage counts to `Daily*Totals` / `DailyApiTotals`). Related ELO-4544 (4.13 Elastic search behaviour).

## ELO-4482 — Drop AbstractProject.HideSubmitterIdentity column
- **Type** Task · **Release** 5.0 · **Status** shipped · PR 4598
- **Story** Column was only used by finished data migration; remove from code, EDMX and SQL, with rollback.
- **Acceptance / cases** Identifier absent from codebase/EDMX/.sql (may remain in commented example code). Drop script in 5.0 **Post**; re-add in 5.0 **Rollback**. Submission Project > "Hide submitter photo from reviewers" and per-field "Do not show this field to reviewers" still work. Data Migration page shows "There's no migration options for current release."
- **Code** EDMX, `5.0/Post/02-DropHideSubmitterIdentityFromAbstractProjects.sql` + `5.0/Rollback/02-ReAddHideSubmitterIdentityToAbstractProjects.sql`; SP `RemoveConstraintsAndDropColumn`. Code and column removed in the same release because only data-migration code used it (`ProductRelease/DB-SCHEMA-CHANGES-HANDLING.md`; ELO-4604 folded in).

## ELO-4497 — Last login date/time in user list
- **Type** Task · **Release** 5.0 · **Status** shipped · PR 4687
- **Story** Show `Users.LastLogin` in the customer user grid, in the customer's timezone; remove the Phone column.
- **Acceptance / cases** Profile > Users > User Accounts: no Phone column; a Last Login column with the timezone label (from Account Settings > Preferences). Value correct for previous and current user after logging in/out as different users.
- **Code** `Areas/Customer/Controllers/UsersController.cs`, `Users/Index.cshtml`.
- **Note** Some timezones off by 1h were attributed to winter/summer shift.

## ELO-4514 — Cloud Manager+ can force-delete linked BillToAccounts
- **Type** Bug (IMP) · **Release** 5.0 · **Status** shipped · PR 4728
- **Story** A billing account tied to `Customer.BillToAccountId` or `Event.BillToAccountId` couldn't be deleted; allow Cloud Manager+ to force-delete after acknowledging.
- **Acceptance / cases** Cloud Manager/Admin deleting a linked account sees a warning modal with a red acknowledgement checkbox listing linked events/subscription; submitting without checking is rejected; with it, deletes (trigger nulls `Customers`/`Events.BillToAccountId`, removes StripeCreditCardTokens). Unlinked account → plain confirm, deletes. Regular user → "Unable to Remove Account" (old message), no override; unlinked card still deletes. Override recomputed server-side from `IsCloudManagerOrHigher()`; anti-forgery token on the POST.
- **Code** `Areas/Customer/Controllers/PaymentSettingsController.cs::RemoveBillToAccount`, `RemoveBillToAccountViewModel`, `DatabaseService.DeleteBillToAccount(..., overrideLinkedUsage)`.

## ELO-4551 — Required multi-select checkbox no longer blocks saving
- **Type** Bug · **Release** 5.0 · **Status** shipped · PR 4699
- **Story** Editing a registration option with "Additional information is required" + Multi-select Checkbox threw a hidden `"select one or more"` model error and didn't save.
- **Acceptance / cases** Reg option: Ask for additional info + required + caption + field type Multi-select Checkbox + add option → saves without the silent `{"Value":["select one or more"]}` error. Attendee side still enforces selecting one or more.
- **Code** `Areas/Customer/Models/FormElementModels/MultiselectCheckboxFormElement.cs` (`RequiredIf(nameof(IsValueRequired), ...)` instead of `IsRequired`).
- **Known, unrelated (Manager 29/Aug)** Once Registration Option > Total Available Quantity is set, it cannot be cleared back to unlimited (blank) — a high number must be entered; backlog candidate, no ticket recorded.

## ELO-4579 — Edit Exhibitor Name for a booth
- **Type** Bug (IMP) · **Release** 5.0 · **Status** shipped · PRs 4716, 4719
- **Story** Only way to change a booth's exhibitor name was Manage Registration, and a name-only change didn't count as a change so it wouldn't save. Add an action-menu edit and make the change-detection consider exhibitor name.
- **Acceptance / cases** Modify Registration changing only the exhibitor name (same booth/qty/options) saves; report shows new value. Changing nothing → existing "no changes" behaviour. (Comparison trims and treats null/empty as equal, so whitespace-only is not a change.) Reports > Registrations - by - Booth has an action column with "Edit Exhibitor Name" that saves. Editing from a stale report (booth changed elsewhere, not refreshed) → clean "no longer available" modal, no unhandled error.
- **Code** `AttendeeHelper.AreTicketGroupsTheSame` (adds exhibitor-name diff, gated on `ShowExhibitionFloorBoothOrganizationName`), `RegistrationHelper.GetSelectedTicketFromCurrentOrderForRegistration` / `GetEditBoothExhibitorNameViewModelForRegistrantBooth`, `OrderItems.UpdateSelectedBoothExhibitorNameForRegistrantBooth`, `ReportsController.EditBoothExhibitorName`. PR 4719 switched lookup from OrderItemId to registrationId (fixes stale-page error).
- **Related** ELO-4369 (same report), ELO-4601 (booth overbooking), ELO-4462 (4.13: booth selection can push the exhibitor name into the event exhibitor list — whether editing the name here also updates that exhibitor is not stated; check before promising it).

## ELO-4582 — Larger MSO email buttons
- **Type** Bug · **Release** 5.0 · **Status** shipped · PR 4685
- **Story** Register button caption clipped in old Outlook (MSO fallback buttons). Increase MSO button height +20, width +50 (40→60, 150→200-ish; e.g. Manage Guests 40/260 → 60/310).
- **Acceptance / cases** Any email with a button (confirmation, invitation, reminder, exhibitor/speaker/sponsor invites) renders buttons uncut in Outlook. No visible change where HTML buttons render.
- **Code** 14 email body views (www/api/Threads) + `EmailSender` MSO button HTML.

## ELO-4601 — Booth overbooking: block duplicate booth in one batch registration
- **Type** Bug · **Release** 5.0 · **Status** shipped · PR 4702
- **Story** Final submit validation didn't stop two attendees in one batch registration from selecting the same booth.
- **Acceptance / cases** Batch: person A booth 1, add person B booth 1, submit → error "booth selected multiple times"; change B to booth 2 → submits; two different booths from start → submits. Single registration with a booth → submits. Modify Registration keeping same booth → no false "already selected" (own rows excluded by RegistrationId/TemporaryId).
- **Code** `AttendeeHelper.IsBoothSelectedInTicketStillAvailableForRegistrantGroup`, `RegistrationSession.GetSelectedTicketGroupsWithRegistrationIdsForAllRegistrants`, string `BoothSelectedMultipleTimesInGroup`.
- **Known/accepted & follow-ups** Two *parallel* sessions can still double-book (submit race) → ELO-4646 (deferred). Two different tickets sharing a booth type may share a booth **by design**. ELO-4637 (block at selection time) deferred.
- **Related** ELO-4369, ELO-4579, ELO-4600 (4.13 ticket quantity under concurrent sessions), ELO-4462 (4.13 booth → exhibitor list).

## ELO-4635 — Check-in report exports: mobile phone + column alignment
- **Type** Bug (Critical) · **Release** 5.0 · **Status** shipped · PRs 4701, 4711
- **Story** Exporting Check-in reports lost the Mobile Phone column and shifted data between columns.
- **Acceptance / cases** For Checked In, Not Checked In, and Attendance Log reports: grid and export columns match row-for-row across custom fields, Mobile Phone shown/hidden via "Do not use this field", with and without reg types; Mobile Phone data never shifts into a neighbouring column; Registration Type column present and correct when reg types exist.
- **Code** `ReportsController.cs` export projections (add `item.MobilePhone` symmetrically in all three), `Registrants.cs`.
- **Follow-up** ELO-4654 (5.1): trailing comma in CSV when a column is absent, Leads and Discount sub-report column order.

## ELO-4650 — API support for 2FA in apps
- **Type** Improvement (RR/SOC2) · **Release** 5.0 · **Status** shipped (merged late, PR 4735 — needs its own peer test)
- **Story** Add 2FA-related endpoints to the app APIs (ported from Lobbytrack), and tighten the web/Join/Threads login lockout.
- **Acceptance / cases** New endpoints on CheckIn/Leads/Guide APIs: `PasswordLogIn` (validates password, then returns credential when 2FA off, or `IsTwoFactorRequired` + ordered methods; emails a code only when email is the user's first/only method), `TwoFactorLogIn` (re-checks password before the code so a caller can't burn another account's lockout; rejects methods the user isn't enrolled in), `ResendTwoFactorCode`. Web/Join/Threads regression: 2FA email-code, TOTP and recovery-code challenges each accept a correct code, reject wrong, and now **lock out** on repeated wrong codes (new); correct code rejected during lockout; failed count clears after success; recovery code consumed once; "Remember this device" still skips; non-2FA user logs in with password only.
- **Code** `Helpers/TwoFactorAuth/*`, `Areas/Account/Controllers/LogInController.cs`, `Areas/Join/Controllers/JoinController.cs`, `ThreadsShared/Controllers/HomeController.cs`, the three app API controllers + DB helpers.
- **Builds on** ELO-4503 (4.13 cloud TOTP, recovery codes, remember device) and ELO-4504 (4.14 customer/Join TOTP); clone of LTO-1415.
- **Blocks** app tickets ELC-203 / ELG-451 / ELL-101 (2FA in the actual apps — not shipped; don't promise mobile 2FA in release notes yet).
- **Follow-up fix** ELO-4672 (5.1): the `PasswordLogIn` / `ResendTwoFactorCode` email was empty because the API build omitted the email templates.
- **Release note (web-visible only)** "Sign-in security: account lockout on repeated incorrect two-factor codes." Do not mention mobile.

---

## Cross-cutting notes from the 5.0 review (not tickets — carry forward)

- **SQL injection — Import From Proposals search box.** `AbstractProposals.GetProposalsListForSpeakersImport` and `GetProposalsListForExhibitorsImport` concatenate the `searchString` UI parameter into a raw `Database.SqlQuery`, reachable by any authenticated customer user via the Speakers/Exhibitors "Import From Proposals" search. Real defect (BV3). **Fix:** parameterize `searchString` (SqlParameter, or LINQ `.Contains()` as `GetProposalForExhibitorImport` already does) and drop the `string.Format` that runs after the concat. Track as a security ticket; not one of the 19 stories.
- **customErrors — investigated, NOT a vulnerability.** All three sites ship `customErrors mode="Off"`, but `Global.asax::Application_Error` clears the error and renders the generic `Shared/Error` page for every unhandled exception; the error view shows the exception/stack **only to logged-in cloud staff**. End users/anonymous never see a stack trace. Setting `mode="On"` is optional hardening, not a release blocker. Don't re-raise this as a leak.
- **Deferred follow-up tickets** (do not re-report as 5.0 bugs): ELO-4639, ELO-4651, ELO-4643, ELO-4641(fixed in 4413), ELO-4638, ELO-4637, ELO-4646, ELG-452.
