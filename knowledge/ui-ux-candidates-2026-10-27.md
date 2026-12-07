# UX rule candidates from ui-ux-pro-max (waiting for Phong)

Source: `ux-guidelines.csv` in github.com/nextlevelbuilder/ui-ux-pro-max-skill (119 rows, read 2026-10-27). Filtered for Bootstrap 5 + Razor + jQuery forms, WebGrids, modals and validation. Nothing here is a rule until Phong picks it; picked items go into `.agents/rules/razor-views.md` (or `javascript.md` / `scss.md` where noted) and this file records the decision.

Already covered by the "UI checklist before delivery" in `razor-views.md` (2026-10-27): 28, 29, 31, 36, 37, 40, 65, 69, 71, 76, 111-117.

## A. Recommended (high value, fits how the app works)

| # | CSV row | Proposed rule | Target | What the code shows today |
|---|---|---|---|---|
| A1 | 32, 61 Loading buttons / submit feedback | A button that posts a form or starts an AJAX save is disabled from the click until the response arrives (spinner or "Saving..." text), so a double click cannot create two orders, two refunds or two email sends. Re-enable it on error. | javascript.md | Some pages disable buttons by hand (`prop("disabled", true)` in 11 files); no shared helper found yet. |
| A2 | 35 Confirmation dialogs | An action that deletes, cancels, refunds, charges or sends to attendees asks first in a Bootstrap confirm modal that names what will happen and to how many ("Send the reminder to 240 attendees?"). No browser `confirm()`. | razor-views.md | No `confirm(` calls; confirm modals already used (`AcknowledgeDeficitChargeForRefund.cshtml`). |
| A3 | 33, 55, 109 Error placement / focusable error | Field errors appear under the field (`ValidationMessageFor`), and after a failed submit focus moves to the first invalid field (scrolled into view, also inside drawers and modals). A summary alone is not enough. | razor-views.md | Same idea as ELO-4676 commit "form validation errors under the matching sidebar controls". |
| A4 | 58, 63, 107 Autofill, keyboards, paste on codes | Code inputs get `autocomplete="one-time-code" inputmode="numeric"` and accept paste (mouse paste too); email, phone and name fields get `type`/`autocomplete` (`email`, `tel`, `given-name`, `family-name`) on attendee and Join forms. Never block paste. | razor-views.md | TOTP inputs have it (`Join/TwoFactorAuthTotp.cshtml:60`); the emailed-code inputs do not (`Join/TwoFactorAuthEmail.cshtml:89`, `Join/Verify.cshtml:59`). No `type="tel"` anywhere. |
| A5 | 79, 90 Empty states | A grid, report or list with no rows shows one line saying why and what to do ("No posts yet. Posts appear here when attendees post in the Guide app."), not an empty table or a bare 0. | razor-views.md | Varies by page (ELO-4421: Posts hides Export when empty). |
| A6 | 15, 18 z-index | New SCSS uses Bootstrap's z-index layers (`$zindex-dropdown`, `$zindex-modal`, ...) or a named variable in `_variables.scss`, never a new 9999/99999 literal; a stacking problem is fixed at its stacking context (see the drawer `appendTo(document.body)` rule). | scss.md | 18 literal `z-index: 9999`..`999999` already, mostly Page Design. |
| A7 | 19 Content jumping | Content that loads later (preview iframe, images, AJAX panels) keeps its space while loading (fixed aspect box or min-height), so the page does not jump. | scss.md | ELO-4676 commit "preview reloads without going blank, jumping". |

## B. Maybe (useful, lower priority or needs a product call)

| # | CSV row | Proposed rule | Note |
|---|---|---|---|
| B1 | 104, 22, 66 Target size | Clickable targets on Attendee, Join and event pages are at least 24x24 px with 8px between them. | Phone users; organizer pages exempt. |
| B2 | 67 Readable font on mobile | Inputs on Attendee/Join pages use at least 16px text, otherwise iOS Safari zooms in when the field is focused. | Check `reg_form_*` sizes first. |
| B3 | 100 Focus not obscured | The sticky menu on the event page must not cover a focused element (`scroll-margin-top` on sections). | Event page only. |
| B4 | 103 Dragging alternatives | Every drag-to-reorder (sort orders, badge designer, exhibition floor) also has a non-drag way (up/down buttons or a sort-order field). | Product call: may be a ticket, not a rule. |
| B5 | 46, 47, 70 Images | Organizer-uploaded images on the event page use `img-fluid` and `loading="lazy"` below the fold. | Only 2 files use `loading="lazy"`. |
| B6 | 10, 78 Loading indicators | AJAX loads that can take over ~1s show the app's existing spinner; quick ones show nothing (no flicker). | Needs the existing spinner pattern named. |
| B7 | 9, 99 Reduced motion | New animations on attendee pages respect `prefers-reduced-motion`. | Already in 3 files. |
| B8 | 5 Deep linking | Grid filters, sort and selected tab stay in the URL so Back and a shared link return to the same view. | Many grids already do via query string. |

## C. Skipped (does not fit Eventleaf)

1 smooth scroll, 2 sticky nav padding, 3/6 nav active and breadcrumbs (layout already does it), 7/8/12/13/14/108/119 animation detail, 11 hover vs tap (covered by A-level checklist), 16/111 overflow (in checklist), 17/20/24-27 touch and mobile gestures (no native app here), 21/72-75/110 typography scale (house style decides), 23 touch spacing (B1), 30 active state (Bootstrap default), 34/83/82 success feedback and toasts (InlineEditor saved popup and `GetActionSuccessfulMessageDivHtml` already), 38/39/41-45 semantic HTML items (axe-core would check them if added), 48/49/52/53 bundling and caching (BundleConfig decides), 50/51 font loading and third-party scripts (theme fonts are customer-chosen), 54/59/62 labels and required `*` (already standard), 56 inline validation timing (unobtrusive validation decides), 57/60 (A4, password toggle exists), 64/68 mobile first and viewport meta (`_CommonHead.cshtml` has it), 80/81 error recovery and progress (case by case), 84/85/86 truncation and formatting (existing helpers), 87 placeholder content, 88 onboarding, 89 search autocomplete, 91 bulk actions, 92/93/98 AI, 94/95 spatial UI, 96/97 autoplay and 3D, 101/102 AAA focus, 105 consistent help, 106 redundant entry, 118 live badges.

## Decisions

2026-10-27, Phong: "what is already consistent with the app goes into the rules; wrong or unsure waits."

Written into `razor-views.md` (UI checklist), each checked against the code first:
- **A2** confirm modals: about 200 views use the `modal_message` "Are you sure ..." modal (`Admin/AdministratorAccount/DeleteCloudUser.cshtml`); no browser `confirm()` anywhere. The "to how many people" wording was dropped (not the current pattern).
- **A3** (part): errors under the field via `ValidationMessageFor` (451 views) and jQuery Validate's default `focusInvalid: true`, which nothing turns off. The "focus inside drawers/modals after AJAX validation" part waits.
- **A4** (part): `one-time-code` + `numeric` on code inputs, as 4 of the 6 code inputs already have. `type="email"` / `type="tel"` waits (1 and 0 uses today).

Waiting (not consistent with today's code, or not sure):
- A1 disable-while-posting: no shared pattern yet; needs a helper decision.
- A4 rest: input types and autocomplete on attendee forms.
- A5 empty states: pages differ.
- A6 z-index variables: 18 literal 9999+ values today.
- A7 reserve space for late content: only seen in ELO-4676.
- B1-B8: all waiting.
