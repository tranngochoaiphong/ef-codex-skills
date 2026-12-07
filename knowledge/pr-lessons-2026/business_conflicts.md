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
