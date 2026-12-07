# Incident: checked-in attendees blocked from session feedback (5.1, Sep 2026)

Read this when a change touches a flag the Guide app or the Attendee Portal uses to show, hide or block something (`EventSessionDetailModel`, `GuideApiDatabaseHelper`, `Api.Models`), check in / check out, or feedback / survey eligibility. It is the worked example behind the "API contracts and shared flags" rules in `SKILL.md`.

## What happened

- The first working day after the 5.1 release (Mon 2026-09-28), three customers reported survey / feedback problems. On a large event, attendees who show as checked in on **REPORTS > Check In by Session** got "Check in required" when they submitted session feedback from the Guide app.
- Workaround for customers: untick "Only allow attendees who checked in to this session to respond" on every session (dozens per event, done by hand by Manager).
- Ashot proved it was server side in one step: for session 244051 the check-in report listed Barry Allen as checked in, and `GetEventSessionDetail` returned `IsCheckedIn = false` for him. Manager then found the code in 3 minutes by opening the one line that assigns the flag.
- The fix needs a server re-release, and possibly an app change.

## Root cause (two defects on one flag)

The app gates the feedback form with:

```
if (CheckInRequiredForFeedback && !IsModerator && !IsCheckedIn) ShowErrorMessage(CheckInRequired, ...)
```

The server fills `IsCheckedIn` in `GuideApiDatabaseHelper.GetEventSessionDetail`:

```csharp
// Check in status is only needed when self check in is enabled
// and attendee is allowed to attend the session
if (eventSessionDetailModel.IsSelfCheckInAllowed &&
    eventSessionDetailModel.CanAttendeeAttendSession)
{
   eventSessionDetailModel.IsCheckedIn =
      CheckInHelper.IsCurrentlyCheckedInForSession(eventId, sessionId, registrationId, dbContext);
}
```

1. **Conditional computation.** `IsCheckedIn` is only computed when self check in is allowed. Everyone checked in by the Check-in app scan, by an admin, or by virtual auto check-in, on a session without self check in, gets the default `false`. The comment says who the flag was written for (the self check in button, ELO-4069, 2024). Feedback (ELG-418, Oct 2025) became a second consumer later and nobody revisited the guard.
2. **Wrong meaning for the new consumer.** `IsCurrentlyCheckedIn` means "latest log has no check-out date". Feedback is usually given after the session, often after checking out (credits are awarded on check-out). Aditya: "checkout too but getting same issue". The server's own feedback endpoints (`GetSessionFeedbackDetailsModel`, `SaveFeedbackResponse`) and the portal (`Join/EventController`, `AttendeeController`) all use **"ever checked in"** (`HasEverCheckedInForSession` / `IsRegistrantCheckedInForSession` = any log row). So the app's pre-check was stricter than the rule the server enforces.

Why the portal looked fine: it hides the feedback button until the attendee is (ever) checked in, computed separately. One client hiding a control masked the bug in the other.

Why it was missed:
- PR 4800 (ELO-4476, 5.1) edited the call inside that exact guard (`IsCheckedInForSession` → `IsCurrentlyCheckedInForSession`) and moved self check in to new columns. Reviewers saw the block in the diff and only checked the rename.
- Peer tests checked in through the feature's own path (self check in), where the guard holds. Nobody tested "checked in by scan, self check in off" or "checked in, then checked out, then give feedback".
- The live 5.0 Guide app runs against the 5.1 server. Server behaviour the app depends on is a contract, but nothing in review or regression treated it as one.

Hypotheses the team spent time on first (all wrong, all ruled out by the one API response): changed API model, second check-in without check-out, a swallowed exception, the app version.

## Rules that come out of it

**Implementing**

1. A flag on an API / view model means one thing and is always computed. If it is expensive, make it `bool?` (null = not computed) or split it; never let a skipped branch leave a default `false` that reads as a real "no".
2. Before a new feature reads an existing flag, grep every assignment of it (`\.IsCheckedIn\s*=`) and read the `if` around each one. If the guard or the meaning does not fit the new use, add a dedicated flag (`HasCheckedInForSession`, `CanSubmitFeedback`) instead of reusing it.
3. "Currently checked in" and "ever checked in" are different questions. Gates for things done during the session (self check out, live Q&A) use currently; gates for things done afterwards (feedback, surveys, certificates) use ever. Match the rule the server enforces when it saves.
4. A client pre-check must use the same definition as the server check on submit. Best: the server computes the eligibility (`CanSubmitFeedback`) once and every client reads that, so the rule lives in one place.
5. A comment like "only needed when X" is a claim about every consumer. When adding a consumer, re-check the claim or delete the shortcut.

**Backward compatibility (apps ship separately)**

6. The Guide / Check-in apps in the stores are older than the server. A server release must keep each field the live app reads with the same name, type, **meaning and default**. Renaming, removing, or changing when a field is filled is a breaking change even if the C# compiles.
7. When a PR touches `Jolly.Eventleaf.Api.Models`, `GuideApiDatabaseHelper`, `Areas/Api*` controllers or any helper they call, list which app versions read the changed fields and what the app does with them. Ask the app developer (Ashot) when the app side is not in this repo.

**Reviewing**

8. Touched code is reviewed code: when a diff edits a line inside an `if`, read the guard and ask whether it is still right for every reader of what the block sets.
9. Grep all readers of a changed flag across server, views, JS and the app contract, not only the callers of the changed method.

**Peer testing / QA**

10. Test the matrix, not the happy path: each gate setting ("Only allow checked in" on/off) × each way to get the state (Check-in app scan, admin check in, self check in via app, self check in via portal, virtual auto check in) × each related setting that the code branches on (self check in on/off) × each client (Guide app, Attendee Portal).
11. Include the lifecycle: checked in → checked out → give feedback; checked in twice; checked in, undo check in.
12. When one client works and the other does not, compare the server paths the two clients use before suspecting the app.
13. Test the currently live app version against the new server before release, not only the next app build.

**Debugging a production report**

14. First get one concrete record where two sources disagree (report says checked in, API says false). Then find every assignment of the wrong value and read its guard. That takes minutes; guessing at model changes and logs takes hours.
