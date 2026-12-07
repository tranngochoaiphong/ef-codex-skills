# Database plan and commit plan rules

Reference for Section F of the refinement pack. Source of truth for the schema rules is `ProductRelease/DB-SCHEMA-CHANGES-HANDLING.md` in the repo; this page is the short version plus the commit conventions.

## Database plan (only when the ticket changes schema or data)

- **Two copies of every DDL, on purpose.** `Jolly.Eventleaf.Database.Sql/dbo/Tables/<Table>.sql` (SSDT model) and a script under `Jolly.Eventleaf.Database.Sql/Deploy Queries Library/<version>/`. Running environments are deployed by script, never by dacpac publish.
- **Version folder** = the newest `x.y` folder in the library (5.1 as of Sep 2026; `1000.x` folders are pipeline demos). Numbering restarts per folder and runs across all tickets in it; scripts are named `nn-ELO-xxxx-<What>.sql`, `nn` = next free number on master.
- **Pre** = add-only and idempotent: new tables, columns, indexes, guarded with `IF OBJECT_ID(...) IS NULL`, `IF COL_LENGTH(...) IS NULL`, `IF NOT EXISTS (... sys.indexes ...)`. New columns on existing tables need a default or NULL so the old release keeps inserting.
- **Post** = anything the old release still needs until the new code is live: `DROP` of columns/tables, `DELETE` of rows, backfills that assume the new code (`5.1/Post/01-BackfillSelfCheckInFieldsOnEventSessions.sql`).
- **`ALTER TRIGGER` of the `INSTEAD OF DELETE` cascade triggers** goes with the objects it depends on: cascades for new tables/columns > Pre, numbered after the create script; removing references to dropped tables > Post with the DROP. Always the full trigger body, generated from the edited table files.
- **Rollback** only when the release drops something the previous release still needs. Add-only releases get none.
- **Register** every table file (`Build Include`) and every library script (`None Include`) in `Jolly.Eventleaf.Database.Sql.sqlproj`. Files are UTF-8 with BOM and CRLF.
- **Repo style:** PK + FK + index only, no CHECK constraints, UNIQUE only as a real race guard, enums stored as strings.
- **EDMX:** the model in `Jolly.Eventleaf.Database.Models` is regenerated from the database in Visual Studio (T4 does not run from the CLI); name the entity and navigation properties that will appear, and say who regenerates it.
- **Environments:** say which environments run Pre/Post (dev, staging, production) and whether a data backfill needs a one-off check afterwards.

In the pack, the database plan is one paragraph: `Pre: ... · Post: ... · Rollback: none (add-only) · EDMX: ... · Runs on: ...`. When nothing changes, write "No schema change, no deploy script".

## Commit plan

- As many small commits as the work splits into, no upper limit: one logical change each (one table, one server method with its callers, one screen, one email template pair), about 200 changed lines at most excluding generated EDMX code. Each builds on its own, works on its own and can be reviewed alone. Order: schema (table files + library script + sqlproj + EDMX) > data access and server logic > views and JS > wiring only visible once everything exists (menu entries, dashboard tiles, links).
- Refactors, renames and reformatting in their own commit, never mixed with behaviour.
- A merge from master is always its own commit and its own push.
- Titles follow the repo history: `ELO-xxxx: added a report that shows app users`, `ELO-xxxx: tweaked wordings` — ticket id, colon, past tense, no trailer.
- The developer makes the commits; the pack only proposes them. Ticket numbers never go into code comments.
