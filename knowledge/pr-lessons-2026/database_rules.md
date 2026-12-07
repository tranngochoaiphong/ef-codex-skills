### Data correctness and soft deletes

- Soft-deleting a ticket leaves its link rows. Every read of `TicketsForSessions` (and `TicketsForDiscounts`, `TicketsForMobileNotifications`, `TicketsForReminders`) filters `!tfs.Ticket.IsDeleted`. "Not ticket-restricted" is `All(tfs => tfs.Ticket.IsDeleted)`, "has ticketed sessions" is `Any(tfs => !tfs.Ticket.IsDeleted)`. No cleanup script for old link rows; the filters cover existing data. *(idea: Lam Nguyen & Jonathon Fischer; fixed by: Jonathon Fischer; PR 3827 ELO-4463 2026-02-13)*
- Do not read second-level navigation properties (`TicketsForSessions[i].Ticket`) on entities handed into a method after the query (`Join.IsSessionAllowedForOrder`); EF may not have loaded them. Filter in the query instead. *(idea: Lam Nguyen (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 3827 ELO-4463 2026-02-13)*
- Before adding a FOREIGN KEY on an existing column, null the orphan values first (`UPDATE RegistrationTypes SET PermissionContactListId = NULL WHERE ... NOT IN (SELECT ContactListId FROM ContactLists)`); live had ~1600 orphans and the FK create would fail the deploy. Folder placement: see conflicts. *(idea: Lam Nguyen; fixed by: Sandeep Jolly; PR 3949 ELO-4488 2026-03-10)*
- A new status column uses NULL as "legacy / not set" and the code interprets it (`DatabaseService.GetTaxpayerInfo`), instead of a data-migration UPDATE at publish. *(idea: Sandeep Jolly (raised), Jonathon Fischer (solution); fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*

### Transactions and failures

- In a DB method with an explicit transaction (`InsertNewGuestRegistrationAndOrder`), after the first write fail with `throw new TransactionAbortedException($"Bad result: {nameof(InsertOrders)}")` so the catch rolls back; never `return null`, and always name the failing call in the message. *(idea: Lam Nguyen; fixed by: Dmitrii Zaraev; PR 3987 ELO-4377 2026-03-18)*
- A raw `ExecuteSqlCommand` before `SaveChanges` commits on its own. Add `BeginTransaction` only when a partial result would be harmful (deleting a session's polls before the session delete is acceptable). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4645 ELO-4613 2026-08-04)*
- `DatabaseService` list methods return `null` from the catch (after `ex.LogException()`), not an empty list, so callers can tell an error from "no results"; callers check `list == null || list.Count == 0`. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4081 ELO-4323 2026-04-14)*

### Money and hot paths

- Code on every event-list load (`AreAnyPastDueFeesExistForCustomer`) reads the precalculated `Events`/`Customers.ClosingBalance`, never recalculates from `Transactions`. Per-row Clear Balance uses the current balance (`PrevClosingBalance + BalanceIncrease`) returned by `GetEventFeesForCollection` instead of recalculating all events. *(idea: Lam Nguyen (raised), Sandeep Jolly (solution); fixed by: Dmitrii Zaraev; PR 4062 ELO-4466 2026-04-25; also PR 4028 ELO-4470 2026-03-26)*

### Queries: load once, load only what is needed

- No DB call per item in a loop. Load once and derive (`DoesEventAndRegistrationTypesHaveTickets`), keep an import's per-key count in a dictionary and increment it locally, and run event-level checks (`DoesEventExist`, `IsEventOverOrArchived`) before the registrant loop. *(idea: Lam Nguyen & Sandeep Jolly & Jonathon Fischer; fixed by: Dmitrii Zaraev & roman.y; PR 4417 ELO-4462 2026-07-17; also PR 3890 none 2026-02-25; PR 3648 ELO-4377 2026-01-09)*
- Fetch only what the page needs: a dedicated count method (`GetTotalLeadsCountForExhibitor`) instead of a list query's total, a narrow method (`GetEventEmbedScriptAllowedHost`) instead of `GetEvent` for one column, and already loaded data (`eventModel.CustomerId`) instead of another call. *(idea: Sandeep Jolly & Brett Changus & Jonathon Fischer; fixed by: roman.y & Jonathon Fischer; PR 4200 ELO-4402 2026-04-28; also PR 3888 ELO-4196 2026-02-25; PR 3668 ELO-4196 2026-02-11)*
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

### DbContext handling

- Methods that touch the DB, and helpers that call them (`UsersHelper.IsCloudSupervisorOrHigher`, `EventSessionHelper.CanAgendaBeUpdated`), take `EventleafDbContext dbContext = null` as the last parameter; a caller holding a context passes `dbContext: dbContext` to every nested call. Supersedes: PR 4062 (Dmitrii Zaraev, 2026-04-25): do not thread a dbContext through non-DatabaseService helpers like `MoneyHelper`. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4767 ELO-4644 2026-09-08; also PR 4463 ELO-4305 2026-06-25; PR 4028 ELO-4470 2026-03-26; PR 3739 ELO-4224 2026-02-03)*
- A method with several DB calls and an optional `dbContext` creates one context when it is null (`var dbContextIsNull = dbContext == null`) inside the `try`, uses it for every call (also bulk loops like `RecalculateAllScoresForEvent`), and disposes it in `finally` only if it created it. Return early once the answer is known. *(idea: Brett Changus & Dmitrii Zaraev & Lam Nguyen; fixed by: Lam Nguyen & Jonathon Fischer & Dmitrii Zaraev; PR 4790 ELO-4662 2026-09-09; also PR 4476 ELO-4464 2026-06-23; PR 4463 ELO-4305 2026-06-25; PR 4028 ELO-4470 2026-03-26)*
- Use `Microsoft.Data.SqlClient`; `EventleafDbConfiguration` maps the EDMX `System.Data.SqlClient` invariant to `MicrosoftSqlProviderServices` with no execution strategy, so `TransactionScope` keeps working. *(idea: Lam Nguyen; fixed by: Lam Nguyen; PR 4524 ELO-4423 2026-07-06)*

### Schema design

- A setting that exists at customer and event level (`EmbedScriptAllowedHost`) gets its column on both `Customers` and `Events` in the same change. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4201 ELO-4533 2026-04-28)*
- Host/URL-like string columns are `NVARCHAR(255)`, never odd lengths like 253; change the deploy script, `dbo\Tables` and both EDMX sections together. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4201 ELO-4533 2026-04-28)*
- An event-level security or setting value (`EmbedScriptAllowedHost`) goes on `EventModel`, not on `EventPageDesignOptionsModel`, even when that model is already loaded on the page. *(idea: Sandeep Jolly; fixed by: roman.y; PR 4068 ELO-4402 2026-04-09)*
- Spell a new column like its related columns, index names included (`TaxpayerIdProofDocumentUrl`, `IX_Customers_TaxpayerVerificationStatus`, not `TaxPayer`). *(idea: Lam Nguyen; fixed by: Jonathon Fischer; PR 4360 ELO-4525 2026-05-21)*

### Copy paths and import/export

- In the duplicate-event path, copy an entity that references another copied entity after it and remap the id through the old-to-new mapping (`CopyRemindersFromOldEventToNewEvent` after sessions, with `sessionsOldToNewIdMapping` for `CheckInSessionId`). *(idea: Jonathon Fischer; fixed by: Phong Tran; PR 4786 ELO-4657 2026-09-16)*
- A new `EventSessions` setting column also goes into the Agenda session export and the import map (`SessionImportBaseMap`) in the same change. *(idea: Phong Tran; fixed by: Lam Nguyen; PR 4851 ELO-4465 2026-10-06)*

### Deploy scripts

- Backfill or data scripts over huge tables (`EmailLog`, `ApiLog`) run in batches: a `WHILE` loop over a key range (e.g. 500 customers) with `WAITFOR DELAY '00:00:02'` and `SET NOCOUNT ON`. *(idea: Sandeep Jolly; fixed by: Lam Nguyen; PR 4462 ELO-4532 2026-07-14)*
- When an index is rebuilt around a column add, drop the old index right before creating the new one, after the slow column add, so the unindexed window stays short. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 4703 ELO-4413 2026-08-24)*
- Rollback scripts are idempotent too: guard `CREATE INDEX` with `IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = ... AND object_id = OBJECT_ID(...))`. *(idea: Phong Tran; fixed by: Dmitrii Zaraev; PR 4598 ELO-4482 2026-08-25)*
- A Rollback script recreates exactly the schema the old release expects, even a flaw in it (a duplicated line); fix the flaw in a new forward script. *(idea: Phong Tran (raised), Lam Nguyen (solution); fixed by: Lam Nguyen; PR 4744 ELO-4473 2026-09-01)*
- A Rollback re-add script needs no EDMX step: the release rolled back to already maps the column. *(idea: Sandeep Jolly; fixed by: Jonathon Fischer; PR 4688 ELO-4368 2026-08-17)*
- Before adding to the SSDT project a stored procedure that a deploy script already created (`RemoveConstraintsAndDropColumn`), verify with schema compare that publishing over the script-created version shows no diff. *(idea: Jonathon Fischer; fixed by: Dmitrii Zaraev; PR 4598 ELO-4482 2026-08-25)*
- Number the steps of a multi-part deploy script in comments (`-- 1. Alter DELETE_Customers trigger`). *(idea: Jonathon Fischer; fixed by: Lam Nguyen; PR 4682 ELO-4473 2026-08-14)*

### Pipelines

- `Sql-Test-Deploy.yml` keeps the Full (dacpac) option; test deploys switch branches and fresh databases need a full schema publish. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4722 none 2026-08-27)*
- `allowDataLoss` in `Sql-Test-Deploy` stays its own checkbox defaulting to `false`, separate from the dacpac choice. *(idea: Sandeep Jolly; fixed by: Phong Tran; PR 4736 none 2026-08-29)*
- SQL deploy pipelines get a fresh Azure AD access token before each script (`templates/run-library-scripts.yml`), not once per run. *(idea: Lam Nguyen (raised), Phong Tran (solution); fixed by: Phong Tran; PR 4722 none 2026-08-27)*
- Order pipeline parameters as the stages run (`scaleUpTo`, `queryFolder`, `prePublish`, `dacpac`, `postPublish`), rarely used ones (`rollbackDeletes`) last. *(idea: Lam Nguyen; fixed by: Phong Tran; PR 4736 none 2026-08-29)*

### Style

- Name LINQ lambda variables after the entity's initials (`ap` for AbstractProjects, `es` for EventSpeaker, `e` for Event), not `x` or letters of another table. *(idea: Dmitrii Zaraev & Sandeep Jolly; fixed by: Lam Nguyen & Dmitrii Zaraev; PR 4463 ELO-4305 2026-06-25; also PR 3819 ELO-4292 2026-02-20)*
- Write `FirstOrDefault(predicate)`, not `Where(predicate).FirstOrDefault()`; keep the `Where` only when a `Select` projection sits between. *(idea: Dmitrii Zaraev; fixed by: Lam Nguyen; PR 3739 ELO-4224 2026-02-03)*
- Put each sub-condition of a multi-part `where`/`if`, and each chained LINQ call (`.OrderBy`, `.ThenBy`, `.ToList`), on its own line. *(idea: Jonathon Fischer & Dmitrii Zaraev; fixed by: Phong Tran & Lam Nguyen; PR 4815 ELO-4666 2026-09-19; also PR 4800 ELO-4476 2026-09-17)*
