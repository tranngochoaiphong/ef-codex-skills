---
paths:
  - "Jolly.Eventleaf.Database.Sql/**"
  - "Jolly.Eventleaf.Database.Models/**"
  - "Jolly.Eventleaf/Helpers/Database/**"
---

# Database and EF (ef team)

Team conventions from real PR review threads (Jonathon Fischer, Dmitrii Zaraev, Sandeep Jolly, Lam Nguyen). For conventions only new or changed lines count; old code is left alone unless the change touches it. Correctness rules apply to every line the change reads or produces.

## Database and EF

- One-to-one data belongs on the primary table as columns. A separate table is only for one-to-many or many-to-one relationships. A settings bag that is never queried on can also be an XML column like `Events.GameSettings`. An extension table for separation of concerns is not the team's convention and is not worth the join, upsert and cascade code.
- Deploy Queries Library: one script per table or per change so a failure points at the right file. Pre scripts are add-only and idempotent (`IF COL_LENGTH(...) IS NULL`). Post is for DROP / DELETE of things the running release still uses. Keep the DDL in `dbo\Tables` in step with the scripts.
- From folder 5.2 a script is named `<nn>-<TICKET>-<WhatItDoes>.sql` (`03-ELO-4465-AddSelfCheckInWindowFieldsToEventSessions.sql`, `01-ELO-4384-AddDisplayOrderToEventSessions.sql`). The number runs across all tickets of the version folder, because the runner executes scripts sorted by name, so the run order is explicit (Lam, PR for ELO-4384; Phong decided 03/Nov/2026). Take the next number after the scripts already on master in that folder; open branches do not count. When another PR merges first with the same number, renumber at merge time. Folder 5.1 keeps its `ELO-xxxx-nn-` names; 5.0 and older stay numbered only. The `sqlproj` `None Include` entry and the `Folder Include` entries follow the same name; `Folder Include` has **no** trailing `\` (`<Folder Include="Deploy Queries Library\5.1\Pre" />`, as on master). Table files are `Build Include`, library scripts `None Include`; all UTF-8 with BOM and CRLF.
- The current version folder is the one the sprint ships in (5.2 for ELO Sprint 5.2), even before it exists on master: create it and its `Folder Include` entries (`5.2`, `5.2\Pre`, …). `1000.x` folders are pipeline demos, not versions.
- Generate trigger bodies from the edited table files and always write the full trigger body; never hand-copy an older trigger version.
- Add-only releases get no Rollback script; do not add one "to be safe".
- Constraints: PK + FK + index only (no CHECK constraints anywhere in the schema), UNIQUE only as a real race guard; enums stored as strings via `.ToString()`.
- An `ALTER TRIGGER` goes with the objects it depends on, not by the word DELETE in its body. Adding cascades for a new table or column is a **Pre** script numbered after the scripts that create them (`5.1/Pre/ELO-4657-03-Cascade...InDeleteTriggers.sql`); left in Post, deletes fail on the new FKs between the code deploy and the Post run. Removing references to a table being dropped goes in Post with the DROP.
- Renaming a column that only exists on the branch is an edit of the Pre script, the `dbo\Tables` DDL and the EDMX (SSDL, CSDL, MSL `Name` and `ColumnName`), not an `sp_rename` script. A local DB that already got the old name needs the old column dropped by hand (its unnamed DEFAULT constraint first).
- Cascade new child tables from the existing INSTEAD OF DELETE triggers. Nullable FKs on a soft-deleted parent are cleared, not dropped.
- Report grid search on name and email fields uses `StartsWith(searchString)`, not `Contains` (Jonathon, PR 4853, `Helpers/Database/Posts.cs`), so SQL can use `LIKE 'x%'`. Free text (a post message, a question, a poll question) keeps `Contains`, so a word from the middle of the text is found (Phong, PR 4853 after Lam's question: `PostText` has no index, so `StartsWith` gained nothing there). Older helpers mostly use `Contains`; leave them.
- Page a report grid with `OrderByAndTakePage` / `ThenByAndTakePage` and pass `page` and `pageSize` as they come; both helpers clamp them already. No `Math.Max` in front of the call (Jonathon, PR 4853). See the C# rule on not repeating a helper's own logic.
- EDMX is DB-first with T4. New CSDL items use the full-namespace style at the end of each section; generated `.cs` files are hand-written in T4 style when Visual Studio is not driving the build.


## Learned from PR reviews (PRs closed 2026-01-03 to 2026-11-17)

Each bullet ends with *(idea: who raised it; fixed by: PR author; PR, ticket, date)*. The full trace for every source thread (cause, what the fix diff actually did) is in `.agents/knowledge/pr-lessons-2026/database_log.md`; points that contradict an older rule above are listed in `database_conflicts.md` and are not applied until Phong decides. Where two PRs disagreed, the later PR won.

#### Data correctness and soft deletes

- Soft-deleting a ticket leaves its link rows. Every read of `TicketsForSessions` (and `TicketsForDiscounts`, `TicketsForMobileNotifications`, `TicketsForReminders`) filters `!tfs.Ticket.IsDeleted`. "Not ticket-restricted" is `All(tfs => tfs.Ticket.IsDeleted)`, "has ticketed sessions" is `Any(tfs => !tfs.Ticket.IsDeleted)`. No cleanup script for old link rows; the filters cover existing data. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer; PR 3827 ELO-4463 2026-02-13)*
- Do not read second-level navigation properties (`TicketsForSessions[i].Ticket`) on entities handed into a method after the query (`Join.IsSessionAllowedForOrder`); EF may not have loaded them. Filter in the query instead. *(idea: Lam Nguyen (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 3827 ELO-4463 2026-02-13)*
- Before adding a FOREIGN KEY on an existing column, null the orphan values first (`UPDATE RegistrationTypes SET PermissionContactListId = NULL WHERE ... NOT IN (SELECT ContactListId FROM ContactLists)`); live had ~1600 orphans and the FK create would fail the deploy. Folder placement: see conflicts. *(idea: Lam Nguyen; fixed by: Sandeep Jolly; PR 3949 ELO-4488 2026-03-10)*
- A new status column uses NULL as "legacy / not set" and the code interprets it (`DatabaseService.GetTaxpayerInfo`), instead of a data-migration UPDATE at publish. *(idea: Sandeep Jolly (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*

#### Transactions and failures

- In a DB method with an explicit transaction (`InsertNewGuestRegistrationAndOrder`), after the first write fail with `throw new TransactionAbortedException($"Bad result: {nameof(InsertOrders)}")` so the catch rolls back; never `return null`, and always name the failing call in the message. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3987 ELO-4377 2026-03-18)*
- A raw `ExecuteSqlCommand` before `SaveChanges` commits on its own. Add `BeginTransaction` only when a partial result would be harmful (deleting a session's polls before the session delete is acceptable). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4645 ELO-4613 2026-08-04)*
- `DatabaseService` list methods return `null` from the catch (after `ex.LogException()`), not an empty list, so callers can tell an error from "no results"; callers check `list == null || list.Count == 0`. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4081 ELO-4323 2026-04-14)*

#### Money and hot paths

- Code on every event-list load (`AreAnyPastDueFeesExistForCustomer`) reads the precalculated `Events`/`Customers.ClosingBalance`, never recalculates from `Transactions`. Per-row Clear Balance uses the current balance (`PrevClosingBalance + BalanceIncrease`) returned by `GetEventFeesForCollection` instead of recalculating all events. *(idea: Lam Nguyen (raised), Sandeep Jolly (solution); fixed by: Dmitrii Zaraev; PR 4062 ELO-4466 2026-04-25; also PR 4028 ELO-4470 2026-03-26)*

#### Queries: load once, load only what is needed

- No DB call per item in a loop. Load once and derive (`DoesEventAndRegistrationTypesHaveTickets`), keep an import's per-key count in a dictionary and increment it locally, and run event-level checks (`DoesEventExist`, `IsEventOverOrArchived`) before the registrant loop. *(idea: Lam Nguyen & Sandeep Jolly & Jonathon Fischer; fixed by: Dmitrii Zaraev & roman.y; PR 4417 ELO-4462 2026-07-17; also PR 3890 none 2026-02-25; PR 3648 ELO-4377 2026-01-09)*
- Fetch only what the page needs: a dedicated count method (`GetTotalLeadsCountForExhibitor`) instead of a list query's total, a narrow method (`GetEventEmbedScriptAllowedHost`) instead of `GetEvent` for one column, and already loaded data (`eventModel.CustomerId`) instead of another call. *(idea: Sandeep Jolly & Brett Changus & Jonathon Fischer; fixed by: roman.y & Jonathon Fischer; PR 4200 ELO-4402 2026-04-28; also PR 3888 ELO-4196 2026-02-25; PR 3668 ELO-4196 2026-02-11; also PR 4929 ELO-4617 2026-11-04)*
- Keep sub-queries (`dbContext.EventTags.Where(...)`) as `IQueryable`; no `ToList()` / `AsEnumerable()` in the middle of a query that can return thousands of rows. Check the generated SQL with SQL Profiler. *(idea: Sandeep Jolly; fixed by: Brett Changus; PR 3856 none 2026-02-20)*
- When a new query filters a column, make an index cover it: `IsDeleted` is in the INCLUDE of `IX_Tickets_TicketId`; `AbstractProjects.HideSubmitterIdentity` got `IX_AbstractProjects_HideSubmitterIdentity` for the data migration. *(idea: Sandeep Jolly; fixed by: Dmitrii Zaraev & Jonathon Fischer; PR 3922 ELO-3863 2026-04-22; also PR 3827 ELO-4463 2026-02-13)*
- Before adding a free-text search on a long field (SQL `Contains`/LIKE on a message, Elastic `WildcardQuery`), state the data volume in the PR and get Sandeep's OK; string search on long fields can hang the page. *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4539 ELO-4544 2026-07-08)*
- In LINQ query syntax filter on the range variable already joined (`!tickets.IsDeleted`), not through a navigation (`ticketsForSessions.Ticket.IsDeleted`), which adds a second join. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 3827 ELO-4463 2026-02-13)*
- List parents that have children with `e.EventSpeakers.Any()` in the base `Where`, not an INNER JOIN followed by `GroupBy` to remove duplicates. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4528 ELO-3583 2026-07-17)*
- A per-row `Count`/`Any` subquery in a list query (reminder recipient counts, as in `GetInvitationList`) is acceptable. *(idea: Dmitrii Zaraev (raised), Jonathon Fischer (solution); fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- Remove joins whose fields are never read (the `Unsubscribes` left join in `GetCustomersWithTaxpayerVerificationRequests`). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- Do not pass `StringComparison` to `string.Equals` inside LINQ-to-Entities; EF6 drops it and the column collation decides. *(idea: Phong Tran (raised), Lam Nguyen (solution); fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08)*
- Raw SQL built in C# uses `nameof` for table and column names (`{nameof(dbContext.EventPolls)}`, `{nameof(EventPoll.EventId)}`), or a query plus `RemoveRange`, so an EDMX rename breaks the build. *(idea: Dmitrii Zaraev; fixed by: Jonathon Fischer; PR 4645 ELO-4613 2026-08-04; also PR 4476 ELO-4464 2026-06-23)*
- Do not add a separate update method for a flag the existing settings save already writes (`UpdateSubmissionGroupCreateSessionForSpeakerFlag`); remove leftovers from earlier requirement versions. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 3590 ELO-4291 2026-02-12)*

#### Query performance (checked on every new or changed query)

Performance comes before getting the feature to work. Before a query counts as done, reason through its execution plan: which index SQL Server seeks on, whether that index covers the `WHERE`, the `ORDER BY` and the selected columns, and where key lookups happen. Read the index DDL in `dbo\Tables\*.sql`; generating millions of test rows is not needed for this. Always look for the cheaper shape: the narrowest filter, the index it seeks on, the fewest columns, no second round trip for data the first query could return. *(idea: Sandeep Jolly & Phong Tran; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09)*

- One query and one `ToList()` at the end. Filter, project, order and page in SQL; never `ToList()` / `ToLookup()` / `AsEnumerable()` and then filter, group or join in memory, which leaves SQL no index to use. Mapping the final, already paged rows in memory (Q1..Q50 into a list) is fine. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09)*
- Filter on the table's own column. When the table carries `EventId` (`SurveyResponses`, `EventPolls`, …), write `sr.EventId == eventId`, not a navigation such as `r.EventSurvey.EventId` or a join through Registrants: the join reaches the event the long way round and skips the table's own `EventId` index. The same goes for every count and `DoesXxxExist` helper. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09)*
- No redundant work: no filter the data already guarantees, but check every insert and state path before calling one redundant. `IsPublished` on survey responses is not redundant: a Draft survey gets responses from Preview (`RegistrationId` NULL, never deleted) and from a publish followed by `CancelSurvey`. So the survey responses report list, its count and its export all filter `IsPublished` (`es.IsPublished` / `sr.EventSurvey.IsPublished`), the same condition in all three so they match (Phong decided 20/Oct/2026, reversing the earlier drop of that filter on PR 4860). Beyond that: no separate list fetched just to look things up, no per-row caption or XML parse, no dictionary rebuilt in memory, no `Include` of a whole entity when a few columns are shown. Every extra fetch must be justified by what the page or file shows. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09)*
- Check the index the query seeks on. When the `WHERE` uses a column the index does not have as a key (`IsDeleted` on `IX_SurveyResponses_EventId`), add it as a key column in a Pre script (`DROP_EXISTING = ON, ONLINE = ON`, the 4.13 AspNetUserRoles pattern) and in `dbo\Tables`. State in the PR which key lookups remain and why: wide text columns (Q1..Q50) never go into an index; the row cap bounds those lookups. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09; also PR 4860 ELO-4615 2026-10-13)*
- Every import and export is batched, so one customer with a lot of data cannot tie up the server: imports cap at 1,000 rows (contact import), exports take a range like Print Badges ("start - end of N", at most 1,000 per export: `ExportHelper.MaxRecordsPerExport`, `NameBadgeHelper.PrintBadgesLimit`; ELO-4615 Peer Testing) and page in SQL with `OrderBy(...).ThenBy(<unique key>).Skip(start - 1).Take(end - start + 1)`. End the order with a unique key so batches neither overlap nor skip rows. Estimate the output size in the PR (10,000 responses × 100 surveys ≈ 1M cells). *(idea: Manager; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09)*
- Lambda aliases name the entity (`sr` SurveyResponse, `es` EventSurvey), never `r`, which reads as Registration. `SurveyResponses.SurveyId` is the FK to `EventSurveys` (legacy name); do not let it suggest another table. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-09)*
- For a capped export, tune the index and page with `Skip`/`Take`; no deferred-join rewrite. *(idea: Manager; fixed by: Phong Tran; PR 4860 ELO-4615 2026-10-13)*

#### DbContext handling

- Methods that touch the DB, and helpers that call them (`UsersHelper.IsCloudSupervisorOrHigher`, `EventSessionHelper.CanAgendaBeUpdated`), take `EventleafDbContext dbContext = null` as the last parameter; a caller holding a context passes `dbContext: dbContext` to every nested call. Supersedes: PR 4062 (Dmitrii Zaraev, 2026-04-25): do not thread a dbContext through non-DatabaseService helpers like `MoneyHelper`. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08; also PR 4463 ELO-4305 2026-06-25; PR 4028 ELO-4470 2026-03-26; PR 3739 ELO-4224 2026-02-03)*
- A method with several DB calls and an optional `dbContext` creates one context when it is null (`var dbContextIsNull = dbContext == null`) inside the `try`, uses it for every call (also bulk loops like `RecalculateAllScoresForEvent`), and disposes it in `finally` only if it created it. Return early once the answer is known. *(idea: Brett Changus & Dmitrii Zaraev & Lam Nguyen; fixed by: Lam Nguyen & Jonathon Fischer & Dmitrii Zaraev; PR 4790 ELO-4662 2026-09-09; also PR 4476 ELO-4464 2026-06-23; PR 4463 ELO-4305 2026-06-25; PR 4028 ELO-4470 2026-03-26)*
- Use `Microsoft.Data.SqlClient`; `EventleafDbConfiguration` maps the EDMX `System.Data.SqlClient` invariant to `MicrosoftSqlProviderServices` with no execution strategy, so `TransactionScope` keeps working. *(idea: Lam Nguyen; fixed by: Lam Nguyen; PR 4524 ELO-4423 2026-07-06)*
- Read-only queries use `AsNoTracking()`, even when the context is disposed right after. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Phong Tran; PR 4905 ELO-4615 2026-10-16)*

#### Schema design

- A setting that exists at customer and event level (`EmbedScriptAllowedHost`) gets its column on both `Customers` and `Events` in the same change. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4201 ELO-4533 2026-04-28)*
- Host/URL-like string columns are `NVARCHAR(255)`, never odd lengths like 253; change the deploy script, `dbo\Tables` and both EDMX sections together. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4201 ELO-4533 2026-04-28)*
- An event-level security or setting value (`EmbedScriptAllowedHost`) goes on `EventModel`, not on `EventPageDesignOptionsModel`, even when that model is already loaded on the page. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- Spell a new column like its related columns, index names included (`TaxpayerIdProofDocumentUrl`, `IX_Customers_TaxpayerVerificationStatus`, not `TaxPayer`). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*
- `LastUpdated` is kept by a table trigger on insert and update (pattern `UPDATE_Customers`), not set by hand in each method. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4921 ELO-4626 2026-11-06)*

#### Copy paths and import/export

- In the duplicate-event path, copy an entity that references another copied entity after it and remap the id through the old-to-new mapping (`CopyRemindersFromOldEventToNewEvent` after sessions, with `sessionsOldToNewIdMapping` for `CheckInSessionId`). *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- A new `EventSessions` setting column also goes into the Agenda session export and the import map (`SessionImportBaseMap`) in the same change. *(idea: Phong Tran; fixed by: Lam Nguyen; PR 4851 ELO-4465 2026-10-06)*
- Imports set `DisplayOrder` from the row order in the file, restarting per group (per day for sessions, per level for sponsors). Import and export files have no DisplayOrder column. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4950 ELO-4384 2026-11-04)*

#### Deploy scripts

- Backfill or data scripts over huge tables (`EmailLog`, `ApiLog`) run in batches: a `WHILE` loop over a key range (e.g. 500 customers) with `WAITFOR DELAY '00:00:02'` and `SET NOCOUNT ON`. *(idea: Sandeep Jolly; fixed by: Lam Nguyen; PR 4462 ELO-4532 2026-07-14)*
- When an index is rebuilt around a column add, drop the old index right before creating the new one, after the slow column add, so the unindexed window stays short. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4703 ELO-4413 2026-08-24)*
- Rollback scripts are idempotent too: guard `CREATE INDEX` with `IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = ... AND object_id = OBJECT_ID(...))`. *(idea: Phong Tran; fixed by: Dmitrii Zaraev; PR 4598 ELO-4482 2026-08-25)*
- A Rollback script recreates exactly the schema the old release expects, even a flaw in it (a duplicated line); fix the flaw in a new forward script. *(idea: Phong Tran (raised), Lam Nguyen (solution); fixed by: Lam Nguyen; PR 4744 ELO-4473 2026-09-01)*
- A Rollback re-add script needs no EDMX step: the release rolled back to already maps the column. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4688 ELO-4368 2026-08-17)*
- Before adding to the SSDT project a stored procedure that a deploy script already created (`RemoveConstraintsAndDropColumn`), verify with schema compare that publishing over the script-created version shows no diff. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4598 ELO-4482 2026-08-25)*
- Number the steps of a multi-part deploy script in comments (`-- 1. Alter DELETE_Customers trigger`). *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4682 ELO-4473 2026-08-14)*
- A deploy script goes in the folder of the version the PR ships in; once a version is cut, new scripts go in the next one. A replaced column's drop script waits for the release that drops it. *(idea: Phong Tran & Jonathon Fischer; fixed by: Dmitrii Zaraev & Phong Tran; PR 4921 ELO-4626 2026-11-06; also PR 4837 ELO-4487 2026-10-08; also PR 4917 ELO-4702 2026-11-03)*

#### Pipelines

- `Sql-Test-Deploy.yml` keeps the Full (dacpac) option; test deploys switch branches and fresh databases need a full schema publish. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4722 none 2026-08-27)*
- `allowDataLoss` in `Sql-Test-Deploy` stays its own checkbox defaulting to `false`, separate from the dacpac choice. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4736 none 2026-08-29)*
- SQL deploy pipelines get a fresh Azure AD access token before each script (`templates/run-library-scripts.yml`), not once per run. *(idea: Lam Nguyen (raised), Phong Tran (solution); fixed by: Phong Tran; PR 4722 none 2026-08-27)*
- Order pipeline parameters as the stages run (`scaleUpTo`, `queryFolder`, `prePublish`, `dacpac`, `postPublish`), rarely used ones (`rollbackDeletes`) last. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4736 none 2026-08-29)*
- A pipeline approval check excludes the PR author. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4957 none 2026-11-03)*
- PR size counts only the lines changed inside renamed or moved files, and diffs with `fetchDepth: 2` and `git diff HEAD^1 HEAD` instead of the full history. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4957 none 2026-11-03)*

#### Style

- Name LINQ lambda variables after the entity's initials (`ap` for AbstractProjects, `es` for EventSpeaker, `e` for Event), not `x` or letters of another table. *(idea: Dmitrii Zaraev & Sandeep Jolly; fixed by: Lam Nguyen & Dmitrii Zaraev; PR 4463 ELO-4305 2026-06-25; also PR 3819 ELO-4292 2026-02-20)*
- Write `FirstOrDefault(predicate)`, not `Where(predicate).FirstOrDefault()`; keep the `Where` only when a `Select` projection sits between. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 3739 ELO-4224 2026-02-03)*
- Put each sub-condition of a multi-part `where`/`if`, and each chained LINQ call (`.OrderBy`, `.ThenBy`, `.ToList`), on its own line. *(idea: Jonathon Fischer & Dmitrii Zaraev; fixed by: Phong Tran & Lam Nguyen; PR 4815 ELO-4666 2026-09-19; also PR 4800 ELO-4476 2026-09-17)*
- Put `OrderBy` after `Select`, as in the other `DatabaseService` methods. *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4950 ELO-4384 2026-11-04)*
