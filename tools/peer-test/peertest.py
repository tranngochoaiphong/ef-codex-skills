"""Run a peer-test plan in Microsoft Edge (Playwright), screenshot every step, keep a trace, write an HTML report.

Usage:
    python peertest.py --login-only [--account admin]   (sign in first)
    python peertest.py <plan.json> [--headed] [--slow MS] [--relogin]

Plan (JSON):
{
  "ticket": "ELO-4421",
  "title": "Posts report",
  "baseUrl": "https://localhost:44300",            optional, default below
  "account": "organizer",                          optional: "organizer" (default), "admin" (Cloud Admin, Admin area)
                                                   or "starter" (customer 8, no subscription = Starter plan)
  "out": "D:/Phong/Jolly Tech/Development/ELO Sprint 5.2/ELO-4421_PeerTest_Oct7",
  "steps": [
    {"id": "1a", "title": "REPORTS > Posts opens from the Reports page",
     "do":     [{"goto": "/Customer/Reports?eId=..."}, {"click": "text=Posts"}],
     "expect": [{"visible": "h1:has-text('Posts')"}, {"text": ["#grid", "Apple Tasting"]}]}
  ]
}

Actions (in "do"): goto, click, dblclick, fill [sel, value], type [sel, text] (key by key, for fields that react to
keyup), select [sel, value or label], check, uncheck, press [sel, key], hover, upload [sel, path], waitFor (selector),
wait (ms), scroll (selector), reload (true: reload the page; on a page shown by a form post Edge sends the post again,
as F5 + "Continue" on "Confirm Form Resubmission" does), viewSource (true: open the current page's HTML source in a new tab, as Ctrl+U does, so a
screenshot proves what is in <head>; check it with "text": ["body", "<meta ..."]; "as" a role goes back to the page),
download [sel, saveAs], emailCode [sel, toEmail] (types the 6-digit code from the newest
mail to toEmail in the local smtp4dev inbox received during this step; [sel, toEmail, regex] types the regex's first
group from the newest mail to toEmail received at any time, e.g. "Code: (\\w{8})" from a registration confirmation), as ("organizer" | "attendee": switch to that
browser context; the attendee one starts signed out and is opened on first use), clickNewTab (selector or [selector, role]:
click a link that opens a new tab, e.g. VIEW EVENT PAGE, and carry on in that tab; with a role name the tab becomes
that role, so "as" switches between it and the tab it was opened from).
Checks (in "expect"): visible, hidden, enabled, disabled, checked, unchecked, text [sel, contains],
notText [sel, text], value [sel, value], count [sel, n], url (substring), title (substring).
Selectors are Playwright selectors (CSS, text=, role=, :has-text()).

Screenshots: lossless PNG of the browser window, sized and scaled like Phong's primary monitor (read from Windows at
start: a 1920x1080 screen at 100% gives 1920x1080 PNGs, a 1920x1200 screen at 125% a 1536x960 window at pixel ratio
1.25, so again 1920x1200 PNGs). --screen 1920x1200@1.25 overrides the detected screen. Never JPEG, never downscaled.

Widths: "widths": [1440, 1024, 768, 375] on a step (or on the plan, for every step; or --widths 1440,1024,768,375 on the
command line) takes one extra screenshot per width after the step's checks, then puts the window back to the screen size.
Only the window size changes (same desktop browser, no phone user agent). A page wider than the window at a width
(horizontal scroll) is reported as a WARN line; it does not fail the step.

Login: the first run signs in with the plan's account from local-test-accounts.txt (the "Organizer" or "Cloud Admin"
block; outside the repo, values are never printed) or, if that file is missing and --headed is given, waits for Phong to
sign in by hand. The session cookies are stored per account outside the repo in ~/.codex/peertest-auth/ and reused.
An organizer run starts on the organizer event list, an admin run on Admin > Customers. Localhost only.
"""
import argparse, datetime, html, json, os, re, sys, time, urllib.parse, urllib.request
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

DEFAULT_BASE = "https://localhost:44300"
ACCOUNTS = r"D:\Phong\Jolly Tech\jollytechnologies_working\local-test-accounts.txt"
AUTH_DIR = os.path.join(os.path.expanduser("~"), ".codex", "peertest-auth")
LOCAL = re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?(/|$)", re.I)
TIMEOUT = 15000


def primary_screen():
    """Phong's primary monitor as (physical width, physical height, Windows scale), e.g. (1920, 1080, 1.0)."""
    import ctypes
    from ctypes import wintypes
    user32, shcore = ctypes.windll.user32, ctypes.windll.shcore
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # per-monitor aware: real pixels, not scaled ones

    class MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]

    user32.MonitorFromPoint.restype = ctypes.c_void_p
    monitor = user32.MonitorFromPoint(wintypes.POINT(0, 0), 1)  # 1 = MONITOR_DEFAULTTOPRIMARY
    info = MONITORINFO(cbSize=ctypes.sizeof(MONITORINFO))
    user32.GetMonitorInfoW(ctypes.c_void_p(monitor), ctypes.byref(info))
    dpi_x, dpi_y = wintypes.UINT(), wintypes.UINT()
    shcore.GetDpiForMonitor(ctypes.c_void_p(monitor), 0, ctypes.byref(dpi_x), ctypes.byref(dpi_y))
    r = info.rcMonitor
    return r.right - r.left, r.bottom - r.top, dpi_x.value / 96


def screen_settings(override=""):
    """Window size in CSS pixels and pixel ratio, so every screenshot has exactly the pixels of Phong's screen.
    override "WIDTHxHEIGHT@SCALE" (e.g. "1920x1200@1.25") replaces the detected primary monitor."""
    if override:
        m = re.fullmatch(r"(\d+)x(\d+)(?:@([\d.]+))?", override.strip())
        if not m:
            sys.exit("--screen must look like 1920x1080 or 1920x1200@1.25")
        width, height, scale = int(m.group(1)), int(m.group(2)), float(m.group(3) or 1)
    else:
        try:
            width, height, scale = primary_screen()
        except Exception as e:
            sys.exit("Could not read the screen size (%s); pass --screen WIDTHxHEIGHT@SCALE." % e)
    return {"width": round(width / scale), "height": round(height / scale)}, scale


VIEWPORT = {"width": 1920, "height": 1080}  # browser window size in CSS pixels; main() sets it from the screen
SCALE = 1.0  # device pixel ratio = Windows display scale; screenshot pixels = VIEWPORT * SCALE = the screen's pixels
WIDTH_HEIGHTS = {375: 812, 768: 1024}  # window height used for a "widths" screenshot; any other width uses 900
ENTRY = "/Customer/Event/EventList?customerId=1"  # organizer event list of the local customer; start page and sign-in check
# account -> (heading of its block in local-test-accounts.txt, entry page of its portal)
ACCOUNT_KINDS = {
    "organizer": ("Organizer", ENTRY),
    "admin": ("Cloud Admin", "/Admin/CustomerAccountManagement/CustomerList"),
    "starter": ("New organizer with no subscription", "/Customer/Event/EventList?customerId=8"),  # Starter plan
}


def ensure_local(url):
    if not LOCAL.match(url):
        sys.exit("Refusing to run against a non-local URL: " + url)


def read_account(kind="organizer"):
    if not os.path.exists(ACCOUNTS):
        return None
    text = open(ACCOUNTS, encoding="utf-8-sig").read()
    block = re.search(r"^%s\b.*?(?=^\S|\Z)" % re.escape(ACCOUNT_KINDS[kind][0]), text, re.M | re.S)
    if not block:
        return None
    email = re.search(r"^\s*Email:\s*(\S+)", block.group(0), re.M)
    pwd = re.search(r"^\s*Password:\s*(.+?)\s*$", block.group(0), re.M)
    return (email.group(1), pwd.group(1)) if email and pwd else None


def state_file(base, kind):
    suffix = "" if kind == "organizer" else "-" + kind
    return os.path.join(AUTH_DIR, slug(urllib.parse.urlparse(base).netloc) + suffix + ".json")


def logged_in(page, base, entry=ENTRY):
    page.goto(base + entry, wait_until="load", timeout=90000)
    return "/account/login" not in page.url.lower()


def login(browser, base, state_path, headed, kind="organizer"):
    entry = ACCOUNT_KINDS[kind][1]
    ctx = browser.new_context(ignore_https_errors=True, viewport=VIEWPORT, device_scale_factor=SCALE)
    page = ctx.new_page()
    if os.path.exists(state_path):
        ctx.close()
        ctx = browser.new_context(ignore_https_errors=True, storage_state=state_path, viewport=VIEWPORT, device_scale_factor=SCALE)
        page = ctx.new_page()
        if logged_in(page, base, entry):
            ctx.close()
            return
    account = read_account(kind)
    page.goto(base + "/Account/LogIn", wait_until="load", timeout=90000)
    if account:
        page.fill("#Email", account[0])
        page.click("button:has-text('NEXT')")
        page.wait_for_selector("input[type=password]", timeout=TIMEOUT)
        page.fill("input[type=password]", account[1])
        page.press("input[type=password]", "Enter")
        page.wait_for_load_state("load")
    elif headed:
        print("Sign in in the Edge window; waiting up to 5 minutes...")
        page.wait_for_url(lambda u: "/account/login" not in u.lower(), timeout=300000)
    else:
        sys.exit("No saved session and no local test account file; rerun with --headed and sign in by hand.")
    if not logged_in(page, base, entry):
        sys.exit("Sign-in did not succeed (still on the login page).")
    os.makedirs(AUTH_DIR, exist_ok=True)
    ctx.storage_state(path=state_path)
    ctx.close()


def as_list(v):
    return v if isinstance(v, list) else [v]


SMTP4DEV = "http://localhost:5000"
STEP = {"started": None}  # UTC time the current step started; emailCode only accepts mail received after it


def read_email_text(message_id):
    """Body of a smtp4dev message as text: the plain-text part, or the HTML part with its tags removed."""
    for part in ("plaintext", "html"):
        try:
            with urllib.request.urlopen(SMTP4DEV + "/api/messages/%s/%s" % (message_id, part), timeout=10) as r:
                text = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError:
            continue
        if part == "html":
            text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(style|script).*?</\1>", "", text)))
        if text.strip() and "does not have a plain text body" not in text:
            return text
    return ""


def read_email_code(to_email, since_utc, timeout_s=90, pattern=r"\b(\d{6})\b"):
    """First group of pattern (default: a six-digit code) in the newest mail to to_email in the local smtp4dev inbox,
    received after since_utc (None: any time)."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        with urllib.request.urlopen(SMTP4DEV + "/api/messages?pageSize=50", timeout=10) as r:
            data = json.load(r)
        for m in (data.get("results", data) if isinstance(data, dict) else data):
            received = datetime.datetime.fromisoformat(m["receivedDate"][:26].rstrip("Z"))
            if to_email.lower() in ",".join(m.get("to") or []).lower() and (since_utc is None or received >= since_utc):
                found = re.search(pattern, read_email_text(m["id"]))
                if found:
                    return found.group(1)
        time.sleep(3)
    raise RuntimeError("no code email for %s in smtp4dev within %ds (is Threads running?)" % (to_email, timeout_s))


NAV_WAIT = 1500  # ms to notice that an action started a navigation (link, form, JS redirect on a dropdown change)


def settle(page, before):
    """If the action changed the URL, wait for the new page to load; otherwise carry on (checks poll for in-page changes)."""
    try:
        page.wait_for_url(lambda u: u != before, timeout=NAV_WAIT, wait_until="commit")
    except PwTimeout:
        return
    page.wait_for_load_state("load", timeout=90000)


def run_action(page, base, a, out):
    (kind, arg), = a.items()
    args = as_list(arg)
    before = page.url
    if kind == "goto":
        url = args[0] if args[0].startswith("http") else base + args[0]
        ensure_local(url)
        page.goto(url, wait_until="load", timeout=90000)
    elif kind == "click":
        page.click(args[0], timeout=TIMEOUT)
    elif kind == "dblclick":
        page.dblclick(args[0], timeout=TIMEOUT)
    elif kind == "fill":
        page.fill(args[0], str(args[1]), timeout=TIMEOUT)
    elif kind == "type":
        page.click(args[0], timeout=TIMEOUT)
        page.locator(args[0]).first.press_sequentially(str(args[1]), delay=40, timeout=TIMEOUT)
    elif kind == "emailCode":
        if len(args) > 2:  # [sel, toEmail, pattern]: a code from a mail received earlier in the run (newest first)
            code = read_email_code(args[1], None, timeout_s=15, pattern=args[2])
        else:
            code = read_email_code(args[1], STEP["started"])
        page.click(args[0], timeout=TIMEOUT)
        page.locator(args[0]).first.press_sequentially(code, delay=40, timeout=TIMEOUT)
        return "typed the code emailed to " + args[1]
    elif kind == "select":
        want = str(args[1]).strip()
        page.wait_for_selector(args[0], state="attached", timeout=TIMEOUT)
        options = page.eval_on_selector(args[0], "s => [...s.options].map(o => [o.value, o.text.trim()])")
        match = [v for v, t in options if t == want] or [v for v, t in options if v == want]
        if not match:
            raise ValueError("no option %r in %s (has: %s)" % (want, args[0], ", ".join(t for _, t in options)[:300]))
        page.select_option(args[0], value=match[0], timeout=TIMEOUT)
    elif kind == "check":
        page.check(args[0], timeout=TIMEOUT)
    elif kind == "uncheck":
        page.uncheck(args[0], timeout=TIMEOUT)
    elif kind == "press":
        page.press(args[0], args[1], timeout=TIMEOUT)
    elif kind == "hover":
        page.hover(args[0], timeout=TIMEOUT)
    elif kind == "upload":
        page.set_input_files(args[0], args[1], timeout=TIMEOUT)
    elif kind == "waitFor":
        page.wait_for_selector(args[0], timeout=TIMEOUT)
    elif kind == "wait":
        page.wait_for_timeout(int(args[0]))
    elif kind == "scroll":
        page.locator(args[0]).first.scroll_into_view_if_needed(timeout=TIMEOUT)
    elif kind == "reload":
        page.reload(wait_until="load", timeout=90000)
    elif kind == "download":
        with page.expect_download(timeout=60000) as d:
            page.click(args[0], timeout=TIMEOUT)
        target = os.path.join(out, "downloads", args[1] if len(args) > 1 else d.value.suggested_filename)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        d.value.save_as(target)
        return "downloaded " + os.path.basename(target)
    else:
        raise ValueError("unknown action " + kind)
    if kind not in ("goto", "wait", "waitFor", "scroll", "reload"):
        settle(page, before)
    return None


def poll(fn):
    """Re-evaluate a check until it holds or TIMEOUT passes; returns the last (ok, detail)."""
    deadline = time.time() + TIMEOUT / 1000
    while True:
        try:
            ok, detail = fn()
        except PwTimeout:
            ok, detail = False, "element not found"
        if ok or time.time() >= deadline:
            return ok, detail
        time.sleep(0.2)


def run_check(page, c):
    (kind, arg), = c.items()
    args = as_list(arg)
    sel = args[0]
    first = lambda: page.locator(sel).first
    label = "%s %s" % (kind, " ".join(str(a) for a in args))
    if kind == "visible":
        try:
            first().wait_for(state="visible", timeout=TIMEOUT)
            return True, label
        except PwTimeout:
            return False, label
    if kind == "hidden":
        return poll(lambda: (not first().is_visible(), label))
    if kind == "enabled":
        return poll(lambda: (first().is_enabled(timeout=1000), label))
    if kind == "disabled":
        return poll(lambda: (first().is_disabled(timeout=1000), label))
    if kind == "checked":
        return poll(lambda: (first().is_checked(timeout=1000), label))
    if kind == "unchecked":
        return poll(lambda: (not first().is_checked(timeout=1000), label))
    if kind == "text":
        def f():
            actual = first().inner_text(timeout=1000)
            ok = args[1] in actual
            return ok, "%s contains %r" % (sel, args[1]) + ("" if ok else " (got %r)" % actual[:300])
        return poll(f)
    if kind == "notText":
        return poll(lambda: (args[1] not in first().inner_text(timeout=1000), label))
    if kind == "value":
        def f():
            actual = first().input_value(timeout=1000)
            ok = actual == str(args[1])
            return ok, "%s value = %r" % (sel, args[1]) + ("" if ok else " (got %r)" % actual)
        return poll(f)
    if kind == "count":
        def f():
            actual = page.locator(sel).count()
            ok = actual == int(args[1])
            return ok, "%s count = %s" % (sel, args[1]) + ("" if ok else " (got %d)" % actual)
        return poll(f)
    if kind == "url":
        def f():
            ok = sel.lower() in page.url.lower()
            return ok, "url contains %r" % sel + ("" if ok else " (got %s)" % page.url)
        return poll(f)
    if kind == "title":
        return poll(lambda: (sel.lower() in page.title().lower(), label))
    raise ValueError("unknown check " + kind)



def shoot_widths(page, out, shot, widths):
    """Screenshot the current page at each width; returns [{width, shot, overflow}] and restores the window size."""
    taken = []
    try:
        for w in widths:
            page.set_viewport_size({"width": w, "height": WIDTH_HEIGHTS.get(w, 900)})
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            path = shot.replace(".png", "-w%d.png" % w)
            page.screenshot(path=os.path.join(out, path))
            taken.append({"width": w, "shot": path, "overflow": overflow})
    finally:
        page.set_viewport_size(VIEWPORT)
    return taken


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:60]


def report(plan, out, results, started, base):
    passed = sum(1 for r in results if r["status"] == "PASS")
    rows = []
    for r in results:
        msgs = "<br>".join(html.escape(m) for m in r["messages"])
        errs = "<br>".join(html.escape(e) for e in r["errors"])
        widths = "".join(
            "<a class='w%s' href='%s' target='_blank' rel='noopener'><img src='%s'><span>%dpx%s</span></a>"
            % (" over" if w["overflow"] > 0 else "", w["shot"], w["shot"], w["width"],
               " +%dpx" % w["overflow"] if w["overflow"] > 0 else "")
            for w in r.get("widthShots", []))
        rows.append(
            "<tr class='%s'><td>%s</td><td>%s</td><td><b>%s</b><br>%ss</td><td>%s%s</td><td><a href='%s' target='_blank' rel='noopener'><img src='%s'></a>%s</td></tr>"
            % (r["status"].lower(), html.escape(r["id"]), html.escape(r["title"]), r["status"], r.get("seconds", ""), msgs,
               ("<div class='err'>" + errs + "</div>") if errs else "", r["shot"], r["shot"],
               ("<div class='widths'>" + widths + "</div>") if widths else ""))
    page = """<!doctype html><html><head><meta charset="utf-8"><title>%(t)s</title><style>
body{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#222} h1{margin:0 0 4px} .meta{color:#666;margin-bottom:16px}
table{border-collapse:collapse;width:100%%} td,th{border-bottom:1px solid #ddd;padding:8px;vertical-align:top;text-align:left}
tr.pass b{color:#1a7f37} tr.fail b{color:#c62828} img{width:320px;border:1px solid #ccc} .err{color:#c62828;font-size:12px;margin-top:6px}
.sum{font-size:18px;margin:12px 0} .widths{display:flex;gap:6px;margin-top:6px;align-items:flex-start}
.widths a{text-decoration:none;color:#666;font-size:11px;text-align:center} .widths img{display:block;width:76px}
.widths a.over span{color:#b26a00;font-weight:600}</style></head><body>
<h1>%(t)s</h1><div class="meta">%(ticket)s · run %(when)s · %(base)s · Microsoft Edge (Playwright)</div>
<div class="sum">%(p)d / %(n)d steps passed</div>
<p>Trace (every action, DOM snapshot and network call): <code>python -m playwright show-trace "%(trace)s"</code></p>
<table><tr><th>Step</th><th>What</th><th>Result</th><th>Checks</th><th>Screenshot</th></tr>%(rows)s</table>
</body></html>""" % {"t": html.escape(plan.get("title", "Peer test")), "ticket": html.escape(plan.get("ticket", "")),
                       "when": started, "base": html.escape(base), "p": passed, "n": len(results),
                       "trace": os.path.join(out, "trace.zip"), "rows": "".join(rows)}
    path = os.path.join(out, "report.html")
    open(path, "w", encoding="utf-8").write(page)
    json.dump(results, open(os.path.join(out, "results.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return path, passed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--login-only", action="store_true", help="only sign in (or confirm the saved session) and exit")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--slow", type=int, default=0, help="slow each action down by MS (easier to watch with --headed)")
    ap.add_argument("--relogin", action="store_true")
    ap.add_argument("--widths", default="",
                    help="comma-separated window widths, e.g. 1440,1024,768,375: extra screenshot per width after every step")
    ap.add_argument("--account", choices=sorted(ACCOUNT_KINDS), default="organizer",
                    help="account for --login-only (a plan names its own with \"account\")")
    ap.add_argument("--screen", default="",
                    help="screen to match instead of the primary monitor, e.g. 1920x1200@1.25 (pixels @ Windows scale)")
    a = ap.parse_args()
    global VIEWPORT, SCALE
    VIEWPORT, SCALE = screen_settings(a.screen)

    if a.login_only:
        base = DEFAULT_BASE
        state_path = state_file(base, a.account)
        if a.relogin and os.path.exists(state_path):
            os.remove(state_path)
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=not a.headed)
            login(browser, base, state_path, a.headed, a.account)
            browser.close()
        print("Signed in: session saved in " + state_path, flush=True)
        return
    plan = json.load(open(a.plan, encoding="utf-8"))
    base = plan.get("baseUrl", DEFAULT_BASE).rstrip("/")
    ensure_local(base)
    kind = plan.get("account", "organizer")
    if kind not in ACCOUNT_KINDS:
        sys.exit("Unknown account %r in the plan (use one of: %s)" % (kind, ", ".join(sorted(ACCOUNT_KINDS))))
    out = plan["out"]
    os.makedirs(os.path.join(out, "shots"), exist_ok=True)
    state_path = state_file(base, kind)
    if a.relogin and os.path.exists(state_path):
        os.remove(state_path)
    started = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    run_widths = [int(w) for w in a.widths.split(",") if w.strip()] or [int(w) for w in plan.get("widths", [])]

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=not a.headed, slow_mo=a.slow)
        login(browser, base, state_path, a.headed, kind)
        print("Signed in. Screenshots: %dx%d PNG (window %dx%d at %g%% scale)." % (
            round(VIEWPORT["width"] * SCALE), round(VIEWPORT["height"] * SCALE),
            VIEWPORT["width"], VIEWPORT["height"], SCALE * 100), flush=True)
        ctx = browser.new_context(ignore_https_errors=True, storage_state=state_path,
                                  viewport=VIEWPORT, device_scale_factor=SCALE)
        ctx.tracing.start(screenshots=True, snapshots=True, sources=False)
        page = ctx.new_page()
        errors = []

        def watch(pg):
            pg.on("console", lambda m: errors.append("console %s: %s" % (m.type, m.text)) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errors.append("page error: %s" % e))
            pg.on("response", lambda r: errors.append("HTTP %d %s" % (r.status, r.url)) if r.status >= 500 else None)

        watch(page)
        # "as": "attendee" opens a second, signed-out browser context, so an
        # attendee portal sign-in does not sign the organizer out; "as": "organizer" switches back.
        pages = {kind: page}
        role = kind

        def switch_role(role):
            if role not in pages:
                actx = browser.new_context(ignore_https_errors=True, viewport=VIEWPORT, device_scale_factor=SCALE)
                pg = actx.new_page()
                watch(pg)
                pages[role] = pg
            pages[role].bring_to_front()
            return pages[role]

        page.goto(base + ACCOUNT_KINDS[kind][1], wait_until="load", timeout=90000)  # every run starts on its portal's entry page

        results = []
        for i, step in enumerate(plan["steps"], 1):
            errors.clear()
            STEP["started"] = datetime.datetime.now(datetime.UTC).replace(tzinfo=None) - datetime.timedelta(seconds=5)
            msgs, status = [], "PASS"
            t0 = time.time()
            try:
                for act in step.get("do", []):
                    if "as" in act:
                        role = act["as"]
                        page = switch_role(role)
                        continue
                    if "clickNewTab" in act:
                        selector, *new_role = as_list(act["clickNewTab"])
                        with page.context.expect_page(timeout=TIMEOUT) as opened:
                            page.click(selector, timeout=TIMEOUT)
                        page = opened.value
                        page.wait_for_load_state("load")
                        watch(page)
                        role = new_role[0] if new_role else role
                        pages[role] = page
                        continue
                    if "viewSource" in act:
                        source_of = page.url
                        ensure_local(source_of)
                        page = page.context.new_page()
                        page.goto("view-source:" + source_of, wait_until="load", timeout=90000)
                        msgs.append("opened the page source of " + source_of)
                        continue
                    note = run_action(page, base, act, out)
                    if note:
                        msgs.append(note)
                for chk in step.get("expect", []):
                    ok, text = run_check(page, chk)
                    msgs.append(("PASS " if ok else "FAIL ") + text)
                    if not ok:
                        status = "FAIL"
            except (PwTimeout, Exception) as e:
                status = "FAIL"
                msgs.append("ERROR " + str(e).splitlines()[0][:300])
            seconds = round(time.time() - t0, 1)
            if any(e.startswith("HTTP 5") or e.startswith("page error") for e in errors):
                status = "FAIL"
            shot = "shots/%02d-%s-%s.png" % (i, slug(step["id"]), slug(step.get("title", "")))
            try:
                page.screenshot(path=os.path.join(out, shot))
            except Exception:
                pass
            width_shots = []
            step_widths = [int(w) for w in step.get("widths", run_widths)]
            if step_widths:
                try:
                    width_shots = shoot_widths(page, out, shot, step_widths)
                except Exception as e:
                    msgs.append("WARN widths screenshots failed: " + str(e).splitlines()[0][:200])
                for w in width_shots:
                    if w["overflow"] > 0:
                        msgs.append("WARN horizontal scroll at %dpx (page %dpx wider than the window)" % (w["width"], w["overflow"]))
            results.append({"id": step["id"], "title": step.get("title", ""), "status": status,
                            "messages": msgs, "errors": list(errors), "shot": shot, "seconds": seconds,
                            "widthShots": width_shots})
            print("[%d/%d] %-4s %5.1fs %s %s" % (i, len(plan["steps"]), status, seconds, step["id"], step.get("title", "")), flush=True)

        page = pages[kind]
        ctx.tracing.stop(path=os.path.join(out, "trace.zip"))
        ctx.close()
        browser.close()

    path, passed = report(plan, out, results, started, base)
    print("%d/%d passed. Report: %s" % (passed, len(results), path), flush=True)


if __name__ == "__main__":
    main()
