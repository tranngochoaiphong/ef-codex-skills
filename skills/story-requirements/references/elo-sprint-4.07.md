# ELO Release 4.07 — Story Requirements

Release: 4.07 (no sprint name) · Updated 2026-09-29 · Source: Jira CSV export "2025" of 2026-09-29 (description, peer/QA test instructions, all comments) + merged PRs on master.

On conflict with any other release file, the newest sprint's entry wins (see SKILL.md). Where a later sprint changed a behaviour, the out-of-date detail was removed from the entry here and replaced by a `Superseded by` / `Extended by` / `Refines` line naming the newer story. `Status` is the ticket state in the export; everything here is Done unless it says otherwise.

---

## ELO-4178 — First ticket can be added to a new event
- **Type** Bug (RR, Catastrophic) · **Release** 4.07 · **Status** Done at capture · PR 2788 · Assignee Jonathon Fischer
- **Acceptance / cases** New event > Registration Steps > Registration Options > add a ticket → ticket and its initial group are created. Sanity: new group, duplicate event / group / ticket, import tickets (CSV must be comma-separated; invalid rows listed under "Skipped (Invalid)" with the reason in the last column).

## ELO-4181 — Event location cleared (not a bug)
- **Type** Bug · **Release** — · **Status** Closed as "Not a bug" (Manager 14/Jan/25).

## ELO-4185 — Custom Cancellation Policy replaces the default text
- **Type** Improvement (BG/RR/RQ, BV Low) · **Release** 4.07 · **Status** Done at capture · PR 2827 · Assignee Jonathon Fischer
- **Story** With no update/cancel options chosen, attendees always saw "All sales are final and no refunds are available." even when the organizer wrote their own policy.
- **Acceptance / cases** Registration Steps > Update, Cancellation and Refund Policies: refund-policy field renamed **Custom Cancellation Policy**. Blank custom policy → auto-generated text (cancel off: "All sales are final…"; cancel on: text built from the settings). Custom policy entered → only the custom text, whether cancellation is on or off. Same text in the registration submit page (below the card entry), confirmation email and ticket PDF.

## ELO-4188 — PayPal REST error handling and logging
- **Type** Improvement (RR, Critical) · **Release** 4.07 · **Status** Done at capture · PRs 2844, 2983, 2997, 2999 · Assignee Jonathon Fischer
- **Story** Failed PayPal payments were reported as "Address match failed" even when the AVS code was blank; PayPal's debug/order id was not logged.
- **Acceptance / cases** Invalid card → a Pre-transaction log entry appears in Cloud > Log (transaction logs); valid card → Transaction Result log includes `PPOrderId`. Blank AVS code is not reported as an address mismatch.
- **Note** The ticket contains PayPal sandbox credentials — never copy them.

## ELO-4191 — Floor plan manager loads and saves in pages of 50 booths
- **Type** Bug (RR, Catastrophic) · **Release** 4.07 · **Status** Done at capture · PRs 2863, 2876 · Assignee Jonathon Fischer (+ roman.y React)
- **Story** Floors with 100+ tables failed with "The JSON request was too large to be deserialized".
- **Acceptance / cases** Exhibition Floor manager and attendee booth picker load floor settings + booth count first, then booths in pages of ≤ 50 (`GetExhibitionFloorBooths`), save settings separately (`UpdateExhibitionFloorSettings`), save booths in pages of 50 and delete removed booths by id in batches of 100 (`DeleteExhibitionFloorBooths`); already-selected booths are paged too. Load-tested on Live with ~200 and ~400 booths, registration with a booth works.
- **Code** `ExhibitionFloorsController`, `AttendeeController`, `TicketController.PreviewBoothSelection`, floor designer React app.

## ELO-4194 — Registration option on badge honoured in batch print
- **Type** Improvement (RR) · **Release** 4.07 · **Status** Done at capture · PR 2931 · Assignee Jonathon Fischer · follow-up of ELO-4150
- **Acceptance / cases** Registration option with "Include in the options list that can be added to the badge" + Badge Friendly Name → appears (with the friendly name) on single Print Badge **and** batch Print Badges from Registrations - Completed; unchecked → on neither.

## ELO-4197 — Duplicating an event no longer multiplies invitation contact lists
- **Type** Bug (RR, Catastrophic) · **Release** 4.07 · **Status** Done at capture · PR 2955 · Assignee Jonathon Fischer
- **Acceptance / cases** Two invitations each linked to contact lists → duplicate event → each copied invitation has exactly the source recipients (no multiplied `ContactsForInvitation` rows).

## ELO-4199 — Recouping PayPal fees on refund charges (duplicate)
- **Type** Task · **Release** Backlog · **Status** Closed as duplicate of ELO-4200.

## ELO-4200 — Refunds with insufficient event balance: charge the organizer + 3 % Card Processing Fee
- **Type** Task (UG/IMP/RR/AR, BV High) · **Release** 4.07 · **Status** Done at capture · PR 3023 · Assignee Jonathon Fischer · relates ELO-4202, ELO-4207
- **Story** When the event balance couldn't cover a refund, Eventleaf paid the card fees from its own pocket. Deficit collection from the organizer's billing card now adds a 3 % fee recorded as a separate transaction type (**RefundDeficitFee**, not Sales Fee).
- **Acceptance / cases** Balance too low (paid out / adjusted to 0): attendee cancel or option change needing a refund → message that they must contact the organizer; nothing refunded. Organizer Cancel with Issue Refund or Refund to Credit Card → after the refund confirmation, an **Insufficient Event Balance** step ("Covered by Event Balance" + amount charged to their card incl. fee) with acknowledgement; accepting refunds and adjusts the balance; customer gets an email with the charge details and a receipt PDF. Sufficient balance → no extra step. New reports: Event > Reports > Transactions > **CC Charges For Refund** (export, print receipt from the action menu) and Event List > Transactions > CC Charges for Refund. Fee rows are not added to the Fees report.
- **Superseded in part by ELO-4207 (4.09)** — attendee-initiated refunds are no longer always refused: the organizer can opt in to "Use linked billing account to cover refund amount".

## ELO-4203 — Booth hover pop-up shows the exhibitor name
- **Type** Bug (RR, Catastrophic) · **Release** 4.07 · **Status** Done at capture · PR 3012 · Assignee Brett Changus
- **Acceptance / cases** With "show exhibitor name" on the booth registration option, hovering a taken booth during booth selection shows booth name, type, **exhibitor name** and status; option off → no name. Planning > Exhibition Floors > Booth Arrangement link opens a working designer.

## ELO-4210 — Booth selection works on mobile
- **Type** Bug (RR, Critical) · **Release** 4.07 · **Status** Done at capture · PR 3024 · Assignee roman.y
- **Acceptance / cases** Registering on a phone (or phone-size viewport), tapping a booth selects it (draggable canvas no longer swallows the tap).

## ELO-4211 — Floor designer / booth selection opens at ≥ 25 % zoom
- **Type** Bug (RR, Catastrophic) · **Release** 4.07 · **Status** Done at capture · PR 3025 · Assignee roman.y
- **Acceptance / cases** Very long floors (e.g. 600 m × 10 m) open with zoom floored at 25 %, same limit as zoom-out.
