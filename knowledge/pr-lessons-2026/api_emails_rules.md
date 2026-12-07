## API

### App sign-in and credentials

- Every endpoint that issues an app credential (sign-in and two-factor actions in `CheckInApiV1Controller`, `GuideApiV4Controller`, `LeadRetrievalApiV2Controller`) rejects an SSO app credential sent in the Password field: `MobileSsoCredentialHelper.LooksLikeSsoCredential` → `InvalidCredentials`. Do not rely on `AreCredentialsValid`; otherwise a credential renews itself forever without the second factor. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4856 ELO-4656 2026-10-03)*
- When validating an app credential, decide cloud-user handling from the credential's own customer slot (`customerId == MobileSsoCredentialHelper.CloudUserCredentialCustomerId`), then confirm the user is still a cloud user and return `AccessDenied` if not. A fresh `IsCloudUser` lookup alone ignores what the credential was issued for. *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4735 ELO-4650 2026-08-28)*
- Normalize input (`Trim`) inside the shared check and parser (`MobileSsoCredentialHelper.LooksLikeSsoCredential`, the credential parser), not at each calling controller, so one caller that forgets cannot let untrimmed input slip past. *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4735 ELO-4650 2026-08-28)*

### Result codes and response shape

- `ResultCodes` are generic across all calls: do not add a value for one call's failure (the removed `NonCompliantPassword`). Return the generic code (`InvalidParameter`) with the specific text in the error message, and check the old app's branch for that code (`InvalidCode` made Guide show its built-in 6-character message). *(idea: Brett Changus; fixed by: Jonathon Fischer; PR 4705 ELO-4640 2026-08-19)*
- `ResultCode` says whether the request ran: `Success`, or `GeneralError` on an exception or unexpected null (prefer it to `DatabaseError`). Business states such as "certificate not available yet" go in the response data, not in `ResultCodes` (`GetAttendanceCertificate`; `NotAvailable` was removed). *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4703 ELO-4413 2026-08-24)*
- On a validation failure in a public API helper (`PublicApiDatabaseHelper`), set `ErrorMessage` / `ResultCode` on the result object and return that result; never `return null`, which drops the message the caller must send back. *(idea: Phong Tran; fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08)*
- Serialize an empty collection the same way across one app's endpoints: Check-in `GetMyEventList` and `GetSessionList` both send `Tags: []`, never `null` in one and `[]` in the other (`CheckInApiDatabaseHelper` now falls back to `[]`). *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 3705 ELO-4431 2026-01-17)*

### Shared helpers and endpoints

- When a `GuideApiDatabaseHelper` method shared by the attendee portal and the Guide app needs a new filter for the web page, add it as an optional parameter whose default returns the existing API response, and confirm with the app team before app-facing data changes. *(idea: Sandeep Jolly & Lam Nguyen; fixed by: Lam Nguyen; PR 4398 ELO-4567 2026-05-27)*
- Keep distinct app concepts on distinct endpoints: virtual-session auto check in is `GuideApiDatabaseHelper.AutoCheckInForVirtualSession` (requires the session's `VirtualSessionAutoCheckInOnJoin` plus `CanRegistrantCheckInForSession`), not folded into `SelfCheckIn`. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4409 ELG-407 2026-06-01)*
- In Guide API helpers, load a record by its own id plus `eventId` (`GetPollById(eventId, pollId)` for `UpdatePoll` / `DeletePoll`); the event is the security scope that stops cross-event tampering. Do not add a `SessionId` filter on top, since the session already belongs to the event. *(idea: Phong Tran; fixed by: Jonathon Fischer; PR 4820 ELO-4677 2026-09-17)*

### Public API input and messages

- Trim public API text inputs (Title, FirstName, LastName, ProfileEmail, search fields) before length validation, duplicate checks and saving; turn an empty trimmed email into `null` before `EmailAddressAttribute.IsValid`. A variable named `...Trimmed` must actually be trimmed. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4841 ELO-4644 2026-09-23; also PR 4767 ELO-4644 2026-09-08)*
- Write reusable API error strings with `{0}` for the attribute name (`UntranslatedStrings.ApiErrorAttributeAlreadyExists = "The {0} is already in use"`, formatted with `"name"`), not one string per field, and pass the attribute name, not the value. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08)*

### Logging

- API key filters (`PublicApiKeyAuthorizationAttribute`, `AuthorizedApiKeyAuthorizationAttribute`) log denials as `Public api access denied: <reason>` (e.g. `Subscription expired`), with the masked token (first/last 3 characters kept) plus the matched key's `customerId` and `userId`, so support can still trace the caller. *(idea: Jonathon Fischer; fixed by: Phong Tran & Lam Nguyen; PR 4700 ELO-3505 2026-08-19; also PR 4635 ELO-4610 2026-08-05)*

### CRM integrations

- Push to a CRM through the provider's batch endpoints (HubSpot batch upsert of contacts), not one search plus update call per contact; per-record calls are too slow for imported registrations. *(idea: Sandeep Jolly & Lam Nguyen; fixed by: Jonathon Fischer; PR 4150 ELO-4535 2026-04-18)*
- Match `[JsonProperty]` names to the external API's exact casing (HubSpot returns `"id"`, so `HubSpotResponse` uses `[JsonProperty("id")]`); a wrong case leaves the property unset without an error. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4150 ELO-4535 2026-04-18)*

## Emails

### Bulk and per-recipient loops

- Inside a per-registrant loop never assign to a method parameter (`confirmationCode ??= ...`); compute a per-iteration local (`registrationConfirmationCode`), otherwise every registrant gets the first registrant's confirmation code. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3745 ELO-4303 2026-02-19)*
- When a loop composes emails from a shared details object passed down the call chain (`RegistrationConfirmationEmailDetailsModel`), save the original subject and body and restore them in `finally`; otherwise mutations pile up ("Updated: Updated: Updated: ..." for the third registrant). *(idea: Lam Nguyen & Dmitrii Zaraev; fixed by: Dmitrii Zaraev; PR 3745 ELO-4303 2026-02-19)*
- In bulk email loops, cache per-key lookups in a dictionary (`GetEventEmailDetails` by `registrationTypeId ?? -1`) instead of hitting the database for every registrant. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3745 ELO-4303 2026-02-19)*

### Recipients, money and tokens

- Before queuing a notification to an `AdminAccountSettingsModel` address, return early when that same property is null or empty: the guard checks the property used as `Recipient`. `SendTaxpayerVerificationRequestEmailToCloud` still guards `CloudAdminSubscriptionEmail` but sends to `CloudAdminApprovalEmail` (see conflicts file). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- Format event-level money in emails with the event currency (`FormatAmountWithCurrencyForDisplay(amount, eventEmailDetails.EventCurrency)`), never a hard-coded `Currencies.USD`. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4544 ELO-4075 2026-07-13)*
- A test email merges tokens with the same inputs as the real send (`MergeLinkTokensWithEmailBody(..., sessionId: eventEmailDetails.CheckedIntoSessionId)`), so `Links.SessionFeedback` and `Links.AttendanceCertificates` match the real reminder. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*

### Templates and markup

- Email HTML keeps inline `style` attributes and inline colour values, in each `.Html.cshtml` and in `MailMergeHelper`; do not add a `<style>` block, a shared email stylesheet or a colour lookup from settings. A shared approach would be its own ticket. *(idea: Dmitrii Zaraev & Phong Tran & Jonathon Fischer; fixed by: Phong Tran & Jonathon Fischer; PR 4815 ELO-4666 2026-09-19; also PR 4544 ELO-4075 2026-07-13, PR 4521 ELO-4571 2026-07-06)*
- MSO (Outlook VML) email buttons are 60px high and 310px wide everywhere (`MailMergeHelper`, `MobileAppsHelper`); when concatenating, keep a space between `href='...'` and `style='...'`. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4685 ELO-4582 2026-08-17)*
- Name resource strings for their specific use (`EmailOrSeparator`, not `Or`), so a generic key is not reused where its wording does not fit. *(idea: Dmitrii Zaraev; fixed by: Phong Tran; PR 4815 ELO-4666 2026-09-19)*
