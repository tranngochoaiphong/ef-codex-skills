---
paths:
  - "Jolly.Eventleaf/Helpers/EmailSender.cs"
  - "**/Areas/Email/**"
  - "**/ThreadManagers/**"
---

# Emails (ef team)

Team conventions from real PR review threads (Jonathon Fischer, Dmitrii Zaraev, Sandeep Jolly, Lam Nguyen). For conventions only new or changed lines count; old code is left alone unless the change touches it. Correctness rules apply to every line the change reads or produces.

## Emails (EmailSender and email templates)

- A `Send...Email` method returns what `InsertMessage` / `InsertMessages` returned, never a bare `return true` after the insert. The controller shows "Email has been sent" on that value (Phong).
- `EmailModel(customerId, eventId, ...)`: the `eventId` switches on the event's custom branding for that message. Pass it only when the email is the customer's own event email. Cloud-admin emails sent *to* the customer (chargeback claim, card declined, fee notices) pass `eventId: null` even when they talk about an event, so the message goes out in Eventleaf branding (Jonathon). A reviewer asking "should pass eventId here?" gets that answer.
- HTML and Text templates carry the same facts. If the HTML paragraph shows an amount, a link or a name, the `.Text.cshtml` twin shows it too. Diff the two files side by side before pushing (Phong).
- Dates in payment emails: `Transaction.TransactionDate` is when the attendee paid; `SalesSummary.SalesDate` / `Order.OrderDate` / `Registrant.RegDate` is when they registered. Chargeback and receipt emails want the payment date (Lam: "register Sep 1, pay Sep 15 must not show Sep 1"). `FeePaymentDetailsViewModel.SalesDate` already is the transaction date.
- Customer-facing sentences get a grammar pass: "for your event", "had **a** chargeback claim against it", "Original Transaction" with a space (Lam, Phong). Reviewers do read the prose.
- In a `.Text.cshtml`, the body of an `@if { <text> ... </text> }` block is indented like the `.Html.cshtml` twin: `<text>` one level inside the braces, its lines one level further (`ReminderEmailBodyView.Text.cshtml`). Flat lines at column 0 get "indentation is flat, please reformat" (Lam). The leading spaces reach the plain-text body and the team accepts that.


## Learned from PR reviews (PRs closed 2026-01-03 to 2026-11-17)

Each bullet ends with *(idea: who raised it; fixed by: PR author; PR, ticket, date)*. The full trace for every source thread (cause, what the fix diff actually did) is in `.claude/knowledge/pr-lessons-2026/api_emails_log.md`; points that contradict an older rule above are listed in `api_emails_conflicts.md` and are not applied until Phong decides. Where two PRs disagreed, the later PR won.

#### Bulk and per-recipient loops

- Inside a per-registrant loop never assign to a method parameter (`confirmationCode ??= ...`); compute a per-iteration local (`registrationConfirmationCode`), otherwise every registrant gets the first registrant's confirmation code. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3745 ELO-4303 2026-02-19)*
- When a loop composes emails from a shared details object passed down the call chain (`RegistrationConfirmationEmailDetailsModel`), save the original subject and body and restore them in `finally`; otherwise mutations pile up ("Updated: Updated: Updated: ..." for the third registrant). *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Dmitrii Zaraev; PR 3745 ELO-4303 2026-02-19)*
- In bulk email loops, cache per-key lookups in a dictionary (`GetEventEmailDetails` by `registrationTypeId ?? -1`) instead of hitting the database for every registrant. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3745 ELO-4303 2026-02-19)*

#### Recipients, money and tokens

- Before queuing a notification to an `AdminAccountSettingsModel` address, return early when that same property is null or empty: the guard checks the property used as `Recipient`. `SendTaxpayerVerificationRequestEmailToCloud` still guards `CloudAdminSubscriptionEmail` but sends to `CloudAdminApprovalEmail` (see conflicts file). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- Format event-level money in emails with the event currency (`FormatAmountWithCurrencyForDisplay(amount, eventEmailDetails.EventCurrency)`), never a hard-coded `Currencies.USD`. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4544 ELO-4075 2026-07-13)*
- A test email merges tokens with the same inputs as the real send (`MergeLinkTokensWithEmailBody(..., sessionId: eventEmailDetails.CheckedIntoSessionId)`), so `Links.SessionFeedback` and `Links.AttendanceCertificates` match the real reminder. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- Internal ids (`CustomerId`) are never mail merge tokens. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4837 ELO-4487 2026-10-08)*
- Use the token constants from `MailMergeHelper`, never hard-coded `{{Recipient.FirstName}}`; name a new token like its siblings (`EventSessionSpeakerNamesToken`). *(idea: Jonathon Fischer & Phong Tran; fixed by: Lam Nguyen & Dmitrii Zaraev; PR 4862 ELO-4243 2026-10-07; also PR 4929 ELO-4617 2026-11-04)*
- A new email type sends with its email settings' `FromName`, `FromAddress`, `ReplyToAddress` and `ReplyToName`. *(idea: Phong Tran; fixed by: Dmitrii Zaraev; PR 4837 ELO-4487 2026-10-08)*
- An email sent from an event-based report merges the event fields, and its default template names the event. *(idea: Jonathon Fischer & Phong Tran; fixed by: Lam Nguyen; PR 4862 ELO-4243 2026-10-07)*

#### Templates and markup

- Email HTML keeps inline `style` attributes and inline colour values, in each `.Html.cshtml` and in `MailMergeHelper`; do not add a `<style>` block, a shared email stylesheet or a colour lookup from settings. A shared approach would be its own ticket. *(idea: Dmitrii Zaraev & Phong Tran & Jonathon Fischer; fixed by: Phong Tran & Jonathon Fischer; PR 4815 ELO-4666 2026-09-19; also PR 4544 ELO-4075 2026-07-13, PR 4521 ELO-4571 2026-07-06)*
- MSO (Outlook VML) email buttons are 60px high and 310px wide everywhere (`MailMergeHelper`, `MobileAppsHelper`); when concatenating, keep a space between `href='...'` and `style='...'`. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4685 ELO-4582 2026-08-17)*
- Name resource strings for their specific use (`EmailOrSeparator`, not `Or`), so a generic key is not reused where its wording does not fit. *(idea: Dmitrii Zaraev; fixed by: Phong Tran; PR 4815 ELO-4666 2026-09-19)*
- In a template where nothing else is translated, do not translate one header. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4917 ELO-4702 2026-11-03)*
