# ELO Release 4.12 — Story Requirements

Release: 4.12 (no sprint name) · Updated 2026-09-29 · Source: Jira CSV exports of 2026-09-29 ("Jira" and "2025") (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4193 — Backlinks + embed event page / sections on the customer's site (parent)
- **Type** Task (IMP/UG/RQ, BV High) · **Release** 4.12 · **Status** Done 13/Apr/26 — delivered through sub-task ELO-4402 (and ELO-4236 / ELO-4533) · Assignee roman.y
- **Story** Many customers asked to embed a live event page, calendar, or sections (agenda, speakers) on their own site (competitors offer "widgets"), and Eventleaf wants backlinks. Registration flow itself can't run inside another site's iframe (third-party cookies).
- **Superseded by ELO-4402 (4.12)** for what was actually built — read that entry.

## ELO-4236 — Page Design settings redesign (new designer)
- **Type** Task (RR/IMP/UG/UI/UX/RQ, Catastrophic, BV High) · **Release** 4.12 · **Status** Done at capture · ~30 PRs (4095–4336) · Assignee roman.y (+ Lam, Dmitrii, Jonathon) · from the Senid Figma redesign
- **Story** Page Design moved to a left sidebar (collapsible, preview resizes) with global and per-section controls for colours, typography, spacing, cards, images and alignment; section order by drag handle; settings stored in the event design XML and rendered through `DesignHelper` / `EventPageDesignOptionsHelper` + generated CSS.
- **Hard requirements (Manager)** Existing event pages must look the same — **empty new controls mean "keep the legacy default"**; no existing option lost. The **banner is always shown** (visibility toggle disabled). Tickets and Attendees sections stay hidden by default and for old events. Cloud Support cannot change a customer's design (GET/preview only). Copyright can be hidden only when website branding is enabled in preferences. Show/hide of the Register button stays a paid-plan feature.
- **Acceptance / cases** Reorder sections by the grip icon and save → preview/live order match. Section visibility is a "Show this section" checkbox inside the section (not the eye icon). Typography: global defaults with per-section overrides that win over the global size. Import design from another event (optional "import images as well", default off; overwrite confirmation). Summernote font list = the curated page-design font list. Uploaded files (custom agenda PDF, exhibitor floor plan, banner image) show an icon/preview and download on click. Style pop-ups stay inside the window. "Items per row (min – max)" labels. Banner register button caption placeholder "Register". Message Organizer checkbox controls the forward-to address.
- **Known / accepted (ignored for now)** Menu opacity < 100 % blends with the sticky header colour; some alignment options do nothing; speaker/exhibitor detail pop-ups stay white; some long names overflow; "Title and style" fields have no inline length error.
- **Superseded in part by** ELO-4562 (4.13 menu regrouping: Global Layout/Fonts/Styles/Section Box, Layout naming, Section Item Styles, Reset Design, View Event Page) and ELO-4649 (5.1 Register Button under Menu > Sticky Header). Where this entry's layout differs from those, they win.
- **Related** ELO-4193 / ELO-4402 (embed), ELO-4357 (Bootstrap 5), ELO-4429, ELO-4560, ELO-4645 (4.14 Safari pop-ups).

## ELO-4271 — Spam account review feedback (closed)
- **Type** Improvement · **Release** 4.12 · **Status** Closed — emails on account disable/re-enable already go to tech support.

## ELO-4342 — Brand colour pass across portal pages
- **Type** Task (UI/UX) · **Release** 4.12 · **Status** Done at capture · many PRs (3440–4186) · Assignee Manager (+ roman.y)
- **Story** Portal colours remapped to the brand palette (done largely with Codex; many mapping and Bootstrap-merge errors fixed over 10+ rounds). Test: compare live vs dev pages — no drastic colour change, everything readable.
- **Known at capture** Possible leftovers (alert background = page background, faint placeholders/disabled radios, several blue/grey tints). Rule since then: map colours by meaning and hue family, never nearest RGB; red/error stays `$color_red` (team convention).

## ELO-4355 — Duplicating an event copies tags (and session settings)
- **Type** Task (BG) · **Release** 4.12 · **Status** Done at capture · PR 3711 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Duplicate (draft or published) event: event's customer tags and sessions' event tags copied; events without tags duplicate fine. `CopySessionsFromOldEventToNewEvent` also copies VirtualAccessOption / VirtualAccessBefore/AfterStartMinutes and AwardCredits / AwardPartialCreditForPartialAttendance / AwardCreditsOn (event duplicate had failed on VirtualAccessOption).
- **Rule since** every new EventSessions column goes into all three copy initializers (team convention).

## ELO-4357 — Bootstrap 5 upgrade
- **Type** Improvement · **Release** 4.11 + 4.12 · **Status** Done at capture · ~15 PRs (3595–4282) · Assignee roman.y / Brett Changus · clone LTO-853
- **Story** Whole site moved from Bootstrap 4 to 5 (summernote-bs5, `data-bs-*` attributes, native full-page modals). Hard-reload before testing.
- **Acceptance / cases (regressions fixed)** Drawer back button/title alignment; modal X size/placement and close buttons; modal backdrops (reverted to the LTO solution); modals from drawers get a full-screen shadow; attendee/event area links not underlined; totals right-aligned; select-all checkboxes on Imported/Pending/Waiting List reports and contact lists; inline-editor prefix controls round; filter pop-ups responsive; subscription upgrade radio buttons clickable (label too); proposal photo Browse/Clear layout; rating stars aligned; screening notification modal closes on save.
- **Known at capture** Marketing-site pricing pop-ups (`/assets/includes/pricing-*.shtml`) still used `data-dismiss` — to be fixed on the marketing site. Follow-on BS5 fixes: ELO-4523, ELO-4548, ELO-4555, ELO-4577 (4.12–4.13).

## ELO-4391 — Registrations - by - Booth: booth link shows the floor map
- **Type** Task (RQ/UI, BV High) · **Release** 4.12 · **Status** Done at capture · PR 4082 · Assignee Jonathon Fischer
- **Acceptance / cases** Clicking a booth (or its row) on Reports > Registrations - by - Booth opens the booth selection map in preview mode with that booth highlighted and **no Select button**; Preview Booth Selection from the registration option also has Select disabled. Registrant name (or First/Last name with All Fields) opens the registration details drawer. Floor arrangement and normal booth selection unaffected.
- **Extended by** ELO-4369 (5.0 action menu: Change Booth, View Registration Summary, View Booth Map), ELO-4579 (5.0 Edit Exhibitor Name).

## ELO-4402 — Embed the event page on the customer's own site
- **Type** Sub-task of ELO-4193 (IMP/UG/RQ, BV High) · **Release** 4.12 · **Status** Done at capture · PRs 4068, 4108, 4126, 4127, 4157, 4169, 4181, 4185, 4270 · Assignee roman.y / Brett Changus · cloned to ELO-4533
- **Story** Event Info > General (and Sharing/Promote) **Event Page URL**: Default Eventleaf URL; Custom Eventleaf URL (`eventleaf.com/e/…`); **My own event page** — Show Instructions (modal with copyable snippet), host verification (allowed domain; whole domain accepted, e.g. `jollytech.com` also covers `www.`), **Download My Event Script** (`EventleafEmbed-{eventId}.js` from `EmbedScriptHelper` + template, SEO fallback HTML in a header comment). The customer places `<div id="eventleaf-container">` (optional static fallback content) and the script.
- **Shipped mechanism** The script renders the event page in an **iframe** (`embed=true`, `_EventPageEmbedLayout`, CORS only for allowed hosts) — injecting HTML clashed with host-site CSS/JS, so iframe was chosen (Brett 24/Apr/26).
- **Acceptance / cases** From another origin (e.g. VS Code Live Server on localhost with host verification = localhost): page loads without CORS errors. Inside the iframe: Print Agenda (generated PDF, custom PDF, tag-filtered) opens a new tab and the iframe stays; tag filter updates in place; session/speaker/exhibitor/hotel/sponsor modals, Share with Others, Contact Organizer, Resend Confirmation Email open inside; Add to Calendar links open new tabs; Manage Registration opens a new tab (with rId) or the Retrieve Registration modal; **Register and waiting-list buttons always open a new tab** (registration is never captured inside a third-party page). Direct event page unchanged; concurrent Print requests each get their own PDF (print action is GET now).
- **Known at capture** Footer still shows inside the iframe; loading placeholder is plain. Registration can't run inside an iframe (third-party cookies).
- **Related** ELO-4546 (cookie alert removed), ELO-4559 (event name link option), ELO-4533 (sections embed, clone).

## ELO-4433 — Manage Registration shows cancelled and pending guests for the host
- **Type** Task · **Release** 4.12 · **Status** Done at capture · PR 3934 · Assignee Dmitrii Zaraev · from ELO-4377
- **Story** A cancelled guest vanished from the host's Manage Registration; the host needs it to see the balance.
- **Acceptance / cases** Host guest list shows Registered, Pending (orange status line) and Cancelled (grey status line) guests. Max-guests counter for ADD GUEST counts only Registered + Pending. Pending registration: Manage Registration opens only in Organizer Mode; Cancelled: opens regardless of mode (balance / Transaction History / Pay Now visible). Pending host or guest: Edit Attendee Info and Modify Reg Options only in Organizer Mode (also enforced on mid-wizard POSTs). Cancelled: neither, even for organizers. New guest added while the host is already Registered is added as Registered (Pending only while the host is Pending). Reports > Registrations - Pending action menu has a single **Manage Registration** item (replaces Edit Reg / Modify Reg Options). Edit Attendee Info blue Registration Type section: hidden outside Organizer Mode; host → regular reg types only; guest → guest reg types only (disabled if none defined). Changing Registration Manager email sends manager notifications to the new address. Delete Guest Registration Type modal cannot submit until the acknowledgement checkbox is ticked. Deleting a reg type and choosing a new one on Edit Attendee Info saves without an exception. Regression from 4.11 RR: dropdown and "Do not show this field to attendees" fields save on modify (ELO-4512); organizer email not disabled by contact sync; Edit Info / Cancel not blocked for organizers when blocked for attendees (ELO-4511); [Pay Now] also shown for cancelled registrations.
- **Known / accepted** Registration Type section shows (empty) on attendee details whenever the event has any reg type — by design.
- **Follow-ups** ELO-4549 (order guests by status).
- **Supersedes in part** ELO-4377 (4.11) — the host's guest list now also shows cancelled guests.

## ELO-4439 — Test env "View Event Page" went to localhost
- **Type** Bug · **Release** — (environment) · **Status** Done — `RootUrl` app setting added on Test; root cause fixed by ELO-4479.

## ELO-4450 — Email can be hidden from exhibitors in the Leads app
- **Type** Improvement (RQ/UG, BV Low) · **Release** 4.12 · **Status** Done at capture · PR 4073 · Assignee Jonathon Fischer
- **Story** "Do not show this field to exhibitors in the Leads App" is now enabled for the **Email** field of the registration form (first/last name stay disabled + unchecked).
- **Acceptance / cases** Email visible (default): Leads app capture caption mentions name, email or confirmation code; search by any of the three; View Leads filter by any; app export includes email. Email hidden (after app restart): caption mentions name or confirmation code only; search/filter by email finds nothing; leads show no email; app export has no email column. Same for the exhibitor leads list on Join (Manage Exhibitor Profile > Leads) and the captured-leads export. API: `IsEmailVisible` added to the Leads API `EventSummaryModel` (GetEventSummary); lead list/details return email = null when hidden.
- **Code** `LeadRetrievalApiV2Controller`, Leads API `EventSummaryModel`, `UpdateField` view.
- **Follow-ups** ELO-4682 (note + link in Leads app options pointing to the field setting).

## ELO-4451 — SQL Test Deploy can ignore data loss
- **Type** Task · **Release** 4.12 · **Status** Done at capture · PR 3765 · Assignee Nguyen Son Lam
- **Story** Test DB deploys failed on schema differences between feature branches. The SQL Test Deploy pipeline got an option to publish with `BlockOnPossibleDataLoss=False` — **Test environment only**.

## ELO-4470 — Past Due Fees warning and page for customers
- **Type** Task (AUTO/SAL/SPT, Critical) · **Release** 4.12 · **Status** Done at capture · PRs 4028, 4167 (+ Manager's SJ-ELO-4470 follow-up) · Assignee Dmitrii Zaraev · relates ELO-4466, ELO-4467, ELO-4486
- **Story** Card-declined emails often go to an unread address, so customers don't know they owe event or account fees.
- **Acceptance / cases** When fees are past due (only after day `Constants.DaysDelayBeforeShowingPastDueFees` of the month), a yellow box "**Payment Required – Past Due Fees** — Our records show past due fees on your account. Immediate payment is required to prevent potential account suspension." shows on the Events list **and** on each event page above the event name. The link opens Profile > Billing Accounts > **Past Due Fees** (tab after Statements, shown only when something is past due): account fees and per-event fees, events by Event Id descending, amounts equal to Cloud > Money > Collect Fees; each amount links to the matching balance page (Balance History / event Reports - Balance History); a **[ Pay Now ]** button per line does the same as Pay Now on that balance page; page and warning update after paying; everything paid → "you have no past due fees" and no warning. Pay Fees with nothing owed shows a "No Fees Due" message, not Access Denied.
- **Known / accepted** Pay Now charges the balance-page amount (can exceed the past-due amount); pay-minimum/custom choice left for later (Manager). Past-due uses closing balances while balance pages use all transactions to date, so amounts can differ.

## ELO-4474 — Registration import: options in [Group].[Option] bracket format
- **Type** Task (RR/RQ/BG, BV Low) · **Release** 4.12 · **Status** Done at capture · PR 3979 · Assignee Nguyen Son Lam
- **Story** Registration import split the Registration Options column on commas, so option names containing "," failed. Options are now written in square brackets.
- **Acceptance / cases** Registrations > Import instructions show the format `[Registration Option Group Name].[Registration Option Name]` and the example `"[Outdoor Activities].[Golf, Feb 14th 2026], [Gear].[Event T-Shirt]"`. Single option with a comma → correct option; several options → all assigned; `[Golf, Feb 14th 2026]` without a group → matched by option name; unknown `[NonExistent].[Ticket]` → error naming it; old unbracketed format → rejected ("Specified registration options do not exist: <group>.<option>" — wording accepted though misleading). Options import only on new registrations, never updates existing ones. Parsing uses a `\[(.*?)\]` regex in `RegistrationImportHelper`.
- **Open point** Lam asked whether rows already sitting in the import list in the old format should keep working after deploy; the ticket records no answer — old format is rejected.

## ELO-4479 — URLs and CORS no longer depend on a hard-coded RootUrl
- **Type** Bug (ARCH) · **Release** 4.12 · **Status** Done at capture · PRs 4051, 4053, 4144 · Assignee Nguyen Son Lam (from roman.y; Manager's SJ-ELO-4479 branch) · also root cause of ELO-4439
- **Story** Badge designer (React) and other pages failed with CORS / TypeError when the site was reached on a host other than web.config `RootUrl` (e.g. `eventleaf.com` vs `www.`, the Azure host, Test env "View Event Page" going to localhost). CORS is handled in the application, not by response-header rewriting, and in-app links are relative.
- **Acceptance / cases** On a custom RootUrl: Badge Designer, Exhibition Floor designer (manage + attendee booth picker) load and save with no console CORS error. Relative links work: event page header/logo, registration wizard event name, confirmation "Back to Event", Manage Registration Attendee Portal + event link, Join surveys, customer survey open/preview, proposal submission URL, event summary "Live Page", Events Calendar footer. Stripe/PayPal registration payment and PayPal return work. Emails keep **absolute** https links (survey invitation / acknowledgement, proposal reviewer, proposal revision). `UrlManager.GetRootUrl` stays for emails / no-request contexts.
- **Follow-ups** ELO-4539 (Manage Registration Pay Now old UI), ELO-4540 (booth modal console errors).

## ELO-4486 — Collect Fees: block fee collection + not-eligible reasons
- **Type** Task (SAL/SPT, Critical) · **Release** 4.12 · **Status** Done at capture · PRs 3958, 4204 · Assignee Nguyen Son Lam · cloned to ELO-4481 (5.1 payout block)
- **Story** Cloud > Money > Collect Fees must skip customers and events that shouldn't be charged.
- **Acceptance / cases** Cloud admin: customer Profile > Preferences "**Block fee collection**" (admin-only, unchecked by default, saves; hidden from customers) → `Customer.FeeCollectionBlocked`. Event Fees and Customer Fees lists: collectible rows show the collect icon; others a warning icon with the reason — "Balance is not negative" (0 or positive), "No billing account selected", "Fee collection is blocked for this customer". [ Collect Fees ] modal: Not Eligible count, expandable "<Event/Customer>: <reason>" list, Collect processes eligible only, disabled when none. Single-collect modal shows **Fee dues** (unpaid from last month) separately from **Total fees owed** (current balance, so the card is never over-charged); when the current balance covers part of last month's dues only the lower amount is collected, and bulk collect skips that case for manual review (accepted).
- **Related** ELO-4466, ELO-4470, ELO-4481 (5.1 payout block reuses the pattern).

## ELO-4511 — Organizers can edit / cancel even when attendee self-service is off
- **Type** Bug · **Release** 4.12 · **Status** Done at capture · PRs 4077, 4170 · Assignee roman.y
- **Story** Turning off "Edit Attendee Information" / "Allow Cancellations" (Registration Settings > Update, Cancellation and Refund Policies) also blocked organizers in Manage Registration.
- **Acceptance / cases** With both off: organizer (Manage Registration) can edit attendee info and cancel, and the cancellation date window does not apply to organizers (`AttendeeHelper.IsUpdateAllowed` / `IsRegistrationCancellationAllowed` take `isOrganizerMode`). Logged-in attendee is still blocked; the Edit link is hidden **and** a copied Edit URL is refused (Save cannot submit).
- **Related** ELO-4433 (pending/cancelled rules in the same UI).

## ELO-4513 — Collect Fees keeps sort / page after Card Declined email
- **Type** Bug · **Release** 4.12 · **Status** Done at capture · PR 4128 · Assignee Dmitrii Zaraev · from ELO-4440
- **Story** After SEND in the Card Declined modal the Event/Customer Fees list jumped back to default sort and page 1.
- **Acceptance / cases** With 10 rows/page, a non-default descending sort, a search string and page 2+: Card Declined > SEND → email sent, green/red result message top-left, list reloads on the same page/sort/search. Changing page afterwards clears the message (removed from the query string). Same message clearing on Cloud > Money > Payout after Confirm Payout.

## ELO-4515 — Edit Attendee Information: "Send an email to the attendee with the updated information"
- **Type** Bug · **Release** 4.12 · **Status** Done at capture · PR 4146 · Assignee Dmitrii Zaraev
- **Story** The organizer checkbox from the legacy Reports-Completed Edit Registration page was missing on Manage Registration > Edit Attendee Information.
- **Acceptance / cases** Checkbox visible in Organizer Mode only. Unchecked → no confirmation email. Checked → confirmation resent only when status is not Imported/Pending **and** the plan is above Starter. Attendee mode always resends regardless of status/plan. When the email address was changed, the resend goes to the **new** address (legacy sent to the old one — fixed). Reports - Imported > Edit Registration modal behaves the same.
- **Supersedes in part** ELO-4301 (4.08) — resend-checkbox rules on Edit Attendee Information and attendee self-edit always resending.

## ELO-4523 — Number columns aligned after Bootstrap 5
- **Type** Bug · **Release** 4.12 · **Status** Done at capture · PRs 4087, 4158 · Assignee roman.y · relates ELO-4357
- **Acceptance / cases** Reports > Registration details drawer (Amount, Current Balance, Quantity) and Cloud Collect Fees (Events + Customers) columns line up with their headers; money/number columns right-aligned, incl. Manage Registration > Transaction History. Event page date tab bar no longer scrolls endlessly.

## ELO-4524 — Badge conditional printing (no change needed)
- **Type** Bug · **Release** 4.12 · **Status** Closed — both LTO-1316 bugs (condition shared between elements; renamed field not updated in badge elements/conditions) already fixed in ELO.

## ELO-4541 — Badge designer React build on Node 24
- **Type** Improvement · **Release** 4.12 · **Status** Done at capture · PR 4168 · Assignee Brett Changus · clone LTO-1335
- **Story** Badge designer project moved from Node 18 to **Node 24+** (required on dev machines after pulling), packages updated, webpack caching on. Fabric not upgraded.
- **Acceptance / cases** Badge designer works as before.

## ELO-4545 — Add Guest errors shown in a friendly page, not "page not found"
- **Type** Improvement (RR/RQ, BV Medium) · **Release** 4.11 + 4.12 · **Status** Done at capture · PRs 4192, 4207 · Assignee Dmitrii Zaraev
- **Acceptance / cases** Manage Registration > Add Guest when no spots remain → "Sorry, no more spots…" in the event's layout, without "page not found" wording. Serious errors (unknown Event ID, cloud-user restriction) still use the standard error page. Manager asked for all attendee error handling to be user-friendly (e.g. Stripe failure / expired session instead of bouncing to registration).

## ELO-4546 — Removed obsolete cookie-blocked alert
- **Type** Bug · **Release** 4.12 · **Status** Done — merged into ELO-4402 · Assignee Brett Changus
- **Story** `commonHelpers.checkIfBrowserCookieEnabled` (navigator.cookieEnabled) wrongly alerted inside iframes where only third-party cookies are restricted; removed. Nothing to test.

## ELO-4548 — Confirmation screen: Download App / Add To Calendar hover links
- **Type** Bug (Critical) · **Release** 4.12 · **Status** Done at capture · PR 4193 · Assignee Jonathon Fischer
- **Acceptance / cases** With both panels enabled (Page Design > Footer), hovering each panel on the post-registration confirmation screen shows the app / calendar links (BS5 `data-bs-target`).
- **Related** ELO-4428 (5.0 calendar link parameters).

## ELO-4550 — Waiting-list URLs refused when the waiting list is off
- **Type** Bug (Critical) · **Release** 4.11 + 4.12 · **Status** Done at capture · PR 4203 · Assignee Jonathon Fischer
- **Acceptance / cases** Waiting list on: Add To Waiting List and Check Status work, also from saved URLs. Waiting list off: buttons hidden on the event page; saved Add To Waiting List / Check Status URLs do not work (shipped: "Sorry, your request could not be processed" page rather than a redirect to the event page).
- **Related** ELO-4597 (4.14 waiting list issues), ELO-4590 (4.13 Spot Reservation under Waiting List).

## ELO-4552 — Guide app Q&A moderation for customer owner / admin / event manager
- **Type** Improvement (RR/RQ, BV Low) · **Release** 4.12 · **Status** Done at capture · PR 4254 · Assignee Jonathon Fischer · blocks ELG-409
- **Story** Only listed moderators could open the moderator Q&A page (`GetQuestionList` access denied).
- **Acceptance / cases** In the Guide app, customer owner, customer admin, event manager, the session's speaker and the session's moderator each open the moderator Q&A page, start/stop Q&A and manage the question list, without being on the moderator list.
- **Extended by ELO-4677 (5.1)** — polls moderation uses the same permission.

## ELO-4555 — Grid action menus not clipped (BS5)
- **Type** Task (BG/RR/RQ) · **Release** 4.12 · **Status** Done at capture · PR 4250 · Assignee Jonathon Fischer · relates ELO-3583, ELO-4554
- **Story** Grids missing `WebGridMethods.addWebgridDropDownMethods()` clipped the (…) menu inside the grid.
- **Acceptance / cases** With one row, the action menu opens outside the grid bounds on: Event Speakers, Event Exhibitors, Planning > Api Keys, Contacts > Unsubscribed Emails, Submission Group > Rating Criteria and Reviewers, General Survey > Responses list, Reports > Check In - Attendance Log, Registrations - by - Registration Option detailed report, Transactions > Balance Reload Payments and Fee Payments, Engagement > Survey > Responses list; and any other grid with actions.

## ELO-4559 — Option to link the event name in the registration wizard
- **Type** Task (RR/RQ, BV Low) · **Release** 4.12 · **Status** Done at capture · PR 4323 · Assignee Dmitrii Zaraev · from ELO-4402 testing
- **Story** Embedded-registration users didn't want the wizard's event name to link back to Eventleaf.
- **Acceptance / cases** Registration Steps > Settings > **Registration Steps** section: "Attendee Information — Choose when attendees enter their information: ○ Show attendee information after registration option selection ○ Show attendee information before registration option selection" and "Event Name — ☐ Link event name in registration steps to the event page" (**on by default**, on for all existing events via an `Events` column default 1). Unchecked → wizard header event name is plain text; re-checked → link. Value saves/loads; step-order radios still work.

## ELO-4560 — Pages with a summernote editor no longer jump to it on load
- **Type** Bug (RR, Critical) · **Release** 4.12 · **Status** Done at capture · PRs 4339, 4340 · Assignee Jonathon Fischer
- **Story** Setting the font name in `summernoteInit` focused the editor and scrolled the page (e.g. Registration Steps > Settings jumped to Confirmation Email). Fix saves and restores the scroll position around it.
- **Acceptance / cases** Registration Steps > Settings opens at the top; summernote editors still work there and on other pages.

## ELO-4566 — Proposal → participant mapping truncates long values
- **Type** Bug (BG) · **Release** 4.12 · **Status** Done at capture · PR 4412 · Assignee Nguyen Son Lam
- **Story** Mapping one long proposal field to both Short and Long Description threw "data exceeds the mapped field's size limit" on Accept.
- **Rule (Manager)** Over-length values are **truncated** — `Left(value, 252) + "…"` for 255-char fields — for both required and optional fields (previously optional ones were emptied). Applies to proposal Add Event Participant (speaker/exhibitor/sponsor, incl. "Create new session for speaker") and auto-adding registrants as participants.
- **Acceptance / cases** Map Title and descriptions to a very long field, accept → session/participant created; Title and Short Description end with "…", Long Description full.

## ELO-4567 — Attendee Portal attendee list respects the reg-type setting
- **Type** Bug · **Release** 4.12 · **Status** Done at capture · PR 4402 · Assignee Nguyen Son Lam
- **Acceptance / cases** Unchecking "Show registrations of this type in the attendee list" on a registration type hides its attendees from Attendee Portal > Event > Attendees (all shown before).
- **Related** ELO-4570 (note on the Attendee App option).
