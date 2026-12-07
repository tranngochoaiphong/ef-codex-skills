# ELO Release 4.10 — Story Requirements

Release: 4.10 (no sprint name) · Updated 2026-09-29 · Source: Jira CSV exports of 2026-09-29 ("Jira" and "2025") (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4262 — New registration confirmation email layout and options
- **Type** Task (IMP/UI/UX/RQ, Critical, BV High) · **Release** 4.10 · **Status** Done at capture · PRs 3525, 3576, 3610–3614, 3619 · Assignee Brett Changus (+ Lam, roman.y)
- **Story** Confirmation email was cluttered. New top section: event name, date | location; check-in QR with confirmation code; registrant name + email; then (if enabled) Get Event App, Manage Registration, Add to Calendar. Then the confirmation message (default on Starter, custom otherwise); other sections below. "Next Steps" removed.
- **Acceptance / cases** New registration → new layout; Registration Steps > Settings > Confirmation Email > Configure Options: "Include 'Manage Registration' button", "Include links to get the [Attendee App] from the app store", "Include 'Add to Calendar' button" each remove their block; paid plans: "Include registration summary" on/off and position above/below the message; all plans: blue background on/off. Same in Send Test Email, Resend Confirmation Email (report link and action menu) and the custom-branding test (Page Design > White Labeling > Email Footer > Send). App store badges embedded so they show in Outlook/SendGrid/Mailchimp. Renders acceptably in Outlook (MSO).
- **Extended by** ELO-4416 (4.13 registration summary enhancements), ELO-4582 (5.0 MSO buttons).

## ELO-4311 — User menu on speaker / sponsor / exhibitor portals
- **Type** Bug · **Release** 4.10 · **Status** Done at capture · PRs 3489, 3540 · Assignee roman.y · relates ELO-4164
- **Acceptance / cases** Logged-in profile administrator sees the avatar menu top-right on the speaker/sponsor/exhibitor portal; [switch] shows the current portal/profile and can move to Attendee Portal, Admin Portal or another profile and back (no Page not found). No separate "Admin" menu item.

## ELO-4319 — Exhibitor panel hidden when exhibitor names aren't shown
- **Type** Improvement · **Release** 4.10 · **Status** Done at capture · PR 3490 · Assignee roman.y
- **Acceptance / cases** Booth option without "Show exhibitor names on booth selection map" → no Exhibitors panel on the booth selection map; with it → panel shown (ELO-4205).

## ELO-4336 — Guest modification summary text (closed)
- **Type** Improvement · **Release** 4.10 · **Status** Closed — replaced by the Manage Registration redesign ELO-4377 (4.11).

## ELO-4339 — Top horizontal scrollbar for wide grids
- **Type** Task (UI/UX) · **Release** 4.10 · **Status** Done at capture · PRs 3546, 3634 · Assignee roman.y (Brett's BC-ELO-4339) · clone LTO-1365
- **Acceptance / cases** When a web grid is wider than its container and its bottom scrollbar is off-screen, a light-grey scrollbar appears under the header row; top and bottom scrollbars stay in sync both ways. Implemented in shared webgrid JS so individual grids don't change.
- **Extended by** ELO-4574 (4.13 header/checkbox spacing, nested scroll containers).

## ELO-4350 — Search on Invitations, Reminders, Surveys, Notifications lists
- **Type** Task (RQ/UI, BV Low) · **Release** 4.10 · **Status** Done at capture · PR 3500 · Assignee Nguyen Son Lam
- **Acceptance / cases** Engagement > Invitations / Reminders / Notifications / Surveys: a search button next to (+) filters by name/title — no results, results, multi-page results.

## ELO-4351 — Add To Calendar image uses a normal cursor
- **Type** Improvement · **Release** 4.10 · **Status** Done at capture · PR 3547 · Assignee roman.y
- **Acceptance / cases** Post-registration confirmation screen: hovering the Add To Calendar image shows the calendar links with a normal pointer (the image itself isn't clickable).
- **Related** ELO-4548 (4.12 hover links after BS5).

## ELO-4358 — "Show get event app" stored with page design
- **Type** Bug · **Release** 4.10 · **Status** Done at capture · PR 3483 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Page Design > Footer > Event App "Show get event app" is saved in the page-design XML as `IncludeGuideAppLink` (moved from GuideAppOptions `RegistrationConfirmationEmailIncludeGuideAppLink`; old value not migrated — minor). Saves/loads for new and existing events; Engagement > Attendee App > Customize still saves its own values.

## ELO-4371 — Easier Pay Now for guests (closed into ELO-4377)
- **Type** Task · **Release** 4.10 · **Status** Closed as duplicate of ELO-4377 (4.11).

## ELO-4374 — Unpaid guests on the Guests tab (closed into ELO-4377)
- **Type** Task · **Release** 4.10 · **Status** Closed — replaced by ELO-4377 (4.11).

## ELO-4378 — Event time zone translated; RTL and en-GB formats
- **Type** Bug (RQ, BV Low) · **Release** 4.10 · **Status** Done at capture · PR 3553 · Assignee Nguyen Son Lam
- **Acceptance / cases** Event page time zone is translated (Chinese / China). Hebrew (Israel) and Arabic events show the translated zone with date/time in correct RTL order (the old Qatar/Saudi workaround removed). English event in the UK shows UK date format for ranges within one month and across months.
- **Related** ELO-4295 (4.08 Chinese dates).

## ELO-4387 — Email field on the registration form with reg-type permissions
- **Type** Task (BG) · **Release** 4.10 · **Status** Done at capture · PR 3571 · Assignee Jonathon Fischer
- **Acceptance / cases** Email field enabled/disabled per the combination of global and reg-type permissions (reg type overrides global): from the event page, adding people with the same/different types, from a reg-type link, adding people/guests; always editable in Manage Registration (incl. guests).
- **Known / accepted (fix later)** Global "Only allow emails from these domains" + a reg type "Allow everyone": the domain is checked at the email step, but the email can then be changed to any domain on the form — the domain rule isn't enforced when reg types are used.

## ELO-4388 — Join: "Provide Feedback"
- **Type** Task · **Release** 4.10 · **Status** Done at capture · PR 3563 · Assignee Nguyen Son Lam
- **Acceptance / cases** Join > Agenda > session with feedback shows **Provide Feedback** (was "Give Feedback"), matching the Guide app.

## ELO-4392 — Duplicated event doesn't copy the Guide app dashboard banner
- **Type** Improvement · **Release** 4.10 · **Status** Done at capture · PR 3557 · Assignee Nguyen Son Lam
- **Acceptance / cases** Duplicate an event whose Attendee App > Customize App has a custom dashboard banner → the copy uses the default banner (new name/date); other Customize App options are copied.

## ELO-4399 — Attendance Certificate in the app/portal dashboard order; test button follows its checkbox
- **Type** Bug · **Release** 4.10 · **Status** Done at capture · PR 3588 · Assignee Nguyen Son Lam · relates ELG-412
- **Acceptance / cases** Engagement > Attendee App > Customize App lists **Attendance Certificate** under App Features: check/uncheck and reordering save (order was invalid before), and the Attendee Portal dashboard follows it. Session (Agenda > Check In > Attendance Certificate) and event (Registration Steps > Check In > Event Attendance Certificate) **Generate Test** buttons are disabled while the certificate option is unchecked; the Word-template icon stays enabled (consistent with every other docx icon).

## ELO-4401 — Award session credits on check-in or on check-out
- **Type** Task (RR/RQ, BV Low) · **Release** 4.10 · **Status** Done at capture · PRs 3625, 3671, 3749 · Assignee roman.y / Nguyen Son Lam
- **Acceptance / cases** Session > Credits > "Award credits to attendee for attending the session" reveals **Award credits on**: **Check Out** (default; percentage-of-time and fractional-credit fields enabled) or **Check In** ("Credits will be rewarded only once on the first check in" — those two fields disabled). Check In: the first check-in awards the full credits immediately; check-out doesn't recalculate. Reports > Check In - Attendance Log > Recalculate Credits respects the setting. Stored as `EventSessions.AwardCreditsOn` (wording is "award", not "reward").
- **Related** ELO-4476 (5.1 Join self check-in awards per this setting), ELO-4355 (copied on duplicate).

## ELO-4404 — Join always shows the Attendance Certificate button when configured
- **Type** Task (RR/UI/UX) · **Release** 4.10 · **Status** Done at capture · PR 3616 · Assignee Nguyen Son Lam · clone ELG-427
- **Acceptance / cases** Event/session with a certificate configured: not checked in → button shown greyed with "Not Checked In"; checked in → works. Also for event owner/admin accounts.
- **Extended by ELO-4413 (5.0)** — more disabled reasons (available after event ends / after session ends / on date / after feedback).

## ELO-4409 — Attendee Portal: Attendance Certificates page
- **Type** Task (RR/RQ, BV Low) · **Release** 4.10 · **Status** Done at capture · PR 3626 · Assignee Nguyen Son Lam · relates ELO-4413, ELO-4425
- **Acceptance / cases** Join > Event > **Attendance Certificates** opens a page listing the event certificate and every session with a certificate, each with Download; sessions not checked into are disabled. Attendee App > Customize "Attendance Certificate" toggles the button in Join too.
- **Extended by ELO-4413 (5.0)** availability rules; ELO-4657 (5.1) links straight to this page.

## ELO-4411 — Virtual Options on a session can be updated
- **Type** Bug (RR) · **Release** 4.10 · **Status** Done · Assignee Manager
- **Story** A nested form in Update Session broke the inline editor for controls after it; the nested form was moved out (nested forms are invalid HTML — avoid them in inline-editor pages).

## ELO-4412 — Ended event: settings locked but still viewable in modals
- **Type** Improvement (RR) · **Release** 4.10 · **Status** Done at capture · PR 3618 · Assignee Jonathon Fischer
- **Acceptance / cases** After End Event Now: Registration Steps > Settings > Permissions text areas (allowed domains, passcodes, blocked domains) disabled; Add Attendees To Another Event — select-event button and main switch disabled, Map Fields opens read-only in a modal; Customize Confirmation Email opens in its drawer (not a full page). Open events: nothing disabled unexpectedly.

## ELO-4414 — Resend confirmation to selected attendees uses each reg type's settings
- **Type** Bug (RR, Critical) · **Release** 4.10 · **Status** Done at capture · PR 3620 · Assignee Brett Changus
- **Acceptance / cases** Registrations - Completed > Send Email > Resend Confirmation Email to attendees of different reg types → each gets the email per their reg type's (or the event's) confirmation settings. Ended event: registration and confirmation email settings disabled with a warning.
- **Related** ELO-4303 (4.11 merged resend code).

## ELO-4420 — Anyone who opens the event in the app counts as an App User
- **Type** Task (RR, Critical) · **Release** 4.10 · **Status** Done at capture · PR 3635 · Assignee Nguyen Son Lam
- **Acceptance / cases** New app user opens the event (e.g. posts a message) → event dashboard "Event App Users" > 0 and the report lists them (a profile-view row is recorded on event access, no duplicates).

## ELO-4424 — Registration custom fields filled in attendance certificates
- **Type** Task (RR/BG/UG, Critical) · **Release** 4.10 · **Status** Done (tested live) · Assignee Nguyen Son Lam
- **Acceptance / cases** Event and session certificate templates with custom registration-field tokens → downloaded certificates (Join) contain the attendee's values.

## ELO-4425 — Organizer views an attendee's certificate from reports (duplicate)
- **Type** Task (UI) · **Release** Backlog · **Status** Closed 29/Aug/26 as duplicate of ELO-4449. Superseded by ELO-4449 (5.2) — built as (…) > Download Event Attendance Certificate and a per-attendee "Download Session Attendance Certificate" link.

## ELO-4427 — Okta package downgraded to 3.2.6
- **Type** Task · **Release** 4.10 · **Status** Done · Assignee Nguyen Son Lam
- **Story** Newer Okta.AspNet packages failed strong-name verification at startup; pinned to 3.2.6. Don't upgrade without testing app start.

## ELO-4429 — Page Design: bold option for event title and description
- **Type** Task (RQ/RR, Critical, BV Low) · **Release** 4.10 · **Status** Done · PR 3672 · Assignee Manager · relates ELO-4236
- **Story** Bold toggles for the event title and description on the event page (later absorbed into the ELO-4236 per-section typography styles).

## ELO-4430 — Conditional fields work on Edit Attendee Information
- **Type** Task (RR/UG/BG, Catastrophic) · **Release** 4.10 · **Status** Done (tested live) · PR 3675 · Assignee Manager
- **Acceptance / cases** Registration-form conditional display works on Edit Attendee Information (`refreshConditionalFields` uses the page's form id).

## ELO-4463 — Soft-deleting a ticket or session removes its TicketsForSessions links
- **Type** Bug (RR) · **Release** 4.10 · **Status** Done at capture · PR 3831 (dev PR 3827) · Assignee Jonathon Fischer
- **Story** A customer deleted registration options linked to sessions; the stale `TicketsForSessions` rows then blocked session check-in for everyone.
- **Acceptance / cases** Soft-deleting a ticket or a session removes its `TicketsForSessions` rows, and the read query also filters `!Ticket.IsDeleted`. After deleting the original tickets: reminders and notifications limited to those options go to all attendees; anyone can check in to the sessions formerly tied to them.

## ELO-4469 — Registrations by Discount groups by code + rate + method
- **Type** Task (RR) · **Release** 4.10 · **Status** Done (tested on Live) · PR 3858 · Assignee Jonathon Fischer
- **Story** The report groups rows by discount code, rate and method, but the attendee sub-list was fetched by code only, so a code edited from $10 fixed to 100 % mixed attendees across rows.
- **Acceptance / cases** One code used with three different rate/method settings → three rows on Reports > Registrations By Discount; the total link lists all attendees with correct amounts; each specific row shows only its own attendees; exports match; send email and print badges from each report/sub-report work. `GetAttendeesForDiscountCode` also filters by rate + method; index includes Discount and Method.
- **Related** ELO-4654 (5.1: this sub-report's CSV First/Last Name order).

## ELO-4475 — Sponsor logos follow the display order
- **Type** Task (RR/BG) · **Release** 4.10 · **Status** Done at capture · PR 3890 · Assignee roman.y
- **Story** Sponsor levels showed on the event page in random order when sponsors shared a DisplayOrder (e.g. after import).
- **Acceptance / cases** Create sponsorship levels and sponsors, import more from a file → event page order matches the display order in settings immediately.

## ELO-4499 — Contact sync sets Mobile Phone on the contact
- **Type** Bug (RR) · **Release** 4.10 · **Status** Done at capture · PRs 3986, 3995 · Assignee Jonathon Fischer
- **Story** With Registration Steps > Settings > Contact Synchronization "Add or update contact list record using information provided during registration", the attendee's mobile phone was not copied to the contact's phone field.
- **Acceptance / cases** New attendee not in the list → new contact with phone set; existing contact → record updated incl. phone. Customer below Professional/Ultimate sees a note on Contact Sync settings that they must upgrade to fully use the feature.
