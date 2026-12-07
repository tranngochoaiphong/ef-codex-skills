---
paths:
  - "Jolly.Eventleaf.Api.Models/**"
  - "Jolly.Eventleaf.Api/**"
  - "Jolly.Eventleaf/Controllers/*ApiV*Controller.cs"
  - "Jolly.Eventleaf/Helpers/ApiDatabaseHelpers/**"
---

# API contracts and shared flags (ef team)

Team conventions from real PR review threads (Jonathon Fischer, Dmitrii Zaraev, Sandeep Jolly, Lam Nguyen). For conventions only new or changed lines count; old code is left alone unless the change touches it. Correctness rules apply to every line the change reads or produces.

## API contracts and shared flags (Guide app, Check-in app, portal)

These are correctness rules, not conventions. They came from the 5.1 incident: the server filled `IsCheckedIn` in `GetEventSessionDetail` only when self check in was on (an old shortcut for the self check in button), the Guide app later reused it to gate session feedback, and checked-in attendees were blocked on a live event the day after release.

**Impact pass before every commit (senior habit, applies to any change, not only APIs).** For each column, flag, setting, guard, shared helper, business rule, message or API field you changed or newly depend on, grep the solution and answer:

1. Who else **reads** it (server, `.Threads`, `Api.Models` read by the store apps, views, JS, HTML and Text emails, reports, exports, SQL triggers)?
2. Who else **produces** the same state (UI, import, duplicate session, copy to new event, API, thread manager, Check-in app scan / offline, admin, portal), and what guard sits around each assignment?
3. Did its **meaning** change (default, null vs false, when filled, "currently" vs "ever", timezone)?
4. Is the **same rule** implemented elsewhere (portal, app, server save-time check, report, email, thread), and do they still agree?
5. What about **older things**: live store app builds, rows created before the release, the gap between deploy and Post scripts, queued emails and reminders?
6. Which **settings, clients, roles and reversals** (undo, cancel, check out, duplicate, copy) change the outcome?
7. If it goes wrong, is it **silent**, how many events does it hit, and what does the organizer's workaround cost?

**Backward compatibility when changing an API.** The Guide, Check-in, Lead Retrieval and Desktop apps, and customer integrations on `Jolly.Eventleaf.Api`, are older than the server you deploy.
- Never rename or remove an action (the method name is the URL: `api/guide/v4/{action}`), a parameter (bound by name from the query string), or a request or response property. Add the new one next to it, keep the old one filled with what the **live** app expects, and mark it `// X was replaced by Y; kept for app versions before n` (as in `AttendanceCertificateApiModel`).
- Never change a property's type, nullability, null vs `[]`, or date kind.
- Enums go out as integers: add members only at the end, give new API enums explicit values, and do not return a new `ResultCodes` value to an app that cannot handle it.
- Keeping the name is not enough. Changing when a field is filled or what it means breaks the old app just as hard.
- When the shape must change, add a new action or controller version instead of changing an existing contract.
- Put the old → new field mapping in the PR description and send it to the app developer. Test with the released store build.

Fix what you find in the same PR, and write the non-trivial answers under an "Impact" heading in the PR description with a peer-test line each, so the reviewer and tester see the combinations you thought about.

- A flag on an API or view model (`IsCheckedIn`, `CanAttendeeAttendSession`) has one meaning and is always computed. Never fill it inside an `if` that only one consumer needs; a skipped branch leaves `false`, which reads as a real "no". Use `bool?` or a separate flag when it must be skipped.
- Before new code reads an existing flag, grep every assignment (`\.IsCheckedIn\s*=`) and read the guard around each. If the guard or meaning does not fit, add a dedicated flag (`CanSubmitFeedback`) instead of reusing it.
- "Currently checked in" (`IsCurrentlyCheckedInForSession`) is for things done during the session; "ever checked in" (`HasEverCheckedInForSession`) is for things done after it (feedback, surveys, certificates). A client pre-check uses the same definition the server enforces on save.
- The mobile apps in the stores are older than the server. Every field a live app reads keeps its name, type, meaning and **when it is filled**. A change to `Jolly.Eventleaf.Api.Models`, `GuideApiDatabaseHelper` or an API controller lists in the PR which app fields change and what the live app does with them.
- Editing a line inside an `if` means reviewing the `if`: is the guard still right for every reader of what the block sets?


## Learned from PR reviews (PRs closed 2026-01-03 to 2026-11-17)

Each bullet ends with *(idea: who raised it; fixed by: PR author; PR, ticket, date)*. The full trace for every source thread (cause, what the fix diff actually did) is in `.agents/knowledge/pr-lessons-2026/api_emails_log.md`; points that contradict an older rule above are listed in `api_emails_conflicts.md` and are not applied until Phong decides. Where two PRs disagreed, the later PR won.

#### App sign-in and credentials

- Every endpoint that issues an app credential (sign-in and two-factor actions in `CheckInApiV1Controller`, `GuideApiV4Controller`, `LeadRetrievalApiV2Controller`) rejects an SSO app credential sent in the Password field: `MobileSsoCredentialHelper.LooksLikeSsoCredential` → `InvalidCredentials`. Do not rely on `AreCredentialsValid`; otherwise a credential renews itself forever without the second factor. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4856 ELO-4656 2026-10-03)*
- When validating an app credential, decide cloud-user handling from the credential's own customer slot (`customerId == MobileSsoCredentialHelper.CloudUserCredentialCustomerId`), then confirm the user is still a cloud user and return `AccessDenied` if not. A fresh `IsCloudUser` lookup alone ignores what the credential was issued for. *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4735 ELO-4650 2026-08-28)*
- Normalize input (`Trim`) inside the shared check and parser (`MobileSsoCredentialHelper.LooksLikeSsoCredential`, the credential parser), not at each calling controller, so one caller that forgets cannot let untrimmed input slip past. *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4735 ELO-4650 2026-08-28)*

#### Result codes and response shape

- `ResultCodes` are generic across all calls: do not add a value for one call's failure (the removed `NonCompliantPassword`). Return the generic code (`InvalidParameter`) with the specific text in the error message, and check the old app's branch for that code (`InvalidCode` made Guide show its built-in 6-character message). *(idea: Brett Changus; fixed by: Jonathon Fischer; PR 4705 ELO-4640 2026-08-19)*
- `ResultCode` says whether the request ran: `Success`, or `GeneralError` on an exception or unexpected null (prefer it to `DatabaseError`). Business states such as "certificate not available yet" go in the response data, not in `ResultCodes` (`GetAttendanceCertificate`; `NotAvailable` was removed). *(idea: Brett Changus; fixed by: Lam Nguyen; PR 4703 ELO-4413 2026-08-24)*
- On a validation failure in a public API helper (`PublicApiDatabaseHelper`), set `ErrorMessage` / `ResultCode` on the result object and return that result; never `return null`, which drops the message the caller must send back. *(idea: Phong Tran; fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08)*
- Serialize an empty collection the same way across one app's endpoints: Check-in `GetMyEventList` and `GetSessionList` both send `Tags: []`, never `null` in one and `[]` in the other (`CheckInApiDatabaseHelper` now falls back to `[]`). *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 3705 ELO-4431 2026-01-17)*

#### Shared helpers and endpoints

- When a `GuideApiDatabaseHelper` method shared by the attendee portal and the Guide app needs a new filter for the web page, add it as an optional parameter whose default returns the existing API response, and confirm with the app team before app-facing data changes. *(idea: Sandeep Jolly & Lam Nguyen; fixed by: Lam Nguyen; PR 4398 ELO-4567 2026-05-27)*
- Keep distinct app concepts on distinct endpoints: virtual-session auto check in is `GuideApiDatabaseHelper.AutoCheckInForVirtualSession` (requires the session's `VirtualSessionAutoCheckInOnJoin` plus `CanRegistrantCheckInForSession`), not folded into `SelfCheckIn`. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4409 ELG-407 2026-06-01)*
- In Guide API helpers, load a record by its own id plus `eventId` (`GetPollById(eventId, pollId)` for `UpdatePoll` / `DeletePoll`); the event is the security scope that stops cross-event tampering. Do not add a `SessionId` filter on top, since the session already belongs to the event. *(idea: Phong Tran; fixed by: Jonathon Fischer; PR 4820 ELO-4677 2026-09-17)*

#### Public API input and messages

- Trim public API text inputs (Title, FirstName, LastName, ProfileEmail, search fields) before length validation, duplicate checks and saving; turn an empty trimmed email into `null` before `EmailAddressAttribute.IsValid`. A variable named `...Trimmed` must actually be trimmed. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4841 ELO-4644 2026-09-23; also PR 4767 ELO-4644 2026-09-08)*
- Write reusable API error strings with `{0}` for the attribute name (`UntranslatedStrings.ApiErrorAttributeAlreadyExists = "The {0} is already in use"`, formatted with `"name"`), not one string per field, and pass the attribute name, not the value. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08)*

#### Logging

- API key filters (`PublicApiKeyAuthorizationAttribute`, `AuthorizedApiKeyAuthorizationAttribute`) log denials as `Public api access denied: <reason>` (e.g. `Subscription expired`), with the masked token (first/last 3 characters kept) plus the matched key's `customerId` and `userId`, so support can still trace the caller. *(idea: Jonathon Fischer; fixed by: Phong Tran & Lam Nguyen; PR 4700 ELO-3505 2026-08-19; also PR 4635 ELO-4610 2026-08-05)*

#### CRM integrations

- Push to a CRM through the provider's batch endpoints (HubSpot batch upsert of contacts), not one search plus update call per contact; per-record calls are too slow for imported registrations. *(idea: Sandeep Jolly & Lam Nguyen; fixed by: Jonathon Fischer; PR 4150 ELO-4535 2026-04-18)*
- Match `[JsonProperty]` names to the external API's exact casing (HubSpot returns `"id"`, so `HubSpotResponse` uses `[JsonProperty("id")]`); a wrong case leaves the property unset without an error. *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4150 ELO-4535 2026-04-18)*
