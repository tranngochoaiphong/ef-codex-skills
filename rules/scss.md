---
paths:
  - "**/*.scss"
  - "**/Content/**/*.css"
---

# SCSS and colors (ef team)

Team conventions from real PR review threads (Jonathon Fischer, Dmitrii Zaraev, Sandeep Jolly, Lam Nguyen). For conventions only new or changed lines count; old code is left alone unless the change touches it. Correctness rules apply to every line the change reads or produces.

## SCSS and colors

- When a raw hex or named color is swapped for a brand palette variable (`shared/helpers/_variables.scss`), decide what the color is *for* before choosing the variable. Picking the nearest swatch by RGB is how PR 4134 (ELO-4342) turned every error red into `$color_orange_7`; Sandeep had to fix it by hand in PR 4186: "red was a must fix as red is universal for error".
- Error, required-field `*`, failed-result and danger colors stay `$color_red`, and so do dark-red status fills (`#902828` on `.registration_cancelled_or_denied` and `.order_replaced`; it had become the maroon `$color_orange_8`). Do not use `$color_txt_error` for this: it currently points at `$color_orange_7`.
- Greys and muted text (`#908787`, `#a09a9a`, and the faded `#d67d7d` on a disabled menu link) go to `$color_black_N`, never to the orange or blue ramps.
- Stay in the same hue family. A small shift inside one family (one blue for another) is fine; red to orange, grey to orange, or purple to blue is not. If nothing in the family fits, keep the raw hex and say so in the PR.
- After the swap, grep the changed files for leftover hex and named colors, `!important` ones included (`a.admin_only` kept `#ec312a` through the whole conversion). In the PR description, list every mapping that changes the hue family (old value, new variable, selector) so the reviewer does not have to find it on screen.
- After a colour swap or theme change, check contrast on every changed text and icon colour against its real background (Edge DevTools colour picker shows the ratio): at least 4.5:1 for normal text, 3:1 for large text and meaningful icons. A new variable that fails is a finding even when it is in the right hue family; list each failing pair (selector, foreground, background, ratio) in the PR description. Then Tab through the changed screens to confirm focus is still visible (Phong, 2026-10-27).
- Change the `.scss` source and rebuild the compiled `.css` / `.min.css`; commit both, as PR 4186 did.


## Learned from PR reviews (PRs closed 2026-01-03 to 2026-11-17)

Each bullet ends with *(idea: who raised it; fixed by: PR author; PR, ticket, date)*. The full trace for every source thread (cause, what the fix diff actually did) is in `.claude/knowledge/pr-lessons-2026/frontend_log.md`; points that contradict an older rule above are listed in `frontend_conflicts.md` and are not applied until Phong decides. Where two PRs disagreed, the later PR won.

#### Shared classes

- Never change a widely shared class or shared partial for one page (`.uniform_control_width`, `.modal_message`, last-column alignment in `_webGrid.scss`); add a separate class or a utility on that page (`.uniform_control_width_overflow_hidden`). *(idea: Lam Nguyen & Brett Changus & Jonathon Fischer; fixed by: Dmitrii Zaraev & roman.y; PR 4528 ELO-3583 2026-07-17; also PR 3945 ELO-4299 2026-03-11; PR 3621 ELO-4299 2026-01-05)*
- Target grid columns by a semantic class (`th.money`), never `:nth-child(n)`; numeric non-currency columns (ticket Quantity) get `integer`, not `money`. *(idea: Brett Changus & Jonathon Fischer; fixed by: roman.y; PR 4158 ELO-4523 2026-04-22; also PR 4087 ELO-4523 2026-04-15)*
- Do not write a new rule that sets one property a Bootstrap utility already sets (`text-start`, `my-3`, `mt-2`), and do not repeat `text-align: left` on elements already left-aligned. *(idea: Brett Changus; fixed by: roman.y; PR 3945 ELO-4299 2026-03-11; also PR 3804 ELO-4357 2026-03-05)*

#### Colours and vendor styles

- Colour variables live in `_variables.scss` only, never declared inside a component partial (`$password-toggle-icon-color` in `_password-toggle.scss`); new SCSS uses an existing variable (`$color_brand_blue`) instead of a hex literal. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4827 ELO-4663 2026-09-19; also PR 4463 ELO-4305 2026-06-25)*
- Never edit vendor Font Awesome files; fix FA7 icons in our SCSS (circled icons: `width: 1em` or `--fa-width`, since FA7 defaults to `1.25em`). *(idea: Lam Nguyen (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 4523 ELO-4569 2026-07-03)*

#### Structure and cleanup

- Attendee page styles go into the attendee SCSS (`attendee-styles.scss`), never an inline `<style>` block in the `.cshtml`. *(idea: Jonathon Fischer; fixed by: roman.y; PR 3668 ELO-4196 2026-02-11)*
- Nest selectors to mirror the component's DOM (`.webgrid-scroll-wrapper { .webgrid-scroll { … } }`) instead of flat repeated selectors, and check after editing that top-level rules have not drifted into an extra indent level. *(idea: Lam Nguyen & Brett Changus; fixed by: Brett Changus & roman.y; PR 4198 ELO-4357 2026-04-28; also PR 3668 ELO-4196 2026-02-11; PR 3634 ELO-4339 2026-01-14)*
- Delete a class from the SCSS in the same change when its last use goes (`.fake_button` in `_portal.scss`), and delete rule blocks that hold only comments. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Sandeep Jolly & roman.y; PR 4393 ELO-4564 2026-06-09; also PR 4140 ELO-4357 2026-04-24)*
- Name new utility classes in the existing style (`semi-strong` for font-weight 500), not ad hoc (`less_strong`). *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4586 ELO-4318 2026-08-17)*
