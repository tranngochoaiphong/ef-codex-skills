## Payments and payouts

- A refund deficit (event balance too low to cover a refund) exists only when the event uses the Eventleaf processor (`UsingEventleafProcessor`). With the customer's own processor the event balance is irrelevant, so cancellation is never blocked and no deficit acknowledgement is asked. Deficit is computed per order, because one order can have several card transactions (partial payments). *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 3648 ELO-4377 2026-01-09; also PR 3648 thread 16355)*
- A Pay Later order is never sent to the online payment step (PayPal Std / Stripe / card charge), even when the event has a merchant account. The online payment step runs only when the chosen payment method is Credit Card. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3987 ELO-4377 2026-03-18)*
- Only an Approved card transaction counts as a successful payment. Declined, Error and Held for Review are failures, even when the gateway call itself returned OK. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4403 ELO-2729 2026-06-03)*
- A payout is blocked when the customer has Block payouts on, when the payout account's routing number is on Blocked Banks, **and also when either check cannot be completed**. If a check fails, no money is released. *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4821 ELO-4481 2026-09-18)*
- Taxpayer verification must not block existing customers. A customer with taxpayer info and no verification status (NULL) counts as Verified. New customers start as Not Verified. Changing Taxpayer Name, Taxpayer ID Number or Tax Form Recipient Email resets the status to Not Verified. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- Taxpayer verification: **Reject** turns down a pending (In Review) request. **Unverify** withdraws an earlier Verified status when the info turns out to be wrong. Both return the customer to Not Verified. On Reject, "send email to customer" is off by default, because most rejections are expected to be attempts to game the system. *(idea: Sandeep Jolly & Jonathon Fischer & Lam Nguyen; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- A customer's taxpayer verification request notifies `CloudAdminApprovalEmail` (the same pattern as event-in-review), not the subscription address. *(idea: Lam Nguyen & Sandeep Jolly; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)* — differs from the catalogue; see conflicts C3.
- Organizer warnings say that Eventleaf staff do the verification: "You must get your taxpayer information verified before Eventleaf can issue a payout", not "you must verify". *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- When Collect Fees > Clear Balance writes its balancing transaction, the transaction carries the memo "Balance clear via Collect Fees", so a later audit can see why the balance changed. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4062 ELO-4466 2026-04-25)*
- Recording a chargeback (event or customer) ticks "send email to customer" and "send email to support" by default. A customer chargeback can be on any fee payment, not only subscription fees, so its texts say "fee payment". *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4544 ELO-4075 2026-07-13)*
- Chargeback notices show the credit card transaction's `TransactionDate`. They do not show `SalesSummary.SalesDate`, which is the order date and can be earlier than the payment (for example, registered Sep 1 and paid Sep 15). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4797 ELO-4594 2026-09-15)*
- Plan change and auto-renew emails attach the PDF invoice only when the amount charged is greater than 0, the same as LobbyTrack. A zero-charge change gets no invoice. *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Dmitrii Zaraev; PR 3713 ELO-4253 2026-01-26)*
- Attendees can print payment receipts from Manage Registration for both Registered and Cancelled registrations, because a cancelled attendee may still need a receipt for what they paid. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4098 ELO-4519 2026-04-09)*
- Threads admin: Force Update Balances is allowed only while the Money Management Thread is stopped. While the thread runs, the button is disabled with a tooltip. It keeps its confirmation step. *(idea: Brett Changus; fixed by: roman.y; PR 4164 ELO-4508 2026-04-21)*

## Registration and orders

- Max-attendee checks for online registration (page blocking and submit) count Registered + Pending; waitlisted and reserved registrants are not counted. Import checks ignore Pending, so organizers can import on top of site registrations. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer; PR 4636 ELO-4597 2026-08-04)*
- In a batch cancellation, a guest that is cancelled on its own (not together with its host) is still checked against the guest-modification deadline (`LastDayToModifyGuests`). Only guests cancelled with their host skip that per-guest check. *(idea: Jonathon Fischer & Dmitrii Zaraev; fixed by: Dmitrii Zaraev; PR 3648 ELO-4377 2026-01-09)*
- Manage Registration never runs in preview mode. It needs a registrant, and registrants exist only after the event is published. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 3648 ELO-4377 2026-01-09)*
- In the host's guest list on Manage Registration, a cancelled guest still shows its balance (when the event has paid tickets for that type), because it can still owe or be owed money. The guest's Make Payment link is hidden. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3934 ELO-4433 2026-04-13)* — see conflicts C9.
- A ticket with no total available quantity (NULL) is unlimited. In practice the ticket edit page always stores a value from 0 to 100000. *(idea: Phong Tran & Dmitrii Zaraev; fixed by: Dmitrii Zaraev; PR 4768 ELO-4255 2026-09-19)*
- Soft-deleted tickets cannot be opened for editing, and their old links cannot be restored. Saving a ticket edit is never an "undelete". *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer; PR 3827 ELO-4463 2026-02-13)*
- Attendee-facing availability text must suit both free and paid events. When no spots remain, the attendee sees "None Left" (`SoldOut` string), not "Sold out". *(idea: Jonathon Fischer; fixed by: Sandeep Jolly; PR 4262 none 2026-05-04)* — see conflicts C10.

## Check-in

- Write "Check in" / "check out" without a hyphen in every UI title, label and attendee string, for example "Check in status", "Delete Check In Record" and "Enter the check in code provided by the event organizer." *(idea: Jonathon Fischer; fixed by: Lam Nguyen & Phong Tran; PR 4800 ELO-4476 2026-09-17; also PR 4786 ELO-4657 2026-09-16; also PR 3641 ELO-4395 2026-01-09)*
- "Currently checked in" (latest log has no check-out) controls the self check-in link and blocks duplicate check-ins. "Ever checked in" controls feedback and attendance certificate eligibility, so checking out never takes away feedback or a certificate. *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4800 ELO-4476 2026-09-17)*
- After a failed self check in/out, the page reloads only when the result means the state changed: AlreadyCheckedIn, NotCheckedIn, NotAllowed or SessionNotFound. For other failures, show the error and re-enable the button. *(idea: Jonathon Fischer & Lam Nguyen; fixed by: Lam Nguyen; PR 4800 ELO-4476 2026-09-17)*
- Delete Check In Record dialog: the text is "This log entry will be permanently removed. Are you sure that you want to continue?" and the checkbox is "I understand, and would like to delete this log". DELETE stays enabled and the checkbox is enforced by validation, like the other delete dialogs. *(idea: Jonathon Fischer & Dmitrii Zaraev & Lam Nguyen; fixed by: Lam Nguyen; PR 3641 ELO-4395 2026-01-09)* — differs from the catalogue; see conflicts C1.
- The Check-in app is only for customer accounts, so a user with no default customer gets InvalidCredentials. Guide and Lead Retrieval skip the customer app-login policy check when there is no customer, because attendees and exhibitor users have no customer account. *(idea: Phong Tran; fixed by: Jonathon Fischer; PR 4856 ELO-4656 2026-10-03)*

## Sessions and agenda

- Session self check-in/out: attendees who miss the check-out window stay checked in and get no credits when credits are awarded on check-out. Organizers get no warning about this; they can set Award credits on to On Check In instead. *(idea: Phong Tran; fixed by: Lam Nguyen; PR 4851 ELO-4465 2026-10-06)*
- Access to a session through registration options is a ticket requirement. It is separate from the registrant's Registered status (`DoesRegistrantHaveAccessToSession`). *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Lam Nguyen; PR 4851 ELO-4465 2026-10-06)*
- Self check-in window messages use "opens at <time>" for a window that is still ahead and "closed at <time>" for one that has passed. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4851 ELO-4465 2026-10-06)*
- Organizer option labels name the channel and the effect, for example "Send an email to remind the attendee to provide feedback when they check in". *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4815 ELO-4666 2026-09-19)* — the catalogue still has the old label; see conflicts C6.
- A session that is auto-created from a proposal never uses the speaker's short or long description as its own description, because a speaker bio reads out of context on a session. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4400 ELO-4566 2026-05-29)*
- On the speaker Session Documents page, speakers edit or delete only the documents they added. Event staff (anyone who can access the event) can edit or delete every document. *(idea: Brett Changus; fixed by: roman.y; PR 3971 ELO-4299 2026-03-13)*

## Certificates and badges

- Copying a session or an event also copies the attendance certificate template file (a new blob), for both session-level and event-level certificates, so the copy keeps working after the original is deleted. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4842 ELO-4683 2026-09-29)*
- A certificate layout change (for example landscape support) applies to every certificate type: session attendance, event survey and general survey. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4845 ELO-4623 2026-09-30)*
- Certificate PDFs keep the fixed generation margins instead of reading the Word template's own margins. Switching would push content in existing customer templates onto a new page or shrink it. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4845 ELO-4623 2026-09-30)*
- On a locked (ended) event, a registration type's Customize Badge button stays enabled. Badges can still be edited from Registration Steps > Badging after the event, and viewing a badge helps reuse its settings. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4672 ELO-4621 2026-08-11)* — see conflicts C11.

## Event page and attendee site

- An event page can be embedded only from the organizer's allowed host (`EmbedScriptAllowedHost`; subdomains included). An empty allowed host, a missing referrer or any other host is refused. Verified on origin/master. *(idea: Jonathon Fischer & Sandeep Jolly; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- New behaviour for embedding (host checks) goes in the separate `EventContent` action, never in `AttendeeController.EventPage`, which serves almost every attendee. A flaw there must not break normal event pages. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4200 ELO-4402 2026-04-28)*
- Preview mode works on the embedded event page, so organizers can test the embed before publishing. *(idea: Brett Changus; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- The embed script JS is cached publicly for one day. Only the script is cached, not event content, so a removed allowed host keeps access for at most one day. *(idea: Lam Nguyen & Sandeep Jolly; fixed by: Sandeep Jolly; PR 4390 ELO-4533 2026-05-22)*
- Embed instructions shown to organizers describe only what the embed actually does. Do not promise CSS namespacing (`.eventleaf-embed`) or anything else that is not built. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4379 ELO-4533 2026-06-15)*
- An event page menu link shows only when its section is shown. Hotels needs ShowHotels + ShowHotelsOnEventPage. Map needs ShowMap + ShowMapOnEventPage. Attendees needs ShowAttendeesOnEventPage + ShowRegistrationList + more attendees than the minimum threshold. *(idea: Lam Nguyen; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28)*
- Page Design uses words that organizers understand. Never show internal section IDs. Say "Banner" (not Hero), "Border" (not Stroke), "Session time" (not Time Text), and always write units as "(pixels)". *(idea: Jonathon Fischer; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28)*
- An Events Calendar link can filter by several tags at once (multi-select, like the Organization page filter). The tag filter stays when the visitor toggles Show Past Events. *(idea: Lam Nguyen; fixed by: Sandeep Jolly; PR 4393 ELO-4564 2026-06-09)* — the catalogue says a single tag; see conflicts C7.
- Attendee Portal (Join) URLs carry the encrypted `eId`, so any portal URL can reload its event and return to itself after sign-in. Access is still guarded by the verified join session. *(idea: Jonathon Fischer & Phong Tran; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- On Attendee Portal Session Details, anyone without a registration in the event sees the "Registration Required" prompt, whatever their customer role. *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4800 ELO-4476 2026-09-17)*

## Exhibitors and sponsors

- When the floor plan is opened from the Registrations - by - Booth report, it is view-only. There is no Select button and no clicking or highlighting of another booth; the user can only hover to see booth details. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4082 ELO-4391 2026-04-07)*
- Import from Event (speakers, exhibitors, sponsors): the organizer picks exactly one source event from a searchable grid, then sees that event's entities. Duplicates are not grouped, and Import needs at least one selected entity. When nothing new exists, show "No additional uniquely named {Entities} exist for this event." *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4528 ELO-3583 2026-07-17)*
- In import modals (from events or proposals), selections survive searching and paging. They are cleared only when the modal is opened fresh. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4528 ELO-3583 2026-07-17)*
- Imported sponsors get sequential display orders within their sponsorship level, after the existing sponsors, the same as adding sponsors one by one. *(idea: Sandeep Jolly; fixed by: roman.y; PR 3890 none 2026-02-25)*
- The exhibitor profile page (Join) shows the exhibitor menu header with the leads count. *(idea: Brett Changus & roman.y; fixed by: roman.y; PR 3668 ELO-4196 2026-02-11)*

## Proposals and speakers

- Import is not allowed on the Starter plan, for both proposals and registrations, to stop spammers importing contacts and mailing them. Basic or higher may import. Show "upgrade to Basic or higher" and enforce the rule on the server (GET and POST). Verified on origin/master. *(idea: Sandeep Jolly; fixed by: Dmitrii Zaraev; PR 3819 ELO-4292 2026-02-20)* — the catalogue says Starter has a limit of 100; see conflicts C2.
- Proposal import is mainly used to update existing proposals, so the duplicate option defaults to Update Existing Records (skip duplicates = false). *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3819 ELO-4292 2026-02-20)*
- Reviewers see the submitter's first and last name by default (the hide-name options default to off). A partly hidden name is abbreviated with a space between the parts: "J. Smith", "John S.", or "J.S." when both are hidden. This applies in the rating panel and in the proposal PDF. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3922 ELO-3863 2026-04-22)*
- The public speaker sign-up profile form and the authenticated Update Speaker Profile stay separate pages (public create vs inline update with deadline rules), but they share look and field order. *(idea: Jonathon Fischer & Lam Nguyen; fixed by: Lam Nguyen; PR 4463 ELO-4305 2026-06-25)*

## Reminders and emails

- Reminder audience "checked into the session" means attended: anyone who ever checked in (checking out later does not remove them). Check-in log rows with no check-in date, which can come from offline app use, are ignored. *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- If a reminder's selected session is deleted, the edit form keeps the stored audience and never switches silently to Everyone, so a minor edit cannot send to the wrong audience. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- Discontinued reminder options (invited-but-not-registered, Registered after date) show as disabled controls with "*This option has been discontinued and can no longer be changed." plus the alternative. Never use the word "legacy" with customers. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)* — the catalogue still quotes "legacy"; see conflicts C5.
- On the reminder edit screen, the session choice (Check in status) comes before the Registration Options list, because that list can grow long. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- The host's email after Add Guest lists the added guests with subtotals and, on paid events, the Payment History. It has no Payment Summary block comparing orders, because a new guest has no original order. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4260 ELO-4505 2026-05-25)* — differs from the catalogue; see conflicts C4.

## Reports

- The customer-area Transactions report is listed for every cloud user, including Cloud Support. It is not filtered by cloud role in the report list. *(idea: Sandeep Jolly; fixed by: Sandeep Jolly; PR 3786 ELO-4447 2026-02-18)* — see conflicts C8.
- The Posts report lists exactly the posts the Guide app shows. It does not filter by Registered status. Names come from the poster's latest registration by email, or from the user's own name when there is no registration. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4853 ELO-4421 2026-10-05)*
- Dashboard counts that depend on registered users (Posts, Users, Leads) are 0 for unpublished events, because nobody can register before publishing. *(idea: Dmitrii Zaraev; fixed by: Phong Tran; PR 4853 ELO-4421 2026-10-05)*
- The Posts report sits with the engagement reports: under Polls on the dashboard, and after Poll Responses (before Questions Asked) in the report dropdown. Its Posted By column opens the registration details drawer, or shows plain text when there is no registration. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4853 ELO-4421 2026-10-05)*
- When a tile is added to the Reports dashboard, the Engagement, Ratings and Transactions panels stay the same height. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4853 ELO-4421 2026-10-05)*

## Guide app and APIs

- The Guide app gets the full attendee list, because it uses the list for more than the directory. The registration type's "hide from attendee list" setting filters only the Attendee Portal; Guide endpoints return the same data as before. *(idea: Sandeep Jolly & Lam Nguyen; fixed by: Lam Nguyen; PR 4398 ELO-4567 2026-05-27)*
- App login endpoints that issue an app (SSO) credential accept only a real password. They reject a value that looks like an existing credential, so a credential cannot renew itself and skip the second factor forever. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4735 ELO-4650 2026-08-28)*
- The Authorized API is a private API that LobbyTrack uses for ELO–LTO account linking. The "Enable API access" setting (Public API) does not apply to it; it is gated on the Ultimate plan instead (ELO-4661). *(idea: Dmitrii Zaraev & Brett Changus; fixed by: Phong Tran; PR 4762 ELO-3505 2026-09-03)*
- Outside the session self check-in/out time window, old Guide app versions show only a generic error. A proper message needs an app release (ELG-462); the server must not change result codes to force one. *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4851 ELO-4465 2026-10-06)*

## Admin and cloud roles

- Cloud admin registration and check-in list exports (`ExportRegistrationListForCloudAdmin`, `ExportCheckInListForCloudAdmin`) are for Cloud Manager and above. Lower cloud roles see only page 1 of those lists. *(idea: Sandeep Jolly; fixed by: Sandeep Jolly; PR 3786 ELO-4447 2026-02-18)*
- The admin Withdraw feature is no longer used. It stays hidden from the cloud menu rather than being maintained. *(idea: Lam Nguyen & Sandeep Jolly; fixed by: Sandeep Jolly; PR 3786 ELO-4447 2026-02-18)*
- "CloudNonAdmin" means a cloud user without the CloudAdmin role. These users get their own account page to edit their own details, because they cannot open Manage Cloud Users. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4656 ELO-4620 2026-08-06)*
- The red notification dot is only for important alerts (for example a failed payment). Informational notices such as New Updates or release notes use yellow. The release-notes badge shows "(1)": it counts one new-release notification, not the number of entries. Same as LTO. *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Sandeep Jolly & Lam Nguyen; PR 4673 ELO-3913 2026-08-11; also PR 4611 ELO-3913 2026-08-01)*
- 2FA status messages stay neutral: "Two-factor authentication is not currently enabled." They do not say who enables it. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4632 ELO-4504 2026-08-07)*

## Login and SSO

- On login, check the customer's SSO setup before the email-confirmed redirect. Otherwise an unconfirmed user at an SSO-only customer is sent to the activation page and locked out. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4856 ELO-4656 2026-10-03)*
- Password reset still checks whether the user is disabled for users without a customer account (attendees, exhibitors, speakers), not only through the customer-disabled check. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer; PR 4856 ELO-4656 2026-10-03)*
- A user may reset their password as long as password login is allowed on either the web or the apps for their customer. The SSO note shows only when password login is off for both. Same as LTO. *(idea: Phong Tran; fixed by: Jonathon Fischer; PR 4856 ELO-4656 2026-10-03)*
- A user flagged "Not a single sign on user" is also refused SSO sign-in in the mobile apps (AccessDenied, logged), the same as on the web, where they go to password login. *(idea: Dmitrii Zaraev & Lam Nguyen; fixed by: Lam Nguyen; PR 4487 ELO-4561 2026-06-30)*

## Integrations

- HubSpot "update existing contacts" matches on the HubSpot email property. A registrant with no field mapped to HubSpot email is pushed with create, not upsert. Otherwise HubSpot reports success and stores nothing. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4150 ELO-4535 2026-04-18)*
- Integration setup pages link to the eventleaf.com/how-to page for that integration. Link elsewhere only while no Eventleaf how-to page exists (as for Marketo today). *(idea: Lam Nguyen & Sandeep Jolly; fixed by: Sandeep Jolly; PR 4143 ELO-4535 2026-04-17)*

## Wording, localisation and release

- Organizer error messages say what happened and the next step, for example "The session this reminder is linked to no longer exists. Please select a different session and try again." *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- A generic "database error" message is acceptable in the organizer area for rare database failures. Attendee-facing screens need non-technical wording. *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Jonathon Fischer; PR 4721 ELO-4369 2026-08-25)*
- Developers add new strings in English only, to strings.resx. Brett translates them into the other strings.*.resx files after the wording is final, just before publishing. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 3648 ELO-4377 2026-01-09)*
- Release notes are written for an average organizer and say what they can now do (for example "Ability to change booth selection from the booth registration report"). Technical items such as API errors or button sizes are left out. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4741 ELO-4318 2026-09-02)*
- Scaling the live database to P11/P15 during Sql-Live-Deploy is optional. Use it for heavy scripts and choose None for light ones (scaling up takes about 9 minutes, down about 7). *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4766 none 2026-09-04)*
