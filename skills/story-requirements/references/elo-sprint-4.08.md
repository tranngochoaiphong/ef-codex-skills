# ELO Release 4.08 — Story Requirements

Release: 4.08 (no sprint name) · Updated 2026-09-29 · Source: Jira CSV export "2025" of 2026-09-29 (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4180 — Session: separate "Show on event page" / "Show in event app"; agenda "Registration Required"
- **Type** Task (RQ, BV Low) · **Release** 4.08 · **Status** Done at capture · PRs 2816, 3053 · Assignee roman.y / Jonathon Fischer · duplicate ELO-3618
- **Story** One "show in agenda" flag split in two: `EventSessions.IsVisible` renamed **ShowOnEventPage** + new **ShowInEventApp**.
- **Acceptance / cases** Agenda > Session: "☐ Show on event page — Show this session in agenda shown on the event page" and "☐ Show in event app — Show this session in agenda shown in the event app"; each hides the session only from its own surface. Page Design > Sections > Agenda > **Restricted Sessions: ☐ Show 'Registration Required'** (in `EventPageDesignOptionsXml.ShowRegistrationRequired`) → [ Registration Required ] link under restricted sessions on the event page only when ticked. App hides a session only per ShowInEventApp (fixed: it had hidden restricted sessions for users without the ticket).
- **Related** ELO-4289 (4.08 ShowInEventApp kept on duplicate).

## ELO-4184 — Spanish wording fixes
- **Type** Improvement · **Release** 4.08 · **Status** Done at capture · PR 2892 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Spanish event: "Revision de pagos", "Añadir al Calendario", "Manejar registros", "Reenviar correo electrónico de confirmación", "Resumen"; default group "Registration Options" shows **"Opciones de registración"** everywhere (all "Opciones de registro" changed for consistency) and default "Tickets" shows "Opciones" (`UntranslatedStrings.DefaultDisplayNameForTicketsShort`, `strings.EventTicketsShort`). Renamed group / tickets tab names show as typed, never localized; languages without a translation keep the English defaults.

## ELO-4186 — Hotels: custom "Choose Room" button caption
- **Type** Improvement (RQ, BV Low) · **Release** 4.08 · **Status** Done at capture · PRs 2848, 3052 · Assignee roman.y · relates ELO-4100, ELO-4101
- **Acceptance / cases** Page Design > Sections > Hotels has a caption field (with placeholder) for the book-rooms button; hotels with a Reservation Web Address show that caption instead of "Choose Room" on the event page.
- **Note** Page Design was reorganised later (ELO-4236 4.12, ELO-4562 4.13) — find the field under Sections > Hotels there.

## ELO-4187 — New session defaults to 90 % time for full credit
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 2840 · Assignee Brett Changus / roman.y
- **Acceptance / cases** Agenda > Add session → "Percentage of time spent in session to get full credit" = 90 (not 0).
- **Follow-up** ELO-4218 (credits missing in session import/export).

## ELO-4190 — Print Agenda from Page Design preview
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 2869 · Assignee roman.y
- **Acceptance / cases** Print Agenda from the Page Design preview and from View Event Page on an unpublished event works (`PrintEventAgendaConfirmation` in `Customer/DesignController`). With Sections > Agenda "Print custom PDF" chosen, Print Agenda downloads the custom PDF straight away (no detailed/basic choice dialog).
- **Related** ELO-4578 (4.13 displayed PDF agenda is a separate file from the print PDF).

## ELO-4195 — Reminder body accepts orderBalance / orderTotal / payNowLink fields
- **Type** Bug (Critical) · **Release** 4.08 · **Status** Done at capture · PR 2933 · Assignee Jonathon Fischer
- **Acceptance / cases** Reminder > body > Registration Fields dropdown: every field, incl. order balance, order total and Pay Now link, saves without "field not allowed".
- **Related** ELO-4657 (5.1 reminder Links dropdown).

## ELO-4198 — Session import allows sessions with the same title and times
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 2965 · Assignee roman.y
- **Acceptance / cases** Agenda import no longer skips rows with the same title, start and end as another session (same as manual add/edit). `EventDataImportHelper`.

## ELO-4201 — Guide messages/posts text columns nvarchar(255)
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 3018 · Assignee Dmitrii Zaraev
- **Acceptance / cases** `Messages.MessageText` nchar(225) → nvarchar(255), `Posts.PostText` nvarchar(225) → nvarchar(255); post-publish script trims trailing spaces of old messages. Guide app messages and posts work for old and new items.

## ELO-4212 — Registrations - by - Attendee Information shows "Other" answers
- **Type** Bug (RR/RQ/UG, Critical, BV Medium) · **Release** 4.08 · **Status** Done at capture · PR 3115 · Assignee roman.y · relates ELO-4221
- **Rule** "Other" answers are stored as free text, so Other = any non-empty value that is none of the field's defined options (NOT IN query).
- **Acceptance / cases** Multi-select checkbox and radio fields with Other: report shows an **Other** link with the count; click → modal of all Other responses (exportable); click a response → Respondents For Other Response (exportable). `ShowRespondentsForOtherResponse`, `ExportOtherResponsesTextForQuestion`.

## ELO-4220 — Changing the owner keeps both users Active
- **Type** Bug (Critical) · **Release** 4.08 · **Status** Done at capture · PR 3060 · Assignee Brett Changus
- **Acceptance / cases** Customer > Users: make an active user the owner → old and new owner both stay **Active** (roles were being re-added as Invited).

## ELO-4227 — Proposal emails never go to reviewers who haven't accepted
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 3105 · Assignee Jonathon Fischer
- **Acceptance / cases** Invited (not accepted) reviewers are excluded from Proposal Reviewers > Send Email counts and sends, and from submitted/updated notifications. Select Proposal Reviewers note: "Select the proposal reviewers that will be sent this email. Invited reviewers that have not accepted the invitation will not be included." SEND EMAIL enabled only with at least one active reviewer.
- **Extended by** ELO-4226 (4.09).

## ELO-4228 — PayPal API: meaningful decline messages
- **Type** Improvement (RR) · **Release** 4.08 · **Status** Done at capture · PRs 3096, 3109 · Assignee Jonathon Fischer / Brett Changus
- **Story** Code "S" (bank declined) and others were shown as an address mismatch.
- **Acceptance / cases** Failed PayPal capture → order not submitted; order summary shows "Your payment could not be processed. {user-friendly text} ({code} {description})", e.g. bank declined → contact the bank or use another payment method.
- **Related** ELO-4188 (4.07).

## ELO-4231 — Survey exports respect the status filter (incl. deleted)
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 3101 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Survey and Survey Campaign responses: filter "All" (incl. deleted) → export contains the deleted responses too; other filters exported as shown.

## ELO-4232 — Editing a new option in a locked survey field edits the right option
- **Type** Bug · **Release** 4.08 · **Status** Done at capture · PR 3103 · Assignee Jonathon Fischer
- **Acceptance / cases** Paused survey, unlocked radio field with responses: add an option, edit its description → only the new option changes (the first option is no longer overwritten/duplicated). Radio fields in registration and contact forms still update correctly.

## ELO-4233 — Proposal form: date pickers and option export
- **Type** Bug (RR) · **Release** 4.08 · **Status** Done at capture · PR 3112 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Date and Date/Time pickers open on the public Proposal Submission URL (not only in Preview Form); Drop Down List Options > (…) > Export downloads.

## ELO-4235 — Add Event Participant (proposals) / Add Attendees To Another Event validation
- **Type** Bug (RR) · **Release** 4.08 · **Status** Done at capture · PR (Lam) · Assignee Nguyen Son Lam · relates ELO-4072
- **Acceptance / cases** Submission group > General settings > **Add Event Participant** and Registration Steps > Advanced Settings > **Add Attendees To Another Event**: can't be saved on without a target event ([ required ] shown); event lists exclude ended/archived events and use the Event List order. Accept Proposal modal for an ended target → add-participant option disabled with "This event has ended and can no longer be modified."; target ended after the modal opened → "The proposal was accepted successfully, but it could not be added as participant. Reason: This event is over or archived and can no longer be modified." Registrants are not added as participants to an ended target event.
- **Related** ELO-4291 (4.11 speaker + session), ELO-4566 (4.12 truncation).

## ELO-4238 — Modify registration works when the chosen ticket was deleted
- **Type** Improvement (RR/RQ) · **Release** 4.08 · **Status** Done at capture · PR 3119 · Assignee Jonathon Fischer
- **Acceptance / cases** Register with option A, delete A, Registrations - Completed > Modify Registration Options > Modify → options can be changed (no "cannot modify" error).
- **Related** ELO-4183 (5.1 hidden/unavailable originally-selected tickets).

## ELO-4239 — Event review rules for Starter / public domains; blocked IP can't publish
- **Type** Task (RR, Catastrophic) · **Release** 4.08 · **Status** Done at capture · PRs 3125, 3128, 3130 · Assignee Jonathon Fischer · relates ELO-4240, ELO-4252
- **Story** Spammers created hundreds of accounts, each with many events.
- **Rule** Customer flags renamed: AllowPublicDomain → **AutoApproveFreeEvent**, AutoApproveEvent → **AutoApprovePaidEvent**. Needs review when: paid event and not AutoApprovePaidEvent; else public email domain and not AutoApproveFreeEvent; else Starter plan with more than 2 events published in the last 30 days (new `Events.PublishedOn`) and not AutoApproveFreeEvent.
- **Acceptance / cases** Starter customer: first two free events publish, the third goes In Review; the review email goes to the owner **and** the cloud review address. Publishing from a blocked IP (Cloud > Settings > Blocked IPs) is stopped and logged as a Warn entry with customer id and IP. Approval pop-up offers "Auto approve future paid events" / "Auto approve future free events".
- **Related** ELO-4240 (Blacklist button), ELO-4241 (PublishedOn), ELO-4277, ELO-4283, ELO-4285, ELO-4287 (4.08 anti-spam).

## ELO-4240 — Disable Customer dialog can block domain/IP and delete (blacklist)
- **Type** Improvement (Critical) · **Release** 4.08 · **Status** Done at capture · PRs 3289, 3291, 3306 · Assignee Jonathon Fischer · clone LTO-1217
- **Story** Blacklisting a spam customer took five screens. Shipped as an extended **Disable Customer** dialog (Brett's design) rather than a separate Blacklist button: organization, name, email, IP and IP location, "☐ Block domain @abc.com", "☐ Block IP" (editable, e.g. partial 1.2.), "☐ Delete customer and user accounts" (button reads DELETE when ticked).
- **Acceptance / cases** Disable without blocking; disable with blocking; delete from the disable dialog; block from the delete dialog of a disabled customer. Re-enabling offers to unblock: IPs removed from the list; domains stay in the public-domain list with Blocked = false.

## ELO-4241 — Events.PublishedOn
- **Type** Improvement · **Release** 4.08 · **Status** Done (with ELO-4239)
- **Story** `Events.PublishedOn` set whenever IsPublished becomes true; `GetRecentlyPublishedEventsCount` uses it; included in the Events CustomerId index.

## ELO-4242 — Check In - By - Sessions counts sessions with identical times separately
- **Type** Bug (RR/RQ, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3133 · Assignee Jonathon Fischer
- **Acceptance / cases** Three sessions with the same start/end, check-ins to each → all three listed with their own counts and the start time under each name (no grouping by time). UI matches Registrations - By - Restricted Session.

## ELO-4244 — Batch email from Payout / Collect Fees (clone, closed)
- **Type** Improvement · **Release** Backlog · **Status** Closed the same day as clone ELO-4243 was created. Superseded by ELO-4243 (5.2), which built per-row and batch Send Email on Payout and Collect Fees.

## ELO-4246 — Registrations by Session froze the DB
- **Type** Task (RR, Catastrophic) · **Release** 4.08 · **Status** Done · PRs 3144, 3145, 3152, 3573 · Assignee Manager
- **Story** Query optimisation. `DoesEventHavePaidTickets` also checks transactions so an event whose paid tickets were later made free still counts as paid.

## ELO-4252 — Starter plan: at most 5 attendees per registration
- **Type** Task (RR, Catastrophic) · **Release** 4.08 · **Status** Done at capture · PR 3155 · Assignee Jonathon Fischer
- **Story** Spammers added many attendees on the order summary page to send spam confirmation emails (import was already blocked on Starter).
- **Acceptance / cases** Starter customer: with 5 attendees on the order, Add Another Person / Add Guest / Duplicate attendee show an error that only 5 can be registered at once; the order still submits. Non-Starter: no limit.

## ELO-4257 — Registration wizard usable after browser Back
- **Type** Bug (RR/RQ) · **Release** 4.08 · **Status** Done at capture · PR 3172 · Assignee Jonathon Fischer · relates LTO-780
- **Acceptance / cases** On every registration step, Next then browser Back → NEXT is enabled (pageshow re-enables submit buttons).

## ELO-4263 — Starter plan: registration spam check pauses the event
- **Type** Task (RR/SPM) · **Release** 4.08 · **Status** Done at capture · PRs 3196, 3199 · Assignee Jonathon Fischer · cloned to ELO-4277
- **Rule** `EventHelper.IsSpamEvent(customerId, eventId)` — only on the **Starter** plan and unless the customer has "skip spam registration check": among the latest `SpamCheckRegistrationCount` (10) registrations in the last `SpamCheckIntervalInMinutes` (60 min), spam if they all came within `SpamCheckSubIntervalInMinutesForRegistrationFrequency` (5 min) or all from one IP. Checked on the registration entry and submit actions of `AttendeeController`.
- **Acceptance / cases** Non-Starter: 11+ registrations work; pause/resume at will. Starter: 10 quick registrations → next registration finds the event **paused**, emails go to the customer and cloud support, the customer can no longer resume; a cloud user resumes it and the customer is notified; after an hour registration works again.
- **Related** ELO-4252 (5 attendees per order), ELO-4277 (part 2).

## ELO-4264 — Check In Agreements column on the Attendance Log (duplicate)
- **Type** Improvement · **Release** Backlog · **Status** Closed 16/Oct/25 as duplicate of ELO-4381 / ELO-3939 — the "View" link column idea is tracked there. The action-menu "View Signed Check In Agreement" is what exists.

## ELO-4272 — A booth can't be selected twice
- **Type** Bug (RR/RQ, Critical) · **Release** 4.08 · **Status** Done at capture · Assignee Brett Changus
- **Acceptance / cases** Booth registration option (with "Only show names of exhibitors…" on): register for a booth → a new registration shows it as no longer available (`GetAlreadySelectedExhibitionFloorBoothCountForTicket` got the wrong parameter).
- **Related** ELO-4314 (4.09 server-side booth check), ELO-4601 (5.0 batch duplicates).

## ELO-4274 — Proposal reviewers can download submission documents
- **Type** Bug (RR, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3217 · Assignee Jonathon Fischer
- **Acceptance / cases** Reviewer opens the review link, signs in and downloads a submission's document (download action in `ProposalReviewerDashboardController`).

## ELO-4277 — Starter plan anti-spam, part 2 (emails, confirmation, SMS, reminders)
- **Type** Task (RR/SPM) · **Release** 4.08 · **Status** Done at capture · PRs 3249, 3340, 3345, 3346, 3349, 3354 · Assignee Dmitrii Zaraev / Brett Changus
- **Acceptance / cases** Starter plan: **Send Email** to registrants (and proposal submitters/reviewers, resend confirmation) limited to 5 per send with an upgrade hint; **Send SMS not available**; confirmation email **subject and body not editable** (yellow note "To customize … upgrade"), Configure > hotel booking title/description not editable, Word→PDF attachment disabled, **custom cancellation policy disabled**; the email goes out with the **default** subject and body (translated per ELO-4304, 4.11), not a value posted around the UI. Events already published before the change (or when a paid plan lapses on a published event) keep their custom confirmation texts; unpublished events show and send the defaults. Send Test Email works on Starter. Reminders on Starter count toward the daily email limit (`Customers.MaxEmailsPerDay`, `DailyEmailTotals`); a reminder whose recipients exceed what is left is not sent — it goes back to **Draft** and the owner gets an email to contact support; the SEND confirmation shows the daily limit. Upgrading lifts all limits; downgrading or an expired plan restores them (published events keep their existing custom texts working).
- **Related** ELO-4263, ELO-4262, ELO-4302 (4.09), ELO-4532 (4.13 daily totals).

## ELO-4278 — Lower-priced Basic/Professional levels (reverted)
- **Type** Bug · **Release** 4.08 · **Status** Done — the new 200/400-attendee levels were added and then **reverted** (Manager 21/Jul/25); existing plan options unchanged.

## ELO-4280 — Public API registrations carry MobilePhone
- **Type** Improvement (RR, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3252 · Assignee Jonathon Fischer
- **Acceptance / cases** `GET …/registrations/registrationform`, `GET …/registrations`, `GET …/registrations/{id}` include MobilePhone (even when the form doesn't use it — by design); `POST` and `PATCH` set it.
- **Related** ELO-3415 (5.0 validation: MobilePhone max 50).

## ELO-4281 — Exhibitor administrator is always a Leads app user
- **Type** Bug (RR/RQ, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3262 · Assignee Jonathon Fischer
- **Story** Capturing a lead failed with an FK error on `LeadsAppUserForExhibitorId`.
- **Acceptance / cases** Existing admins can capture leads. Setting the administrator email (Update Exhibitor, import from another event, from a proposal with the email mapped, from a file) adds it to the Leads App user list marked "Administrator" (not removable). Changing the administrator adds the new one; the old stays as a normal, removable user.

## ELO-4282 — Correct card last-4 stored for deficit payments
- **Type** Bug (RR, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3261 · Assignee Jonathon Fischer
- **Acceptance / cases** Event balance 0, refund an attendee → deficit email, its PDF and Cloud > Money > Transactions show the same, correct last 4 of the billing card; transaction logs have a start entry before the CC Charge for Refund with the right type.

## ELO-4283 — Sign-up blocked by the email's MX domain too
- **Type** Improvement (RR/SPM, Catastrophic) · **Release** 4.08 · **Status** Done at capture · PR 3309 · Assignee Jonathon Fischer · clone LTO-1214
- **Acceptance / cases** Cloud Admin > customer profile > block next to the email offers "block the MX domain" too; both email domain and MX domain appear in Cloud > Settings > Public Domains as blocked. Signing up with that email fails; still fails when only the MX-domain entry remains (DnsClient MX lookup).

## ELO-4285 — reCAPTCHA Enterprise on sign-up
- **Type** Improvement (RR/SPM, Catastrophic) · **Release** 4.08 · **Status** Done at capture · PRs 3287, 3292, 3315 · Assignee Brett Changus · clone LTO-1215
- **Acceptance / cases** Sign-up verifies a reCAPTCHA Enterprise token (`ReCaptchaEnterpriseService.VerifyToken`); minimum risk score configurable in Cloud > Settings > Site Maintenance. App settings `ReCaptchaV3SiteKey`, `ReCaptchaV3ProjectId` + Google service-account key per environment. Cloud error-log report filters by exactly the selected level (not "and higher").

## ELO-4287 — Sign-up requires a 6-digit email code
- **Type** Improvement (RR) · **Release** 4.08 · **Status** Done at capture · PRs 3302, 3319 · Assignee Jonathon Fischer · clone LTO-1218
- **Acceptance / cases** Getting Started > email + password > Next → code page and an email with a 6-digit code (typing or pasting enables Submit) → account created and user sent to sign in; no activation email. Wrong code → "invalid code"; after 10 wrong codes back to sign-up with "session has expired".

## ELO-4289 — Duplicating keeps "Show in event app"
- **Type** Improvement (RR, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3296 · Assignee Jonathon Fischer
- **Acceptance / cases** Duplicate session, agenda day and event → each copy keeps the source session's Show In Event App.
- **Related** ELO-4180.

## ELO-4295 — Chinese date format on the event page
- **Type** Bug (RR/RQ) · **Release** 4.08 · **Status** Done at capture · PR 3317 · Assignee Jonathon Fischer · relates ELG-414, ELC-157, ELL-79 (apps)
- **Acceptance / cases** Chinese event page shows dates as number + year/month/day character; header dates correct for single day, multiple days in one month and ranges across months.

## ELO-4301 — Resend confirmation counts toward the daily limit; Starter edit doesn't resend
- **Type** Improvement (RR/SPM, Catastrophic) · **Release** 4.08 · **Status** Done at capture · PRs 3335, 3337 · Assignee Jonathon Fischer
- **Acceptance / cases** Resending confirmation emails (single or batch, organizer-triggered) counts toward the customer's daily email limit; once reached, organizer resends stop. Starter plan: the organizer's edit-registration page has no "resend confirmation" checkbox.
- **Superseded in part by ELO-4515 (4.12)** — the resend checkbox rules on Manage Registration > Edit Attendee Information (organizer only, not for Imported/Pending, not on Starter) and "attendee self-edit always resends" come from 4515.

## ELO-4309 — Partial payment on order modification recorded correctly
- **Type** Improvement (RR/BG/IMP, Catastrophic, BV High) · **Release** 4.08 · **Status** Done at capture · PR 3371 · Assignee Jonathon Fischer
- **Acceptance / cases** Paid event with partial payment: register with the minimum, then Manage Registration > modify options and pay partially → card transaction and order payment show the amount actually paid (order not marked fully paid); with redirecting and non-redirecting processors.

## ELO-4312 — Hidden reg type isn't blocked by another type's contact-list permission
- **Type** Improvement (RR, Critical) · **Release** 4.08 · **Status** Done at capture · PR 3389 · Assignee Jonathon Fischer
- **Acceptance / cases** Attendee type limited to a contact list, VIP type hidden (registration link only), contact sync on: event page registration with an email not on the list → blocked; on the list → completes. VIP link with an email not on the list (or on it) → completes; the email check only applies the chosen type's permission.

## ELO-4352 — Pay Now works with Authorize.Net / PayFlowPro
- **Type** Bug (RR, Catastrophic) · **Release** 4.08 · **Status** Done at capture · PR 3443 · Assignee Jonathon Fischer
- **Acceptance / cases** Alternate-payment registration → Pay Now link from the confirmation email with Authorize.Net or PayFlowPro → payment succeeds (card details taken from the posted model). Guest modification payment page shows the right state/province control per country (US states, Canada provinces, text box otherwise).
