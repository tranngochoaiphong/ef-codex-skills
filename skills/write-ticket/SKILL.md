---
name: write-ticket
description: "Draft an Eventleaf Jira story, improvement or bug from notes or a discussion, including priority, severity, business value, estimate and points for manual entry."
---

# Write ticket

Turn what was agreed into a short ticket the team can pick up. The reply in chat **is** the ticket (no file, unless Phong asks for one). Codex never creates or edits the ticket in Jira; Phong pastes it.

## Rules

- **Short.** A developer reads it in a minute. No background essay, no restating the meeting.
- **English** for the ticket body, even when Phong writes Vietnamese. The one or two lines around it follow his language.
- **Only what was decided.** Anything still open goes under *Open questions*, never into the solution as if it were agreed. When the options are not chosen yet, write the recommended one and say in one line which part changes if another option is picked.
- **Grounded in code.** Before writing *Technical notes*, open the code the ticket touches and cite real `File.cshtml:line` locations and existing patterns to reuse. No generic advice.
- UI labels use the product's wording ("Check In", not "Check-in"); new labels follow the sibling they sit next to.

## Template

```
**Title:** <Area>: <what changes, imperative, under 80 characters>

| Field | Value |
|---|---|
| Type | <Bug / Improvement / New Feature / Task> |
| Priority | <1 - Now / 2 - Soon / 3 - Near Future / 4 - Future> |
| Severity | <1 - Catastrophic / 2 - Critical / 3 - Must Resolve / 4 - Should Resolve> |
| Business Value | <1 - Exceptional / 2 - High / 3 - Medium / 4 - Low> (<one line why>) |
| Time Estimate | <1 - Hours (1 to 8h) / 2 - Days (1 to 3d) / 3 - Weeks (1 to 3w) / 4 - Months (1 to 3m)> |
| Story Points | <1 / 2 / 3 / 5 / 8 / 13> |

**Story** (or **Bug** for a defect: steps, expected, actual)
As a <role>, I want <goal> so that <reason>. One or two sentences on today's problem.

**Solution**
Bullets describing what the user sees and does.

**Acceptance criteria**
Numbered, testable, one behaviour each. At least one negative case.

**Technical notes**
Up to 4 bullets: where the code is (`file:line`), what to reuse, the one trap that matters.

**Open questions**
Only undecided points. Omit the section when there are none.

**Mockup / links:** <path or ticket links, if any>
```

## How to fill the fields

Write the Jira option exactly as Jira shows it, number included (`3 - Near Future`), so it can be picked as is. Every Jira field also has `5 - Undetermined`: use it only when the value really cannot be judged yet, and say what would settle it. When a value is a judgement call, add a few words of reason after it.

- **Type** (only the four Jira offers; there is no Story or Epic): `Bug` = existing behaviour is wrong; `Improvement` = changes something that already exists; `New Feature` = adds something organizers or attendees cannot do today; `Task` = technical work with no user-visible change (refactor, upgrade, spike). The body heading stays **Story** for everything except `Bug`.
- **Priority** (when to do it): `1 - Now` = blocks a live event or a release, do it immediately; `2 - Soon` = this or the next sprint, customer-visible pain; `3 - Near Future` = within the next few sprints, clear value; `4 - Future` = nice to have, no date.
- **Severity** (how bad it is for users today): `1 - Catastrophic` = data or money lost, or attendees blocked on a live event; `2 - Critical` = a main flow broken or wrong with no reasonable workaround; `3 - Must Resolve` = wrong behaviour with a workaround, or a gap a customer has asked for; `4 - Should Resolve` = inconvenience or improvement, easy workaround (most improvements); `5 - Undetermined` for a pure new feature where nothing is broken.
- **Business Value** (what doing it is worth to customers): `1 - Exceptional` = protects money, data or a live event, or wins/keeps a customer; `2 - High` = removes real daily pain for many organizers or attendees; `3 - Medium` = clear improvement for a common flow; `4 - Low` = cosmetic or rare flow. Give the reason in customer terms ("organizers lose time finding reports; the list grows each release"). For a bug, the ticket-qa-review ranks map as BV2–BV6 → `1 - Exceptional`, BV1/BV7 → `2 - High`, Low → `4 - Low`.
- **Time Estimate** (the bucket that feeds Jolly Rank; it is not summed): from the story points, under 1 point → `1 - Hours (1 to 8h)`; 1–3 points → `2 - Days (1 to 3d)`; 5–13 points → `3 - Weeks (1 to 3w)`; an Epic of several sprints → `4 - Months (1 to 3m)`.
- **Story Points**: 1 point = 1 developer day, everything included (coding, review fix-ups, peer and QA testing, deploy scripts), on the 1/2/3/5/8/13 scale. 8 or more → suggest splitting.

## Before replying

1. Every field in the table has a value.
2. Nothing in Solution or Acceptance criteria is still undecided.
3. Every `file:line` in Technical notes was opened in this session.
4. Say in one line that the ticket was not created in Jira.
