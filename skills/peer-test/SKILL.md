---
name: peer-test
description: "Walk Eventleaf ticket peer-test steps in local Edge using Playwright, capturing screenshots, traces and an evidence-backed report."
---

# Peer test in Edge with screenshots

Tool: `.agents/tools/peer-test/peertest.py` (Playwright 1.63, `channel="msedge"`, the installed Edge). Localhost only: the tool refuses any other host. Run it, and `verify.py`, with `py -3.14`: Playwright is installed only in Python 3.14, and plain `python` is 3.15 since late Nov 2026 (`No module named 'playwright'`).

## Screenshots: best quality, at Phong's screen

Phong (2026-12-01): every evidence image must be the best quality his screen can show, the same size and sharpness as what he sees on his monitor.

- Evidence screenshots come **only** from `peertest.py`. It reads Phong's primary monitor from Windows at start (now 1920x1080 at 100%) and sizes the window and pixel ratio so each PNG has exactly the screen's pixels: lossless PNG, not downscaled, text as sharp as on screen. The run prints the size (`Screenshots: 1920x1080 PNG ...`). `--screen 1920x1200@1.25` matches the laptop panel instead, when Phong asks for it.
- Never use the built-in browser pane, browser extension or computer-use screenshots as evidence (ELO-4790, 2026-12-01: copied browser-pane tool results were JPEG of 13-44 KB, downscaled and blurry). Those are for looking around only. Never pass `scale`, never convert to JPEG, crop, resize or re-compress a shot.
- Before reporting, check every evidence PNG: its pixel size equals the size the run printed and the text is readable when opened at 100%. A shot that fails this is retaken, not used.
- When what a step proves lies below the window, scroll it into view (`{"scroll": ...}`) or split the step; never shrink the page to fit.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- **Performance**: the report shows how long each step took; a step much slower than the others (or than the same step in the previous run) is a finding to look into, not noise.
- **Quality**: every check comes from the newest spec and is verified against the screenshot; never loosen a check to make it pass.
- **Stability**: the plan sets every piece of state it depends on itself (page size, sort, filters, open drawers), because the site remembers choices between runs. A step that passes on one run and fails on the next is a stability finding, never something to retry until green.
- **No patches**: after any change to the plan, the tool or the code under test, run the whole plan again from step 1 after `--login-only`, never only the failed step. The result counts only when the full run is clean twice in a row.

## 1. Spec

- Use the **newest** refinement: `D:\Phong\Jolly Tech\Development\*\<ID>_Refinement_*.html`, highest date. Older packs can describe behaviour that was changed later (ELO-4421: the Sep29 pack said a thumbnail opens a new tab, the Sep30 pack and the code use a lightbox). Read Section A (plan) and Section D (peer testing); when they differ, the plan sub-item decides and the difference is noted in the report.
- No refinement: the ticket's own Peer Testing Instructions field, or the `_Verify.sql` UI checks.
- Write the expected results from the spec before opening the view, so the checks stay independent of the code.
- Existing cases first: look the ticket up in `D:\Phong\Jolly Tech\jollytechnologies\Eventleaf.Tests\traceability.md` and read its cases in `specs/<domain>/`. Run them next to the plan (`npm run test:ui -- --grep @ELO-xxxx`, `npm run test:api -- --tags=ELO-xxxx`, from that folder) and the domain's cases (`--grep @domain-<name>`) for regressions. The plan covers only the Section D lines those cases do not; reuse their wording for the lines they do.
- That suite is stable: never edit, skip or loosen one of its cases to match the screen. When a case fails because the ticket changed that behaviour on purpose, report it with the case ID, the old and new expected result and the ticket line, and ask Phong before anything in that repo changes ("Test suite" in `.agents/project.md`).

## 2. Data and selectors

- Find test data with read-only `SELECT`s against `(LocalDB)\JollyCloud` (customer 1 = the local organizer). Never `INSERT`/`UPDATE`/`DELETE`; when the data a step needs does not exist, either create it through the UI as a step of the plan, or mark the step "not run: needs <data>".
- Take selectors from the real Razor view (`id=`, grid id, button text) and, when unsure, from a quick DOM probe with Playwright. Prefer ids and visible text; `<option>` texts are checked with `text` on the `<select>`, not `visible`.
- Move through the app only by clicking the UI in the order a user would (menu, list, row, tab, button), exactly as the spec's steps read. `goto` is allowed only for a portal's entry page: the organizer event list (`/Customer/Event/EventList?customerId=1`, where the tool already starts) and `/Join` for the attendee portal, opened once in its own role (`{"as": "attendee"}`; Join's sign-in page signs out whoever is signed in, so the attendee runs in a second browser context and `{"as": "organizer"}` switches back); never `goto` a deep link (edit page, `?sessionId=`, `?eId=`, a token or sign-in link taken from an email or the DB), even when it is faster. Every later page is reached by clicks from the page before.
- A step's checks run after its actions, so whatever it opened (drawer, modal) stays open for them; the next step closes it with its own close button as its first action (a reopened drawer also proves the values were saved).
- A sign-in code sent by email is typed into the page the way the attendee would read it from their inbox: `{"emailCode": [selector, email]}` takes the 6-digit code from the local smtp4dev (http://localhost:5000; Threads on 44320 must be running to deliver it). Never open the link in that email.
- When a spec line can only be reached through anything else outside the page (a value from the DB, a link from an email), do not work around it with a URL: mark the step "not run: needs <what>" and tell Phong.
- Accounts (`"account"` in the plan): `organizer` = customer 1 (Ultimate, about 2,400 registrations), `starter` = customer 8 (no subscription, so Starter plan; event "ELO-4820 Starter probe"; spam check skipped by a Cloud Admin, see below), `admin` = Cloud Admin, who can open any customer from Admin > Customers (customer 7 "Phong Jolly" is Ultimate with few registrations). A Cloud Admin viewer changes some results (for example registration counts include deleted events for cloud users), so a check about what a visitor sees runs as the customer's own organizer when one exists.
- What is in `<head>` (meta tags, canonical links, scripts) is proved with `{"viewSource": true}`: it opens the page's HTML source in a new tab, the step's screenshot shows the line, and `text` / `notText` on `body` checks it. Every source step also checks a marker only that page has (`<meta property="og:type"` for attendee pages), because a `notText` check on the wrong page always passes. The next step goes back with `{"as": "<role>"}`.
- A run that needs many attendee registrations on a Starter customer trips the app's spam guard (ELO-4820, 2026-12-01): 10 registrations within 5 minutes, or all from one IP (locally always true), disable the customer and put the event in review. Customer 8 has "Skip spam checks for this customer's events" ticked for that reason. Every Review page Submit also waits 11 s (`PreventSpam` on `OrderSummaryPost`, 10 s per visitor). A plan that registers people cancels them again at the end through the organizer's Registrations grid (row ••• > Cancel Registration), so the next run starts from the same count.

## 3. Plan file

Write `D:\Phong\Jolly Tech\Development\<Sprint>\<ID>_PeerTest_<MonDD>\plan.json` (format in the tool's docstring): one step per Section D line that the UI can show, `id` = the Section D numbering (`D2c`), `title` = the line in plain words, `do` = actions, `expect` = checks. Lines that cannot run locally (staging-only data, store app, other roles without a test account) stay out of the plan and are listed in the report as "not run" with the reason.

## 4. Sign in first, then run

Always sign in before any test step, and stop if it fails:

```bash
py -3.14 .agents/tools/peer-test/peertest.py --login-only
```

- It must print `Signed in: session saved in ...`. If the saved session is stale it signs in again with the local organizer test account; add `--relogin` to force a fresh sign-in.
- If it cannot sign in (site down, account file missing, wrong password), do not run the plan: say what failed. Site down means the IIS Express sites are not running (`..\build-and-run-eventleaf.bat /nobrowser`, Phong starts it); "Server is not found" from LocalDB means `..\start-eventleaf-services.bat`.
- Never run steps against the login page: every plan step assumes a signed-in organizer.

Then run the plan through the evidence runner, so the result is recorded against the content it ran on:

```bash
py -3.14 .agents/tools/verify/verify.py ui --plan "<plan.json>" -- --slow 250
```

- It runs `peertest.py` with the arguments after `--`, streams its output, keeps a copy of `results.json` in `<Sprint>\<ID>_Evidence\`, and records `PASS` only when every plan step has a result written by this run and all are `PASS`. `verify.py status` then shows the run as `ui:<plan folder>`, and as `STALE` once the code or the plan changes.
- `peertest.py` alone (same arguments) is fine for trying a plan out; that run is not evidence.

- No video: Phong decided (2026-10-08) that Playwright plus a screenshot per step is enough. Edge runs headless by default, so the run does not touch his mouse or screen; `--headed` opens a visible window to watch, `--slow MS` slows every action.
- Run it directly (not piped through `tail`) so `Signed in.`, each `[n/N] PASS|FAIL ...` line and the final `Report:` line show up as they happen; relay that progress. About 10 steps take under a minute.
- The browser window matches Phong's screen (see "Screenshots" above; replaces the fixed 1920x1200 of 2026-10-08). Content below the window is not in the screenshot; end the step's `do` with `{"scroll": "<selector>"}` when what it proves sits lower on the page.
- Narrow screens (Phong, 2026-10-27): a step that ends on an Attendee, Join or event page gets `"widths": [1440, 1024, 768, 375]`; organizer steps whose layout the ticket changes get `"widths": [1440, 1024]`. `--widths 1440,1024,768,375` does it for every step. After the step's checks the tool takes one extra screenshot per width (window size only, still desktop Edge) and puts the window back. A page wider than the window prints `WARN horizontal scroll at 375px`; it does not fail the step, but open that screenshot and report it in Section D (or Section A when the ticket is about that page's layout). Go through the "UI checklist before delivery" in `.agents/rules/razor-views.md` on those screenshots.
- Output in the plan's `out` folder: `shots/` (screenshot of the browser window, not the full page, after every step), `report.html` (pass/fail table with the screenshots; clicking one opens it in a new tab), `results.json`, `trace.zip` (every action, DOM snapshot and network call: `python -m playwright show-trace <path>`).
- Sign-in uses the organizer test account in `D:\Phong\Jolly Tech\jollytechnologies_working\local-test-accounts.txt` (outside the repo, values never printed or copied anywhere) and stores the session in `~/.codex/peertest-auth/`.

## 5. Read the result before reporting

For every FAIL, open its screenshot and decide which it is:
- **Selector/plan mistake** (the screenshot shows the expected behaviour): fix the plan and rerun. Never loosen a check just to make it pass.
- **Real difference** from the spec: keep the FAIL, name the spec line, the view/controller `file:line` that causes it, and what the user sees.
- Server errors (HTTP 5xx) and page errors are captured per step and fail the step.
- When a step sends email, read what smtp4dev actually received (recipient, subject, body with the tokens merged) through its API (`http://localhost:5000/api/messages`, GET only) and put that in the summary; the inbox screenshot alone does not show the body.

## 6. Summary report (always, next to the run)

Before writing the summary, read `assets/summary-template.html` completely and use its masthead, verdict tiles, cards, and section structure. Do not substitute a hand-written table-only HTML page for the template.

Keep each run's plan, screenshots, trace, results, and runner report in its own output folder so a later run cannot overwrite earlier evidence. When the user restricts output to a folder, keep the summary and evidence ledger there too (`verify.py --evidence-dir <allowed folder>`); explicit output restrictions override the default paths below.

Before handoff, reconcile every requested spec line with its evidence and status, check all local report links, and inspect the rendered summary. A runner PASS applies only to its actual assertions, never automatically to the entire spec line. Any unexecuted check remains NOT_RUN with a concrete reason; do not stop an authorized run merely because some checks are still unfinished.

Every peer test also gets a written report in the QA review style (Phong, 2026-10-08), besides the tool's `report.html`:

- File: `D:\Phong\Jolly Tech\Development\<Sprint>\<ID>_PeerTest_<MonDD>.html`, next to the `<ID>_PeerTest_<MonDD>\` run folder. Start from `assets/summary-template.html` and fill every `{{...}}`; drop a section that has nothing in it.
- Masthead: ticket ID and Jira summary, build (branch @ short sha), role, run time, spec source. Verdict tiles: steps run, passed, differences from spec, not run.
- Section A, Differences from the spec: one card per real FAIL from step 5, most important first, with the UI path, the spec line it breaks (quoted short, with its source), what the screen showed, the cause as `file:line`, and its screenshot.
- Section B, Passed: one card per spec line (group the steps that prove it), with the UI path, expected, what was seen, and its screenshots.
- Section C, Not run: each spec line left out of the plan, with the reason and what would make it runnable.
- Section D, Notes: observations outside the spec and environment caveats, and the `Eventleaf.Tests` runs (command, `passed / failed / skipped`, report path; each skipped case as not run with its reason). A failed case is a card in Section A with its case ID, like any other real difference.
- Screenshots and the link to `report.html` are relative paths into the run folder, each wrapped in `<a target="_blank" rel="noopener">` so a click opens a new tab and the report stays put.

Reply with the link to the summary report and to `report.html`, the count as `n PASS, n FAIL, n NOT_RUN` (agent-kit, 2026-11-12: a spec line left out of the plan or a step that errored before its checks is `NOT_RUN`, never counted as passed), each real difference in one line, and the `NOT_RUN` lines with their reason. A peer test proves "verified locally"; it is not Phong's acceptance and not a release.
