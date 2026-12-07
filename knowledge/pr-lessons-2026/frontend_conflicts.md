# Frontend: conflicts, open items, suspected bugs

## Conflicts with existing rules

### C1. Hex colour with no fitting variable: keep raw hex, or add a new variable?
- **Existing (`scss.md`, from PR 4134 / PR 4186, ELO-4342, Sandeep Jolly):** "Stay in the same hue family ... If nothing in the family fits, keep the raw hex and say so in the PR."
- **New (PR 4463 ELO-4305, 2026-06-25, Dmitrii Zaraev, fixed by Lam Nguyen, thread 21697):** "Use existing SCSS colour variables (`$color_brand_blue`) instead of hex literals like `#48c5fe`; add a new variable if none fits." Backed by PR 4827 ELO-4663 (2026-09-19, Dmitrii, thread 24280): colour variables belong in `_variables.scss`.
- The new rules file only carries the uncontested part (use existing variables, variables live in `_variables.scss`). The "add a new variable" half is left out.
- **Recommendation:** both can hold. The existing rule is about bulk conversion of old hex values; Dmitrii's is about new code. Proposed wording: "New code: use a variable; if none fits, add one to `_variables.scss` named by meaning. Bulk conversion of old code: if nothing in the same hue family fits, keep the raw hex and list it in the PR." Needs Phong's decision because it changes `scss.md`.

## Disagreements between lessons

### D1. `text-left` or `text-start`?
- **PR 3804 ELO-4357 (2026-03-05, Brett Changus, fixed by roman.y, thread 17358):** in Bootstrap 5 markup replace `text-left` with `text-start` (`text-right` with `text-end`).
- **PR 3945 ELO-4299 (2026-03-11, later, Brett Changus, fixed by roman.y, threads 18203/18209):** "add a modifier (Bootstrap `text-left`)", fix "markup uses `text-left`".
- The later PR's point was "reuse a utility class instead of a new SCSS rule", not the class name; the class name looks incidental (ELO-4299 may have branched before the BS5 work landed).
- **Recommendation:** keep `text-start` (written as a rule) and treat PR 3945's `text-left` as an outdated example. Worth a quick grep for `text-left` / `text-right` left in views after the BS5 migration.

## Decided by reviewers, but against an objection (confirm before relying on them)

### K1. Modal close button id "even if unused"
- **PR 4645 ELO-4613 (2026-08-04, thread 22751):** Dmitrii Zaraev said `DeleteNoSessionPollsCloseButton` is unused; Jonathon Fischer kept it as "the team habit" (kept-by-design).
- Sits awkwardly next to the existing `razor-views.md` rule that hidden fields / properties nobody reads are "Not used" comments waiting to happen (Lam).
- Written as a rule combined with PR 4564 (close by own id, never `$('.btn-close').click()`). **Recommendation:** keep; an id on the close button is what makes the "close by id" rule possible.

### K2. Password scripts in `~/bundles/commonHelpers`
- **PR 4583 ELO-3765 (2026-07-30, thread 22540):** Dmitrii suggested a separate bundle for pages with password inputs; Lam kept commonHelpers (about 50 pages and modals).
- **PR 4827 ELO-4663 (2026-09-19, thread 24280):** Jonathon asked to move `password-toggle.js` out; kept, reviewer agreed.
- Written as a rule (small idempotent scripts used on many pages go into commonHelpers). **Recommendation:** keep; two reviewers raised it and both accepted the answer.

## Open items (not fixed)

### O1. Auto-init WebGrid action dropdowns (PR 4247 ELO-4555, 2026-05-01, Lam Nguyen, thread 20066)
- Lam: initialize `addWebgridDropDownMethods` automatically for every `.webGrid` inside `webgrid.js` instead of a per-view call that is easy to forget. Left for "the Bootstrap upgrade ticket".
- Still manual today: 35 files under `Jolly.Eventleaf/Areas` call it. The rule written meanwhile is "every grid with an action dropdown calls it".
- **Recommendation:** a small separate ticket; then replace the per-view rule.

### O2. Sentence case for organizer labels on the design screens (PR 4248 ELO-4236, 2026-05-01, Jonathon Fischer, thread 20090)
- Jonathon: "Text color", not "Text Color". Not fixed; `_HeaderSectionNew.cshtml` no longer exists, but `Areas/Customer/Views/Design/_PageDesignSectionBanner.cshtml` still has `Background Color` (line 24) and `ColorLabel = "Text Color"` (lines 284-332).
- **Recommendation:** decide whether sentence case is a general organizer-UI rule (then add it to `razor-views.md` next to the "Check in" wording rules) or design-screen only.

### O3. Repeated "delivery is not guaranteed" note (PR 4783 ELO-4668, 2026-09-07, Dmitrii Zaraev, thread 23759)
- Dmitrii: move the repeated customer-facing sentence into an `UntranslatedStrings` constant. Not changed.
- Still literal in 4 views: `CheckInApp/CheckInAppOptions.cshtml:130`, `MobileNotifications/Index.cshtml:71`, `Registrations/SendTextMessageToRegistrants.cshtml:83`, `RegistrationSettings/Index.cshtml:1203` (SMS vs Notification wording).
- Not a conflict with the "one-off English stays literal in the view" rule (PR 4045): that is about single-use strings. **Recommendation:** accept as a rule "a sentence repeated in several views goes into one `UntranslatedStrings` constant", or drop it.

## Suspected leftovers in code (old code, rule applies to new lines)

- `$(".btn-close").click()` is used in 108 `.cshtml` files under `Jolly.Eventleaf/Areas` (e.g. `Admin/Views/Money/ConfirmPayout.cshtml:25`). PR 4564 (Dmitrii) says it clicks every close button on the page, a real bug when a modal opens over a drawer. Not a sweep candidate on its own; fix when a file is touched.
- `Areas/Admin/Views/Money/AdjustTransaction.cshtml:85` `@Html.HiddenFor(m => m.EventName);` renders a stray `;` (rule from PR 4476).
- Checked and already fixed in current code: `organizationUrlId` duplicates (PR 4393), the `?`/`&` separator in `OrganizationPage.cshtml` `generateLinkCode` (PR 4393), success div in `ClearEngagementScoresAfterDisable.cshtml:118` (PR 4476).
