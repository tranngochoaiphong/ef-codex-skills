# ELO Release 4.13 — Story Requirements

Release: 4.13 (sprint "ELO 4.13") · Updated 2026-09-29 · Source: Jira CSV exports of 2026-09-29 ("Jira" and "2025") (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4305 — Speakers can sign themselves up
- **Type** Task (IMP/RQ, BV High) · **Release** 4.13 · **Status** Done at capture · PRs 4463, 4560 · Assignee Nguyen Son Lam
- **Acceptance / cases** Event > Speakers > Self-Service: "**Allow speakers to sign up themselves**" shows Sign Up URL (`/e/{eventHandle}/speaker-signup`) + auto-generated Sign Up Code with Regenerate and copy buttons, "**Require acceptance**" and a **Last Date To Submit Profile**; saved. Works before the event is published (event name shown as plain text) until the last submit date; otherwise "Sign Up Not Available". Sign-up page: email + code → wrong code "Invalid sign up code."; email already a speaker admin for the event → "Already Signed Up" (access via Attendee Portal; no multiple sign-ups); else profile form (required fields, website, profile email and YouTube URL validated; code not recoverable via browser Back). Submit → speaker added with the email as administrator; admin notification email. Require acceptance off → Accepted and visible; the invite to manage the profile is sent at once. On → **Pending**, hidden; invite sent only when **accepted**. Accept / Delete from the speaker list each ask for confirmation; deleting a pending speaker offers to email them; rejection mail only for Pending. Status filter All / Accepted / Pending. Duplicate event copies settings with a new code. Self-service and Accept/Delete hidden once the event is over/archived. Account setup after the invite only asks for the password (names come from the profile).
- **Deferred to a later ticket (Manager 16/Jul, "4.17")** filter icon instead of dropdown, bigger modal, sign-up notification recipients, Pending badge + Accept/Delete in the details header, option to send the invitation on accept. ELO-4581 (facebook/linkedin validation).

## ELO-4323 — Join: profile links only when relevant; pick one of several profiles
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4081 · Assignee Nguyen Son Lam · relates ELO-4251, ELO-4223
- **Acceptance / cases** Join event details: no speaker/sponsor/exhibitor profile link when the user has no such profile (same for event admin/owner). A customer owner/event manager who isn't a profile admin sees the link but gets a restriction modal. One profile → link opens it directly. Two or more profiles with the same administrator email → **Select Profile** full page (breadcrumbs, name + profile email, back link) → opens the chosen profile. For speakers, exhibitors and sponsors.

## ELO-4416 — Confirmation email Registration Summary: more toggles; Manage Registration Link token
- **Type** Task (RQ/UI/UX, Critical, BV Low) · **Release** 4.13 · **Status** Done at capture · PR 4443 · Assignee Dmitrii Zaraev · follows ELO-4262
- **Acceptance / cases** Registration Steps > Settings > Confirmation Email > Customize Email (and reg-type overrides) gain "☐ Include basic event info", "☐ Include QR Code" (off hides the QR **and** the "Code: …" text), "☐ Include attendee name and email" — all **on by default**, saved with the other options. Every combination renders without extra/missing separators (incl. with "Highlight summary", above/below position, colour). Registration Fields gain **Manage Registration Link** (a text link, not a button) for the confirmation message; correct URL in test and real emails.
- **Supersedes in part ELO-4206 (4.09)** for the confirmation email: the separate Edit Attendee Information / Modify Registration Options links are replaced by the Manage Registration Link (old tokens still resolve — ELO-4377).

## ELO-4423 — Microsoft.Data.SqlClient + Managed Identity
- **Type** Improvement (IMP, BV High) · **Release** 4.13 · **Status** Done at capture · PR 4524 · Assignee Nguyen Son Lam · clone LTO-1263
- **Story** Moved from System.Data.SqlClient to Microsoft.Data.SqlClient; Azure SQL can use Managed Identity (`CreateManagedIdentityDatabaseUsers.sql` is Azure-only — fails on LocalDB by design).
- **Acceptance / cases** Create customer/event, CSV imports, Threads processing, API calls all work locally and on Test. Accepting ~400 imported registrations at once can hit the request timeout (300 fine) — known.

## ELO-4462 — Booth selection: add exhibitor to the event exhibitor list
- **Type** Task (RQ/AUTO, BV High) · **Release** 4.13 · **Status** Done at capture · PR 4417 · Assignee Dmitrii Zaraev
- **Story** Registration option Booth Selection gets a third nested checkbox under "Show exhibitor names on booth selection map" > "Require providing exhibitor name during booth selection": **"Add exhibitor to the event exhibitor list"**, with the hint "If an exhibitor with the same name exists, update the booth number and admin email; otherwise, add a new exhibitor with the selected booth."
- **Acceptance / cases** Checkbox saves/loads and is enabled only when the two above are checked. Only tickets with all three checked push to Exhibitors: exhibitor name = what the attendee typed at booth selection; admin email = the attendee's email; booth = the selected floor booth, matched to the event booth list by `ExhibitionFloorBooths.Name == Booths.Number` (added if missing). Registration flow wins over existing data: the booth is taken from any other exhibitor holding it; last registrant wins within a batch; same exhibitor name → booth + admin email updated. Works for several registrants at once, guests, free and paid, mixed booth/item tickets. Case table (R=registrant, E=exhibitor name, B=booth): R1 E1/B1 + R1 E1/B2 → E1→B2; R1 E1/B1 + R1 E2/B1 → E1 no booth, E2→B1; existing E1(email1)→B1 + R1 E1(email2)/B2 → E1(email2)→B2; R1 E1(email1)/B1 + R2 E1(email2)/B2 → E1(email2)→B2.
- **Known / accepted** Not fully transactional: a booth can be committed even if the exhibitor insert later fails.
- **Related** ELO-4369 / ELO-4579 / ELO-4601 (5.0 booth report, exhibitor name, overbooking).
- **Extends** ELO-4205 (4.09 exhibitor panel on the booth map); realises the booth→exhibitor idea dropped from ELO-4256 (4.11).

## ELO-4464 — Games & Prizes: Clear / Recalculate Scores
- **Type** Task (RQ, BV Medium) · **Release** 4.13 · **Status** Done at capture · PR 4476 · Assignee Jonathon Fischer · relates ELO-3809, ELO-4465
- **Story** Engagement > Gamification intro now reads that points are awarded only while Games & Prizes is on, activity is always tracked, and scores can be recalculated any time.
- **Acceptance / cases** Engagement > Gamification > Points and Reports > Game Scores have **Clear Scores** (all → 0) and **Recalculate Scores** (recompute from tracked activity with the current point values — e.g. change "rating a session" 4→6 and recalculate → total rises accordingly). Game Scores action menu clears / recalculates one registrant. Turning Games & Prizes **off** shows a pop-up "Keep Scores / Clear All Scores"; keep leaves scores, clear zeroes them. **No pop-up when turning on** (agreed — formula cannot change while off); recalc is done with the links.

## ELO-4466 — Collect Fees: (…) > Clear Balance per event / customer
- **Type** Task (AUTO/SAL/SPT, Critical) · **Release** 4.13 · **Status** Done at capture · PRs 4062, 4533 · Assignee Dmitrii Zaraev · relates ELO-4470, ELO-4486, ELO-3770
- **Story** Cloud admins cleared balances of unresponsive or ACH-paying customers one event at a time via Balance History > Adjust Balance. Cloud > Money > Collect Fees > Event Fees and Customer Fees now have an Action column (…) with a single **Clear Balance** item.
- **Acceptance / cases** Modal shows event / customer organization name, Current Balance and "Balance after clearance" (always $0), plus "[ ] Also clear balance for remaining (n) events/customers (total: $x)". On Event Fees "remaining" means **other events of the same customer** only (Manager: MUST). Remaining count/total ignores the page filter, search and paging; total shows "(different currencies)" when currencies differ. Selected item with zero/positive balance but others clearable → info "does not need clearance, you may opt in to clear remaining", button disabled until the checkbox is ticked. Negative balance, nothing else to clear → confirmation + balances only. Nothing to clear at all → info only. CLEAR BALANCE can be clicked once; page reloads. Each cleared item gets an **OtherDeposit** transaction equal to the balance before clearing (no new transaction type — Manager).
- **Known / accepted** Only negative balances appear (if Eventleaf owes money it shows in Payout). No partial amount — use Balance History > Adjust Balance. Clearing does not add a Fees Collection History row (that history tracks real processor payments). Fees Due column vs manual adjustments handled in ELO-4587.

## ELO-4480 — Eventleaf processor needs Basic plan or a verified payout account
- **Type** Task (RR/SAL/SPT) · **Release** 4.13 · **Status** Done at capture · PRs 4093, 4139, 4423, 4508 · Assignee Nguyen Son Lam · relates ELO-4580
- **Story** Like the USD-only rule, the Eventleaf processor is restricted by plan (`SubscriptionHelper.IsEventleafProcessorAvailable`).
- **Final rule (Manager 04/May)** Eventleaf processor is unavailable when the customer is on **Starter and has no verified payout account**. A Starter customer that already has a verified payout account (e.g. downgraded from a paid plan) keeps it. Free events (no paid tickets) ignore the check. A Starter customer with no payout account cannot add one.
- **Acceptance / cases** New Starter customer: Registration > Payment Settings label "Use Eventleaf to process credit card payments (USD only)" (no plan text in brackets); option disabled with a yellow box "To use the Eventleaf processor you need to upgrade your plan to Basic or higher" linking to the subscription page — shown on **draft** events only; new events do not pre-select Eventleaf (Basic+ does). Payouts > Payout Accounts on Starter with no account: "requires Basic plan or higher" banner, no (+), empty grid "Not Available". Starter with a verified payout account: processor enabled, banner gone, (+) works. Existing published Starter events keep Eventleaf selected. Draft paid event still on Eventleaf after downgrade → cannot publish until the processor is changed ("Change the payment processor"); free draft publishes. Duplicating an Eventleaf-processor event on Starter does not carry the processor into a publishable state. Non-USD event: "[ not available for the selected currency ]".
- **Follow-ups** ELO-4580 (payout verification modal error). Tax-info red banner shows even for customers not using the processor — existing behaviour (JF), wording change suggested only.

## ELO-4503 — TOTP authenticator app + recovery codes for cloud users
- **Type** Improvement (UG/IMP/SOC2, BV High) · **Release** 4.13 · **Status** Done at capture · PRs 4045, 4204, 4445 · Assignee Nguyen Son Lam · clone LTO-1320 · relates ELO-4437, ELO-4561, ELO-4504
- **Story** Email-only 2FA locked cloud users out whenever email delivery failed. Cloud users can add an authenticator app (TOTP) as an alternative, plus recovery codes and remember-device.
- **Acceptance / cases** Cloud 2FA is switched on by the Cloud Admin; TOTP is set up per user. Admin > Settings > Cloud User (admins) / Account Settings (other cloud users) show Two-Factor Authentication: Email "Enabled" (always), Authenticator App "Not configured" + **Set Up Authenticator App** + "Show reminder at sign-in" (default on). When the Cloud Admin 2FA toggle is **off** the section is shown **read-only** with a note that 2FA is managed by the administrator (Manager) and no reminder shows. Setup modal: QR code + manual key ("Can't scan the QR code? Enter this setup key manually in your authenticator app instead:"); enter 6-digit code → Enabled + Disable button; closing mid-setup saves nothing; re-setup generates a new secret. On enabling: modal with **8 recovery codes** `1234-5678`, "save your codes" warning, Done disabled until "I have saved my recovery codes" ticked; settings show "8 of 8 recovery codes remaining"; Regenerate invalidates old codes after a warning. Login with TOTP → "Enter the 6-digit code from your authenticator app."; wrong / expired / blank / non-numeric rejected; **Use email code instead** falls back to email; **Use a recovery code** logs in once per code. Post-login activation prompt for users without TOTP and reminder on: Skip, "Do not show me this option again", or set up from the prompt. Disable: **Send Disable Code** by email → code → back to email 2FA. **Remember this device**: skips 2FA on that browser only; revoked by password change or TOTP disable/re-enable. Threads admin login supports TOTP and the email fallback. Non-cloud users see nothing of this (until ELO-4504).
- **Related** ELO-4504 (4.14 same for customer users), ELO-4650 (5.0 lockout on wrong codes + app APIs), ELO-4663 (5.1 screen cleanup and "Remember this device for {N} days" wording). A "PIN for Cloud Admin" was noted as TODO by Manager — not built here.

## ELO-4505 — Host email on adding a guest shows Payment Summary + Payment History
- **Type** Improvement · **Release** 4.13 · **Status** Done at capture · PR 4260 · Assignee Dmitrii Zaraev · relates ELO-4377
- **Story** `SendEmailForGuestRegistrationModificationSummaryToAttendee` was built for batch guest changes; now only single guest add uses it. Simplified, and Payment Details replaced by Payment History like the registration confirmation.
- **Acceptance / cases** Manage Registration > Add Guest → two emails: the guest's (unchanged) and the host's. Host email always has Payment Summary and Payment History; correct values for paid tickets; free-only guest → Payment History "None" and Summary zeros. Guest update/cancel emails follow the same rules as updating a registrant (JF).

## ELO-4522 — Registration Manager / Payment Receipt Recipient UI (not built)
- **Type** Task (UI/UX/RQ) · **Release** 4.13 · **Status** Closed without this UI — replaced by **Print Payment Receipt** in Manage Registration (4.13, Manager 24/Jul).

## ELO-4525 — Taxpayer ID Proof upload and cloud verification
- **Type** Task (SEC) · **Release** 4.13 · **Status** Done at capture · PRs 4360, 4568 · Assignee Jonathon Fischer
- **Story** Wrong tax IDs caused returned 1099s. Customers upload a Taxpayer ID Proof and cloud staff verify it; paid events on the Eventleaf processor cannot publish until the taxpayer is **Verified**.
- **Acceptance / cases** Existing customer with paid events: Events list message that taxpayer information needs verification; link → Profile > Tax Info. Free event publishes; paid event on the **Eventleaf processor** (non-Starter) cannot publish and lists "taxpayer information hasn't been verified" (own-processor events are not affected). Tax Info has a verification subsection, status "Not Verified"; upload / clear / download the document (PDF, Word, PNG, JPG). Hint: individuals — hand-signed W-9; businesses — EIN letter (IRS CP 575 or 147C); documents discarded after verification. **Request Verification** (customer) + acknowledgement → status "In review" (Verification Requested) and an email with a clickable link to the Tax Info page goes to the Cloud Admin Subscription Emails address; cancelling the request returns to Not Verified (optionally deleting the document). Cloud > Money > **Taxpayer Verification** lists requested customers. Red **Verify** link (cloud Supervisor, Manager, Accountant, Admin — Supervisor added by ELO-4619; never visible to customers) → Verify / Reject modal with message to customer (sent on both paths when "send email" is ticked): Reject → Not Verified; Verify → "Verified", document deleted, link becomes **Unverify**. Unverify → Not Verified. Verify with no uploaded document shows a warning but is allowed (for known existing customers). Verified customer can publish paid events. Message "Taxpayer ID Proof is not yet verified."
- **Related** ELO-4619 (4.14: Cloud Supervisors can verify/unverify), ELO-4480 (processor rules), ELO-4481 (5.1 payout blocks).

## ELO-4532 — Plan usage counts read daily totals, not log tables
- **Type** Improvement · **Release** 4.13 · **Status** Done at capture · PR 4462 · Assignee Nguyen Son Lam · blocks ELO-4473
- **Story** `SubscriptionHelper.GetEffectivePlanLimitUnitsSpent()` counted EmailLog / SmsLog / ApiLog rows. It now reads daily totals so the log tables can be dropped.
- **Acceptance / cases** New `DailyApiTotals` (CustomerId, NumApiCalls, CallDate), incremented on every public-API-key call and backfilled from ApiLog. `DailyEmailTotals.NumEmails` renamed **NumEmailsForDailyLimit** (bulk/marketing mail only) + new **NumAllEmails** (every email, incremented by MessageQueue). Custom email to registrants → both counters rise; system email (confirmation) → only NumAllEmails. Plans / Change Subscription usage matches the old log-table counts (minor differences allowed). Backfill script is re-runnable without duplicates.
- **Superseded in part by ELO-4473 (5.0)** — "log tables kept as fallback" no longer holds: 5.0 Post drops the SQL log tables; Elastic only.

## ELO-4538 — Discount code field on Add Guest
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4189 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Manage Registration > ADD GUEST shows the Discount code field and it applies while the code has uses left; guest balance reflects the discount. Modifying the guest's order still offers the field and recalculates.
- **Superseded in part by ELO-4712 (5.2)** — a code whose usage limit is reached is refused on Add Guest with "This discount code is no longer valid."

## ELO-4539 — Pay Now from Manage Registration ends on the new UI with Print Payment Receipt
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PRs 4235, 4567 · Assignee Jonathon Fischer
- **Story** After Pay Now in Manage Registration the final page used the old layout, and its Print Confirmation button only opened a tab.
- **Acceptance / cases** For Eventleaf, Stripe, PayPal Std and PayPal Rest events (partial / alternate payment), host and guest: Pay Now completes on the Manage Registration layout; the final button is **Print Payment Receipt** and downloads a PDF receipt (same as receipts printed from Manage Registration).
- **Follow-ups** ELO-4596 (PayNowForRegistrationManagerConfirmation still prints the window). Replaces ELO-4522's Payment Receipt Recipient idea.

## ELO-4540 — Booth selection modal leaves no console errors
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4430 · Assignee Nguyen Son Lam
- **Story** The React floor designer inside the Select Booth modal was never unmounted, so resize fired on a detached Konva stage.
- **Acceptance / cases** Group with two booth options: select one, close, select the other, close, resize window → no console errors. The floor app disposes its own container on exit. Preview Booth Selection needs a booth type set (not a bug).

## ELO-4542 — Cloud 2FA: remember device + backup access
- **Type** Improvement · **Release** — · **Status** Closed — remember-device delivered in ELO-4503 (4.13). The cloud-admin backup PIN was not built.

## ELO-4543 — Check-in app SSO (Azure AD) API
- **Type** New Feature (UG/IMP/SOC2/RQ, BV High) · **Release** 4.13 · **Status** Done at capture · PR 4429 · Assignee Nguyen Son Lam · clone LTO-1351 · blocks ELC-120
- **Story** Server side of mobile SSO: app sends the email, gets the customer's SSO config, runs Azure AD OAuth with PKCE, exchanges the code for an Eventleaf credential usable in the password slot. **Azure AD only**; Okta is a follow-up (requested by a prospect).
- **Acceptance / cases** Ultimate customer with Azure AD configured (Customer > Users > Single Sign On); Azure app registration redirect URIs `msauth.checkinapp.eventleaf://auth`, `msauth.guideapp.eventleaf://auth`, `msauth.leadsapp.eventleaf://auth`. `GetSsoConfig(email)` → `IsSsoEnabled` true, `AuthorityType` "AzureActiveDirectory", `Scopes` "user.read", TenantId / ClientId / AuthorizeUrl / CustomerId filled. `SsoLogIn(code, customerId, redirectUri, codeVerifier)` → `Credential` starting `eventleaf://sso/v1/` with 4 dot-separated parts (userId.customerId.expiry.hash). That credential in the CheckIn `login` endpoint (and Guide v4 login via `LooksLikeSsoCredential`) logs in like a password; sign-in log entry "CheckIn Mobile SSO: Success".
- **Related** ELO-4561 (web SSO or password), ELO-4606 (4.14 SSO re-auth), ELO-4662 (5.1: cloud users never go through customer SSO).

## ELO-4544 — Elastic log search: exact phrase + paging reset
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PRs 4394, 4539 · Assignee Nguyen Son Lam
- **Acceptance / cases** Cloud Log > System / Email / SMS / Sign-In: a multi-word search returns only entries containing the phrase in sequence (not any single word). New search after paging deep shows its own results from page 1. Sign-In log search also matches the Message column. System log matches whole words only (performance — accepted); Email and Sign-In match partial words.
- **Related** ELO-4460, ELO-4473 (5.0 Elastic only — the "Log Source" dropdown in these steps is gone).

## ELO-4557 — Salesforce: add leads to a campaign
- **Type** Bug (RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PRs 4392, 4570 · Assignee Jonathon Fischer
- **Story** Like Marketo lists, Salesforce leads can be pushed into a chosen **Campaign** (CampaignMember after Lead). Campaigns picked from a paginated, searchable pop-up (large orgs have thousands).
- **Acceptance / cases** Event > Integrations > Salesforce: checkbox to add leads to a campaign + **Select Campaign** (search + paging); chosen campaign name shown in settings. Unchecked: test push and registrations create leads with empty campaign history. Checked: test push and registrations create leads whose campaign history shows the campaign. Company is a required Salesforce field — map it or leads fail silently for attendees (not a bug).
- **Note** Salesforce sandbox credentials live in ELO-1691; never copy them into the catalogue.

## ELO-4558 — Modal scrollbars inside the content area
- **Type** Improvement (RR) · **Release** 4.13 · **Status** Done at capture · PR 4280 · Assignee Brett Changus
- **Story** Modal max-height removed. Portal modals scroll inside the modal body; attendee-area modals take the height they need and the browser scrollbar scrolls (reg-wizard modals such as add guest / add registration / select booth keep the portal pattern — fine).
- **Acceptance / cases** Portal: add event, print badges — height right, scrolls. Attendee: event page sponsors (modal option) and hotel with long description scroll correctly.

## ELO-4561 — SSO customers: password login option and non-SSO users
- **Type** Bug (RQ, BV Medium) · **Release** 4.13 · **Status** Done at capture · PRs 4487, 4536, 4563 · Assignee Nguyen Son Lam · clone of LTO-926 · relates ELC-200, ELL-97
- **Story** Requested by HubSpot and Janicki (fallback when SSO breaks). "Create new user on first sign in" was **dropped**.
- **Acceptance / cases** Account Settings > Users > Single Sign On: "**Allow users to login with password as well**" — disabled while SSO is off; saves when on. Invite User / View User: "**Not a single sign on user**" — hidden when SSO off, editable when on; read-only Yes/No for non-editable users (e.g. admin). Login: SSO on + password not allowed → straight to IdP, and `/Account/LogIn/LogInPassword` still redirects to IdP; SSO on + password allowed → **Choose Login Method** screen (Okta/Azure or Eventleaf Password), both work; NotSsoUser → password page only; SSO off → normal password login. App API SSO config models updated for the mobile apps.
- **Extended by (5.1)** ELO-4664 — same chooser on /Join; ELO-4662 — users with a cloud role never go through the customer's SSO.
- **Superseded in part by ELO-4656 (5.2)** — the single "Allow users to login with password as well" checkbox is replaced by Sign In Options for Web and Apps (SSO / Eventleaf credentials each); the chooser, "Not a single sign on user" and SSO-off behaviour still hold.

## ELO-4562 — Page Design reorganisation
- **Type** Task (UI/UX/RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PRs 4413, 4503, 4542, 4557 · Assignee Nguyen Son Lam (+ Manager)
- **Story** Page designer menus regrouped and renamed for consistency.
- **Acceptance / cases** Menu: Import from another event, **Reset Design** (default design with the selected theme), **View Event Page** (new tab). **Global** has an intro ("Settings defined here apply across the event page…") and sub-blocks Layout, **Fonts** (was Typography), Styles (Colors; Buttons with Colors and Box groups), and **Section Box** (padding/margin, moved from Sections > General Section Options). Section spacing controls are labelled **Layout** consistently; captions sit below headings; per-element styles grouped as collapsible **Section Item Styles** (e.g. Section Heading, Section Description, Speaker Name/Title/Box/Image); "Section Heading", "Section Description", "Booking Button Caption" labels; Footer colors Text / Link / Link Hover. Global font changes save and refresh the preview. Reset restores Global > Styles > Buttons > Border Radius too. Menu/sticky off leaves no coloured band. Designer reload (F5) keeps the close button working. Banner Register Button caption limited to 20 characters like the menu one. Attendee portal only takes body text/background/link defaults from the theme (portal readability).
- **Superseded in part by ELO-4649 (5.1)** — the Register Button block now lives under Menu > **Sticky Header** > Register Button; its Caption and Border Radius apply only to the sticky header button (Banner uses its own). Where this entry places Register Button directly under Menu, 4649 wins.
- **Refines** ELO-4236 (4.12 Page Design redesign).

## ELO-4564 — Events Calendar link filtered by tag
- **Type** Task (RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PRs 4393 (+ merged into ELO-4533 work) · Assignee Manager / Nguyen Son Lam
- **Acceptance / cases** Events Calendar settings > Generate Website Link: choose a tag in "Filter by Tags" → link shows only events with that tag; no tag → all events.
- **Noted, not fixed at capture** Empty tag dropdown look; tag shown twice; Enter in the "Include Tag For Event" dialog errors (Phong 07/Aug).

## ELO-4569 — Twitter renamed to X
- **Type** Bug (RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PRs 4452, 4523 · Assignee Jonathon Fischer
- **Story** UI strings and icons only (no DB rename); Font Awesome upgraded to v7.
- **Acceptance / cases** X name/logo in: Cloud Settings > Hotel Providers > Update; Attendee Portal My Profile; Hotels & Venues RFP > Hotel Provider link; Events Calendar edit/view; event footer contact; Exhibitor/Speaker/Sponsor detail pop-ups. Direct X-handle entry is hidden for exhibitors/speakers/sponsors but import/export keep an **X Handle** column (exhibitor template also has LinkedIn). Guide app shows the X icon.
- **Known at capture** Some localized strings (`EventTwitterPage`, `TwitterUsername`) still say Twitter; released Guide app still shows the Twitter logo/link until an app release. FA7 made the success icon oval (fixed).

## ELO-4570 — Note under Attendee App > Customize > Attendees
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4425 · Assignee Jonathon Fischer
- **Acceptance / cases** Engagement > Attendee App > Customize shows a note under the Attendees checkbox that hidden registration types and attendees who opted out of the attendee list are not shown.

## ELO-4571 — Registration notification to organizer: full details for every attendee
- **Type** Bug (RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PR 4521 · Assignee Jonathon Fischer
- **Story** The multi-attendee "registered" notification listed only "Fn Ln (email)". New options under Registration Steps > Settings > Notifications > notify on registration: "○ Include all attendee details and registration details" / "○ Only include the name and email for attendees" (new `Events` column via `AddNotifyCustomerOfRegistrationsShowAllDataToEventTable.sql`).
- **Acceptance / cases** All details: for each attendee Attendee Info then Registration Summary, then Transactions once — same shape for one or many attendees. Names only: list of name + email then Transactions Summary, for one or many. Repeat with Screening on, free event with tickets (no transactions), free event without tickets (no transactions or registration summaries). Subject stays "A registration has been completed" for multi-attendee registrations (by design).

## ELO-4572 — HubSpot OAuth moved off v1 endpoints
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4525 · Assignee Jonathon Fischer
- **Story** HubSpot retires `/oauth/v1/` on 16 Feb 2027; token calls now use `/oauth/2026-03/`.
- **Acceptance / cases** Connect to HubSpot, load fields in settings, push data — all work.
- **Related** ELO-4535 (4.11 update duplicates).

## ELO-4574 — Grid top horizontal scrollbar improvements
- **Type** Improvement · **Release** 4.13 · **Status** Done at capture · PRs 4457, 4596 · Assignee Brett Changus
- **Acceptance / cases** Top scrollbar doesn't overlap header text or header checkboxes (e.g. Contacts > All Contacts); normal grids (Registrations - Completed) unchanged; visibility correct when nested in a scrollable parent. The LTO `width: max-content !important` rule was reverted so column text wraps.

## ELO-4575 — Large images crop without error
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4459 · Assignee Brett Changus · clone LTO-1363
- **Story** `CropImageToByteArray` returned base64 JSON and exceeded maxJsonLength for high-resolution images; now returns raw image bytes (fetch/blob), errors as `{ errorMessage }` with HTTP 200.
- **Acceptance / cases** Add Speaker > Browse a high-pixel image > crop > save → preview, no error. Missing crop area or output over the **3 MB** cap → error message in the modal. Edit Speaker, Page Design banner image and other crop entry points still work.
- **Noted at capture** Stale >3 MB error stays after uploading a valid logo (Exhibitor/Sponsor); Page Design > Menu Bar > Logo over 3 MB shows no error toast.

## ELO-4576 — Full Page Modal behaviour
- **Type** Bug (BG/UI) · **Release** 4.13 · **Status** Done at capture · PR 4460 · Assignee Brett Changus · clone LTO-1065
- **Acceptance / cases** First open slides in from the right with a back chevron (‹). Reload caused by an inner modal/drawer save reloads in place without replaying the animation. Full-page modal URL opened as the first page of a new tab shows **X**, which closes the tab (no dead history.back). Closing nested drawers keeps a working back button. Visitor-form reorder doesn't reopen the drawer. Page Designer still works (F5 overlap fixed under ELO-4562).
- **Noted at capture** X didn't close in one test (browsers only allow `window.close` for script-opened tabs); Cancel in Edit Contact still reloads.

## ELO-4577 — Contact list refreshes after add / delete
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4461 · Assignee Brett Changus
- **Story** The BS5 migration lost `data-after-modal-close-callback`.
- **Acceptance / cases** Contacts > list: adding a contact shows it, deleting removes it, without manual refresh.
- **Noted, not fixed at capture** List not refreshed after CSV import; consecutive dots in email accepted; one error redirects instead of a toast.

## ELO-4578 — Agenda section can display an uploaded PDF
- **Type** Bug (RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PR 4512 · Assignee Jonathon Fischer
- **Story** Page Design > Sections > Agenda > Layout gains **Show PDF Agenda** with its own PDF upload, separate from the custom PDF used for **printing** (two PDFs by design — e.g. a printer-friendly one; Manager approved).
- **Acceptance / cases** Choosing Show PDF Agenda shows Browse; uploading shows Remove + PDF icon and the PDF in the preview (object tag; Chrome/Edge/Firefox), fit to width initially with +/- zoom, no extra side margin on mobile. PDF icon opens the file in a new tab (stored with a content type that displays rather than downloads). Remove → layout back to List All Sessions. Duplicate event and Import design copy the PDF; importing without "Copy images and PDF" does not leave Show PDF Agenda selected with no file. Browser that can't render → fallback message with links to open the PDF or load the HTML schedule.
- **Noted at capture** Agenda section hidden if the event has no sessions even with a PDF uploaded (Lam).

## ELO-4580 — Payout account verification shows an error when the trial deposit fails
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4518 · Assignee Nguyen Son Lam · found in ELO-4480
- **Acceptance / cases** Payouts > Payout Account > account > Start verification: if the trial deposit fails the modal shows a (default) error message instead of nothing.

## ELO-4584 — Test environment Threads: Log dropdowns and email sending
- **Type** Bug · **Release** 4.13 · **Status** Done at capture · PR 4537 · Assignee Nguyen Son Lam
- **Story** Log page dropdowns didn't react on Test (bootstrap-select not minified — fixed). Email on Test fails by design because the SendGrid key is not configured there (added temporarily on request from Lam).

## ELO-4587 — Fees owed reflect balance adjustments
- **Type** Task (BG, Critical) · **Release** 4.13 · **Status** Done at capture · PR 4541 · Assignee Manager
- **Story** Event fees owed stayed non-zero after the fee was waived via Adjust Balance; manual adjustments in the current month now count in the fees-owed calculation (`GetEventFeesForCollection` / fees collected after date).
- **Acceptance / cases** Customers/events with negative closing balance show in Collect Fees and on the customer's event list; adjusting the balance reduces the fees owed accordingly.
- **Related** ELO-4466 (Clear Balance), ELO-4470 (Past Due Fees).

## ELO-4590 — Hold registration spot moved under Waiting List
- **Type** Task (UI/UX) · **Release** 4.13 · **Status** Done at capture · PRs 4550, 4569 · Assignee Jonathon Fischer (from Manager's SJ-ELO-4590)
- **Story** The separate Spot Reservation section only matters with a registration limit.
- **Acceptance / cases** Registration Steps > Settings > Waiting List, under "Limit the number of registrations": "☐ **Hold registration spot** — Reserve a spot while the registrant completes registration. This prevents the spot from being taken by someone else. Hold spot for [5 ▾] minutes." — positioned above "Allow waiting list", enabled only when the limit is on; turning the limit off also stops the hold timer for new registrations. Settings save.
- **Related** ELO-4597 (4.14 limit fixes), ELO-4629.

## ELO-4595 — {SpeakerName} token for attendance certificates
- **Type** Improvement · **Release** none · **Status** Done 16/Jul/26 (closed a minute after creation; no PR, no test notes) · Assignee Brett Changus
- **Story** Request for a `{SpeakerName}` token on session attendance certificates filled with the session's speakers. Verify in code before relying on it.

---

## Cross-cutting notes from 4.13 (not tickets — carry forward)

- **Release rule (ELO-4598, Manager 20/Jul/26)** — a release never drops or renames what the previous release's code still uses; drops happen releases later, and publishing Vn−1 code must always work as a rollback. Current mechanics: drops only in `Deploy Queries Library\<ver>\Post` with a matching `Rollback` script (see ELO-4653, 5.1).
- **Deferred / backlog created from 4.13 testing** (do not re-report as new): ELO-4596 (PayNowForRegistrationManagerConfirmation print), ELO-4614, ELO-4616 (polls, 4.14 follow-ups), ELO-4630.
