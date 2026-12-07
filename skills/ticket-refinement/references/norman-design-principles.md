# Norman's design principles — applied to UI/UX tickets

Reference for the ticket-refinement skill. Read this whenever the ticket adds or changes a screen, dialog, form, list, notification, or any interaction a human performs. Source theory: Don Norman, *The Design of Everyday Things* (revised ed.) and *Emotional Design*. Everything below is paraphrased and turned into refinement questions, acceptance criteria, and risk flags.

Use it to **generate UI/UX questions and proposed ACs**, not to redesign the feature. If the ticket's mock-up violates a principle, raise it as a question with a suggested alternative — the PO decides.

## Contents

1. The seven fundamental principles
2. The seven stages of action and the two gulfs
3. Conceptual models and the three images
4. Knowledge in the head vs. in the world
5. Constraints (physical, cultural, semantic, logical)
6. Human error: slips vs. mistakes, and designing for error
7. Emotional design: visceral, behavioral, reflective
8. Human-centered design process
9. UI/UX refinement checklist (walk this for every screen)
10. Turning principles into acceptance criteria

---

## 1. The seven fundamental principles

| Principle | Meaning | Refinement question it generates |
|---|---|---|
| **Discoverability** | The user can work out what actions are possible and what state the system is in, just by looking. | Where does the new action live? Will a user who hasn't read release notes find it? Is it hidden behind a menu three levels deep? |
| **Feedback** | Every action produces immediate, informative, proportionate confirmation of what happened. | What does the user see after clicking Save / Send / Delete — success toast, inline state change, redirect? What during a slow operation (spinner, progress, disabled button)? What on failure? |
| **Conceptual model** | The design communicates a mental model of how the thing works, so users can predict outcomes. | Does the ticket's terminology match how users already think about the entity (e.g. "registration type" vs. "ticket")? Does the new feature fit the model the rest of the app already teaches? |
| **Affordances** | The relationship between an object and what a person can do with it (a button can be pressed; a list row may or may not be clickable). | Are we adding an element whose interactions are unclear (a card that is sometimes clickable, a row that is editable only in some states)? |
| **Signifiers** | The perceivable cues that tell the user *where* and *how* to act — labels, icons, underlines, cursors, placeholders. Affordances without signifiers are the classic "Norman door". | Does every new control have a visible label or recognisable icon? Are disabled/read-only states visually distinct and explained? Is there a signifier that a field is required, optional, or has a limit? |
| **Mapping** | The spatial/logical relationship between controls and their effects should be natural (the layout of the controls mirrors the layout of the outcome). | Does the order of steps/fields match the order the user thinks in? Is a setting placed next to the thing it controls, or in a distant global settings page? |
| **Constraints** | Limit the set of possible actions so wrong ones are hard or impossible (see §5). | What should be impossible rather than merely validated? (Date picker that excludes past dates vs. an error after submit.) |

## 2. The seven stages of action and the two gulfs

Norman's action cycle: **Goal → Plan → Specify → Perform → Perceive → Interpret → Compare**. The first three are the *gulf of execution* (how do I do this?), the last three are the *gulf of evaluation* (did it work?). A good UI bridges both.

For each user task in the ticket, walk the cycle:

1. **Goal** — what does the user want to achieve? (If the ticket gives a solution but not the goal, that is Q-1.)
2. **Plan** — which options does the user consider? Are the alternatives visible?
3. **Specify** — does the user know the exact sequence of actions? Is the sequence obvious from the screen?
4. **Perform** — can it be done in one place, or does it require bouncing between screens?
5. **Perceive** — what changes on screen after the action?
6. **Interpret** — does the user understand what the change means? (A row turned grey — is it disabled, archived, or pending?)
7. **Compare** — can the user tell the goal was met? (Was the email actually sent? To whom?)

Questions to raise: "After the organiser saves the confirmation email, how do they verify it will be sent — is there a preview or a test-send?" is a *gulf of evaluation* question. "The ticket puts the new toggle in Global Settings but the effect is per-event — how does a user on the event page know the setting exists?" is a *gulf of execution* question.

## 3. Conceptual models and the three images

- **Designer's model** — how the person building it thinks it works.
- **System image** — what the product actually shows: screens, labels, docs, error messages.
- **User's model** — what the user infers from the system image alone.

The designer never talks to the user; only the system image does. Refinement job: check the ticket's language, mock-up and messages form a coherent system image consistent with the rest of the app. Flags:

- The same concept has two names in the app (ticket says "attendee", screen says "registrant").
- A new state is added to an entity, but nothing in the UI explains what the state means or how the entity gets out of it.
- A feature silently behaves differently at event level vs. session level.

## 4. Knowledge in the head vs. in the world

Users should not have to memorise things the UI could show. Prefer *recognition* (pick from a list) over *recall* (type the exact code). Refinement flags:

- Free-text fields for values that have a known finite set (statuses, countries, registration types).
- Codes/IDs that the user must copy from another screen.
- Rules that exist only in documentation or in the developer's head ("the discount only works if...") with no in-UI hint.
- Multi-step flows with no indication of the current step or what remains.

Suggested default when in doubt: put the knowledge in the world — a dropdown, an inline hint, a step indicator, a pre-filled value.

## 5. Constraints

Four kinds, from strongest to weakest:

| Kind | Example in a web app | Use for |
|---|---|---|
| **Physical** | Date picker can't select a past date; number input can't take letters; a button is disabled until prerequisites are met | Making the wrong action impossible |
| **Cultural** | Red = danger/delete, green = success, primary button on the right in a dialog | Consistency with what users already know |
| **Semantic** | A "Send to all attendees" action makes no sense on an event with zero attendees — hide or disable it | Context-appropriate availability |
| **Logical** | If three of four fields are filled, the fourth is obviously next; only one option remains | Guiding the user through elimination |

Question to ask for every input in the ticket: *can this be constrained instead of validated?* Validation after submit is a weaker, later, more annoying form of constraint. But do not over-constrain: an admin sometimes needs the escape hatch — ask.

## 6. Human error: slips vs. mistakes

- **Slip** — right goal, wrong execution (clicked Delete instead of Edit because they are adjacent; typed the date in the wrong format; double-clicked Submit). Caused by design, not carelessness.
- **Mistake** — wrong goal or plan (thought "Cancel registration" would just cancel the edit dialog; assumed the toggle applied to one session, not all).

Design for error, in Norman's order of preference:

1. **Prevent** — constraints, sensible defaults, disabling destructive actions when they make no sense.
2. **Make errors easy to detect** — immediate feedback, clear state, preview before commit.
3. **Make errors easy to recover from** — **Undo** is better than a confirmation dialog. Confirmation dialogs get clicked through by habit; an "Undo" toast or a soft-delete with restore actually saves data.
4. **Forcing functions** where the consequence is severe:
   - *Interlock* — force the correct sequence (can't publish an event with no registration type).
   - *Lock-in* — keep the user from leaving mid-task without saving ("You have unsaved changes").
   - *Lock-out* — keep the user out of a dangerous action (bulk delete requires typing the event name).
5. **Sensibility checks** — flag values that are legal but implausible (ticket price of 0 on a paid event, 10,000 seats in a room named "Meeting Room 2").

Refinement questions this generates:

- "What happens if the organiser clicks Send twice?" (idempotency + feedback)
- "Is there an undo after bulk-cancelling registrations, or a confirmation, or nothing?"
- "Delete and Edit are adjacent icons in the mock-up — should Delete be moved to an overflow menu?"
- "Is the destructive action reversible (soft delete) or permanent? If permanent, what is the forcing function?"

Never accept "user should be careful" as a design. If a slip is plausible and the consequence is data loss, that is a risk in the pack, and the mitigation is a proposed AC.

## 7. Emotional design: three levels

| Level | What it is | What to check in the ticket |
|---|---|---|
| **Visceral** | Immediate, pre-conscious reaction to appearance | Does the new screen look like it belongs to the app? Are the loading/empty/error states designed, or will users see a raw blank table or a stack trace? |
| **Behavioral** | The pleasure (or frustration) of use: does it work, is it understandable, is feedback right | Everything in §1–§6. This is where most tickets live. |
| **Reflective** | What the user thinks about the experience afterwards; trust, professionalism | Does the feature make the organiser look competent in front of attendees (email quality, badge layout)? Does an error message blame the user or help them? |

Attendee-facing surfaces (registration pages, confirmation emails, badges, check-in screens) carry reflective weight for the *organiser's* reputation, so their polish matters more than internal admin screens. Weight your questions and estimate accordingly.

## 8. Human-centered design process

Norman's process — **observe → ideate → prototype → test**, iterated — is the PO's job, but refinement should check its outputs exist:

- Is the ticket based on an observed user problem, or on a requested feature? (Ask for the problem if only the solution is given.)
- Is there a mock-up or prototype, and has anyone who will use it seen it?
- Is there a way to learn whether the feature worked after release (usage, support tickets, feedback)? Not always needed, but worth one question for large features.
- Norman's "paradox of technology": every added capability adds complexity. Ask whether a new option/setting is really needed or whether a good default would serve 95% of users. Fewer settings = smaller estimate and fewer support tickets.

## 9. UI/UX refinement checklist

Walk this for **every screen, dialog or component** the ticket touches. Keep only items whose answer changes scope, design or estimate; turn each kept item into a Q-n (with suggested default) or a PROPOSED AC.

**Discoverability & signifiers**
- [ ] Menu path / entry point is specified and consistent with sibling features
- [ ] Every new control has a label; icons-only controls have tooltips
- [ ] Required / optional / limits are signified before the user submits
- [ ] Disabled and read-only states are visually distinct and explain why

**Feedback**
- [ ] Success feedback specified (toast, inline, redirect)
- [ ] In-progress feedback specified for anything > 1 s (spinner, disabled submit, progress)
- [ ] Failure feedback specified: message text, where it appears, what the user can do next
- [ ] Empty state and first-use state specified

**Conceptual model & mapping**
- [ ] Terminology matches the rest of the app (same word for the same thing)
- [ ] Setting lives next to the thing it affects; scope (global / event / session) is visible where the effect happens
- [ ] Field / step order matches the user's order of thinking

**Constraints & error**
- [ ] Each input: can it be constrained (picker, dropdown, disabled) rather than validated after submit?
- [ ] Destructive actions: reversible (undo / soft delete)? If not, forcing function specified?
- [ ] Adjacent dangerous actions separated
- [ ] Double-submit / refresh / back-button behaviour specified
- [ ] Unsaved-changes handling specified for multi-field forms
- [ ] Sensibility checks for implausible-but-legal values

**Knowledge in the world**
- [ ] No free-text field for a finite set of values
- [ ] Multi-step flows show progress and remaining steps
- [ ] Hidden rules surfaced as inline hints or previews

**Emotional / reflective**
- [ ] Attendee-facing outputs (emails, badges, public pages) have a preview or test path for the organiser
- [ ] Error messages are written for the user, not the developer (no exception text, no blame)
- [ ] New setting genuinely needed, or would a default do?

**Consistency**
- [ ] Reuses existing components / patterns from a named sibling screen
- [ ] Works on the smallest supported viewport (check-in app / mobile if in scope)
- [ ] Keyboard and screen-reader basics (labels tied to inputs, focus order) if the product commits to accessibility

## 10. Turning principles into acceptance criteria

Norman principles become testable ACs when phrased as observable behaviour. Examples:

| Principle | Weak AC (reject) | Testable AC (propose) |
|---|---|---|
| Feedback | "User is notified on save" | Given the organiser edits the confirmation email, When they click Save, Then a "Saved" toast appears within 1 s and the Save button returns to enabled |
| Constraint | "Validate the date" | Given the registration close-date picker, When the organiser opens it, Then dates before today and after the event end date are not selectable |
| Design for error | "Confirm before delete" | Given a registration type with ≥ 1 registration, When the organiser clicks Delete, Then the action is blocked with the message "<n> registrations use this type — reassign them first" |
| Signifier | "Show required fields" | Given the Create Session form, Then every required field shows an asterisk and the label "required" for screen readers, and Submit is disabled until all are filled |
| Gulf of evaluation | "Emails are sent" | Given the organiser triggers "Send reminder", Then the Sent Emails list shows one row per recipient with status within 5 s, and a "Send test to me" button exists on the compose screen |

Mark all such ACs as PROPOSED with the principle as justification ("PROPOSED — feedback/gulf of evaluation: ticket specifies the send action but no way to verify it happened").

Estimate impact: well-designed feedback, constraints and undo are real work — a soft-delete with restore is a schema change plus UI; a proper in-progress state on a slow job may need polling or SignalR. Put them in the task breakdown explicitly so the estimate reflects a usable feature, not just a functional one — and let the PO decide if they want to cut them, as a recorded decision.
