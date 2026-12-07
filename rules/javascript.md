---
paths:
  - "**/Scripts/**/*.js"
  - "**/*.cshtml"
---

# JavaScript (ef team)

Team conventions from real PR review threads (Jonathon Fischer, Dmitrii Zaraev, Sandeep Jolly, Lam Nguyen). For conventions only new or changed lines count; old code is left alone unless the change touches it. Correctness rules apply to every line the change reads or produces.

## JavaScript

- Declare variables that are never reassigned with `const` in new code. Existing `var` lines stay untouched.
- A form id is a C# `const` at the top of the view's `@{ }` block, used by the markup and the script: `const string formId = "PostsFormId";`, `Html.BeginForm(null, null, FormMethod.Post, new { id = formId })`, `$('#@formId')` (Dmitrii, PR 4853; as in `CheckInAppOptions`, `UpdateContact`, `PublishEvent`). This replaces the earlier "plain strings only" rule from ELO-4421. Any other element the script drives (an Export link, a button) gets the same treatment: its id is a C# `const` in the `@{ }` block (`const string exportSurveyResponsesLinkId = "ExportSurveyResponsesLinkId";`), used by the markup (`id="@exportSurveyResponsesLinkId"`) and the selector (`$('#@exportSurveyResponsesLinkId').on('click', …)`); inside the handler use `$(this)`. Do not create jQuery `const` variables (`const $exportSurveyResponses = $('#…')`) in the page's `$(function () { … })` (Jonathon, PR 4860, 2026-10-13; Phong decided 13/Oct/2026). Supersedes: PR 4853 (Dmitrii): look an element up once into a jQuery `const` and reuse it.
- Never select by a class or another common selector to drive logic (`$('.webGrid')`, `$('.post_photo_link')`). Modals, drawers and partials injected into the page carry the same classes, now or later. Scope to the page's own id: `$(document).on('click', '#PostsGridId .post_photo_link', …)`, `$('#PostsGridId .post_photo_link')` (Dmitrii, PR 4853). Delegate from `document` or a container that survives the WebGrid ajax refresh.
- Do not copy the empty `function webgridCallback() { }` stub. When there is nothing to refresh after a WebGrid ajax update, drop the function and the `ajaxUpdateCallback:` argument of `new WebGrid(...)`, then check that sort, paging, page size and search still work (Dmitrii, PR 4853).
- Bind events with `.on('click', ...)`; `.click(...)` is deprecated.
- A function with a long list of `true` / `false` parameters takes one options object instead, merged over defaults with `$.extend`: `summernoteInit(elementId, { height: 150, showEventFields: false, ... })`. Every call site writes out every option, in the order of the old parameter list, so the reader sees what each flag is for.
- Summernote: when adding a menu, gate it with a new flag and keep every other editor identical to live. Moving items between dropdowns must not remove them from editors that had them; check each `summernoteInit` call site.
- A new flag goes next to the flags it belongs with, and flag order follows the order of the toolbar items on the editor. A button factory returns `null` when none of its flags is set, so the toolbar never gets an empty dropdown.
- Bind dropdown items with one delegated handler on the container (`$dropdown.on('click', '.dropdown-item', ...)`) instead of a handler per item.

- Names a human can read (Phong, 2026-10-28; full rule in `csharp.md` "Code a human can read"): variables say what they hold in business terms (`$selectedSessionRows`, `remainingSeatsCount`), never `data`, `res`, `obj`, `tmp`, `el2`; callback parameters name the item (`function (session)`, `(index, row)`) except in a one-line arrow; an AJAX response is named for what it carries (`saveResult`, `sessionsResponse`).


## Learned from PR reviews (PRs closed 2026-01-03 to 2026-11-17)

Each bullet ends with *(idea: who raised it; fixed by: PR author; PR, ticket, date)*. The full trace for every source thread (cause, what the fix diff actually did) is in `.agents/knowledge/pr-lessons-2026/frontend_log.md`; points that contradict an older rule above are listed in `frontend_conflicts.md` and are not applied until Phong decides. Where two PRs disagreed, the later PR won.

#### Correctness and security

- Never build DOM with `innerHTML` or string concatenation from data (organization or event names, even from our own AJAX response); use `.text()` and `document.createTextNode`. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4062 ELO-4466 2026-04-25)*
- In an AJAX success handler, check the response is JSON; when it is not (HTML redirect after the session expired) show `strings.GeneralError` and reload only after the user closes the message. The error callback shows the same and re-enables the button. *(idea: Dmitrii Zaraev (raised), Jonathon Fischer (solution); fixed by: Lam Nguyen; PR 4800 ELO-4476 2026-09-17)*
- Never name a page's grid instance `WebGridMethods` (it overwrites the global constructor and breaks paging after an AJAX reload); name it by its grid (`discountWebGridMethods`, `exhibitorLeadsWebGridMethods`). *(idea: Brett Changus & Sandeep Jolly; fixed by: roman.y; PR 3668 ELO-4196 2026-02-11; also PR 3694 ELO-4432 2026-01-07)*
- Every WebGrid with an action-button dropdown calls `addWebgridDropDownMethods` (`webgrid.js`) after render, or the Bootstrap 5 menu is clipped inside the grid. *(idea: Sandeep Jolly (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 4247 ELO-4555 2026-05-01)*
- Register a namespaced handler (`$doc.off('change.pdAgendaLayout').on(...)`) in one place only; a second `off/on` later in the page silently replaces the first. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4512 ELO-4578 2026-06-30)*
- When a view has two similar upload controls, wire each control's upload and delete callbacks to its own hidden field (`DisplayedSchedulePdfFilename` vs `CustomPdfForAgendaFilename`). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4512 ELO-4578 2026-06-30)*
- Ids in selectors are case-sensitive: copy them exactly, use one casing per view (`TotpSetupDiv`, `TotpSetupCloseButton`), and after copying a view rename every id its script toggles (no leftover `#publishEventSubmitId`). *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Jonathon Fischer & Lam Nguyen; PR 4564 ELO-4075 2026-07-16; also PR 4411 ELO-4503 2026-06-09; PR 4360 ELO-4525 2026-05-21)*
- Never write a doubled form selector (`'#formId #formId .editor-field'`); it matches nothing and silently skips the enable/disable logic. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4586 ELO-4318 2026-08-17)*
- Post an empty search box as an empty value, never the string `"null"`, or the server filters on the text "null". *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4528 ELO-3583 2026-07-17)*
- Convert values with `Number(...)` before a strict comparison when callers may pass strings (`get12Hour`: `'0' === 0` is false, so 12:00 AM showed as 0:00 AM). *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4689 ELO-3571 2026-08-17)*
- A React module that calls a function from the parent `.cshtml` checks it first: `if (window.showSuccessDiv) { showSuccessDiv(); return; }` then falls back (`window.location.reload()`). *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer; PR 4753 ELO-4369 2026-09-01)*
- A `load` handler bound on document ready is not a user action: an image that finishes loading late (slow network) fires it again. Never set or save state from it as if the user uploaded. Test such handlers with DevTools Disable cache + Slow 4G. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 5027 ELO-4676 2026-11-13)*
- One save trigger per autosave input: a debounced save plus a `blur` save on the same field saves twice. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 5026 ELO-4676 2026-11-13)*

#### jQuery and AJAX

- Use `.on('submit' | 'change' | 'ajaxComplete', …)` instead of the deprecated `.submit()`, `.change()`, `.ajaxComplete()` shorthands, and `return false` (not bare `return`) when validation fails in a submit handler. *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer; PR 4657 ELO-4621 2026-08-07; also PR 4564 ELO-4075 2026-07-16; PR 4476 ELO-4464 2026-06-23; also PR 4921 ELO-4626 2026-11-06; also PR 4860 ELO-4615 2026-10-13)*
- Use `$.post` for a plain form POST instead of `$.ajax({ type: this.method, … })`, and never pass `cache: false` to a POST (it only affects GET and HEAD). *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Jonathon Fischer & Lam Nguyen; PR 4564 ELO-4075 2026-07-16; also PR 4463 ELO-4305 2026-06-25)*
- Set several attributes on one selection in one call: `$('#attendeeTickets select').attr({ readonly: true, disabled: true })`. *(idea: Brett Changus; fixed by: Jonathon Fischer; PR 3920 ELO-4303 2026-03-04)*
- Limit a number field's range with an inputmask on the field instead of custom clamp code in JS or C#. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 5027 ELO-4676 2026-11-13; also PR 4860 ELO-4615 2026-10-13)*

#### Structure and globals

- Wrap shared scripts in an IIFE that exposes one namespace object (`window.PasswordRequirements = { init }`); name globals in full (`window.PageDesign`, not `window.PD`). *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Lam Nguyen & roman.y; PR 4583 ELO-3765 2026-07-30; also PR 4095 ELO-4236 2026-04-28)*
- Do not re-init widgets with a document-wide `MutationObserver`; init on DOM ready and on `$(document).on('ajaxComplete')` for html responses only, behind an idempotent guard (`data-pr-init`). *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4583 ELO-3765 2026-07-30)*
- Put external URLs and version-pinned values in a named `const` at the top of the file with a comment on when to update it (`BOOTSTRAP_BUNDLE_CDN_URL`). *(idea: Brett Changus; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- A script never wraps an element in a div that reuses the wrapped element's class; give the wrapper its own class matching the SCSS, or make the existing container scroll. *(idea: Brett Changus; fixed by: roman.y; PR 3634 ELO-4339 2026-01-14)*
- Reference an element through an id const declared like `formId` (`$('#@ExportSurveyResponsesLinkId')`), not a jQuery object stored in a const in the main function. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-13)*
- Functions of a partial that is loaded into a parent page stay inside its `$(function () { ... })`, so they cannot clash with the parent page's functions. *(idea: Dmitrii Zaraev; fixed by: Dmitrii Zaraev; PR 4875 ELO-4652 2026-10-12)*

#### Style and cleanup

- Always brace `if` bodies on their own lines in JavaScript, even a lone `return;`. *(idea: Jonathon Fischer; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28; also PR 3634 ELO-4339 2026-01-14)*
- Name a UI toggle function after everything it toggles (`toggleAttendanceCertificateAvailabilityAndFeedbackOptionsUi`), declare variables next to their use, and call a statement once after an `if/else` instead of in both branches. *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Jonathon Fischer & Lam Nguyen; PR 4657 ELO-4621 2026-08-07; also PR 4703 ELO-4413 2026-08-24)*
- Write names in full words: `$submitButton` / `#SubmitButton`, not `$submitBtn`. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4800 ELO-4476 2026-09-17)*
- Remove `console.log` lines, functions and calls that toggled an element the PR removed (`toggleSendTestTransactionButton`), and class names nothing styles (`drodown-style`) before opening the PR. *(idea: Lam Nguyen & Dmitrii Zaraev (raised), Phong Tran (solution); fixed by: Jonathon Fischer & Phong Tran; PR 4786 ELO-4657 2026-09-16; also PR 4626 ELO-4593 2026-08-03; PR 4564 ELO-4075 2026-07-16)*
