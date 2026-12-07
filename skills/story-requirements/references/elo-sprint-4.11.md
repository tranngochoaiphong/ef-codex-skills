# ELO Release 4.11 — Story Requirements

Release: 4.11 (no sprint name) · Updated 2026-09-29 · Source: Jira CSV exports of 2026-09-29 ("Jira" and "2025") (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4196 — Exhibitor administrator downloads all their organisation's leads
- **Type** New Feature (RQ, BV Low) · **Release** 4.11 · **Status** Done at capture · PRs 3668, 3888, 3965 · Assignee roman.y / Jonathon Fischer · relates ELO-4149
- **Story** Organizers had to run the leads report and send each exhibitor their list.
- **Acceptance / cases** Join > (exhibitor administrator) Update Exhibitor Profile > **Leads** tab: grid of every lead captured by the exhibitor's app users + export (search, filter and date filter respected by the export). Leads grids (Reports > Leads Captured and the Join Leads tab) get a **Visible Fields: Basic / All** filter; exports include custom fields. Visibility rules: organizer report grid/export show Mobile Phone (when used by the form) and fields hidden from exhibitors; exhibitor views (Join grid/export, Leads app export) never show fields marked "Do not show this field to exhibitors", and show Mobile Phone only when it's used and not hidden from exhibitors; Mobile Phone not used by the form → shown nowhere.
- **Related** ELO-4450 (4.12 Email can be hidden from exhibitors), ELO-4349 (4.09 all leads for an exhibitor in the app).

## ELO-4224 — Cloud users can open any customer's events in the Attendee Portal
- **Type** Bug · **Release** 4.11 · **Status** Done at capture · PRs 3739, 3910 · Assignee Nguyen Son Lam · relates ELG-360, ELO-4223
- **Story** Cloud Supervisor, Manager and Admin preview events in Join like customer users (ELO-4223). Agreed route (Manager): Cloud dashboard → customer → Customer area user menu → [switch] → **Attendee Portal**; no event search inside Join for cloud users.
- **Acceptance / cases** Customer-area user menu for a cloud user shows cloud info and an Account section; switch to Attendee Portal lists all published events of that customer; Join user menu shows cloud user + customer info and [switch] back to the admin portal; back navigation from event details returns to a filled list. In an event: Join virtual session, Polls, Questions and each survey show "Registration Required"; Documents and Attendees work. A cloud user logging in directly at /Join without any registration gets a message with a link to reach the Attendee Portal through the back end. Customer and attendee menus unchanged.

## ELO-4253 — PDF invoice attached to plan upgrade / renewal emails
- **Type** Improvement (SPT/SAL) · **Release** 4.11 · **Status** Done at capture · PR 3713 · Assignee Dmitrii Zaraev · clone LTO-626
- **Acceptance / cases** Upgrade or renew (by customer or cloud user) and auto-renewal → email to the customer contacts and the cloud admin subscription address with a PDF invoice attached.

## ELO-4256 — Add registrant as participant to the same event (dropped)
- **Type** Task · **Release** 4.11 · **Status** Closed 14/Oct/25 as not feasible — every attendee of the event would become a participant; limiting by reg type would allow only one participant type. Mapping the selected booth to the exhibitor later came as ELO-4462 (4.13).

## ELO-4260 — Invalid billing account message on event settings pages
- **Type** Bug · **Release** 4.11 · **Status** Closed without change ("we will see if it is a problem, none reported"). The message shows on the Events list and subscription page only.

## ELO-4290 — Proposal form: "Do not show this field to submitters"
- **Type** Improvement (RQ/AB, Critical, BV Low) · **Release** 4.11 · **Status** Done at capture · PR 3783 · Assignee Dmitrii Zaraev · relates ELO-4091, ELO-4291, ELO-4292
- **Acceptance / cases** Proposal form fields **and headers** get "**Do not show this field to submitters**" (own flag `InvisibleToSubmitter`, label "Hidden from submitters") — hidden when submitting and when revising via the Request Revision link, but shown to the organizer in Submitted Proposals edit, the **All fields** grid filter, export and Print. Proposal form "Do not show this field" renamed **"Do not use this field"** (fields/headers not used anywhere — excluded from grid, export and Print PDF incl. headers). Reordering fields keeps values mapped correctly. Registration form: "Do not show this field to attendees" fields/headers visible and editable in Organizer Mode, labelled "Hidden from attendees" (headers too); an attendee saving the form no longer erases hidden or excluded field values.
- **Related** ELO-4477 (4.11 proposal filters kept).

## ELO-4291 — Accepting a proposal can add a speaker **and a new session**
- **Type** Improvement (IMP/RQ/UG, Critical, BV High) · **Release** 4.11 · **Status** Done at capture · PRs 3590, 3881, 3908 · Assignee Nguyen Son Lam · duplicate ELO-3124
- **Acceptance / cases** Submission group > General Settings > Add Event Participant (Speaker) > "**Create New Session for Speaker**" with field mapping: Title, Short Description, Long Description, Date (date fields only; unmapped → event start date), Start Time and End Time (new **Time** form element, same picker style as the time part of Date/Time; unmapped → defaults). Accepting creates the speaker and the session and links them (SpeakersForSessions). Accept dialog text: "Add a speaker and session to '{eventName}'". End before start → session created with end = start + 1 h and the result (shown ~5 s) says "Speaker has been added. Session has been added with errors, please verify the date and time for the session."
- **Related** ELO-4235 (4.08 validation), ELO-4566 (4.12 truncate long values).

## ELO-4292 — Import for Submitted Proposals
- **Type** Improvement (RQ/AB/UG, BV Low) · **Release** 4.11 · **Status** Done at capture · PRs 3819, 3924, 3960 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Planning > Abstracts & Proposals > group > Submitted Proposals > **Import** (like Registrations - Completed): template (no LastUpdated, Rating, Status columns — those are ignored if present); duplicates matched by **Email** only; "Update Existing Records" (absent custom fields cleared) or "Skip Duplicate Records"; result counts Added / Updated / Skipped (Invalid) / Skipped (Duplicate); limits 100 on Starter, 1000 otherwise; no photo import. Export always includes all configured custom fields (not only the visible filter) and never "Do not use this field" fields; Export disabled when the list is empty. Editing a proposal from the list enforces one proposal per email per project. Closing the import result refreshes the list.

## ELO-4299 — Speakers upload session documents from their profile
- **Type** Improvement (RQ, Critical, BV Low) · **Release** 4.11 · **Status** Done at capture · PRs 3470, 3621, 3695, 3945, 3971, 3978 · Assignee Dmitrii Zaraev / roman.y / Lam
- **Acceptance / cases** Speaker portal > Update Speaker Profile > **Sessions** grid of linked sessions (name, date-time range; sort/paging; "not currently linked to any sessions — contact the event manager" when none). Action menu: **Add Document** ("Add/Update a document that will be available for '{Session}'", same fields as the organizer's session document modal) and **View My Documents** when documents exist — drawer "Session Documents For {Session}" listing documents the speaker added **plus organizer-added ones** (`EventSessionDocuments.AddedBySpeakerId`, null = organizer); edit/delete only the speaker's own (no delete button on organizer documents); drawer stays open and refreshes after edit/delete ("Are you sure that you want to delete '{Document}' from '{Session}'?"); no reordering. Event over/archived or past the speaker's last update date → read-only view (file and document names, downloads) without add/edit/delete.

## ELO-4300 — Cloud users: 2FA toggle + Sign-In Log
- **Type** Bug (ARCH) · **Release** 4.11 · **Status** Done at capture · PRs 3895, 3926 · Assignee Nguyen Son Lam · duplicate ELO-4437
- **Acceptance / cases** Admin > Account Settings > Cloud Users: "**Enable 2FA (Two-Factor Authentication) for Cloud Users**" (persists) → every cloud user gets the email code at web and Threads login; off → no prompt (unless customer-level 2FA applies); customer users unaffected. New **Sign In Log** in the Cloud Log section: types Eventleaf / API / Threads, levels Cloud User / Customer / General (attendees, speakers…) / Failed; every web, Join, Threads and API login attempt (success and failure, with IP) is recorded; Join logins for customer users logged as Customer; unknown email at Join logs "No event is associated with this mail"; Guide API logins classified correctly.
- **Extended by** ELO-4503 (4.13 TOTP, recovery codes, remember device), ELO-4650 (5.0 lockout), ELO-4473 (5.0 logs read from Elastic only). **Follow-ups** ELO-4483, ELO-4484.

## ELO-4303 — One code path for (re)sending registration confirmation emails
- **Type** Task (AR) · **Release** 4.11 · **Status** Done at capture · PRs 3745, 3920, 3968 · Assignee Dmitrii Zaraev · relates ELO-4306
- **Story** `ResendRegistrationConfirmationToRegistrant` and `…ToSelectedRegistrants` merged into one list-based method that loads shared data once; callers always pass the registration type so reg-type overrides of subject/body/options are honoured everywhere.
- **Acceptance / cases** Correct confirmation email for: no reg type; reg type without override; reg type overriding subject/body/options; free event with tickets (no Payment Summary section, incl. after editing options); free event without tickets — across Manage Registration (attendee and organizer, host and guest) Edit Attendee Information / Modify Options / Pay Now / Add Guest (order summary lists the guest's tickets), public registration (single, several, with guests), Registrations > Pay By Credit Card, Pending > Approve (single and selected), Import List > Accept, Join payment, Check-In API (GetEvent edit, MakeCreditCardPayment, RecordPayPalHereTransaction) and Public API Add/Update Registration and ReplaceRegistrationOptions. Several registrations sharing one email each get their own email and are each listed as sent (by design). **Guests always use the event's default confirmation email** (no guest reg-type override — agreed).
- **Follow-up** ELO-4485 (API modification email double send).

## ELO-4304 — Default confirmation email is translated
- **Type** Improvement (Critical) · **Release** 4.11 · **Status** Done at capture · PR 3708 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Default subject "Your Registration Confirmation" and body "Hello {{Registration.FirstName}}, / Thank you for registering for {{Event.LinkToEventPage}}. / Please print this email and bring it with you." come from `strings.resx` (per line) via `RegistrationConfirmationEmailOptionsHelper.GetDefaultRegistrationConfirmationEmail(cultureInfo)` in the **event's language** (Event Info > Event Language; new events default to the account language); untranslated languages fall back to English; all locales translated. Starter: settings show the default (read-only) and a forged POST can't change it; sent, test and resent emails use it, also for reg types. Basic+: custom subject/body editable (event and reg-type "use custom confirmation email").

## ELO-4377 — Manage Registration redesigned as one page (host, guests, edit, modify, pay, cancel)
- **Type** Task (RR/IMP/UI/UX, BV High) · **Release** 4.11 · **Status** Done at capture · PRs 3648, 3709, 3952, 3977, 3987 · Assignee Dmitrii Zaraev (+ Lam, Jonathon) · replaces ELO-4370/4371/4372/4374/4336
- **Story** One Manage Registration page (new controller/views) listing the host and their guests, each with Edit Attendee Information, Modify Registration Options, Pay Now, Balance (link → transaction history modal) and Cancel Registration; an **Attendee Portal** section linking to /Join. Old tabs (Agenda, Exhibitors, Speakers) dropped — the Attendee Portal covers them.
- **Entry points** MANAGE REGISTRATION and MANAGE GUESTS email buttons, Registrations - Completed action **Manage Registration** (single item replacing Edit Reg / Modify Options), event page header/centre buttons, calendar/contact share view, attendee-area header/footer. Old URLs (`/Attendee/Attendee/RegistrationInformation?…`) **redirect** to the new page. Token links `{{Registration.EditAttendeeInformationLink}}` / `{{Registration.ModifyRegistrationOptionsLink}}` still resolve (backward compatibility); new content should use the Manage Registration link. A guest's own email link opens the same page for that guest only.
- **Modes** From the customer area: **Organizer Mode** header and none of the attendee-area limits; `isOrganizerMode=True` in a URL without an organizer login does nothing. Edit Attendee Information in Organizer Mode keeps the registration-type change box ("I understand and still want to change the registration type").
- **Add Guest** Full pages (modal flow replaced): guest name header, order summary with fee breakdown, amount due; **pay later / alternate payment and partial payment supported** like a normal registration (Manager 13/Mar). Cardholder defaults to the host's name when opened from the host's link, the guest's when from the guest's link.
- **Cancel** Host with guests: "Cancel only this registration" / "Cancel all guests as well" (guests cancelled first, each refunded where applicable, failures listed by name/email at the end); refund method selector (Issue Refund / Mark as Refunded — organizer mode) with Net Refund / Total Net Refund details; free registrations show no refund UI. Organizer Mode with an event balance short and "cover refunds" off → **Acknowledge Deficit Charge** step (attendee mode never gets it and is blocked instead); a cancelled host can still open the page (shows Cancelled, no changes). Result dialog matches the Registrations - Completed one. Registrations - Completed > Cancel Registration left as is.
- **Superseded in part by ELO-4433 (4.12)** — the guest list also shows **Cancelled** guests (and Pending with an orange line), with the pending/cancelled edit rules; ignore "only registered or pending guests are listed". **Extended by** ELO-4505 (4.13 host email on Add Guest), ELO-4515 (4.12 resend-confirmation checkbox), ELO-4538 (4.13 discount on Add Guest), ELO-4539 (4.13 Pay Now result page), ELO-4545 (4.12 friendly Add Guest errors).
- **Known / deferred** Guests don't support: reg-type change warning, Add Attendees To Another Event outside the main flow, Book Hotel button on confirmation, event password permission, screening and spot-reservation timer outside the main flow (collected in a later ticket). One deficit charge per batch cancel → ELO-4435; remove old code → ELO-4436; Modify Options styling → ELO-4501; guest ordering by status → ELO-4549.

## ELO-4395 — Delete a check-in record
- **Type** Task (RQ) · **Release** 4.11 · **Status** Done at capture · PR 3641 · Assignee Nguyen Son Lam
- **Acceptance / cases** Reports > Check In - Attendance Log > (…) > **Delete Record** → "Delete Check-In Record — This action will permanently remove the record. Are you sure you want to continue? ☐ Yes, delete this record [Delete]" (Delete enabled by the checkbox) → success message.

## ELO-4403 — Virtual session join window: Anytime or a custom window
- **Type** Task (RQ, BV Low) · **Release** 4.11 · **Status** Done at capture · PRs 3640, 3970, 4021 · Assignee roman.y · relates ELO-4465, ELG-435 (app)
- **Acceptance / cases** Session > Enable Virtual Session > "**When can Attendees Join?**": **Anytime** (join button always available — e.g. recordings) or **Set a Time Window** (default) with minutes before start (default 5, was hard-coded) and minutes after start (optional). Inside the window → can join; before → "Session Not Started — Please join after {time}" (today) or "Please join on {date} at {time}" (future date); after → cannot join. Correct message when online attendance is unchecked. Columns `VirtualAccessOption`, `VirtualAccessBeforeStartMinutes`, `VirtualAccessAfterStartMinutes` (copied on duplicate — ELO-4355).

## ELO-4431 — Check-In API returns session tags
- **Type** Task (UG, Critical) · **Release** 4.11 · **Status** Done at capture · PR 3705 · Assignee Nguyen Son Lam · blocks ELC-121
- **Acceptance / cases** `api/checkin/v1/GetSessionList` and `GetMyEventList` return `Tags` per session (TagId, TagName, TagColor, TextColor). Query loads the event's tags first and filters per session (Manager's "option B" — predictable plans on events with 500+ sessions / 100+ tags).

## ELO-4432 — Discounts list paging no longer breaks the page
- **Type** Bug (RR) · **Release** 4.11 · **Status** Done at capture · PR 3694 · Assignee roman.y
- **Story** Paging the Discounts list (Registration Steps > Reg Options > Discounts) threw "WebGridMethods is not a constructor" and then broke Export and the Update Discount drawer. Cause: pages declaring a local `var WebGridMethods` shadowed the global constructor from `webgrid.js`, so the second AJAX page load failed.
- **Acceptance / cases** 20+ discount codes → paging at 20/page works; add, update, duplicate, import, export and closing the UpdateDiscount drawer throw no JS error. Manager widened scope: every web grid with broken paging (incl. cloud reports) and every other `var WebGridMethods` usage fixed in 4.11.
- **Code** `Scripts/webgrid.js`, `Discounts.cshtml` and other views declaring `var WebGridMethods`.

## ELO-4434 — Auto-deploy Pre and Post DB queries in the pipeline
- **Type** Task · **Release** 4.11 · **Status** Done at capture · PR 3698 · Assignee roman.y · cloned to ELO-4608
- **Story** The release pipeline runs the `Deploy Queries Library\<version>\Pre|Post` scripts automatically (ported from Lobbytrack). Test: Pipelines > deploy.
- **Code** `pipelines/*.yml`, `Jolly.Eventleaf.Database.Sql/Deploy Queries Library`.

## ELO-4437 — 2FA for cloud users
- **Type** Task (UG/IMP/SOC2, Critical, BV High) · **Release** 4.11 · **Status** Done — implemented under ELO-4300 · PR 4554 (lockout fix ported from LTO, Jul 2026) · Assignee Nguyen Son Lam · duplicate of ELO-4300, clone LTO-1269
- **Story** Customer users already had email-code 2FA; cloud users get the same, with an enable/disable 2FA setting on the cloud user settings page; when on, every cloud user must enter the emailed verification code.
- **Related** ELO-4447 (cloud roles — accountant access waited on this), ELO-4503 (TOTP for cloud users, 4.13), ELO-4542, ELO-4650 (5.0 app API 2FA + lockout).

## ELO-4440 — Card Declined email goes to every customer administrator
- **Type** Task (SAL/SPT/CR) · **Release** 4.11 · **Status** Done at capture · PRs 3848, 3853, 3902 · Assignee Dmitrii Zaraev
- **Story** Card Declined email (Cloud > Money > Collect Fees > Event/Customer Fees > [Card Declined], and on failed Collect) went only to the customer owner.
- **Acceptance / cases** Email "Your credit card was declined" goes to Technical support, the Customer Owner and every customer Admin who accepted the invitation, confirmed email and is enabled (not: unaccepted invite, unconfirmed email, disabled user). Greeting "Hello, <that user's name>". Mass Collect sends the email on failure too (it did not before). Customer with empty organization name shows "New User" (constant `EmptyOrganizationNameAsNewUser`) instead of "null" in Collect Customer Fees result modal and the Event Fees grid.
- **Known / accepted** User with no first/last name gets "Hello ," — by design (Manager: same as any CRM).
- **Follow-ups** ELO-4513 (sorting/page reset after SEND EMAIL). Reused by ELO-4594 (5.1 chargeback-claim email uses the same owner + admins recipient list).

## ELO-4447 — Cloud Accountant role + reorganised cloud user access
- **Type** Task (UG/IMP/SOC2, Critical, BV High) · **Release** 4.11 · **Status** Done at capture · PRs 3786, 3882, 3904, 3905, 4003, 4013, 4016, 4037, 4149 · Assignee Nguyen Son Lam · clone of LTO-1322
- **Story** New **Cloud Accountant** role and a cleaned-up access matrix for cloud roles. Buttons may be visible but return "Access Denied" when the role is too low; some GET pages are viewable while POSTs are blocked.
- **Access matrix (as shipped after testing)**
  - **Support** — view any event; resend registration confirmation; create / enable / disable customers (added 21/Mar on support-staff request); no other changes (POSTs blocked; cannot edit registrants via Manage Registration); cannot approve invitations/events or "confirm" customer-invited users (Access Denied); lists show one page only and must be searched (`&page=N` workaround blocked); cannot export.
  - **Supervisor** — Support + approve/deny events and invitations, process upgrades, record chargebacks, disable customers; can edit, add, export and archive within an event; cannot delete an event with registrations.
  - **Accountant** — based on **Support** (not Supervisor): sees only the MONEY section (incl. Chargebacks and Payout Accounts) + Settings; LOG hidden; can view and export lists; cannot edit transactions or Adjust Transaction. After login it lands on Money > Balance History. Hidden on UI only — controller actions outside Money are not role-blocked (Manager approved). Action column hides actions it cannot run.
  - **Manager** — Supervisor + everything in Cloud except MONEY financial data: can view lists, send email, export non-money lists; **Transactions report hidden**; no Adjust Transaction.
  - **Administrator** — full access, including Adjust Transaction.
  - All roles: Settings (own name/phone/password). Top-right menu shows first+last name for every cloud role except Cloud Administrator. Admin > Customers > Users no longer lists cloud users — cloud users are managed only in Settings > Cloud Users. Threads admin: Cloud Admin and Cloud Manager only. Log section hidden for Cloud Sales.
- **Acceptance / cases** Create a Cloud Accountant in Settings > Cloud Users → login redirects to Money > Balance History; walk each role through the matrix above.
- **Refined by** ELO-4609 (4.14) — Cloud Manager has no Export on Cloud > Subscriptions (Admin and Accountant keep it); ELO-4619 (4.14) — taxpayer Verify/Unverify for Supervisor, Manager, Accountant and Admin; ELO-4620 (4.14) — non-admin cloud users can save Settings > Account.
- **Related** ELO-4437 (2FA had to ship before accountant access was handed out), ELO-4594 (5.1: Cloud Accountant can use Notify Of Claim Filed).

## ELO-4452 — Badge print conditions can use hidden fields
- **Type** Task (BG/RQ, BV Low) · **Release** 4.11 · **Status** Done at capture · PR 3859 · Assignee Nguyen Son Lam
- **Story** Fields with "Do not show this field to attendees" were missing from the badge **print condition** Field dropdown; organizers use them to decide what prints.
- **Acceptance / cases** Hidden custom fields appear in the print-condition Field dropdown (all three condition rows) and conditions on them save and work. Hidden fields still do **not** appear in Insert Attendee Field for badge text elements.

## ELO-4459 — Clicking a report row div opens a populated drawer
- **Type** Improvement · **Release** 4.11 · **Status** Done at capture · PR 3806 · Assignee Jonathon Fischer
- **Story** In nested reports (e.g. Reports > Check In By Registration Type > Registration Type) clicking the row div opened a blank drawer ("Identifier 'isLoadingDrawer' has already been declared" in `clickableDivs.js`); only the link worked.
- **Acceptance / cases** Clicking the row div opens the drawer with data (hard reload first).
- **Code** `Scripts/clickableDivs.js`.

## ELO-4460 — Logging to Elastic (SQL/Elastic source picker)
- **Type** Task · **Release** 4.11 · **Status** Done at capture · PR 3844 · Assignee Nguyen Son Lam · clone LTO-1313
- **Story** Logs moved to Elastic Cloud; the Log pages (web and Threads admin) got a Source dropdown (SQL / Elastic) for a transition period; Kibana for admins only. Elastic search additionally supports Subject/Purpose (email) and Message (SMS) that SQL could not.
- **Superseded by ELO-4473 (5.0)** — SQL logging and the source dropdown were removed; Elastic only. Only the Elastic search behaviour above still applies.

## ELO-4477 — Proposal actions keep the list filter
- **Type** Bug · **Release** 4.11 · **Status** Done at capture · PR 3892 · Assignee Jonathon Fischer
- **Story** Planning > Abstracts & Proposals > Submission Group > Proposals: Accept, Reject and Request Revision redirected to a fixed URL and lost the filter.
- **Acceptance / cases** With filter "In Review", each of the three actions reloads with the filter kept and the proposal gone from the list; other actions unchanged.

## ELO-4478 — All Registrations report timeout (no change)
- **Type** Bug · **Release** 4.11 · **Status** Closed without code — intermittent Azure issue (Manager 05/Mar/26).

## ELO-4485 — API registration-options change emails registrant and manager correctly
- **Type** Bug · **Release** 4.11 · **Status** Done at capture · PRs 3928, 3969 · Assignee Dmitrii Zaraev
- **Story** `EmailSender.SendEmailForApiRegistrationModificationConfirmation` had a wrong null check: the registrant got two emails when no registration manager was set.
- **Acceptance / cases** Public API `PUT /api/v1/events/{eventId}/registrations/{registrationId}/options`: no manager → only the registrant gets one "registration updated" email; with a manager → two emails (registrant + manager), and the manager gets the **registration-updated** email, not a copy of the confirmation.

## ELO-4488 — Deleted contact list on a reg-type permission no longer blocks registration (data fix)
- **Type** Task (BG) · **Release** 4.11 · **Status** Done — DB data fix, no code (Manager)
- **Story** A registration type limited to a contact list that was later deleted (~1600 ended events on Live) broke registration. Agreed: a missing/invalid list must not block registration (behaves as anyone can register); fixed by restoring data integrity in the DB.
- **Acceptance / cases** Reg type "only in contact list" → delete the list → registering with that type still works.

## ELO-4491 — Contact swap via badge confirmation code (not built)
- **Type** Task (Catastrophic, BV High) · **Release** none · **Status** Closed 17/Mar/26 without implementation
- **Story** Proposed: contact exchange by scanning the badge QR (confirmation code) via `AddRegistrantAsContact`, invitation email for non-users, Contacts + My Profile in the Attendee Portal, `CapturedContacts.CapturedAtEventId` with This Event / All Events filter. Agreed direction if ever built: confirmation code only; Contacts only inside an event and only for registered attendees; moving the badge QR to EventId+code would need Check-In, Leads and Guide app releases.
- **Outcome** The complaints came from wording; handled by ELG-440 (wording), ELO-4502 and ELG-439 (convenience changes). Nothing from this ticket shipped — treat as a fresh scope if it comes back.

## ELO-4492 — More reserved field captions
- **Type** Bug · **Release** 4.11 · **Status** Done at capture · PR 3967 · Assignee Jonathon Fischer · clone LTO-1307
- **Story** A custom field "Registration Status" clashed with a fixed report column and broke the detailed Registration Option export. Every fixed column of reports that show custom fields is now reserved (`VisitorFormHelper.IsCaptionReserved`).
- **Acceptance / cases** Attendee-form field add/update rejects: Balance, Booth, Booth Type, Captured By, Captured On, Check In Date, Check Out Date, Credits, Discount Amount, Discount Code, Email, Exhibition Floor, Exhibitor, Exhibitor Name, Host Registrant Name, Last Check In Date, Mobile Phone, Notes, Option Group, Order Fee, Order Subtotal, Order Total, OrderDate, Price, Quantity, Rating, Registration Date, Registration Manager, Registration Manager Email, Registration Status, Registration Type, Response Date, Session, Tax, Total Sales. Other captions still allowed.

## ELO-4506 — Confirmation PDF barcode/logo GDI+ errors
- **Type** Bug (RR, Critical) · **Release** 4.11 · **Status** Done at capture · PR 4006 · Assignee Jonathon Fischer
- **Story** "A generic error occurred in GDI+" (barcode) and a null reference (logo) in `MigraDocETicketHelper` when building the auto-generated confirmation PDF.
- **Acceptance / cases** Page Design > Header > Menu bar logo on; Confirmation Email > include Registration Summary + "Attach auto-generated confirmation PDF" → new registration and resend both attach a PDF with the logo and QR code.
- **Noted, not fixed** Barcode missing from the "Your registration is being reviewed" (screening) email; [ Preview ] link styling differs.

## ELO-4507 — Push notifications failed (assembly version mismatch)
- **Type** Bug (RR, Critical) · **Release** 4.11 · **Status** Done at capture · PR 4005 · Assignee Brett Changus
- **Story** `Microsoft.Extensions.Options` version mismatch stopped Azure Notification Hub pushes. All `Microsoft.Extensions.*` packages aligned to one version.
- **Acceptance / cases** Engagement > Notifications > send a push → sent, no error in the log (Threads + web running).

## ELO-4508 — Threads admin UI after Bootstrap 5
- **Type** Bug (RR) · **Release** 4.11 · **Status** Done at capture · PRs 4011, 4131, 4164 · Assignee roman.y
- **Story** Threads site layout broke with the BS5 / bundle change; latest CSS copied from the web project.
- **Acceptance / cases** Every Threads page renders and saves; Force Update Balances gives feedback; Settings has no stray "Saving" text and proper save/cancel buttons; thread status indicator slides correctly.

## ELO-4512 — Modify registration saves hidden dropdown fields
- **Type** Bug · **Release** 4.11 · **Status** Done at capture · PR 4026
- **Story** When modifying an existing attendee, dropdown fields marked "Do not show this field to attendees" were not saved.
- **Acceptance / cases** Such dropdown values save and appear under Registrations. Re-verified in ELO-4433's regression list.

## ELO-4517 — Pay Later invoice attached when the order still has a balance
- **Type** Bug (RR) · **Release** 4.11 · **Status** Done at capture · PR 4041 · Assignee Jonathon Fischer
- **Story** The invoice attachment checked payment method = PayLater, so a paid registration later modified with "pay later" got no invoice. Now decided by the order's net balance (same as the Pay Now button).
- **Acceptance / cases** Alternate Payment Method with attach invoice on; Download Sample's "Remit Payment" line uses `{{Order.OrderBalance}}` (not OrderTotal). Paid in full → no invoice (on confirmation and resend). Pay later → invoice. Paid then modified to owe more with pay later → invoice on the modification email and on resend.

## ELO-4518 — Customer subscription upgrade/renew logs SubscriptionFee; fee refunds log reversal
- **Type** Bug (RR, Catastrophic) · **Release** 4.11 · **Status** Done at capture · PRs 4057, 4058, 4063 · Assignee Jonathon Fischer
- **Story** Customer-side upgrade/renew added only the FeePayment transaction, leaving the balance wrong; Fee Payments refunds were logged as plain Refund without reversal.
- **Acceptance / cases** Cloud admin or customer upgrade/renew → Balance History shows both Subscription Fee and Fee Payment. Free subscription renewed by customer → works, no transactions. Profile > Billing > Fee Payments action **Refund** (renamed from "Waive Fee & Refund"): full refund logs **Subscription Fee Refund + Subscription Fee Reversal**; refunding again → "fully refunded" message; partial refund logs both and reduces the max refundable amount. "Mark as Refunded" logs the same transaction types.

## ELO-4531 — Tags > session opens the Update Session modal
- **Type** Bug (RR, Critical) · **Release** 4.11 · **Status** Done at capture · PRs 4102, 4107 · Assignee roman.y
- **Acceptance / cases** Event > Agenda > Sessions > click a tag > click a session name in the modal → the Update Session modal opens correctly (no broken screen).

## ELO-4535 — HubSpot: update existing contacts option
- **Type** Bug (RR/RQ, BV High) · **Release** 4.11 · **Status** Done at capture · PRs 4148, 4152, 4154, 4156 · Assignee Jonathon Fischer
- **Story** HubSpot Create Contact is add-only, so returning registrants never updated their contact. Event > Integrations > HubSpot > Field Mappings > **Duplicate Records**: do nothing with duplicates, or update them (search by email → update, else create; the search is skipped when "do nothing" is chosen).
- **Acceptance / cases** Do-nothing option: test push and registrations add new contacts; an existing contact (same email) is not updated. Update option: new contacts added; existing contact updated — by test push and by registration.
- **Related** ELO-4572 (4.13 OAuth endpoint move).

## ELO-4536 — Modifying a registration re-uses its own limited discount code
- **Type** Bug (RR/RQ/BG, Critical) · **Release** 4.11 · **Status** Done at capture · PRs 4165, 4178 · Assignee Dmitrii Zaraev
- **Story** With a discount code limited to N uses and N registrations using it, those registrants could not modify their registration ("discount code is no longer available"). Their own usage is released on modify, like ticket quantities.
- **Acceptance / cases** Code limited to 3, three registrants used it; Manage Registration > Modify Registration Options → the original code is auto-applied and accepted in the new total; order submits. A new registrant cannot use the code (limit reached); after a cancellation it can. Refund amount recalculates on Order Summary when a discount is applied/removed.
- **Related** ELO-4183 (5.1: same principle for tickets that became unavailable).
