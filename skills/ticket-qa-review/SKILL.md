---
name: ticket-qa-review
description: "Review an Eventleaf branch against a ticket and produce a local QA report with reproducible failures and risk-ranked edge cases."
---

# Ticket QA Review

Find what the current branch gets wrong against a ticket and give a tester reproducible UI steps. The report contains only failure cards: no summary paragraph, no branch/commit facts, no scope lede, no "Repro reliability" block, no notes section, no coverage table, no PASS cases. Every step must be clickable in the app, never "call the API with X".

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- Edge cases always include performance (largest event, page size 200, export of everything, slow third party) and stability (double submit, refresh after POST, failure in the middle of a save, thread retry, old rows, old app builds), next to the functional cases.
- **No patches**: each time the branch changes, review the whole branch against the ticket again from the start; earlier results are re-checked, not carried over.

## Evidence rule (non-negotiable, overrides the token budget)

No guessing. Every claim in a card is backed by evidence that was actually opened or observed in this session. A wrong BV1 costs more than a missed Low.

- **Read the body, not the name.** Every method in a causal chain is opened and its body read before it is cited. A method name, parameter name, comment or naming convention is never evidence. Example of the failure this prevents: `EnumHelper.GetStringDescFromEnum` returns the enum *name*, not the `[Description]`; a card built on its name reported a BV1 that did not exist.
- **Values that cross a boundary are proven at the boundary.** What is stored in the DB, written to an export, sent in an API response or shown on screen is confirmed by the code that writes it (read in full) or by observing it: a `SELECT`, a real exported file, the page text, the network response. Never by reasoning about what it "should" be.
- **Repro uses real artefacts.** When a card is about a file, response or state another feature produces (export, template, email, API payload), produce it with that feature and use it. A hand-made file that "looks like the export" is not evidence about the export.
- **Pre-report gate.** Before writing `body.html`, check each card link by link: can every `File:line` be opened and show exactly what the link claims? Any link that was inferred is either verified now or the card is dropped; if it cannot be verified (app code not available, state unreachable locally), the title carries `❓ needs manual verification` and the Actual names the unverified link.
- **Fact, hypothesis or unknown** (agent-kit, 2026-11-12): every claim in a card is Verified (read in full or observed), a Hypothesis (said as such, with the check that would confirm it), or Unknown (cannot be reached locally); a method or commit that only matches the symptom is a Hypothesis until its body or a run shows the cause. A card resting on a Hypothesis or Unknown carries `❓ needs manual verification` in its title, as in the pre-report gate.
- **Say how each card is known.** "Actual per code" only for what was read; "Actual (reproduced <date>)" only for what was observed. A runtime result that differs from the prediction is reported as observed, and the prediction is corrected, never stretched to fit.

## Chat title

Once the ticket is read, rename the chat to `<ticket ID> <summary exactly as in Jira, tags included>`, e.g. `ELG-451 (IMP)(SOC2) Add 2FA support`, using `set_session_title` with `session_id: "self"`.

## Token budget (strict)

- Batch independent reads and greps into one response.
- Never read whole changed files. Read the `-w` diff; open unchanged code only with Grep or Read `offset`/`limit` (about ±40 lines around the method) when a specific failure hypothesis needs it.
- Skip generated and mechanical files: `*.edmx`, `*.Designer.cs`, `*.min.*`, compiled `.css` next to a `.scss`, `*.csproj`/`*.sqlproj` item lists, lock files. For one signature change repeated across many call sites, verify with a single Grep instead of reading each hunk.
- Once the code clearly satisfies a criterion, move on. Do not gather evidence for behaviour that works.
- Do not read the CSS asset, do not Read the finished report back, do not re-read files already in context.
- Caps: at most 8 FAIL cards, about 120 words per card.

## Workflow

### 1. Ticket

- Use the file path or pasted text already in the chat; search the repo (e.g. `docs/tickets/*.pdf`) only if there is none. No ticket anywhere → ask; never invent requirements.
- PDF: `pdftotext "<file>" -` (quote the path). Empty or garbage output means a scanned PDF → ask for the text.
- As soon as the ID and title are known, rename this chat session to `<TICKET-ID> <ticket title>` (title exactly as on the ticket) with `mcp__ccd_session_mgmt__set_session_title` (`session_id: "self"`; load it via ToolSearch if deferred). If the tool is unavailable or the rename is declined, carry on without it.
- Number acceptance criteria AC-1, AC-2, ... from the description, peer-testing steps and reviewer issues (tag those like `DZ #1`). This list stays internal.
- Before opening the diff, write the expected result of each AC and the edge cases the ticket implies (one line each) to `<scratch>/expected.txt`. Test cases derived from the code only confirm what the code does; when the same session wrote the code, this is the only independent check.
- Then add the existing cases from the stable suite `D:\Phong\Jolly Tech\jollytechnologies\Eventleaf.Tests`: the ticket's row in `traceability.md` and the cases of each domain the branch touches (`specs/<domain>/*.md`). Note their IDs next to the ACs they cover.

### 2. Diff

`<scratch>` is the session scratchpad directory, or the system temp dir if there is none.

```bash
BASE=$(git merge-base HEAD origin/main 2>/dev/null || git merge-base HEAD origin/master 2>/dev/null || git merge-base HEAD origin/develop)
git log --oneline $BASE..HEAD
git diff --stat $BASE...HEAD
git diff -w $BASE...HEAD -- . ':!*.edmx' ':!*.Designer.cs' ':!*.min.*' > "<scratch>/diff.txt"
```

Read `diff.txt` in chunks. Ambiguous base → ask. Branch already merged → diff the ticket's commits against their merge-base and say so in the chat reply.

### 3. Hunt failures

Map each AC to its code mentally. An AC with no code or only half done becomes a BV1 card (title starts "Not implemented:" or "Partly met:").

When the local sites run, run the noted `Eventleaf.Tests` cases from that folder (`npm run test:ui -- --grep @ELO-xxxx`, `--grep @domain-<name>`, `npm run test:api -- --tags=ELO-xxxx`). A failed case is observed evidence: it becomes a card titled with the consequence, the case ID in the first step and "Actual (reproduced <date>)" from the run, ranked like any other card. Never edit, skip or loosen a case in that repo; when the ticket changes that behaviour on purpose, say so in the card and leave the test change to Phong's OK ("Test suite" in `.agents/project.md`). The footer names the run (`Eventleaf.Tests: n passed, n failed, n skipped`), or `Eventleaf.Tests not run: <reason>` when the sites are not running. Then probe the changed code with the checklist below. Report a FAIL only when the code shows it, under the Evidence rule above; if the code cannot confirm either way, add `❓ needs manual verification` to the title. When a fix exists at one level (session), check the sibling level (event).

### 4. Write the report

Write only the body fragment below to `<scratch>/body.html`, then assemble. The page head with all CSS is `assets/report-template.html`; never read or retype it.

```bash
ASSET=".agents/skills/ticket-qa-review/assets/report-template.html"
OUT="D:/Phong/Jolly Tech/Development/<Sprint folder name>/<TICKET-ID>_QA_Review_<MonDD>.html"
mkdir -p "$(dirname "$OUT")"
sed "s|{{TITLE}}|<TICKET-ID> QA Review|" "$ASSET" > "$OUT"
cat "<scratch>/body.html" >> "$OUT"
printf '\n</div>\n</body>\n</html>\n' >> "$OUT"
```

- **Sprint folder name**: the ticket's `Sprint` field verbatim (e.g. `ELO Sprint 5.2`), or the folder that already holds the ticket's refinement. Reuse an existing folder with a slightly different name instead of creating a second one. If the sprint cannot be determined, ask.
- **File name**: `<MonDD>` is today's date as a 3-letter English month plus the day with no leading zero (`Oct6`). If the file already exists, append `_2`, `_3`; never overwrite a previous report.
- Never write the report inside the repo.

Reply in chat with the file path as a link and nothing else. If the user asks for chat or markdown output, use the same sections in markdown and skip the file.

Body fragment skeleton:

```html
<header class="masthead">
  <p class="eyebrow">Ticket QA Review</p>
  <h1>TICKET-ID &mdash; Feature title</h1>
</header>

<div class="verdict">
  <div><span class="n">n</span><span class="l">Criteria checked</span></div>
  <div><span class="n bad">n</span><span class="l">Expected failures</span></div>
  <div><span class="n mid">n</span><span class="l">Not implemented</span></div>
  <div><span class="n">n</span><span class="l">Needs manual check</span></div>
</div>

<section>
  <h2><span class="sec">Section A</span>Edge cases &mdash; expected to FAIL</h2>
  <p class="lede">Shared root cause, if several cards have one.</p>
  <div class="tc fail">
    <div class="tc-head"><span class="tc-id">TC-1</span><h3 class="tc-title">&#9888;&#65039; Consequence, not input</h3><span class="chip bv">BV1</span></div>
    <ol>
      <li><span class="nav">Event &gt; <b>MENU</b> &gt; Page &gt; Show dialog "Title"</span></li>
      <li>One action per step.</li>
      <li><b>Expected:</b> what the ticket implies.<br><span class="actual"><b>Actual per code:</b><br>first link of the causal chain with <code>File.cs:123</code><br>next link with <code>File.cs:140</code><br>can anyone recover?</span></li>
    </ol>
  </div>
</section>

<footer>Reviewed against TICKET &middot; commits sha..sha &middot; base sha</footer>
```

"Criteria checked" is the number of ACs; the other three counters count cards. Chips: `chip bv` for BV1-BV4, `chip bvmid` for BV5-BV7 and Low, optional `chip note` for a reviewer tag. If there are no failures, keep Section A with a one-line lede saying so.

## Card rules

- Title starts with ⚠️ and states the consequence ("Certificate is unobtainable when...", not "Test feedback window").
- Nav step: `>` chain from the top menu, menu names bold, UI labels quoted exactly. Look labels up once with Grep and reuse them.
- Last step holds Expected plus Actual per code, with the causal chain as `File:line`. Expected, Actual per code and each link of the causal chain go on their own line (`<br>`); never join them with arrows (`→`, `&rarr;`, `->`) anywhere in the report.
- Steps are UI-only. The database is read-only in a repro: `SELECT` to look up an id or observe a side effect is fine; never `UPDATE`/`INSERT`/`DELETE`, backdate rows, flip flags, or hack config to manufacture state. If the state is unreachable through the UI locally, say so, name where it is reachable (staging with sandbox processor), and prove the failure from code.
- Escape `<` and `>` inside code as `&lt;` and `&gt;`.

## Business value ranking

Sort cards by rank, then likelihood. A card may carry two tags (BV2/BV5); sort by the higher one.

| Rank | Category |
|------|----------|
| BV1 | Code does not do what the ticket says (includes not implemented / partly met) |
| BV2 | Unhandled exception takes down a page or the app service |
| BV3 | Security: authz bypass, injection, IDOR, data exposure |
| BV4 | Payment fails or double-charges |
| BV5 | Registration data lost or written incorrectly |
| BV6 | Check-in app cannot check anyone in during a live event |
| BV7 | Concurrency: locks, deadlocks, races |
| Low | Cosmetic / other |

## Edge-case checklist

- Null or empty input; missing related entity (deleted session, template, registration type)
- Lower-privileged role reaching the UI or endpoint
- Double submit, two admins editing, background job racing the UI
- Partial save when a later step throws; email sent vs DB rollback
- Non-ASCII text, long strings, timezone or culture formatting
- Retry or refresh on payment or registration submit
- Wrong file type or size, unknown merge fields
- Entity changed between steps; UI change not saved but an action still runs on the stored state
- Empty sequence: `.First()` / `.Single()` / `.Max()` on no rows (event with no sessions, session with no check ins)
- Works on the developer's data only: a query EF6 cannot translate to SQL (`NotSupportedException` on first run), a NOT NULL column or column length that only SQL Server enforces, rows created before the release with the new column null
- `.Result` / `.Wait()` in a request, fire-and-forget `Task.Run` for an email or save, a new outbound HTTP call without a timeout
- A navigation property read per row on a large event's list, report or export
- A `catch` that returns `false` / empty so the page says "nothing found" instead of an error; a log line without the event / session / registration id
- A value hardcoded for one environment (URL, e-mail, processor id) or a new `appSettings` key missing on staging
- A behaviour change that switches on for every existing event at deploy instead of behind a setting

## Impact beyond the diff (senior QA pass)

Think like the senior QA who signs off a release for a large live event. This skill does its own analysis; it does not rely on any other skill's output. The failures customers find are rarely in the ticket's happy path. They are where the changed thing meets something the developer did not test. Example: in 5.1 the Guide app blocked checked-in attendees from session feedback because the server filled `IsCheckedIn` only when self check in was on; peer tests had only checked in through self check in.

For each thing the branch changes (column, flag, setting, guard, shared helper, business rule, API field, message), grep the branch and ask:

1. **Other ways into the state**: can the state be produced by a path other than the feature's own? Import, duplicate session, copy to new event, admin action, Check-in app scan (and offline), virtual auto check in, portal, Guide app, thread manager. Each one the code treats differently is a card candidate.
2. **Other readers**: which other screens, emails (HTML and Text), reports, exports, threads and app endpoints read what changed, and do they still show the right thing?
3. **Same rule in two places**: does the portal, the Guide app, the server's save-time check and the report agree? One client hiding a button can mask a wrong answer in another, so test the client that submits.
4. **Guards and defaults**: a value filled only inside an `if` keeps its default (`false`, `0`, `null`) when the branch is skipped, and a reader that does not share the guard gets a wrong "no".
5. **Related settings flipped**: every setting the code branches on, the other way round (self check in off, feedback "only checked in" on, ticket restriction on, registration type hidden).
6. **Reversals and repeats**: undo, cancel, check out then act, check in twice, refund, transfer, edit after save.
7. **Time and versions**: the live store app build against this server, events and rows created before the release, emails and reminders already queued.
8. **Blast radius**: silently wrong vs visible error, how many attendees, and what the organizer's workaround costs.
9. **Old clients against the new server**: if the branch touches `Jolly.Eventleaf.Api.Models`, an `*ApiV*Controller`, the `Jolly.Eventleaf.Api` project or a helper that fills an API model, check what the **released** Guide / Check-in / Lead Retrieval / Desktop app or a customer integration receives:
   - renamed or removed action, parameter or property (the old app gets a 404 or a default value)
   - changed type, nullability, or null vs empty
   - enum or `ResultCodes` numbers shifted by an insert, or a new code the old app does not know
   - a field kept by name but filled under a new condition or with a new meaning
   - stricter validation the old app cannot satisfy

   The card's steps use the live store build, and the Actual per code names the field and the app branch that reads it. When the app code is not available, tag the card `❓ needs manual verification` and name the field and scenario for the app developer.

Rank by the table above. A combination reachable on a live event that silently blocks attendees or corrupts data is BV1-BV6 even if the setting looks rare.
