---
name: api-backward-compatibility
description: "Check Eventleaf API changes against shipped mobile and desktop clients and customer integrations, including binding, defaults, result codes and shared models."
---

# API backward compatibility

The server ships on its own schedule; the apps ship through the stores weeks later, and attendees do not update on the day. Customer integrations never update unless someone tells them. So for months after a release, **old clients call the new server**. Every change they can see is a contract change, even when the C# compiles and every in-repo caller was updated.

Think like the senior engineer who will get the call from a live event: the question is not "does it build" but "what does the version of the app in an attendee's pocket right now do with this response".

The 5.1 incident is the reference case. `EventSessionDetailModel.IsCheckedIn` kept its name and type, but the live Guide app used it for a feedback gate while the server only filled it when self check in was on. Checked-in attendees were blocked from feedback on a large event the day after release. The field never changed its signature, only its behaviour.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- **Performance**: app endpoints are called by every device at an event; a change that adds a query per item, loads a navigation property in a loop, or grows the response for every call is a finding.
- **Quality**: the contract the live store build reads stays exactly the same (names, types, nullability, when a field is filled, result codes).
- **Stability**: a failure inside the action still returns a valid response with a result code the old app understands; never an HTML error page or an exception.
- **No patches**: after any change to the code under review, run this whole check again on every endpoint and model it touches, not only the field that was fixed.

## Who the clients are (this repo)

| Surface | Route (`App_Start/WebApiConfig.cs`) | Client | Updates |
|---|---|---|---|
| `GuideApiV4Controller` | `api/guide/v4/{action}` | Guide app (attendee), iOS / Android | Store release, users update slowly |
| `CheckInApiV1Controller` | `api/checkin/v1/{action}`, `api/mobileapi/{action}`, `checkin/v1/{action}` | Check-in app (staff, often offline) | Store release; devices at events may be months old |
| `LeadRetrievalApiV2Controller` (+ V1 routes) | `api/leadretrieval/v2/{action}` | Lead Retrieval app (exhibitors) | Store release |
| `DesktopApiV1Controller` | `api/desktop/v1/{action}`, `api/cloudapi/{action}` | Desktop / badge printing app | Installed software, manual updates |
| `Jolly.Eventleaf.Api` project (`PublicApiKey`, `AuthorizedApiKey`, attribute routes) | `[RoutePrefix]` / `[Route]` | Customer integrations, Zapier-style connectors | Never, unless the customer changes their code |
| Models in `Jolly.Eventleaf.Api.Models` | shared | Every endpoint that returns or accepts them | Any of the above |

Serialization facts that decide what breaks:
- Web API with Newtonsoft defaults. Property names go out **PascalCase as declared** (the camelCase resolver is commented out in `Jolly.Eventleaf.Api/Startup.cs`).
- Enums go out as **integers** (no `StringEnumConverter`). `ResultCodes` and most API enums use implicit numbering.
- Conventional routes are `.../{action}`, so the **C# method name is the URL**.
- Simple parameters (`int eventId`) bind by **name** from the query string, and Web API uses them to select the action.
- A missing property in a response reaches the app as its default (`false`, `0`, `null`), with no error.

## What breaks an old client

**Always breaking (never do it in place):**
1. Renaming or removing an action method: its URL disappears (404).
2. Renaming a parameter: binding fails. For simple types, Web API may not select the action at all.
3. Adding a required parameter, or making an optional one required.
4. Renaming or removing a response property. The old app reads the old name, gets the default, and a default `false` often means "not allowed".
5. Changing a property's type: `int` → `string`, `bool` → `bool?` / enum, `DateTime` → `string`, a list → object. Also changing date kind or time zone (UTC vs event time zone).
6. Inserting, removing or reordering an enum member, including `ResultCodes`. Numbers shift, and the old app shows the wrong message or takes the wrong branch. Add new members **only at the end**, and give explicit values to new API enums.
7. Returning a new `ResultCodes` value to an old app that does not know it. It usually falls into a generic error. Return a code the old app already handles, or gate the new code by app version.
8. Renaming a request-model property the old app still sends. The server silently receives the default.

**Breaking by behaviour (the dangerous ones, because nothing looks renamed):**
9. Changing **when** a field is filled: a new guard, early return, or `try/catch` that returns a default.
10. Changing **meaning** under the same name: "currently" vs "ever", inclusive vs exclusive, UTC vs local, count vs flag, "enabled" vs "enabled and configured".
11. Changing null vs empty (`null` list vs `[]`, `null` string vs `""`). Old app code may crash or show "none".
12. Tightening validation or authorization on an existing action (a new required field, a stricter code check, a new ticket restriction). The old app cannot send what it does not know about.
13. Changing a model shared by several endpoints for the sake of one of them.
14. Moving a setting to a new column without keeping the old column in step while old readers still exist. The 5.1 self check in move kept `GuideApp*` columns written in parallel; that is the pattern.

**Safe:**
- Adding a new optional response property. Old apps ignore unknown JSON.
- Adding a new action.
- Adding an optional parameter with a default that keeps old behaviour.
- Adding enum members at the end (only if old apps tolerate an unknown number; check how the app maps it).

## How to change an API safely

1. **Add, do not rename.** Add the new property or action next to the old one. Keep the old one filled with the value the **live app** expects, not the value the new design prefers.
2. **Keep old fields meaningful.** A compatibility property must answer the question the old app asks. If one old field feeds two app features that now need different answers, pick the mapping that fails safest for the live app. Write down the remaining gap in the PR and send it to the app developer.
3. **Mark it:** `// IsCheckedIn was replaced by HasEverCheckedIn and IsCurrentlyCheckedIn; kept for app versions before <x.y>` (existing pattern in `AttendanceCertificateApiModel`). Remove it only after the app release that stops reading it is the minimum supported version.
4. **Version when the shape must change:** a new action name or a new controller version (`GuideApiV5`) instead of changing an existing action's contract.
5. **Tell the app side.** Put the field mapping in the PR description (old field → new field, what each app feature should read) and send it to the app developer (Ashot for Guide / Check-in). The app is not in this repo, so a reviewer cannot check it.
6. **Server-side enforcement stays the source of truth.** If the app pre-checks something (check in required, ticket required), the server's save-time check must use the same rule, and the response flag must be computed from that same rule.

## The check (run it on the diff)

For each change under `Jolly.Eventleaf.Api.Models`, `*ApiV*Controller`, `Jolly.Eventleaf.Api`, `App_Start/WebApiConfig.cs`, or any helper whose result lands in an API model (`GuideApiDatabaseHelper`, check in / lead retrieval / desktop helpers):

1. List the contract items touched: action names, parameter names and types, request properties, response properties (including nested models), enum members and values, result codes, routes.
2. For each item, find every endpoint that uses the model (`git grep -n "<ModelName>"`) and every client that calls those endpoints (table above).
3. Classify: safe / breaking by name or type (1-8) / breaking by behaviour (9-14). For behaviour, read every assignment of the field and the guard around it, before and after the change.
4. For anything breaking, state what the **currently released** client does with the new response: which screen, which branch, what the attendee or staff member sees. If the app code is not available, write it as a question for the app developer, with the exact field and scenario.
5. Check rows and state created before the change: new columns null or default, backfilled or not, and what the old app sees for them.
6. Severity: an old client on a live event gets a wrong answer, blocked flow, crash, or lost data → 🔴 / release blocker. A cosmetic difference in an old client → 🟡. Only affects the next app build, which is not released yet → 🔵, but note the mapping for the app developer.

## Test it (UI only)

- Use the **currently released store build** of the app against the new server, not only the next app build or a debug build.
- Cover the settings the changed field depends on, on and off, and each way the state is reached (for check in: scan, admin, self check in, checked out afterwards).
- For the public / authorized API, replay a request exactly as an existing integration sends it (same parameter names, casing and body). Compare the response field by field with the previous release: names, types, null vs empty, enum numbers.
- The database is read-only in these tests. `SELECT` to look up ids or observe results; never `UPDATE` rows to create a state.

## Report shape

```
[API-BC 🔴] Jolly.Eventleaf.Api.Models/Guide/EventSessionDetailModel.cs:37  IsCheckedIn now = IsCurrentlyCheckedIn
  Old client: Guide app (store) feedback gate  ·  Scenario: checked in then checked out  ·  Result: "Check in required"
  Fix: keep IsCheckedIn meaning "ever" where self check out is off; new app reads HasEverCheckedIn
```

One line per contract item: severity, `file:line`, what changed, which live client reads it, the scenario, what the user sees, and the fix.
