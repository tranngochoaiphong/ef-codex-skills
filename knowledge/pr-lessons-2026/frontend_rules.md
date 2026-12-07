## Razor views

### Security and money

- Never round-trip calculated amounts (`DeficitAmount`, `DeficitFee`, `TotalDeficitChargeAmount`) or permission flags (`CanOverrideLinkedUsage`) through `@Html.HiddenFor`; the POST action recomputes them. A hidden field can be edited in the browser. *(idea: Jonathon Fischer; fixed by: Lam Nguyen & Dmitrii Zaraev; PR 4728 ELO-4514 2026-08-26; also PR 3648 ELO-4377 2026-01-09)*
- Put user or external text into an inline JS string with `@Html.Raw(HttpUtility.JavaScriptStringEncode(x))` (`onclick="selectCampaign('…')"`); a name like "Founder's Day" breaks the handler. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4392 ELO-4557 2026-06-11)*
- HTML-encode any message built from exception text before `Response.Write` (`HttpUtility.HtmlEncode(errorMessage)`, as in `_EventPageEmbedLayout`). *(idea: Lam Nguyen; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28)*
- Render `@Html.AntiForgeryToken()` only inside the form that posts to the `[ValidateAntiForgeryToken]` action; for AJAX read the token from a form that is actually on the page. A token outside any form is never sent. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4045 ELO-4503 2026-04-07)*
- An Admin `_Menu.cshtml` visibility condition matches the target action's `EventleafAuthorize` roles (Taxpayer Verifications: `isCloudManagerOrHigher || isCloudAccountant`, not `isCloudAdmin`). *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- Pass the event/report currency (`Model.Currency`) to `PaymentHelper.FormatAmountWithCurrencyForDisplay`; any other value (e.g. `discount.DiscountMethod`) silently falls back to USD. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 3850 ELO-4469 2026-02-20)*

### View model and data flow

- Views never read `Session`. Put the flag on the view model, name it after where it is set (`OpenedFromManageRegistrationController`, not `IsNewManageRegistrationMode`), and add `@Html.HiddenFor` for it when it must survive the POST. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 3648 ELO-4377 2026-01-09)*
- Pass result messages and view state through view model properties, never `ViewBag.ActionMessage` / `ViewBag.ActionResult`. Create a dedicated view model (`RemoveBillToAccountViewModel` with `IsRemovalBlocked`, `ActionMessage`) instead of growing a shared one. *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Lam Nguyen & Dmitrii Zaraev; PR 4728 ELO-4514 2026-08-26; also PR 3648 ELO-4377 2026-01-09)*
- Branch on an explicit bool from the view model (`Model.PayoutOrBankBlocked`), not on `Model.PayoutBlockedReason != null`. *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4821 ELO-4481 2026-09-18)*
- Compute data such as custom column mappings (`RegistrationFormHelper.GetCustomColumnNameToCaptionMapping`) in the controller; the view only reads `Model.CustomColumnMapping`. *(idea: Brett Changus; fixed by: Jonathon Fischer; PR 3888 ELO-4196 2026-02-25)*
- A modal form that posts back a `PartialView` reports errors with `ModelState.AddModelError` and `@Html.ValidationSummary(true)` in the view, not a `Json` failure the view never handles. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4626 ELO-4593 2026-08-03)*
- No `[RequiredIf]` on a bool acknowledge checkbox (it has no effect): check it in the POST action and keep the submit button disabled until it is ticked, like `AcknowledgeTestTransactionReceived` in `VerifyProcessorTestTransaction.cshtml`. *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4728 ELO-4514 2026-08-26)*
- Overriding an input id (`new { id = … }`) does not change its `name`; keep `@Html.ValidationMessageFor(m => m.Prop)`, never `@Html.ValidationMessage(customId)`, or the required message never appears. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4586 ELO-4318 2026-08-17)*

### Localization

- Every attendee-facing string in Attendee-area and event pages comes from `strings.resx` (`@strings.Close`, `@strings.DownloadSchedule`), including "should never happen" branches. Never literal English or `UntranslatedStrings` there; look for an existing key first. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer & Dmitrii Zaraev; PR 4512 ELO-4578 2026-06-30; also PR 4098 ELO-4519 2026-04-09; PR 3648 ELO-4377 2026-01-09)*
- Name resx keys after the message's meaning (`SomeRegistrationsCouldNotBeCancelled`), never numbered parts (`AttendeeInformationUpdated2`). Write one whole sentence per key with `{0}` placeholders; never assemble a sentence from fragments, word order differs by language. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 3648 ELO-4377 2026-01-09)*
- Organizer, Account and Admin views hard-code one-off English in the `.cshtml`: no single-use `UntranslatedStrings` entry and no `[Display(Name = …)]` on the view model for a label, so the visible text shows up in the view diff. *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Lam Nguyen; PR 4045 ELO-4503 2026-04-07; also PR 3641 ELO-4395 2026-01-09)*

### Ids, forms and modals

- Ids are unique per page: two forms never share an id (copied `SiteMaintenanceForm`), an inner div never reuses the form id, and no id repeats (`organizationUrlId` x3). jQuery silently takes the first match. *(idea: Lam Nguyen; fixed by: Jonathon Fischer & Sandeep Jolly & Dmitrii Zaraev; PR 4476 ELO-4464 2026-06-23; also PR 4393 ELO-4564 2026-06-09; PR 3922 ELO-3863 2026-04-22)*
- Prefer `Html.IdFor` ids. Only when a modal opens over a page bound to the same view model (`UpdateGuestRegistrationType` over `UpdateRegistrationType`) give its inputs custom ids, point labels at them, and prefix every selector with `#@formId`; label `for` cannot be scoped by form. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4586 ELO-4318 2026-08-17)*
- A partial that can render several times on one page (`_PlainWebgridTextSearch`) builds its ids from `Guid.NewGuid()` and selects by those ids, never by random-numbered classes; name the variables `unique…`. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4528 ELO-3583 2026-07-17)*
- A shared viewer opened from several pages (NameBadgeDesigner / badge preview) takes `callbackFormId` and `callbackFunction` and updates `@callbackFormId #printPreviewPage`, never a single global id, or it refreshes the parent page instead of the modal. *(idea: Lam Nguyen (raised), Dmitrii Zaraev (solution); fixed by: Dmitrii Zaraev; PR 4586 ELO-4318 2026-08-17)*
- Give every modal close button its own id (`DeleteNoSessionPollsCloseButton`), even when unused yet, and close a modal from script by that id; never `$('.btn-close').click()`, which clicks every close button on the page. *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer; PR 4645 ELO-4613 2026-08-04; also PR 4564 ELO-4075 2026-07-16)*
- A Bootstrap modal has exactly one `.modal-body`; switch states (confirm, codes) with inner divs inside that one body and form. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4411 ELO-4503 2026-06-09)*
- A Bootstrap modal rendered inside a drawer is moved with `$modal.appendTo(document.body)` before `show`, with a comment saying why (the drawer's stacking context puts the backdrop over it). *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4632 ELO-4504 2026-08-07)*
- A modal that shows `.action_successful_message_div` renders it in the same view with `HtmlHelperExtension.GetActionSuccessfulMessageDivHtml(...)`, worded for that action ("Scores Cleared", not a copied "Score Recalculated"). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4476 ELO-4464 2026-06-23)*
- Lists in a modal use the client-side `paginated_list`, which needs the full data set loaded up front (no WebGrid paging); loading every Salesforce campaign there is intended. *(idea: Lam Nguyen (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 4392 ELO-4557 2026-06-11)*

### WebGrid

- WebGrid column names are `nameof(RowViewModel.Property)` (`grid.Column(nameof(UserGridRowViewModel.LastLogin), …)`); a string that does not match the row property breaks sorting. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer & roman.y; PR 4687 ELO-4497 2026-08-17; also PR 3668 ELO-4196 2026-02-11)*

### Event page and Page Design

- In `_EventPageThemeStyles.cshtml`, emit the global typography CSS before the per-section CSS (both use `!important`, so order decides), and never use a section variable (`@speakersPlaceholderBg`) in a rule shared by all sections. *(idea: Lam Nguyen (raised), Jonathon Fischer (solution) & Sandeep Jolly; fixed by: Jonathon Fischer & roman.y; PR 4267 ELO-4236 2026-05-05; also PR 4245 ELO-4236 2026-04-30)*
- Build padding, margin and border-radius CSS with `DesignHelper.PaddingValues.ToCss(...)`, not repeated `string.Format("padding: {0}px …")` in the view. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4781 ELO-4649 2026-09-09)*
- Do not wrap event page section partials in extra container divs in `EventPage.cshtml`; the alternating section background relies on the sections being siblings. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4512 ELO-4578 2026-06-30)*
- On the Design page, save a field through the existing `.InlineEditor({ afterSaveCallback: updatePreview })` like its neighbours, never a one-off `$.validator.unobtrusive.parse` + `valid()` + `saveFormData` branch. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4542 ELO-4562 2026-07-09)*
- Never emit two `style` attributes on one element (the browser drops the second); build one string (`string.Concat`) and render `style="@x"`. Null-check helper output (`HtmlColorHelper.ConvertHexColorToRgbaColor`) before putting it into inline CSS. *(idea: Lam Nguyen; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28)*
- The mobile navbar in `_AttendeePageHeader` lists the same items and `alternateActionNames` as `AttendeePageMenu`; add a new attendee action to both. *(idea: Lam Nguyen; fixed by: Sandeep Jolly; PR 4387 none 2026-05-21)*

### Layouts and bundles

- Layouts load CSS/JS through the project bundles (`@Styles.Render("~/Content/bootstrap")`, `@Scripts.Render("~/bundles/jquery")`), never CDN links, and never two versions of one library (Font Awesome 5 and 6). *(idea: Brett Changus; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- Never add page-specific bundles to `_CommonHead.cshtml` (every page, before jQuery). A small idempotent script needed on many pages (password toggle/requirements) goes into `~/bundles/commonHelpers` rather than a bundle each page must remember. *(idea: Jonathon Fischer & Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4827 ELO-4663 2026-09-19; also PR 4583 ELO-3765 2026-07-30)*
- Explain a conditional script or bundle include with an `@* *@` comment (`@if (!isEmbedded)` around `~/bundles/showMoreExtension` because the embed layout loads it after jQuery); a bare condition reads as a bug. *(idea: Brett Changus; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- Write plain `<script>`, no `type="text/javascript"`, and delete ReSharper comments (`// ReSharper disable once …`) from copied view scripts. *(idea: Dmitrii Zaraev & Brett Changus; fixed by: Lam Nguyen & Jonathon Fischer & roman.y; PR 4716 ELO-4579 2026-08-24; also PR 3888 ELO-4196 2026-02-25; PR 3668 ELO-4196 2026-02-11)*

### Bootstrap 5 markup

- Bootstrap 5 classes only: `text-start` / `text-end` replace `text-left` / `text-right` (never both); `.btn-close` with no `&times;` replaces `.close`, also in HTML built in strings and in selectors like `$(".close")`. *(idea: Lam Nguyen (raised), Brett Changus (solution) & Brett Changus; fixed by: Brett Changus & roman.y; PR 4198 ELO-4357 2026-04-28; also PR 4068 ELO-4402 2026-04-09; PR 3804 ELO-4357 2026-03-05)*
- When no Bootstrap utility fits, add a named class in the area's SCSS (`waiting_list_button`, `login_secondary_action` in `_activation_email.scss`) instead of repeating inline styles; copy a standard dialog's markup (`AcknowledgeDeficitChargeForRefund.cshtml`) without its old inline styles. *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer & Lam Nguyen; PR 4675 ELO-4629 2026-08-12; also PR 4045 ELO-4503 2026-04-07; PR 3641 ELO-4395 2026-01-09)*
- A disabled list item is `<a class="disabled">` without `href="#"`. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4703 ELO-4413 2026-08-24)*

### Razor code style

- In Razor code blocks, put every `if` body on its own braced lines (no `if (...) return x;`), put `&&` / `||` at the start of continuation lines (find with ` &&\r?\n`), and break long ternaries with leading `?` and `:`. *(idea: Jonathon Fischer & Lam Nguyen; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28)*
- Break a long helper call inside markup one argument per line inside `@( … )` (`GetStatusMessage`). *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4703 ELO-4413 2026-08-24)*
- Never end a Razor helper call with `;` (`@Html.ValidationSummary(true);`): the semicolon is rendered as text. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4476 ELO-4464 2026-06-23)*
- Name view booleans as plain predicates (`showFooterLogo`, `doesTicketsSectionHaveAnyPadding`), no `should` prefix; declare a local right before the code that uses it. *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Phong Tran & roman.y; PR 4793 ELO-4361 2026-09-10; also PR 4095 ELO-4236 2026-04-28)*
- Text rendered several times in a view (`*@strings.EventSoldOut.ToUpper()*`) is built once into a variable (`soldOutLabelString`) and reused. *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer; PR 4675 ELO-4629 2026-08-12)*

## JavaScript

### Correctness and security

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

### jQuery and AJAX

- Use `.on('submit' | 'change' | 'ajaxComplete', …)` instead of the deprecated `.submit()`, `.change()`, `.ajaxComplete()` shorthands, and `return false` (not bare `return`) when validation fails in a submit handler. *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer; PR 4657 ELO-4621 2026-08-07; also PR 4564 ELO-4075 2026-07-16; PR 4476 ELO-4464 2026-06-23)*
- Use `$.post` for a plain form POST instead of `$.ajax({ type: this.method, … })`, and never pass `cache: false` to a POST (it only affects GET and HEAD). *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Jonathon Fischer & Lam Nguyen; PR 4564 ELO-4075 2026-07-16; also PR 4463 ELO-4305 2026-06-25)*
- Set several attributes on one selection in one call: `$('#attendeeTickets select').attr({ readonly: true, disabled: true })`. *(idea: Brett Changus; fixed by: Jonathon Fischer; PR 3920 ELO-4303 2026-03-04)*

### Structure and globals

- Wrap shared scripts in an IIFE that exposes one namespace object (`window.PasswordRequirements = { init }`); name globals in full (`window.PageDesign`, not `window.PD`). *(idea: Dmitrii Zaraev & Jonathon Fischer; fixed by: Lam Nguyen & roman.y; PR 4583 ELO-3765 2026-07-30; also PR 4095 ELO-4236 2026-04-28)*
- Do not re-init widgets with a document-wide `MutationObserver`; init on DOM ready and on `$(document).on('ajaxComplete')` for html responses only, behind an idempotent guard (`data-pr-init`). *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4583 ELO-3765 2026-07-30)*
- Put external URLs and version-pinned values in a named `const` at the top of the file with a comment on when to update it (`BOOTSTRAP_BUNDLE_CDN_URL`). *(idea: Brett Changus; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- A script never wraps an element in a div that reuses the wrapped element's class; give the wrapper its own class matching the SCSS, or make the existing container scroll. *(idea: Brett Changus; fixed by: roman.y; PR 3634 ELO-4339 2026-01-14)*

### Style and cleanup

- Always brace `if` bodies on their own lines in JavaScript, even a lone `return;`. *(idea: Jonathon Fischer; fixed by: roman.y; PR 4095 ELO-4236 2026-04-28; also PR 3634 ELO-4339 2026-01-14)*
- Name a UI toggle function after everything it toggles (`toggleAttendanceCertificateAvailabilityAndFeedbackOptionsUi`), declare variables next to their use, and call a statement once after an `if/else` instead of in both branches. *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Jonathon Fischer & Lam Nguyen; PR 4657 ELO-4621 2026-08-07; also PR 4703 ELO-4413 2026-08-24)*
- Write names in full words: `$submitButton` / `#SubmitButton`, not `$submitBtn`. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4800 ELO-4476 2026-09-17)*
- Remove `console.log` lines, functions and calls that toggled an element the PR removed (`toggleSendTestTransactionButton`), and class names nothing styles (`drodown-style`) before opening the PR. *(idea: Lam Nguyen & Dmitrii Zaraev (raised), Phong Tran (solution); fixed by: Jonathon Fischer & Phong Tran; PR 4786 ELO-4657 2026-09-16; also PR 4626 ELO-4593 2026-08-03; PR 4564 ELO-4075 2026-07-16)*

## SCSS

### Shared classes

- Never change a widely shared class or shared partial for one page (`.uniform_control_width`, `.modal_message`, last-column alignment in `_webGrid.scss`); add a separate class or a utility on that page (`.uniform_control_width_overflow_hidden`). *(idea: Lam Nguyen & Brett Changus & Jonathon Fischer; fixed by: Dmitrii Zaraev & roman.y; PR 4528 ELO-3583 2026-07-17; also PR 3945 ELO-4299 2026-03-11; PR 3621 ELO-4299 2026-01-05)*
- Target grid columns by a semantic class (`th.money`), never `:nth-child(n)`; numeric non-currency columns (ticket Quantity) get `integer`, not `money`. *(idea: Brett Changus & Jonathon Fischer; fixed by: roman.y; PR 4158 ELO-4523 2026-04-22; also PR 4087 ELO-4523 2026-04-15)*
- Do not write a new rule that sets one property a Bootstrap utility already sets (`text-start`, `my-3`, `mt-2`), and do not repeat `text-align: left` on elements already left-aligned. *(idea: Brett Changus; fixed by: roman.y; PR 3945 ELO-4299 2026-03-11; also PR 3804 ELO-4357 2026-03-05)*

### Colours and vendor styles

- Colour variables live in `_variables.scss` only, never declared inside a component partial (`$password-toggle-icon-color` in `_password-toggle.scss`); new SCSS uses an existing variable (`$color_brand_blue`) instead of a hex literal. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4827 ELO-4663 2026-09-19; also PR 4463 ELO-4305 2026-06-25)*
- Never edit vendor Font Awesome files; fix FA7 icons in our SCSS (circled icons: `width: 1em` or `--fa-width`, since FA7 defaults to `1.25em`). *(idea: Lam Nguyen (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 4523 ELO-4569 2026-07-03)*

### Structure and cleanup

- Attendee page styles go into the attendee SCSS (`attendee-styles.scss`), never an inline `<style>` block in the `.cshtml`. *(idea: Jonathon Fischer; fixed by: roman.y; PR 3668 ELO-4196 2026-02-11)*
- Nest selectors to mirror the component's DOM (`.webgrid-scroll-wrapper { .webgrid-scroll { … } }`) instead of flat repeated selectors, and check after editing that top-level rules have not drifted into an extra indent level. *(idea: Lam Nguyen & Brett Changus; fixed by: Brett Changus & roman.y; PR 4198 ELO-4357 2026-04-28; also PR 3668 ELO-4196 2026-02-11; PR 3634 ELO-4339 2026-01-14)*
- Delete a class from the SCSS in the same change when its last use goes (`.fake_button` in `_portal.scss`), and delete rule blocks that hold only comments. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Sandeep Jolly & roman.y; PR 4393 ELO-4564 2026-06-09; also PR 4140 ELO-4357 2026-04-24)*
- Name new utility classes in the existing style (`semi-strong` for font-weight 500), not ad hoc (`less_strong`). *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 4586 ELO-4318 2026-08-17)*
