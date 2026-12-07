# ELO Release 4.09 — Story Requirements

Release: 4.09 (no sprint name) · Updated 2026-09-29 · Source: Jira CSV export "2025" of 2026-09-29 (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4204 — Booth types can be rectangles or ellipses
- **Type** Task · **Release** 4.09 · **Status** Done at capture · PRs 3222, 3363 · Assignee roman.y
- **Acceptance / cases** Planning > Exhibition Floors > floor > Booth Types: shape **Rectangle** or **Ellipse**. Booth Arrangement: move, resize, copy, multi-move and edit X/Y/width/height/type for both shapes; attendees can select either shape.
- **Known / accepted** Metric floors (100×100 m) show very small booth text — text scales with overall floor size.

## ELO-4205 — Exhibitor list beside the booth selection map
- **Type** Bug (IMP/UI, BV High) · **Release** 4.09 · **Status** Done at capture · PRs 2061, 3282, 3332, 3339 · Assignee roman.y / Brett Changus
- **Story** Exhibitor **logo** was dropped from scope (can't be edited on an order item later).
- **Acceptance / cases** With "Show exhibitor names on booth selection map" + "Require providing exhibitor name during booth selection": Register > Select booth shows an **Exhibitors** panel right of the map with search (disabled when empty), exhibitor name + booth number of booths already taken; hover highlights the booth; click zooms to it and shows its pop-up (does not select it for registration). Exhibitors on deleted booths are excluded.
- **Extended by** ELO-4319 (4.10: panel hidden when exhibitor names are not shown), ELO-4462 (4.13: add exhibitor to the event exhibitor list).

## ELO-4206 — Custom email: Modify Registration Options / Edit Attendee Information links
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PRs 3300, 3333, 3348 · Assignee roman.y
- **Acceptance / cases** Registrations - Completed > Send Custom Email > Registration fields: "**Modify Registration Options Link**" opens the minimal modify-options page and "**Edit Attendee Information Link**" the minimal edit-info page (not the full Manage Registration). Tokens also exist for the confirmation email but render blank there (same as Pay Now Link — accepted).

## ELO-4207 — Option: use the linked billing card to cover refunds when the event balance is short
- **Type** Task (IMP/UG, Critical, BV High) · **Release** 4.09 · **Status** Done at capture · PRs 3277, 3387 · Assignee Dmitrii Zaraev / Jonathon Fischer · relates ELO-4200
- **Acceptance / cases** Eventleaf-processor events only: Registration Steps > Payment > **Refund Processing with Insufficient Event Balance** — "☐ Use linked billing account to cover refund amount" (the Processing Fee Payment Method card; "A 3% processing fee will apply to the collected amount"); editable while live (`Events.UseLinkedBillingAccountToCoverRefundAmount`). **Off**: organizer cancel/refund shows the acknowledgement step before charging (ELO-4200); attendee cancel/modify needing a refund → "assistance needed", blocked. **On**: organizer refund/cancel runs without the acknowledgement step, attendee cancel and modify (incl. guest modification refunds) go through; Balance History shows the balance reload.

## ELO-4213 — Dropped the Events columns migrated to page-design XML
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PRs 3250, 3352 · Assignee roman.y
- **Story** After ELO-3961 (4.08) moved page-design settings into the options XML, the old `Events` columns were dropped (ShowEventDatesInSession, Speakers*/Exhibitors*/Sponsors* display options, Header*, Logo*, ShowEventName/Date/Time/LocationInHeader, ShowEventInfoOnBanner, footer Show* flags, EmailToForwardMessagesFromAttendees, ShowSponsorsInPopup, ShowPrintButtonForAgenda, PrintCustomPdfForAgenda, CustomPdfForAgendaUri/Filename, Speakers/Sponsors/Exhibitors/PhotosDescription, PhotoDisplayFormat/Height, ExhibitorsFloorPlanUri/Filename, ShowAddToCalendar, ShowShareViaEmail, ShowMessageOrganizerLinkOnEventPage, ShowOrganizedByInFooter, ShowLinkToOrganizationPage…). Migration script checks an index exists before dropping it.
- **Acceptance / cases** Migration runs cleanly; Events table has none of these columns; page design still works from XML.

## ELO-4216 — Cloud Admin can refund Balance-Reload Payments and event Fee Payments
- **Type** Bug (Critical) · **Release** 4.09 · **Status** Done at capture · PR 3074 · Assignee Jonathon Fischer
- **Story** Renames: "CC Charged for Refund" → **Balance-Reload Payment**, "Balance Refill Fee" → **Balance-Reload Fee** (3 % from ELO-4200). Balance-reload payments are charged before the refund, so a failed refund left the organizer charged.
- **Acceptance / cases** Cloud Admin only (customers never see the action): Reports > Transactions > **Balance Reload Payment** > Refund Transaction and Event > Reports > Transactions > **Fee Payments** > Refund: refused with a message when the event balance can't cover it; otherwise partial refund (Issue Refund) then the rest (or **Mark As Refunded**); max amount reduces by what was refunded; fully refunded → message. Refunds (and the Balance-Reload Fee reversal) appear in event Balance History and Cloud > Money > Balance History. Fee Payment refunds use the event currency.
- **Superseded in part by ELO-4518 (4.11)** — the subscription fee refund action is named **Refund** (this ticket had renamed it "Waive Fee & Refund").

## ELO-4218 — Session import/export carries credit settings; duplicate choice on import
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PRs 3208, 3351, 3366, 3368 · Assignee roman.y
- **Acceptance / cases** Agenda export and import template include RewardCredits, RewardPartialCreditForPartialAttendance, CreditsAllocated, PercentageOfTimeToGetFullCredit; importing sets them. Import asks "**What should be done with duplicate sessions?**" (hint: sessions with the same title, date and time are considered duplicates) — **Update existing session** (default) / Import as new session / Do not import.
- **Supersedes** ELO-4198 (4.08) — duplicates are no longer always imported as new; the user chooses.

## ELO-4219 — "Select Account" step at login
- **Type** Bug (Critical) · **Release** 4.09 · **Status** Done at capture · PRs 3178, 3398, 3406 · Assignee Dmitrii Zaraev · extends ELO-4149
- **Acceptance / cases** Users with several accounts (customers, proposal-reviewer, attendee): Account > [switch] modal, the Customer profile page (gear) and the login-time selection page all have "**Show account selection during login**" (`Users.ShowAccountSelectionDuringLogin`). On → after password (also after 2FA and SSO) the account picker is shown; off → straight into the last used customer as before. /Join login never shows the picker (Join stays in the attendee portal). Join header: Exit replaced by a Profile icon menu with Switch and Log out.
- **Not done here** Remembering the last account *type* and updating LastUsedCustomerId when switching to a reviewer account of another customer (left for a later ticket).
- **Related** ELO-4447 (4.11 cloud users land on the cloud dashboard), ELO-4662 (5.1).

## ELO-4221 — "Other" answers in poll and survey response reports
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PRs 3168, 3243, 3334, 3364, 3399, 3403 · Assignee roman.y / Jonathon Fischer · relates ELO-4212, ELO-4308
- **Acceptance / cases** Reports > Poll Responses, Engagement > Surveys > responses, Planning > General Surveys > responses: multi-select and radio fields show an **Other** link only when there are Other answers, with the right count; it opens the Other responses and their respondents (respondents hidden for anonymous surveys); search and export (incl. while filtered) include Other values; poll export includes Other.
- **Known / accepted** Search inside drawers can close the drawer → ELO-4308.

## ELO-4222 — Importing exhibitors from another event brings their Leads app users
- **Type** Improvement · **Release** 4.09 · **Status** Done at capture · PR 3254 · Assignee Dmitrii Zaraev · follows ELO-3924 (file import)
- **Acceptance / cases** Exhibitors > Import from another event (one or several, with several / one / no Leads app emails) → imported exhibitors keep their Leads App user list, editable as usual.
- **Known / accepted** Same-name exhibitors in two source events show once; picker has no search; pending admin invitations are not re-sent for the new event (can be re-sent manually).

## ELO-4223 — Customer users can open their events in the Attendee Portal (Join)
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PRs 3312, 3359, 3390 · Assignee Nguyen Son Lam · relates ELG-360, ELO-4224, ELO-4323
- **Story** Like the Guide app, customer users (owner/admin/event manager) see their events in /Join without registering, to preview the attendee experience.
- **Acceptance / cases** Customer user logs in to Join → the event is listed; attendee list opens; Agenda > session: Join virtual session, Polls and Questions are clickable but show a "Registration Required" modal; Documents work; Surveys list shows, opening one shows "Registration Required". Registered attendees: everything works, no warnings. No exception when a non-registered customer user views sessions.
- **Extended by** ELO-4224 (4.11 cloud users), ELO-4323 (4.13 cleanup), ELO-4393 (4.09 non-public events).

## ELO-4225 — Agenda "Show event start and end dates" (already fixed)
- **Type** Bug · **Release** 4.09 · **Status** Closed — fixed by ELO-3961 (4.08 page-design migration): with it on, the agenda shows the dates (if not otherwise visible) and includes them in the printed PDF.

## ELO-4226 — Proposals: email one submitter/reviewer; reviewer status filter
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PRs 3268, 3375, 3397 · Assignee Dmitrii Zaraev · relates ELO-4090
- **Acceptance / cases** Proposals and **active** Reviewers rows have a **Send Custom Email** action (not shown for invited reviewers). Reviewers tab has a status filter (All / Active / Invited); SEND EMAIL uses the filtered list, is hidden until the project has reviewers, and is disabled when all listed reviewers are Invited; invited reviewers in a bulk send are listed as failed with "User has not accepted invitation". Submitter, reviewer and test emails count toward the daily email limit.
- **Extends** ELO-4227 (4.08 invited reviewers never emailed).

## ELO-4237 — Filter badges with apostrophes / special characters
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PR 3184 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Reg types / guest types named with ' " or HTML-special characters: Reports filter badge shows the full name, the grid filters, survives F5, and × clears it — on Registrations - Completed and other filtered reports.

## ELO-4248 — Fast clicks on clickable rows don't glitch drawers
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PR 3193 · Assignee roman.y
- **Acceptance / cases** Reports > Check In - By - Session: opening/closing row drawers quickly (row, not link) waits for the pending load (`isLoadingDrawer` in `clickableDivs.js`).
- **Related** ELO-4459 (4.11 fixed the double declaration this introduced in nested drawers).

## ELO-4251 — Join: speaker/exhibitor/sponsor profile links and agenda visibility
- **Type** Task (BG, Critical) · **Release** 4.09 · **Status** Done at capture · PRs 3279, 3407, 3409 · Assignee Nguyen Son Lam (+ Brett) · relates ELO-4323
- **Acceptance / cases** Join > event: the **Update profile** link is always shown to the profile administrator, even after "Last Date To Update Profile" — the manage-profile page then shows the expiry notice and is read-only (Brett's final change; replaces the first idea of a disabled link + red message). Customer owner/event manager are treated like the admin on manage-profile pages, with a clear message when they aren't the admin. Speaker profile stays reachable after the event ends (like exhibitors/sponsors). Invitation link from the admin email signs in and returns to the update page. Join agenda shows sessions per **Show in event app** (not Show on event page).
- **Related** ELO-4180 (4.08 split flags).

## ELO-4261 — Plan feature redistribution (dropped)
- **Type** Bug · **Release** 4.09 · **Status** Closed 07/Jul/25 — decided not to remove badge printing / custom emails from Starter (66 % of Starter users print badges). Flags `IsCustomEmailAllowed` / `IsBadgePrintingAllowed` were prototyped only.

## ELO-4273 — SendGrid bounce list bypassed
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PR 3275 · Assignee Jonathon Fischer · clone LTO-1197
- **Story** Users stopped receiving emails after one earlier bounce. Every SendGrid send passes `bypass_list_management` so the bounce/suppression list is ignored. Hard to test locally.

## ELO-4276 — {{EventSession.EarnedCredits}} token on session attendance certificates
- **Type** New Feature · **Release** 4.09 · **Status** Done at capture · PRs 3264, 3360, 3392 · Assignee roman.y
- **Acceptance / cases** Agenda > session > Check In tokens list includes `{{EventSession.EarnedCredits}}`; Word template download has it; Generate Test Certificate and the Join certificate download show the credits the attendee earned (from their check-in logs). Generate Test Certificate without a docx no longer errors.
- **Related** ELO-4413 (5.0 availability rules), ELO-4360 (5.0 Generate Test PDF everywhere).

## ELO-4293 — Event-level attendance certificate + credit tokens
- **Type** Improvement (RR/IMP/RQ, Critical, BV High) · **Release** 4.09 · **Status** Done at capture · PRs 3473, 3492, 3555, 3564 · Assignee Nguyen Son Lam / Brett Changus · relates ELO-4367
- **Acceptance / cases** Registration Steps > Check In > **Event Attendance Certificate** ("global certificate for attending the event; session certificates are configured in each session"): enable, token list, sample file, upload template, test-generate a PDF (uses registration tokens). New tokens for event and session certificates: `{{SessionsAndCreditTable}}` (table of sessions and credits earned) and `{{TotalCredits}}`. Join > Event > **Attendance Certificate** downloads the event certificate with the attendee's data; session certificates from the session page. Certificate settings stay editable after the event ends (event and session).
- **Extended by** ELO-4409 / ELO-4404 (4.10 Join), ELO-4413 (5.0 availability options), ELO-4666 (5.1 email on availability).

## ELO-4294 — UI touch-up after the settings reorganisation
- **Type** Task (IMP/UI/UX, BV High) · **Release** 4.09 · **Status** Done at capture · PR 3400 · Assignee Jonathon Fischer / Brett Changus (Manager's SJ-ELO-UI-Touchup)
- **Acceptance / cases** Event Info > **Sharing** (moved from Communications; URL section, Generate Website Link text/button style — the Button option selects its radio, QR code; sliding "saved" indicator when the Event Page URL changes). Registration Steps > **Badging** (new page; flexible badge designer easy to find, left aligned) and **Check-In** (from the old Mobile Apps page). Engagement > **Lead Capture** and **Attendee App** (from Mobile Apps). Tab groups separated; no double-highlighted parent tabs. Check-In App "Customize App" saves without error. "Check-In App Options / Customize App" wording kept on purpose (marketing).

## ELO-4296 — Faster Guide app list queries
- **Type** Improvement (IMP/RR/UG, BV High) · **Release** 4.09 · **Status** Done · Assignee Manager
- **Story** `GuideApiDatabaseHelper.GetEventSessionList` / `GetEventSurveyList` (and Event App Users report) rewritten to avoid nested per-row queries.

## ELO-4297 — Static touchless QR code for session self check-in (not built)
- **Type** Improvement (RQ) · **Release** Backlog · **Status** Closed 12/Mar/26 without implementation — asked: a static QR per session (check-in 15 min before start until the end, downloadable) with optional email validation. Session self check-in by code shipped later on Join (ELO-4476, 5.1).

## ELO-4298 — Game points for event/session check-in and exhibitor badge scan
- **Type** Improvement (RR/RQ, BV Low) · **Release** 4.09 (live 28/Oct/25) · **Status** Done at capture · PRs 3532, 3533 · Assignee Jonathon Fischer
- **Acceptance / cases** Engagement > Gamification: "Points for checking into event", "Points for checking into session", "Points for badge scan by exhibitor". Check-in via Check-In app or Join adds points (Reports > Game Scores); check-out + check-in again doesn't add again; **undo check-in removes** the points; same for session check-in; Leads app capture adds points, deleting the lead removes them.
- **Related** ELO-4343 (duplicate), ELO-4464 (4.13 recalculate/clear), ELO-4476 (5.1 Join session self check-in awards first-check-in points).

## ELO-4302 — Disable confirmation email customisation on Starter (duplicate)
- **Type** Task · **Release** 4.09 · **Status** Closed as duplicate — delivered by ELO-4277 (4.08).

## ELO-4314 — Booth availability re-checked on every POST
- **Type** Improvement (Catastrophic) · **Release** 4.09 · **Status** Done at capture · PRs 3395, 3401 · Assignee Jonathon Fischer · short-term fix before ELO-4315
- **Acceptance / cases** Registration, ticket modification and guest modification: two sessions with the same booth — the second submit is sent back to ticket selection (single person) or gets an error on the order summary (others on the order); clicking Next on ticket selection / add-person after the other session submitted shows "booth is not available" above the booth. Keeping your own booth on modify still submits.
- **Extended by** ELO-4601 (5.0 duplicate booth inside one batch); parallel-session race remains ELO-4646.

## ELO-4316 — New Balance shown when applying credit / refunding
- **Type** Improvement (RR/RQ, Critical, BV Low) · **Release** 4.09 · **Status** Done at capture · PRs 3444, 3452, 3466 (+ ELO-3942 UI) · Assignee Brett Changus / Dmitrii Zaraev · relates ELO-4327
- **Acceptance / cases** Registrations - Completed action menu: **Apply Credit**, **Refund to Credit Card** and **Record Refund** dialogs and their confirmations show **New Balance**, updating while the amount is typed (not on blur); fractional and negative values; currency symbol and decimals per currency. Refund dialogs explain "New Balance (new amount owed to you after issuing refund)" and hint to apply a credit first if the attendee shouldn't owe anything.

## ELO-4317 — More Info text keeps its alignment without a photo
- **Type** Improvement · **Release** 4.09 · **Status** Done at capture · PR 3405 · Assignee Jonathon Fischer
- **Acceptance / cases** More Info sections with photo left/right/center and without photo: left/center/right-aligned text in the editor renders the same on the event page (no forced centering without a photo).

## ELO-4320 — Payment-then-insert failure handling review (closed)
- **Type** Task (AR, Catastrophic) · **Release** — · **Status** Closed 12/May/26 — "underlying code changed significantly since 3D Secure" (ELO-4123). Open concern recorded: when payment succeeds but inserting orders/registrations fails, attendees saw only "registration failed"; some paths (PayPal Std capture, guest/ticket modification) didn't email "payment needs review" or refund, and `VoidPayment` is not implemented for any processor. Re-check these paths when touching payment completion.

## ELO-4321 — Renaming a form field with a reg type no longer errors
- **Type** Bug (RR, Catastrophic) · **Release** 4.09 · **Status** Done at capture · PR 3402 · Assignee Jonathon Fischer
- **Acceptance / cases** Event with a registration type: rename an attendee field → saved (no "Collection was modified"); badge designs update the field in text blocks and visibility conditions (`NameBadgeHelper.UpdateNewNameBadgeDesignFieldName`).

## ELO-4325 — Speakers/sponsors/exhibitors log in from the site Log In (part of ELO-4149)
- **Type** Bug · **Release** — · **Status** Closed 12/May/26 — belongs to ELO-4149 "one login". Profile admins can now sign in normally and use the user menu / switch (ELO-4311, 4.10).

## ELO-4328 — Cancel/modify: show "not available" with a reason instead of hiding
- **Type** Task (RR/UI/RQ, Critical) · **Release** 4.09 (live Oct 2025) · **Status** Done · PR 3510, 3511, 3515 · Assignee Manager / Brett Changus
- **Story** Cancel/modify were silently hidden or failed with a generic message (checked in, bad auto-add-participant settings, past the last date…). Being **checked in no longer blocks** cancelling or modifying — organizers who don't want it set the last change date before the event.
- **Acceptance / cases** `IsRegistrationCancellationAllowed(eventId, out notAllowedReason, out allowedButNotAvailable)`: when cancellation is allowed by settings but not available now, Manage Registration still shows **Cancel Registration**; clicking it explains why.
- **Related** ELO-4511 (4.12 organizers bypass attendee policies), ELO-4433 (4.12 pending/cancelled rules).

## ELO-4329 — Session self check-in by code in Join (duplicate)
- **Type** Task · **Release** Backlog → closed 06/Aug/26 · **Status** Superseded by **ELO-4476 (5.1)**, which shipped Join session self check-in/out. The ask here to restrict it to Professional+ is not in ELO-4476's agreed behaviour — check the code/plan rules before promising either way.

## ELO-4330 — Cloud: Enable customer link; Chargebacks report with no customer
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PR 3415 · Assignee Brett Changus
- **Acceptance / cases** Customer > Account Info: Disable, then **Enable** works (link points to enable). Cloud > Chargebacks lists, searches and date-filters rows whose customer is null.

## ELO-4331 — Guide chat/meeting invite email says nothing was shared
- **Type** Improvement (RR/RQ) · **Release** 4.09 · **Status** Done at capture · PR 3435 · Assignee Brett Changus
- **Acceptance / cases** Email to an attendee without an app account after a Guide chat or meeting invitation ends with "No personal information, such as your email address, has been shared with {sender}." (not customisable — agreed minimum).

## ELO-4332 — API/Threads System.ValueTuple binding fixed
- **Type** Bug · **Release** 4.09 · **Status** Done · Assignee Brett Changus · relates LTO-1400
- **Story** Check-in API `GetEvent` failed loading System.ValueTuple (time-zone abbreviations); the binding redirect was removed from the API and Threads web.config like www.

## ELO-4334 — "Upgrade Account" from an app user follows the sign-up spam checks
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PR 3422 · Assignee Brett Changus
- **Acceptance / cases** App-only user (no roles) signs in: public email (e.g. gmail) → Upgrade Account explains it's an app account and asks to sign up with a business email; allowed private domain → option to upgrade to a customer account.

## ELO-4335 — Guide app welcome image uploads
- **Type** Bug · **Release** 4.09 · **Status** Done at capture · PR 3420 · Assignee Brett Changus
- **Acceptance / cases** Guide App Options > welcome image: crop modal shows and the image saves.

## ELO-4337 — Stripe 3D Secure follow-ups
- **Type** Task (RR, Catastrophic) · **Release** 4.09 · **Status** Done at capture · PRs 3424, 3425, 3447 · Assignee Jonathon Fischer / Manager · relates ELO-4123
- **Acceptance / cases** Processor keys (Stripe publishable/secret and others) are trimmed when the account-details XML is parsed, so pasted spaces don't break payments; a processor API error shows a "contact the organizer" message instead of Page Not Found. Session Feedback got a note that it isn't available in the app; waiting-list wording cleaned up.

## ELO-4341 — {{Order.OrderBalance}} and {{Order.TransactionHistory}} in DOCX invoices
- **Type** Improvement (RR/RQ, Critical, BV Low) · **Release** 4.09 · **Status** Done at capture · PR 3461 · Assignee roman.y
- **Acceptance / cases** Alternative Payment Method invoice template and Confirmation Email > Additional Options custom PDF support `{{Order.OrderBalance}}` (current order balance) and `{{Order.TransactionHistory}}` (the confirmation email's transaction history table); both listed in the token list. Confirmation email options show a note/link that the pay-later invoice lives under Payment Settings > Alternate Payment.
- **Related** ELO-4517 (4.11 invoice attached by net balance, sample uses OrderBalance).

## ELO-4343 — Gamification points for session check-in / lead capture (duplicate)
- **Type** Task · **Release** 4.09 · **Status** Closed as duplicate of ELO-4298.

## ELO-4344 — List-item captions trimmed on save
- **Type** Improvement (RR/BG) · **Release** 4.09 · **Status** Done at capture · PR 3428 · Assignee Jonathon Fischer
- **Acceptance / cases** Multi-select / radio option edited to "D " with a description → saved as "D"; registering with A, B, C, D shows D selected on edit and in Attendee Information (all data forms).

## ELO-4345 — Order summary shows totals/payment when a paid guest or person is added
- **Type** Improvement · **Release** 4.09 · **Status** Done at capture · PR 3432 · Assignee Jonathon Fischer
- **Acceptance / cases** Free "Unpaid Host" registrant: no totals / payment UI; add a guest (or another person with a paid type) with a paid ticket → totals and payment UI appear immediately (paid check uses **any** registrant's reg type).

## ELO-4347 — View previous orders from Transaction History
- **Type** New Feature (RR/RQ, Critical, BV Low) · **Release** 4.09 · **Status** Done at capture · PRs 3441, 3445, 3446 · Assignee Jonathon Fischer / Lam
- **Acceptance / cases** Reports > Registrations - Completed > registration details > Transaction History: "Order placed" and "New order" are links opening a modal with registrant name, order date, a **Replaced** note for replaced orders and that order's selected options (same format as Selected Options). No links when the details are shown in a modal (e.g. from Registrations - by - Attendee Information).

## ELO-4348 — Leads app export by the exhibitor admin includes all leads
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PR 3436 · Assignee Jonathon Fischer
- **Acceptance / cases** Admin's app export = all the exhibitor's leads + a Captured By email column; another app user exports only their own leads without that column (when ELO-4349's option is "own leads only").

## ELO-4349 — Leads app option: users see all of the exhibitor's leads
- **Type** Improvement (RR/RQ, Critical, BV Low) · **Release** 4.09 · **Status** Done at capture · PR 3438 · Assignee Jonathon Fischer
- **Acceptance / cases** Engagement > Lead Capture > Leads App Options > Customize (also linked from Exhibitor > Leads App Users): "Show leads captured by the user" / "Show leads captured by the user and the exhibitor's other users" (event-wide setting, copied on duplicate). Own-only → View Leads and export show only the user's leads (no Captured By column); all → every lead of the exhibitor, export with Captured By. The exhibitor **admin always sees and exports all** regardless.
- **Related** ELO-4196 (4.11 Join exhibitor leads tab), ELO-4450 (4.12 hide email).

## ELO-4354 — Duplicate Exhibition Floor works; booth shape defaults to Rectangle
- **Type** Task (RR/BG, Catastrophic) · **Release** 4.09 · **Status** Done at capture · Assignee roman.y (Manager's SJ-ELO-4354)
- **Acceptance / cases** Duplicating a floor copies booth types with their shape (no "BoothShape field is required"). Blank/invalid shape → Rectangle; misspelled stored "Reactangle" handled as Rectangle.

## ELO-4356 — Guide app section in the confirmation email follows its checkbox
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PR 3463 · Assignee Jonathon Fischer
- **Acceptance / cases** Page Design > Footer "show guide app links" shows/hides footer links and the confirmation screen links. Confirmation email Guide App section follows the event option, or the registration type's option when the type overrides the confirmation email.

## ELO-4364 — Booth selection options always quantity 1
- **Type** Improvement (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PRs 3476, 3478 · Assignee Brett Changus
- **Acceptance / cases** Booth-selection option (even if min/max were set before switching type) has no quantity dropdown and always quantity 1; its range is ignored when deciding whether to show quantity dropdowns, so other options with max > 1 still show theirs. Max available quantity and "show remaining quantity" moved to the top of the option settings; sold-out/remaining and the option description show above the Select Booth button.

## ELO-4365 — Session feedback form: checkbox and dropdown questions editable
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PR 3479 · Assignee Brett Changus
- **Acceptance / cases** Edit Session > Feedback Form: a Single Checkbox question reopens its properties when clicked; a Drop Down List question can add options.

## ELO-4366 — "Only show names of exhibitors who selected this registration option" removed
- **Type** Improvement (RR) · **Release** 4.09 · **Status** Done at capture · PR 3477 · Assignee Manager
- **Story** The checkbox made booths taken through another option of the same group look available; no valid use case, so removed (code commented, column kept then).
- **Acceptance / cases** Two booth options on the same floor + booth type: a booth taken through option 1 shows as taken when selecting through option 2. New events can add options (null column fixed).
- **Extended by ELO-4368 (5.0)** — dead code removed and the `OnlyShowExhibitorNamesOfSameTicket` column dropped.

## ELO-4367 — Email / resend attendance certificates (closed)
- **Type** Task (RQ) · **Release** — · **Status** Closed 18/Oct/25 — certificates are available from the Attendee Portal and the app. **Superseded by ELO-4666 (5.1)**, which emails the session certificate at check-in when availability is Immediately. Resend-certificate actions in reports were never built.

## ELO-4370 — Pay Now hidden on the Guests tab (interim)
- **Type** Task (RR) · **Release** 4.09 · **Status** Done
- **Superseded by ELO-4377 (4.11)** — the Manage Registration redesign replaced the Guests tab and its Pay Now handling.

## ELO-4372 — Guest modification blocked while a guest is unpaid (interim)
- **Type** Task (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PRs 3482, 3485 · Assignee Jonathon Fischer
- **Superseded by ELO-4377 (4.11)** — guests are managed one by one in the redesigned Manage Registration; the "contact the organizer and pay for the existing guests" block on the old Guests tab no longer applies.

## ELO-4375 — Modify options while screening is on shows payment options
- **Type** Task (RR) · **Release** 4.09 · **Status** Done at capture · PR 3481 · Assignee Manager
- **Acceptance / cases** Paid, fully paid registrant; screening turned on later → Manage Registration > modify options shows pay by card / pay later (registration status decides, not the event's screening setting). A still-pending registration modified from Reports > Pending shows no payment options.

## ELO-4379 — Request a quote / demo forms: captcha + blocked IPs
- **Type** Bug (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PR 3491 · Assignee Brett Changus
- **Acceptance / cases** Math captcha numbers up to 12; normal submit works; a blocked IP (Cloud > Blocked IPs) gets an error and no email is sent.

## ELO-4380 — Summernote Insert Video works
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PR 3502 · Assignee Brett Changus
- **Acceptance / cases** Event Description > insert a YouTube link → preview shows it; code view has an https:// URL (summernote 0.9.1; a YouTube console error can be ignored).

## ELO-4382 — Auto-renew notice instead of expiry warning
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PR 3503 · Assignee Brett Changus
- **Acceptance / cases** Subscription ending within 30 days with auto-renew on → Events list and Plans page say the plan will auto-renew on {date}; auto-renew off → the expiry warning (registration will be interrupted) on both.

## ELO-4383 — Discount code limited to registration types
- **Type** Task (RR/RQ, BV Low) · **Release** 4.09 · **Status** Done at capture · PR 3527 · Assignee roman.y
- **Acceptance / cases** Discount edit modal (after Expiration date): "☐ Allow this discount code for the following registration types" + type list (`RegistrationTypesForDiscounts`). D1→R1, D2→R2, D3 unrestricted: R1 can use D1/D3, R2 D2/D3, R3 only D3; mixed order (R1 + two R3) with D1 discounts only the R1 attendee. Adding a guest on a host with a discount doesn't error.
- **Related** ELO-4536 (4.11 own limited code re-used on modify), ELO-4538 (4.13 discount on Add Guest).

## ELO-4385 — Guide app hides unpublished events from speakers/sponsors/exhibitors
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PR 3520 · Assignee Brett Changus · relates ELO-3567
- **Acceptance / cases** Speaker admin of an unpublished event doesn't see it in My Events; after publishing it appears.

## ELO-4386 — Modify options keeps a ticket that is now oversold
- **Type** Task (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PR 3522 · Assignee Jonathon Fischer
- **Acceptance / cases** Ticket with selectable quantity, available quantity lowered below what's sold: existing registrations can modify options keeping that ticket (quantity dropdown no longer empty — negative availability clamped to 0); new registrants see it sold out.
- **Related** ELO-4183 (5.1 unavailable originally-selected tickets).

## ELO-4389 — Reminder test email includes the Manage Registration button
- **Type** Improvement (RR/RQ, BV Medium) · **Release** 4.09 · **Status** Done at capture · Assignee Jonathon Fischer
- **Acceptance / cases** Reminder with "Include Manage Registration button in reminder email" → the test email shows a (dummy) button; unchecked → none.
- **Related** ELO-4657 (5.1 Links dropdown — the checkbox is noted as redundant but still exists).

## ELO-4393 — Guide app: customer/cloud users open non-searchable events
- **Type** Improvement (RR) · **Release** 4.09 · **Status** Done at capture · PR 3549 · Assignee Jonathon Fischer
- **Acceptance / cases** With "Allow attendees to find this event by searching in the Guide app or by using Find My Event" on or off: a registered attendee and a non-registered customer user (and cloud user) can both load the event (`AreGuideCredentialsValid` skips the visibility check for them).

## ELO-4394 — Reg-type custom badge prints what the preview shows
- **Type** Bug (RR) · **Release** 4.09 · **Status** Done at capture · PRs 3562, 3567, 3569 · Assignee Brett Changus / Jonathon Fischer
- **Acceptance / cases** Reg type 1 overrides the badge without editing, reg type 2 overrides with a saved design, reg type 3 no override → single and batch prints match their previews; type 1 follows the global design (also after the global design changes). Update Registration Type shows a note when its custom badge isn't configured.
- **Related** ELO-4318 (5.0 guest reg types).

## ELO-4396 — Profile admin "Accept Invite" button renders in Outlook
- **Type** Improvement (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PR 3574 · Assignee Jonathon Fischer
- **Acceptance / cases** Exhibitor / speaker / sponsor administrator invitations show the Accept Invite button in HTML mail and in Outlook (MSO fallback).
- **Related** ELO-4582 (5.0 larger MSO buttons).

## ELO-4397 — 3D Secure for customer subscription payments
- **Type** Improvement (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PRs 3580, 3583, 3585, 3600, 3605 · Assignee Jonathon Fischer · clone LTO-1284
- **Story** Subscription changes now charge first (with a 3DS redirect when the card needs it), then save subscription changes; auto-renew and cloud-admin changes still work without a redirect.
- **Acceptance / cases** Customer upgrade/renew with a 3DS card → redirect, success or failure handled; card charged but saving the subscription fails → message to contact support + email to the Cloud admin address. Cloud-admin changes and auto-renew (Subscriptions thread) still succeed.

## ELO-4398 — Payment forms ask for cardholder name and country/postal code
- **Type** Improvement (RR, Critical) · **Release** 4.09 · **Status** Done at capture · PRs 3589, 3594, 3599 · Assignee Jonathon Fischer
- **Story** Card declines were often caused by using the registrant's name instead of the (company) cardholder's, and missing postal codes.
- **Final rule (15/Nov/25)** Cardholder name always shown (prefilled with the first/host registrant — except Pay Now for registration manager, where no name is known). **Country always shown and required**; **postal code shown and required for US, Canada, UK and Ireland** only (list can grow); Authorize.Net keeps its full billing address form.
- **Acceptance / cases** Every card flow with PayPal REST, Stripe (and PayFlowPro where possible): test transaction, customer subscription payment, registration, ticket modification, guest modification, Pay Now, Pay Now for registration manager, Pay By Credit Card, touchless check-in payment, Check-In app payment. Cardholder name reaches the processor; zip/country passed where supported; payments work with and without zip where optional.

## ELO-4407 — Certificate templates survive blob cleanup
- **Type** Bug (RR, Catastrophic) · **Release** 4.09 · **Status** Done · PR 3609 · Assignee Jonathon Fischer
- **Acceptance / cases** With event and session certificate templates set, trigger `CleanupEventBlobs` (e.g. change a sponsor photo) → both certificates still generate from Join.
- **Related** ELO-4419 (event template, same cleanup).

## ELO-4419 — Event certificate template stored as an event blob
- **Type** Task (RR/RQ, Critical) · **Release** 4.09 (live Dec 2025) · **Status** Done · PR 3636 · Assignee Jonathon Fischer
- **Acceptance / cases** Event and session certificate templates still generate after event blob cleanup **and** customer blob cleanup (e.g. change an exhibition floor photo) — the event template had been saved as a customer blob.
