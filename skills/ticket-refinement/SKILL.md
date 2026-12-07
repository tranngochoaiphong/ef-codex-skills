---
name: ticket-refinement
description: "Refine an Eventleaf backlog ticket using its comments, story history and current code. Produce the local HTML refinement pack, estimate and implementation brief."
---

# Ticket Refinement

Turn a raw ticket into something the team can commit to: what it means, what still needs a PO answer, and a defensible estimate. The value is in what the code reveals, not in restating the ticket. Read `references/refinement-best-practices.md` (INVEST, Definition of Ready, question catalogue) before writing; for any ticket that touches a screen, form, email or app flow also walk §9 of `references/norman-design-principles.md`.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- The plan, tasks and estimate include what performance and stability need: queries and paging for the largest event, timeouts, failure messages, idempotency, old rows and old app builds. Leaving them out to make the estimate smaller is not allowed.
- **No patches**: when the ticket, its comments or the code change, redo the refinement from step 1 and write a new dated pack; never edit one section of an old pack.
- **Implementation brief (Section E)**: Reuse and Done when cover performance (query shape, paging, largest event) and stability (failure message, logging with ids, double submit, old rows) for every task, not only the happy path.
- **Commit plan (Section F)**: split the work into the smallest commits possible, so each one can be read and understood in a single review pass; a fast AI-written diff that nobody can review in reasonable time is the failure this rule prevents. Small never means half-done: every commit is complete on its own: it builds, works and passes its own Done when without waiting for a later commit. No "fix", "cleanup" or "hardening" commit is planned after a feature commit; hardening belongs inside the commit that introduces the code. A shared function or signature changes in exactly one commit, together with every caller.
- **A function or approach that must change during implementation** invalidates the plan: the implementer stops, Section E and F are rewritten (new dated pack), and every check runs again from the start.

## Chat title

Once the ticket is read, rename the chat to `<ticket ID> <summary exactly as in Jira, tags included>`, e.g. `ELG-451 (IMP)(SOC2) Add 2FA support`, using `set_session_title` with `session_id: "self"`.

## Hard constraints

- **Read-only.** No file edits in the repo, no checkout/stash/merge/commit. Reading is `git log`, `git diff`, `git show`, Grep, Read.
- **Never invent requirements.** Everything is *stated* (cite the ticket section or comment) or *assumed* (marked, with the question that confirms it). No ticket → ask, never refine from a title.
- **Never estimate without reading the code.** Every task in the breakdown names the files that change.

## Token budget (strict)

- Batch independent reads and greps into one response.
- Keep the wide searches out of the main context: once the ticket is read, launch up to three `Explore` subagents in one message, each with the ticket's nouns, IDs and the questions below, asking for conclusions with `File.cs:123` refs and short quotes, not file dumps: (a) the conflict and impact check of step 1 (story catalogue + git history, classified Conflict / Impact / Reuse / Same area); (b) the code location of step 2 (every layer the ticket touches, the closest sibling feature and its PR footprint, Built vs To do per ticket item); (c) the readers and producers greps of step 6b for each column, flag, setting or helper the ticket changes. Treat their answers as leads: open the cited lines yourself before a claim goes in the report. Small tickets that touch one or two files skip the subagents.
- Grep for the ticket's nouns, then read only the methods you need (Read `offset`/`limit`, about ±40 lines). Skip generated files (`*.edmx`, `*.Designer.cs`, `*.min.*`).
- Find the closest sibling feature once (`git log --oneline -- <path>`, `git show --stat <sha>`) and reuse its footprint as the top-down check; do not re-read every file it touched.
- Do not read the CSS asset, do not Read the finished report back.
- Caps: at most 7 questions, 10 acceptance criteria, 5 risks, 8 tasks, 8 top-level peer testing items, 6 related stories, 5 Don't lines; about 60 words per question, one line per testing rule.

## Workflow

### 1. Ticket

- Use the path or pasted text already in the chat. PDF: `pdftotext "<file>" -` (quote the path). Empty output → scanned PDF, ask for the text.
- As soon as the ID and title are known, rename this chat session to `<TICKET-ID> <ticket title>` (e.g. `ELO-4683 (BG) When you duplicate a session - attendance certificate properties are not copied`) with `mcp__ccd_session_mgmt__set_session_title` (`session_id: "self"`; load it via ToolSearch if deferred). Keep the title as written on the ticket. If the tool is unavailable or the rename is declined, carry on without it.
- Note: ID, title, reporter, Sprint field, Story Points field, existing ACs (number them AC-1..), roles, linked tickets, out-of-scope lines, every vague phrase ("should handle", "like X"), and the **comment thread**: unanswered questions and "decide later" fail the Definition of Ready; decisions in comments override the description (cite author, date).
- **Older tickets: conflict and impact check (mandatory, before estimating).** Two sources, searched once with a single batched call:
  - The story catalogue data files, if present (`.agents/skills/story-requirements/references/elo-sprint-*.md`, newest first; read them as plain data, the classification below is this skill's own): grep for the ticket ID, the IDs it links to, and the ticket's nouns (screen, report, email, setting, endpoint, table). Read only the matching entries. Newest release wins on any overlap. Grep `.agents/skills/business-knowledge/references/business-rules-from-prs.md` with the same nouns too: business rules decided in PR review threads since January 2026, each with person, PR and ticket; a ticket that would undo one of them is a Conflict.
  - Git history for the code the ticket touches: `git log --oneline -- <files>` and `git log --oneline -i --grep=<noun>`; `git show --stat <sha>` on the few commits that matter. This catches tickets that pre-date the catalogue (ELO / ELG IDs in commit titles) and in-flight branches (`git branch -r`).
  Classify every hit: **Conflict** (old entry says X, this ticket says Y for the same screen, rule, message or default — quote both, becomes a question and is flagged "change, not new build"), **Impact** (behaviour an older story agreed that this ticket changes, relies on, or could regress — becomes a risk, a plan sub-item or a peer-test line), **Reuse** (already built — scope shrinks, cite the entry), **Same area** (touches the same files, no behavioural overlap — one line). Say "No conflicts" explicitly when there are none.

### 2. Branch and code

```bash
git branch --show-current
BASE=$(git merge-base HEAD origin/main 2>/dev/null || git merge-base HEAD origin/master 2>/dev/null || git merge-base HEAD origin/develop)
git log --oneline $BASE..HEAD          # empty = fresh branch
git diff --stat $BASE...HEAD
```

Work already started → the diff is the developer's interpretation; flag divergences from the ticket as questions and estimate both full story and remaining work. Then locate the affected code for every layer the ticket touches: UI/view, controller, service, data access, DB schema/deploy script, jobs, emails, permissions, tests. Look deliberately for the things that silently double an estimate: a schema change needing a deploy script, a second location (event vs session, web vs check-in app, admin vs attendee), a permission matrix, a third-party integration, a fragile area.

**Built vs to do.** Split every numbered item of the ticket into the pieces it asks for, and for each piece check the code: **Built** (exists and needs nothing), **Built, move / extend / repoint** (exists but has to be shown elsewhere, get a new entry, or have its links changed), or **To do** (does not exist). A "like X" or "similarly" line in a ticket names a model: open X and write down what it really does before copying it (e.g. Poll Responses' export gives percentages per choice, not a row per respondent). An item marked ON HOLD stays out of scope unless the user brings it in; note who decided and when. Existing features the ticket only uses as a model never get their own task, and a split into an Epic of "the model + the new thing" is wrong when the model is already built.

### 3. Analyse

1. Restate as *As a / I want / so that* for your own understanding only; it is not written in the report. A missing "so that" is Q-1.
1b. Related stories from the conflict and impact check: one row each (story, release, relation, what it means here). A Conflict always produces a question; an Impact always lands somewhere downstream (risk, plan sub-item or peer-test line) — never only in the table.
2. Keep the ticket's ACs, then add the missing ones; always one negative case. The plan and peer testing cover only the pieces marked To do or Built, move / extend / repoint: no plan or test line for behaviour that already works and is not touched (no "X still works", "Pause/Publish unchanged", "Poll Responses unchanged"), and the negative case is about what the new behaviour must not do. A new label, menu entry or report name follows the naming of the sibling it sits next to (Poll Responses → Survey Responses); do not invent qualifiers the product does not already use. Work out the justification (ticket section or code ref) during analysis, but the report shows them as an **Implementation plan**, not an AC list: numbered top-level items, one per screen or step in the order the user meets them ("Reports", "Reports > Survey Responses", "Clicking "n Responses"", "Export button in …", "Survey detail page", "Other links to …"), lettered sub-items (a, b, c) with one short behaviour each, and square bullets under a sub-item for what happens on click. It describes behaviour the user can see: no column names, no code refs, no test steps (those go in Peer Testing Instructions). A mockup sits inside the item it illustrates. Every new field that depends on another field (a dropdown that needs an uploaded file, an option that needs a checkbox ticked, a date that needs a mode selected) gets its own sub-item saying it is disabled until that field is valid or selected, and Peer Testing gets the matching "X is greyed out until Y" line, including going back (Clear, untick) (Phong, ELO-4623). Mark a sub-item that depends on an open decision with `[pending: …]`. Other sections refer to them as plan 2, plan 5c and so on. When the user supplies their own draft plan (text or screenshots), keep every item of theirs verbatim and in their order; put each addition in its own sub-item (never reworded into their sentence) and tag it `<span class="chip bvmid">Added</span>`, then list the additions in chat with one line of why each is needed.
3. INVEST: one line per failing letter only.
4. UI/UX pass (only if a screen is touched): add a mockup inside the plan item it illustrates (list page under the list item, dialog under the "Clicking …" item, detail page as the last sub-item of that page), showing the screen as it would look after the change. The mockup uses the project's own CSS and fonts, not copied values: write `<scratch>/mock/<name>_body.html` as a `<body …>` holding the real Razor view's rendered markup with its real classes (copy the view or the closest sibling view, drop Razor code, fill in sample data; no inline styling except a page padding wrapper), then run `bash .agents/skills/ticket-refinement/assets/build-mock-frames.sh "<repo>/Jolly.Eventleaf" "<scratch>/mock" m1:420 m2:900:fixed …` (`:fixed` for a full-page dialog whose layout is `position: fixed`). The script embeds, once per report, the CSS `_Head.cshtml` loads (`bootstrap.min.css`, `bootstrap-select.min.css`, `awesome-bootstrap-checkbox.css`, `fontawesome/all.min.css`, `portal-styles.css`) with the Avenir fonts from `fonts/` and the Font Awesome 7 Pro solid/regular/light icon fonts as base64; every other `@font-face` is dropped. It writes `<name>.html` (an iframe 1200px wide, scaled to the column, plus a `<template>` with the body) and `frames-assets.html` (the CSS template and the script that builds each iframe, sets its height and scale, and puts an "Open full screen in a new tab" link above each mockup that opens the same page unscaled in its own tab; include it once at the end of Section A). Put each `<name>.html` inside the plan item it illustrates, wrapped in `<div class="el-mock">`. Splice all outputs with `cat`/`perl` and never Read them: they are megabytes of CSS and base64, and the report grows by about 3 MB but opens anywhere. JS-built widgets (bootstrap-select, datetimepicker) show as their plain element unless you paste the markup the JS generates. One mockup per screen or dialog touched (a dialog opened from a report uses the `_FullPageModalLayout` markup: `body.full-page-modal`, `.full_page_modal_close_button`, `.full-page-modal-container` › `.full-page-modal-content-container` › `.full-page-modal-content`, `.modal-header` with `h4.modal_drawer_title`, then the view's `.sub_section`). Sample data uses specific, made-up names that cannot be mistaken for another feature (e.g. "Apple Tasting Survey", not "Post-event feedback"). After assembling, render the finished report file itself with headless Edge (`msedge --headless=new --virtual-time-budget=6000 --screenshot=<scratch>\full.png --window-size=1000,2600 file:///<report path>`, run from PowerShell; the time budget lets the iframes load their CSS and fonts) and look at the PNG; rendering the fragment alone hides CSS leaks from the template. Show only the mockup: no intro paragraph, no NEW box or badge, no plan refs, no side panel of cases or warning texts, and no output sketch. The plan and peer testing already explain the behaviour. Norman §9 → unstated behaviour becomes a question with a default, implied behaviour becomes a plan sub-item, data-loss slips become risks.
5. Questions: only those whose answer changes scope, design or estimate. Each carries *why it matters* and a *suggested default*; order by impact on the estimate.
6. Risks and dependencies with code refs.
6b. Impact pass, as the senior engineer who will own this in production (this skill does its own analysis and does not rely on any other skill's output). Refinement is the cheapest point to find the bug a customer would otherwise find. In 5.1 a newer feature (Guide app feedback gate) reused an older flag (`IsCheckedIn`) that the server only filled when self check in was on; nobody asked "who else fills or reads this?" and checked-in attendees were blocked on a live event. For each thing the ticket will change or newly depend on (column, flag, setting, guard, shared helper, business rule, API field, email, message), grep the code and answer:
   - **Readers**: every place that reads it: server, `.Threads`, `Api.Models` (the store apps read these and are not in this repo), views, JS, HTML and Text emails, reports, exports, SQL triggers.
   - **Producers**: every other way the state comes about (UI, import, duplicate session, copy to new event, API, thread manager, Check-in app scan / offline, admin, portal) and the guard around each assignment.
   - **Reuse of an existing flag or helper**: does its meaning and the condition under which it is filled fit the new use ("currently" vs "ever", filled only when X)? If not, the plan needs a dedicated one.
   - **Same rule elsewhere**: portal, Guide app, server save-time check, reports and emails must agree; list each place the plan has to touch.
   - **Time and versions**: live store app builds against the new server; existing rows (defaults, backfill); queued emails and reminders.
   - **Settings matrix and lifecycle**: related settings on and off, each client, each role; duplicate, copy, delete, undo, cancel, check out.
   - **Failure mode and blast radius**: silently wrong vs visible error; what a customer's workaround would cost. When the ticket changes what existing events already do, the plan puts it behind an event or session setting that defaults to today's behaviour for existing rows (the team's feature-flag equivalent), unless the ticket says it applies to everyone; ask the PO when unclear.
   - **Production constraints the developer must know**: new `appSettings` keys and their value per environment, outbound calls to third parties (timeout, what the page shows when they are down), the largest event the screen, report or export must handle, retries and double submits that must not charge, register or send twice. Each one that applies becomes a plan sub-item or a task, so the code is written for production and not only for local data.
   - **API backward compatibility** (when the ticket needs a change to an app endpoint, `Jolly.Eventleaf.Api.Models`, or the public / authorized API): plan it as add-next-to, never rename or remove. That covers the action (its method name is the URL), parameters (bound by name), properties, types and enum values (serialized as integers, append only). Keep the old field filled with what the released app expects. When the shape must change, plan a new action or controller version. The plan names the old → new field mapping and an app-side task or question for the app developer. Peer testing uses the released store build against the new server. Old-field compatibility and the app coordination add to the estimate.
   Major rows become plan sub-items (behaviour the plan must state), questions (when the answer changes scope), or tasks in the breakdown; they also raise the estimate. Every major row gets a peer-test data setup.
7. Task breakdown per layer in hours including review and test; the estimate is built from it, then sanity-checked against the sibling feature's PR footprint.
8. Story or Epic (reference §6). Definition of Ready verdict against the seven items (reference §3): READY / READY WITH ASSUMPTIONS / NOT READY, with the minimum answers needed.
9. Peer testing instructions, in the team's Jira style (see ELO-4657, ELO-4666, ELO-4086 for the reference shape): a numbered outline grouped by screen, pasteable into the ticket's *Peer Testing Instructions* field. Each top-level item is a screen path with menu names in caps (`EVENT INFO > Agenda > Edit a session`, `REPORTS > Posts`); under it, short declarative rules to verify ("Session feedback is greyed out until you pick a Session", "B is greyed out"), not click-by-click steps and no "Expected:" labels. Compact data setups ("Set up four registrants: A checked in, B ..., D never checked in") followed by a filter → result mapping. A "Check on other places" item lists every sibling screen the change reaches. The peer testing data setup covers every major row from the impact pass (step 6b). Cover every plan sub-item, including the negative ones and the defaults of open questions ("per Q-n"). Write the rules from the ticket and the plan, not from an implementation that already exists on the branch: they are the independent check on code the developer (or an AI session) wrote, and cases copied from the code only confirm it. Include rows created before the release (an existing event, a session without the new value) and a large event where the change reaches a list, report or export. Look up real labels once with Grep. UI-only and database read-only (`SELECT` to look up is fine, never `UPDATE`/`INSERT`/`DELETE`); if state is unreachable locally, say where it is. Do not restate the evidence rule; the ticket has its own field for it.
10. Commit plan: the task breakdown split into as many small commits as it naturally divides into (no upper limit), each building on its own and reviewable in isolation. One logical change per commit: one table, one server method or helper with its callers, one screen, one email template pair, one report column. Aim for a diff a reviewer reads in one sitting (roughly 200 changed lines, generated EDMX code and copied email views not counted); a bigger commit is split further, or the plan says why it cannot be. Never split so that a commit fails to build, leaves a caller on the old signature or shows a half-working screen. Order: DB scripts + table files + EDMX first, then data access and server logic, then views/JS, then wiring that is only visible once everything is in (menu entries, dashboard tiles); refactors and reformatting go in their own commit; a merge from master is always its own commit and its own push. Each commit lists its files and a suggested title in the repo style `ELO-xxxx: <what changed, past tense>`. Commits are for the developer to make; never commit for them. No ticket numbers in code comments.
10b. Implementation brief: the spec the developer (or an AI session) codes from, so the first attempt matches the codebase instead of being corrected in review. It does not repeat the plan, tasks or commits; it adds what they do not say. Four parts, each from the code read in step 2:
   - **Scope**: one line "In:" naming the plan items, one line "Out:" naming what the change must not touch (ON HOLD items, sibling screens that only look related, refactors of old code nearby).
   - **Reuse**: per task, the existing method, view or script to copy or call, as `File.cs:123` (the sibling feature found in step 1, `DoesXxxExist` helpers, the Survey session picker, the copy initializers in `Helpers/Database/EventSessions.cs`). Name the thing to reuse, never "follow the existing pattern". A task with nothing to reuse says "new, no sibling".
   - **Don't**: at most 5 traps specific to this ticket that the code shows, each one line with the reason (a flag filled only under a guard, an API field the live app reads, a column missing from a copy path, a template with an HTML and a Text twin). No generic conventions; `.agents/rules/` already carries those.
   - **Done when**: per commit of the commit plan, the check that proves it works on the real stack: which project builds, the `SELECT` whose result must match (read-only), the page and action to open, the peer-test line it satisfies.
11. Database plan, only when the ticket changes schema or data; otherwise one line "No schema change, no deploy script". Rules from `references/database-plan.md`: table DDL in `dbo\Tables\*.sql` AND a library script under the current version folder of `Deploy Queries Library` (newest `x.y` folder, `nn-ELO-xxxx-<What>.sql` naming, `nn` = next free number in the folder); Pre = add-only and idempotent, Post = drops / deletes / backfills the old release still needs, Rollback only when something is dropped; cascade-trigger ALTERs for new tables go in Pre after the create script; register every file in the sqlproj; note the EDMX regeneration and which environments run the script. When there is a schema change, give it its own **Database changes** section before the commit plan, holding only a "New columns" table (table, column, type, default, values). No intro paragraph, no Pre script, no file list and no decisions list. Still check the rest during analysis (Pre script style, sqlproj, EDMX Default Value on NOT NULL properties because EF inserts every column, index, deploy order), and let it show in the tasks and the commit plan. The previous release must still run after Pre, so the app can be rolled back: a new NOT NULL column gets a DB `DEFAULT` (the old EDMX inserts without it), and nothing the old code reads is renamed or dropped in Pre (expand now, contract in Post).

### 4. Write the report

Write only the body fragment below to `<scratch>/body.html`, then assemble. The page head with all CSS is `assets/report-template.html`; never read or retype it. Output goes to the Development sprint folder, never inside the repo. `{Sprint}` is the ticket's Sprint field (e.g. `ELO Sprint 5.2`); if the field is empty use the newest `ELO Sprint x.y` folder and say so.

```bash
ASSET=".agents/skills/ticket-refinement/assets/report-template.html"
OUT="D:/Phong/Jolly Tech/Development/{Sprint}/<TICKET-ID>_Refinement_<MonDD>.html"
mkdir -p "$(dirname "$OUT")"
sed "s|{{TITLE}}|<TICKET-ID> Refinement|" "$ASSET" > "$OUT"
cat "<scratch>/body.html" >> "$OUT"
printf '\n</div>\n</body>\n</html>\n' >> "$OUT"
```

The HTML file is the only deliverable. In chat, reply with the file path as a link and nothing else: no summary, estimate, questions or peer testing text (everything lives in the file). Chat-only or markdown requested → same sections in markdown, no file.

Body fragment skeleton. There is no "Open questions" section and no "Affected code" table: questions and affected files are still worked out during analysis, but an unresolved decision appears only as `[pending: …]` on the plan sub-item it affects and in the estimate rationale, and the files show up in the task breakdown and the commit plan. Refer to decisions in plain words, never as Q-n. There is no "Risks & readiness" section either: INVEST, risks and the Definition of Ready check are still done during analysis, but only their results go in the report — the DoR verdict in its verdict tile, each risk as a plan sub-item, an open question or a peer-test line. The masthead holds only the eyebrow and the title: no standfirst summary paragraph and no facts row (branch, sprint, points, requester, type). The verdict tiles right below already carry the headline numbers.

```html
<header class="masthead">
  <p class="eyebrow">Ticket Refinement</p>
  <h1>TICKET-ID &mdash; Feature title</h1>
</header>

<div class="verdict">
  <div><span class="n">2</span><span class="l">Story points</span></div>
  <div><span class="n mid">medium</span><span class="l">Confidence</span></div>
  <div><span class="n">Story</span><span class="l">Shape</span></div>
  <div><span class="n mid">Ready with assumptions</span><span class="l">Definition of Ready</span></div>
</div>

<section>
  <h2><span class="sec">Section A</span>Implementation plan</h2>
  <style>
    .el-mock, .el-mock * { letter-spacing: normal; text-transform: none; }
    .el-mock h1, .el-mock td, .el-mock th, .el-mock label, .el-mock span, .el-mock a, .el-mock div { font-family: Avenir-Next, calibri, sans-serif; }
    .el-mock table { width: auto; margin: 0; background: transparent; font-size: 16px; }
    .el-mock th, .el-mock td { border-bottom: 0; white-space: normal; vertical-align: middle; font-size: 16px; }
    .el-mock td:first-child { color: #333; }
    .el-mock h1 { line-height: 1.2; }
    ol.plan { padding-left: 22px; margin: 14px 0 24px; }
    ol.plan > li { margin: 14px 0 0; }
    ol.plan ol { list-style-type: lower-alpha; padding-left: 26px; margin: 6px 0 0; }
    ol.plan ol > li { margin: 6px 0; }
    ol.plan ul { list-style-type: square; padding-left: 22px; margin: 6px 0; }
    ol.plan .el-mock { margin: 10px 0 4px; }
    ol.plan .chip { margin-left: 6px; vertical-align: 1px; }
  </style>
  <ol class="plan">
    <li>Screen or step name
      <ol>
        <li>Behaviour the user can see, one short sentence</li>
        <li>Behaviour that depends on a decision [pending: the decision in plain words]</li>
        <li>Addition to the user's own draft <span class="chip bvmid">Added</span></li>
      </ol>
      <div class="el-mock"><!-- contents of <scratch>/mock/<name>.html from build-mock-frames.sh --></div>
    </li>
    <!-- after the last item and before </section>: contents of <scratch>/mock/frames-assets.html, once -->
    <li>Clicking "…"
      <ol>
        <li>Opens …
          <ul><li>Click on … &gt; navigate to … &gt; …</li></ul>
        </li>
      </ol>
    </li>
  </ol>
</section>

<section>
  <h2><span class="sec">Section B</span>Related stories, conflicts &amp; impact</h2>
  <p class="lede">Conflicts: none. <i>or</i> One line naming the conflict and the question it became.</p>
  <table><tr><th>Story</th><th>Release</th><th>Relation</th><th>What it means for this ticket</th></tr>
    <tr><td>ELO-xxxx</td><td>5.1</td><td><span class="chip bv">Conflict</span></td><td><b>Old:</b> "..."<br><b>New:</b> "..."<br><b>Pending:</b> which one wins; change, not new build</td></tr>
    <tr><td>ELO-xxxx</td><td>5.0</td><td><span class="chip bvmid">Impact</span></td><td>Behaviour this ticket changes or could regress<br><b>See</b> plan n / risk / peer test</td></tr>
    <tr><td>ELG-xxx (PR n, git only)</td><td>2025</td><td><span class="chip note">Reuse</span> or Same area</td><td>...</td></tr>
  </table>
</section>

<section>
  <h2><span class="sec">Section B2</span>Already built vs to do (per ticket)</h2>
  <!-- Never use rowspan: the template styles td:first-child as mono/grey/nowrap, so a merged cell pushes that style onto the next column and the table overflows. One colspan group row per ticket item, fixed widths, and the inline reset on every first cell. -->
  <table style="table-layout:fixed">
    <tr><th style="width:42%">What it asks</th><th style="width:16%">Status</th><th style="width:42%">Where / what is left</th></tr>
    <tr><td colspan="3" style="font-family:inherit;font-size:14px;font-weight:600;color:inherit;white-space:normal;background:var(--surface-sunk)">1. Item title as in the ticket</td></tr>
    <tr><td style="font-family:inherit;font-size:14px;color:inherit;white-space:normal">The model the ticket points to ("like X")</td><td><span class="chip note">Built</span></td><td><code>File.cshtml:80</code>; nothing to change (and what it really does, if it differs from the ticket's wording)</td></tr>
    <tr><td style="font-family:inherit;font-size:14px;color:inherit;white-space:normal">Piece that exists elsewhere</td><td><span class="chip bvmid">Built, move</span></td><td><code>File.cs:532</code>; what has to change (or Built, extend / Built, repoint)</td></tr>
    <tr><td style="font-family:inherit;font-size:14px;color:inherit;white-space:normal">Piece that does not exist</td><td><span class="chip bv">To do</span></td><td>Where it goes</td></tr>
  </table>
</section>

<section>
  <h2><span class="sec">Section C</span>Estimate</h2>
  <table><tr><th>#</th><th>Task</th><th>Layer</th><th>Hours</th></tr>
    <tr><td>T1</td><td>...</td><td>DB</td><td>3</td></tr>
    <tr><td></td><td><b>Total ~n h</b> &mdash; dev x &middot; review y &middot; test z &middot; deploy w</td><td></td><td></td></tr>
  </table>
  <!-- No sibling-feature or rationale paragraph; if ≥ 8 points or Epic, add only the split as a table. A 5-point Story may add a slice table (slice, scope, tasks, points) when the user asks how to split it. -->
</section>

<section>
  <h2><span class="sec">Section D</span>Peer testing instructions</h2>
  <ol class="pti">
    <li><b>MENU &gt; Page &gt; Sub-area</b>
      <ol>
        <li>Rule to verify, one line
          <ul><li>Detail or value list</li></ul>
        </li>
        <li>Negative rule ("X is greyed out until Y")</li>
      </ol>
    </li>
    <li><b>Data setup and result mapping</b>
      <ol>
        <li>Set up registrants: A ..., B ..., C ...</li>
        <li>Filter or action &gt; who is affected
          <ul><li>Case 1 &gt; A, B</li><li>Case 2 &gt; B only</li></ul>
        </li>
      </ol>
    </li>
    <li><b>Check on other places</b>
      <ul><li>MENU &gt; sibling screen the change also reaches</li></ul>
    </li>
  </ol>
</section>

<section>
  <h2><span class="sec">Section E</span>Implementation brief</h2>
  <p class="lede"><b>In:</b> plan 1&ndash;4. <b>Out:</b> what must not be touched, one line.</p>
  <table style="table-layout:fixed">
    <tr><th style="width:10%">#</th><th style="width:45%">Reuse</th><th style="width:45%">Don't</th></tr>
    <tr><td>T1</td><td><code>Helpers/Database/EventSessions.cs:210</code> DuplicateEventSession initializer; add the column in all three copies</td><td>Do not read <code>IsCheckedIn</code>: only filled when self check in is on</td></tr>
  </table>
  <table><tr><th>Commit</th><th>Done when</th></tr>
    <tr><td>C1</td><td>Database.Sql and Database.Models build; <code>SELECT ... FROM EventSessions</code> shows the new column with its default on an old session</td></tr>
  </table>
</section>

<section>
  <h2><span class="sec">Section F</span>Commit plan</h2>
  <table><tr><th>#</th><th>Commit</th><th>Files</th><th>Why this order</th></tr>
    <tr><td>C1</td><td><code>ELO-xxxx: added X table and deploy script</code></td><td><code>dbo/Tables/X.sql</code>, <code>Deploy Queries Library/5.3/Pre/01-ELO-xxxx-AddX.sql</code>, sqlproj, EDMX</td><td>Schema first so every later commit builds against it</td></tr>
    <tr><td>C2</td><td><code>ELO-xxxx: ...</code></td><td>...</td><td>...</td></tr>
  </table>
  <p class="lede"><b>Database plan.</b> No schema change, no deploy script. <i>or</i> Pre: ... &middot; Post: ... &middot; Rollback: none (add-only) &middot; EDMX: ... &middot; Runs on: ...</p>
</section>

```

Chips on questions: `chip bv` when the answer can move the estimate a bucket (write the delta, e.g. `+1 pt`), `chip bvmid` for design/scope only, `chip note` for permissions or data. Peer testing outline: `ol.pti` with nested `ol`/`ul`, top-level items bold screen paths with menu names in caps, no chips, no "Expected" labels. Escape `<` and `>` in code as `&lt;` and `&gt;`. Never use arrows (`→`, `&rarr;`, `->`) anywhere in the report: put each part on its own line (`<br>`) or write it out ("See Q-2", "becomes").

## Story point scale (project standard)

**1 point = 1 developer day**, everything included (investigation, coding, tests, PR review and fix-ups, peer and QA testing, deploy scripts). The number goes in Jira's **Story Points** field; *Time Estimate* is a range feeding Jolly Rank and cannot be summed (reference §8).

| Points | Meaning |
|---|---|
| 1 | up to 1 day |
| 2 | ~2 days |
| 3 | ~3 days |
| 5 | ~a working week |
| 8 | > 5 days — must be split |
| 13 | > 10 days — split or Epic |

Rules: build bottom-up from the tasks, sanity-check top-down against the sibling PR; give both numbers when a question crosses a bucket ("2 if Q-5 = default, 3 if yes") and set confidence low; ≥ 8 needs a split into vertical slices, each with its own points; several user goals, unclear *what*, or not buildable in one sprint → Epic with pointed children; unknown-heavy → propose a 1–2 point spike ticket instead of padding; if the ticket already carries points, do the bottom-up anyway and explain the difference.

## Quality bar

- Every code claim has a `File.cs:123` ref; every requirement claim has a ticket ref.
- Facts, hypotheses and unknowns are kept apart (agent-kit, 2026-11-12). In Related stories, Risks, the impact pass and the Don'ts, each claim is one of: **Verified** (the body was read at `File.cs:123`, or a `SELECT` was run and shows it), **Hypothesis** (likely from the code read so far, with what would confirm it), or **Unknown** (could not be checked here: store app code, staging data, third-party behaviour). Tag a Hypothesis or Unknown with `<span class="chip bvmid">Hypothesis</span>` / `<span class="chip bvmid">Unknown</span>`; untagged means Verified. An Unknown that changes scope or estimate becomes a question; a Hypothesis is never written as fact in the plan or the brief.
- Questions are answerable in one sentence by a PO. Five sharp questions beat twenty vague ones.
- A small clear ticket gets a short pack: 1 point, high confidence, zero blocking questions is a good outcome. Do not manufacture doubt.
