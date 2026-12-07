# ELO Release 4.14 — Story Requirements

Release: 4.14 (sprint "ELO Sprint 4.14 SOC2 Phase II") · Updated 2026-09-29 · Source: Jira CSV export of 2026-09-29 (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4504 — TOTP authenticator app + recovery codes for customer and Join users
- **Type** Improvement (UG/IMP/SOC2, BV High, 3 pts) · **Release** 4.14 · **Status** Done at capture · PRs 4632, 4671 · Assignee Dmitrii Zaraev · clone LTO-1321
- **Story** The ELO-4503 feature applied to customer users and the Join portal.
- **Acceptance / cases** Same cases as ELO-4503 with: 2FA on/off by Customer Owner/Admin (User icon > Two-Factor Auth); owners/admins see TOTP settings under that toggle **and** on their profile (User icon > Gear); other customer users on the profile page (last section). A customer user's 2FA is on if **any** of their customers has 2FA on. Join portal: TOTP + recovery-code sign-in and a remember-device checkbox (localized; wording now per ELO-4663, 5.1: "Remember this device for {N} days") for any user; Join profile has no TOTP settings. Successful TOTP sign-in on Join resets the failed-attempt counter. Settings save and refresh in every place. Cloud and Threads 2FA unchanged; cloud users do not see the customer TOTP section on Users > Two-factor Auth nor TOTP on the customer profile page.
- **Known / accepted** Clicking the recovery-codes box selects all codes for Ctrl+C (no Copy button — improvement idea only). One report of a valid code failing was not reproducible (authenticator timer rollover).
- **Related** ELO-4503, ELO-4650 (5.0 app API 2FA builds on this), ELO-4663.

## ELO-4592 — Stripe: download our PCI certificate (SAQ-D) from the processor modal
- **Type** Task (RQ/SPT, BV High, 3 pts) · **Release** 4.14 · **Status** Done at capture · PR 4606 · Assignee Jonathon Fischer
- **Story** Support emailed the ~3 MB SAQ-D to every Stripe customer.
- **Acceptance / cases** Registration Steps > Payment > "Use my credit card processor account" > Add / Edit processor > **Stripe** shows "Stripe PCI Requirement": generate Publishable + Secret key (Developers > API Keys), download our PCI compliance certificate and ask Stripe Support to enable **Raw PAN API Access**, then send a test transaction before going live. "Download our PCI compliance certificate" opens the PDF in a new tab; the hosting URL is **not** shown on hover (served through the app to avoid repeat-download abuse). Non-Stripe processors do not show the block.
- **Related** ELO-4593.

## ELO-4593 — Custom processors must be test-transaction verified before publishing
- **Type** Task (RQ/SPT, BV High, 3 pts) · **Release** 4.14 · **Status** Done at capture · PR 4626 · Assignee Jonathon Fischer
- **Story** Customers went live with a broken processor and needed support to unpublish.
- **Acceptance / cases** New `PaymentProcessor.TestTransactionSent` (with `IsVerified`). Under the processor dropdown (Registration Steps > Payment): never tested → **Send Test Transaction**; sent, not verified → **Verify Test Transaction** button + "Resend test transaction" link; verified → ✓ Verified + Resend link. Sending (or resending) sets TestTransactionSent = 1 and IsVerified = 0. Verify modal: "Test Transaction Successful — I have verified by logging in to my Payment gateway that I have received the test transaction ☐ Yes, I confirm [Verified]" — enabled only when ticked. **Editing a processor (even a rename) resets both flags** (accepted). Publish (customer): blocked with "test / verify your payment processor" items linking to the Payment page. Publish (cloud user): checkbox "contacted the customer about their processor" enables Publish. Eventleaf-processor and free events publish without it. Migration marks processors that already took a real OrderPayment (non-Eventleaf, with a card transaction id) as sent + verified.
- **Known / accepted** The 3DS test-result URL can be called directly to mark a test successful — not a security control, only a go-live safeguard (JF).

## ELO-4597 — Waiting list: limit checkbox, pending count, limit-reached email
- **Type** Bug (BG/UI/UX, 3 pts) · **Release** 4.14 · **Status** Done at capture · PR 4636 · Assignee Jonathon Fischer
- **Acceptance / cases** Unchecking "Limit the number of registrations to" clears the textbox (no stale [required] mark); the value survives End/Archive and Re-open. Remaining spots on the event page = max − approved − **pending** registrations, and the customer header status shows **Limit Reached** at the same point. "Send an email notification whenever this limit is reached" fires with Screening on as well as off. At the limit the event page shows Sold out and a cached Register link ends in "Event Is Full"; removing the limit lets registration continue. Empty limit box with the option on shows the "No Limit" placeholder + [Required] (no default value — by design).
- **Follow-up** ELO-4629 (Registration Full placement).

## ELO-4598 — Release checklist 4.13 (process)
- **Type** Task (REL) · **Release** 4.13 · **Status** Done
- **Rule introduced (Manager 20/Jul)** A release must never break the previous release's code: no dropping/renaming columns or tables in the release that stops using them; do it 2–3 releases later, keep writing old columns until the new version is final, so publishing Vn−1 code is always a working rollback. Led to ELO-4599.
- **Superseded by ELO-4653 (5.1)** for the checklist steps; the rollback principle still stands and is implemented by dropping only in **Post** scripts with a Rollback script.

## ELO-4599 — Customer.EmbedScriptAllowedHost drop postponed
- **Type** Task · **Release** 4.13 · **Status** Done · PR 4578 · Assignee Dmitrii Zaraev
- **Story** `4.13/DropEmbedScriptAllowedHostForCustomers.sql` removed from 4.13 because 4.12 code still used the column (ELO-4598 rule); drop to happen in a later release.

## ELO-4600 — Ticket quantity check holds under concurrent sessions
- **Type** Task (RR/BG, Catastrophic) · **Release** 4.13 · **Status** Done at capture · PR 4580 · Assignee Jonathon Fischer
- **Story** Several open registration sessions submitted close together over-sold a registration option when some attendees had used Edit (QuantityAlreadySelected ≠ 0).
- **Acceptance / cases** Option min 1, max 5, available 5: total across attendees never exceeds 5. Free one unit, start registration A (edit shows max 1), start registration B in another tab and submit → A's submit fails. Same for Manage Registration > Modify Registration Options and for group registrations (combined quantity).
- **Related** ELO-4601 (5.0 booth duplicates in one batch), ELO-4646 (parallel booth race, deferred).

## ELO-4602 — Exhibitor long description links with underscores
- **Type** Bug (BG/RQ, BV Low) · **Release** 4.13 · **Status** Done at capture · PR 4584 · Assignee Jonathon Fischer
- **Acceptance / cases** A URL with "_" in an exhibitor/speaker/sponsor long description is linked in full in the event page detail pop-up and opens the right page.
- **Known / accepted** URLs containing "(" ")" or "!" (e.g. Wikipedia `Python_(programming_language)`) still break — regex excludes those characters, accepted (JF). Raw `<a href>` / `<https://…>` in the description led to an error page (Phong 06/Aug) — not addressed here.

## ELO-4605 — Cloud admin setup page never shown when the DB is unreachable
- **Type** Bug (BG/UG, Critical, 5 pts) · **Release** 4.14 · **Status** Done at capture · PR 4608 · Assignee Nguyen Son Lam · clone LTO-1397
- **Story** During an Azure outage the cloud-admin setup page (SignUp > RegisterCloudAdministrator) was offered to everyone because the DB check failed open.
- **Acceptance / cases** Broken connection string: Login and `/Account/SignUp/RegisterCloudAdministrator` show Page not found. The page is only available when the app setting **EnableCloudAdminSetup = True** (new DB after publishing the schema) and registration then works.

## ELO-4606 — SSO sign-in always re-authenticates and pre-fills the email
- **Type** Improvement (SOC2, 3 pts) · **Release** 4.14 · **Status** Done at capture · PR 4634 · Assignee Jonathon Fischer · clone LTO-1395
- **Story** Azure AD / Okta sign-in passes `prompt=login` and `login_hint=<email>` so the IdP asks again instead of silently reusing a session for another account.
- **Acceptance / cases** SSO (Azure AD, then Okta): enter email on Eventleaf → IdP shows it pre-filled; complete sign-in; log out; sign in again → IdP asks for credentials again. Apps should do the same (app tickets).
- **Note** The ticket holds local Azure/Okta test secrets — never copy them into the catalogue.

## ELO-4609 — Cloud Managers cannot export Subscriptions
- **Type** Bug (RR, Critical, 3 pts) · **Release** 4.14 · **Status** Done at capture · PR 4647 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Cloud Manager: no Export on Cloud > Subscriptions; GET and POST to `Admin/CustomerSubscription/ExportSubscriptions` → Access denied. Cloud Admin and Cloud Accountant still see and use Export.
- **Refines ELO-4447** (manager has no money exports).

## ELO-4610 — Logs no longer contain secrets
- **Type** Bug (SOC2/BG, 5 pts) · **Release** 4.14 · **Status** Done at capture · PR 4649 · Assignee Nguyen Son Lam
- **Acceptance / cases** API log: public API key logged as `abc***789` (valid and "Invalid public api token" cases); query params `token`/`access_token` masked first-3/last-3, others readable. Web log: same masking; `password=***` never partially shown. Payment log (Authorize.Net, Stripe, incl. errors and refunds): no card number, secret or API login in clear — card last 4 + expiry allowed, transaction key last 4, charge id in full, Stripe publishable key allowed (public by design), email allowed.

## ELO-4612 — Changing only the email's letter case saves
- **Type** Bug (5 pts) · **Release** 4.14 · **Status** Done at capture · PR 4658 · Assignee Jonathon Fischer
- **Acceptance / cases** Event with one attendee per email: Manage Registration > Edit Attendee Info changing TEST@TEST.COM → test@test.com saves; a new unused email saves; an email already used in the event → email-limit error, nothing saved.

## ELO-4613 — Session-less polls can be cleaned up
- **Type** Bug (BG, 5 pts) · **Release** 4.14 · **Status** Done at capture · PRs 4645, 4652 · Assignee Jonathon Fischer
- **Story** Deleting sessions left their polls under "No Session" in Poll Responses with no way to remove them.
- **Acceptance / cases** Reports > Poll Responses: next to "No Session" a delete control opens a modal whose acknowledgement checkbox (data loss for polls with responses) enables Delete → all session-less polls of the event deleted, others kept. **Unpublished** event: deleting a session (or an agenda day) also deletes its polls. Viewing response details of a no-session poll works.
- **Deferred** ELO-4614 (published event: delete polls without responses on session delete), ELO-4616 (don't duplicate session-less polls).

## ELO-4619 — Cloud Supervisors can verify / unverify taxpayer info
- **Type** Bug (5 pts) · **Release** 4.14 · **Status** Done at capture · PR 4642 · Assignee Jonathon Fischer
- **Acceptance / cases** Profile > Tax Info shows the red Verify / Unverify link and works for **Cloud Supervisor, Manager, Accountant and Admin**. Request / Cancel Verification stay customer-only (a cloud accountant clicking them gets an error — expected).
- **Refines ELO-4525.**

## ELO-4620 — Non-admin cloud users can save Settings > Account
- **Type** Bug (1 pt) · **Release** 4.14 · **Status** Done at capture · PR 4656 · Assignee Jonathon Fischer
- **Acceptance / cases** Non-admin cloud user edits name/email in Cloud > Settings > Account → saved. The TOTP section on that page is initialised (fixed with ELO-4504).

## ELO-4621 — Used registration type locks all its fields
- **Type** Bug (2 pts) · **Release** 4.14 · **Status** Done at capture · PRs 4657, 4672 · Assignee Jonathon Fischer
- **Story** A duplicated `#formId #formId` selector in `UpdateRegistrationType.cshtml` meant the grey "already selected" overlay covered controls without disabling them.
- **Acceptance / cases** Unused reg type / guest type: all fields and buttons (badge design, confirmation screen…) usable. Used type: acknowledgement checkbox + grey overlay with every field and button disabled underneath; ticking it enables what may be edited. Ended event: note at the top, everything disabled incl. Access Code; used type shows the acknowledgement disabled; guest registration types list still opens; Manage Guests link works.

## ELO-4622 — SQL-Test-Deploy pipeline login failure
- **Type** Bug (2 pts) · **Release** 4.14 · **Status** Done · Assignee Nguyen Son Lam
- **Story** Test DB deploy failed with "Login failed for user '<token-identified principal>'"; fixed by (re)adding the `Sql-Deploy` external-provider user as db_owner on the Test DB (it already existed on Live). The deploy appears to reset it occasionally.

## ELO-4627 — Release checklist 4.14 (process)
- **Type** Task (REL) · **Release** 4.14 · **Status** Done · PR 4668
- **Superseded by ELO-4653 (5.1).** Kept only for history: 4.14 introduced running the rollback scripts on Test and re-checking the prior release before publishing.

## ELO-4629 — Registration Full / Join Waiting List placement on the event page
- **Type** Bug (Critical, 2 pts) · **Release** 4.14 · **Status** Done at capture · PR 4675 · Assignee Jonathon Fischer
- **Acceptance / cases** Limit reached, waiting list off: "Registration Full" label appears where the Register button sits, for both "Banner text on the image" and "Banner text under image". Waiting list on: under the label a **[ JOIN WAITING LIST ]** button (boxed, call to action) and "Check Status" directly below, same widths, both banner modes. (Shape agreed with Manager: \*REGISTRATION FULL\* / [JOIN WAITING LIST] / CHECK STATUS.)
- **Related** ELO-4597, ELO-4630 ("Banner text under image" needs a background image first).

## ELO-4640 — Apps show the password-policy error when creating an account
- **Type** Improvement (RR, Catastrophic, BV Medium) · **Release** 4.14 (hotfix, tested on Live 19–20/Aug) · **Status** Done · PR 4706 · Assignee Jonathon Fischer
- **Story** After the stricter password policy the Guide and Leads apps showed a generic error. The server now returns a message instead of `InvalidCode` so the apps display it.
- **Acceptance / cases** Guide app (new attendee email) and Leads app (new Leads App user on an exhibitor): password not meeting **10–50 characters, 1 uppercase, 1 lowercase, 1 number, 1 special character** → pop-up naming the missing requirements, updating per attempt; valid password creates the account.

## ELO-4645 — Page Design style pop-ups on top in Safari
- **Type** Bug (RR, Catastrophic) · **Release** 4.14 (hotfix, live 20/Aug) · **Status** Done · PR 4709 · Assignee Nguyen Son Lam
- **Acceptance / cases** Safari, Chrome, Edge, Firefox: Page Design style and colour pop-ups (e.g. Sections > Banner > Styles > Event Name) appear above the preview and every field is usable.

---

## Cross-cutting notes from 4.14 (not tickets — carry forward)

- **Sprint** "ELO Sprint 4.14 SOC2 Phase II"; ELO-4640 and ELO-4645 were hotfixes published and tested on Live 19–20/Aug/26.
- **Secrets in tickets** — ELO-4606 (Azure/Okta test app) and ELO-4557 / ELO-1691 (Salesforce sandbox) carry credentials in Jira. Never copy them into the catalogue, code, skills or memory.
