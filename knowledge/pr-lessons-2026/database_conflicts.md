# Database bucket: conflicts, open items, suspected issues

## Conflicts with the existing written process / rules

### 1. Backfill in Pre or after publish
- **A (lesson, kept-by-design):** PR 4462 ELO-4532, 2026-07-14, thread 21411. Jonathon Fischer argued a backfill belongs in POST-PUBLISH; Sandeep Jolly (owner) kept adding tables/columns **and the backfill** in PRE-PUBLISH, so the new app and the script never write the new columns at the same time. Also PR 4462 thread 21431 (Sandeep): "copy data immediately before and after publishing".
- **B (existing):** `ProductRelease/DB-SCHEMA-CHANGES-HANDLING.md`, Release B: "After deploying Rn: Copy/backfill existing data from Cn-1 to Cn". `.agents/project.md`: "Pre = add-only and idempotent". The doc was reworked later (PR 4688, 2026-08-17, and PR 4751, 2026-09-01) and still says after deploy. Master practice agrees with B: `5.1/Post/01-BackfillSelfCheckInFieldsOnEventSessions.sql`.
- **Recommendation:** keep B (backfill after publish, in Post) as the rule; add a note that a backfill of brand-new columns the old code never reads may also run in Pre, and a rename copy runs before and after publish. Phong to decide whether to write that exception.

### 2. Where Rollback scripts live
- **A:** PR 4598 ELO-4482, 2026-08-25, thread 23248 (Lam Nguyen raised, Jonathon Fischer rule) and PR 4688 ELO-4368, 2026-08-17, thread 23044 (Dmitrii Zaraev raised, Jonathon Fischer): Rollback scripts go in the **previous** version's folder (`4.14/Rollback`, plus `PRE-ROLLBACK-TODO.txt`).
- **B (later, kept-by-design):** PR 4751, 2026-09-01, thread 23559 (Lam Nguyen raised, Phong Tran solution): Rollback scripts go in the **same** version folder as the drop (`5.0/Rollback`), one pipeline folder input; "team agreed and DB-SCHEMA-CHANGES-HANDLING.md already says so".
- Per SYNTH rules the later lesson is kept-by-design, so not written as a rule. Evidence: master has `Deploy Queries Library/5.0/Rollback/01..03-ReAdd*.sql`; the doc says the release that drops Cn-1 "must include a Rollback query".
- **Recommendation:** adopt B as a rule in `database.md` ("Rollback scripts sit in `<version>/Rollback` of the release that drops; no TODO file").

### 3. Ownership check for a lookup by id
- **A (lesson, kept-by-design):** PR 4721 ELO-4369, 2026-08-25, thread 23358 (Dmitrii Zaraev raised, Jonathon Fischer): a lookup returning a non-sensitive label (booth name by `exhibitionFloorBoothId`, `Helpers/Database/ExhibitionFloors.cs`) needs no customerId/eventId check.
- **B (existing, newer):** `.agents/rules/csharp.md` line 28 (Phong decided 03/Oct/2026, PR 4853): "Any other id from the URL (`postId`, `registrationId`, …) is unknown to the filter and is still loaded scoped to the event". Line 27: public Attendee/JOIN actions load by `(eventId, id)`.
- **Recommendation:** keep B for any id that comes from the URL; A only for internal lookups whose id comes from data already scoped. Not written as a rule.

### 4. Orphan cleanup UPDATE before a new FK: which folder
- **A (lesson):** PR 3949 ELO-4488, 2026-03-10, thread 18197 (Lam Nguyen; fixed by Sandeep Jolly): the `UPDATE RegistrationTypes SET PermissionContactListId = NULL ...` cleanup ran as a **pre-deploy** script, before the FK is created.
- **B (existing):** `.agents/project.md` "Pre = add-only and idempotent"; DB-SCHEMA doc "ALL drop and delete queries MUST run as Post-publish". An UPDATE of existing data is neither add-only nor a drop/delete.
- The rule "clean orphans before the FK" is written (rules file, Data correctness). Only the folder is open.
- **Recommendation:** allow it in Pre in the same script, right before `ADD CONSTRAINT` (it must precede the FK, and nulling ids of deleted lists cannot break the old release). Add this as an explicit exception in `database.md` if Phong agrees.

### 5. PRE-PUBLISH-TODO.txt lessons are obsolete
- **A:** PR 4204 (2026-04-28, Sandeep Jolly): list every new script in the folder's `PRE-PUBLISH-TODO.txt`; PR 4590 (2026-07-22, Jonathon Fischer): put the environment-specific step last; PR 4688 (2026-08-17, Sandeep Jolly): every schema step notes its script in PRE-PUBLISH-TODO / PRE-ROLLBACK-TODO.
- **B (later):** PR 4722 (2026-08-27, Lam Nguyen / Phong Tran): scripts run name-sorted from `Pre` / `Post` / `Rollback` folders by the pipeline; folders 5.0, 5.1, 5.2 on master have no TODO files. Current DB-SCHEMA doc does not mention TODO files.
- **Recommendation:** drop the TODO lessons (done: logged as dropped). Nothing to write.

## Open items (not fixed)

### 6. Partial insert left behind in AutoAddExhibitionFloorExhibitorToEvent (suspected bug, still in code)
- PR 4417 ELO-4462, 2026-07-17, thread 21343. Lam Nguyen: `RevertUnsavedChangesMadeForEntityModel` only undoes changes not yet saved; `AutoAddExhibitionFloorExhibitorToEvent` calls `SaveChanges` per step, so a failure at `EventExhibitors` leaves a new `Booth` row. Dmitrii Zaraev only added a revert for `LeadsAppUsersForExhibitor`; limitation accepted.
- Still present: `Jolly.Eventleaf/Helpers/Database/Orders.cs` lines ~365-367 revert `EventExhibitor`, `Booth`, `LeadsAppUsersForExhibitor` after earlier saves.
- **Recommendation:** separate ticket: wrap the auto-add in one transaction (or one `SaveChanges`), then roll back on failure.

### 7. Old self check-in columns on EventSessions without a removal plan in code
- PR 4800 ELO-4476, 2026-09-17, thread 24211. Sandeep Jolly: when `AllowSelfCheckIn` replaces `GuideAppAllowSelfCheckIn`, group the old properties with a comment naming the release that removes them, stop referencing next release, drop the one after. Follow-up ticket created; no comment added (fixed by Lam Nguyen: not-fixed).
- **Recommendation:** check the follow-up ticket is in the 5.2/5.3 backlog; whether a "removed in release X" comment becomes a rule is Phong's call (it touches generated EDMX classes, where a comment is lost on regeneration).

### 8. Event settings to an XML field instead of new Events columns
- PR 4521 ELO-4571, 2026-07-06, thread 21889. Dmitrii Zaraev: settings never used in SQL conditions or grids (notify-after-registration options) belong in a settings XML field, grouped logically. Agreed; separate Jira issue to be created (Jonathon Fischer); not done in the PR.
- Already covered in principle by `database.md` line 14 (settings bag never queried on can be an XML column like `Events.GameSettings`). Open part: the refactor ticket itself.

## Suspected issues found while checking (not from a lesson)

### 9. Script names on master do not follow the 5.1+ naming rule
- `database.md` line 16 and `.agents/project.md`: from 5.1 scripts are `ELO-xxxx-nn-What.sql`. Master has `5.1/Pre/01-AddSelfCheckInFieldsToEventSessions.sql`, `5.1/Post/01-BackfillSelfCheckInFieldsOnEventSessions.sql`, `5.2/Pre/01-ELO-4465-AddSelfCheckInWindowFieldsToEventSessions.sql` (PR 4851) and `5.2/Pre/AddSingleSignOnLoginOptionColumnsToCustomers.sql` (PR 4856, no number, no ticket). The runner sorts by name, so order within 5.2/Pre is alphabetical across tickets.
- **Recommendation:** no change to the rule; mention to the team that new 5.2 scripts follow `ELO-xxxx-nn-`, and check the 5.2 Pre order does not matter between these two scripts.
- **Decided (Phong, 03/Nov/2026):** superseded by `nn-ELO-xxxx-What.sql` (Lam, ELO-4384 PR); see `DECISIONS.md` item 9.
