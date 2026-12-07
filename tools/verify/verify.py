"""Evidence runner for Eventleaf ticket checks.

Runs the repo's real checks (MSBuild, the ticket's _Verify.sql, a peer-test plan), keeps the raw output, and records
in an append-only ledger what ran, on which content of the working tree, with which exit code. PASS / FAIL is worked
out again from the raw output every time `status` runs, never taken from a summary or from the ledger's own field.

Usage (from the Eventleaf checkout; the ticket defaults to the ELO-xxxx in the branch name):
    python .agents/tools/verify/verify.py build
    python .agents/tools/verify/verify.py sql --red          before the first code edit: baseline, the checks must fail
    python .agents/tools/verify/verify.py sql                after each change
    python .agents/tools/verify/verify.py ui --plan "<plan.json>" [-- <extra peertest.py args>]
    python .agents/tools/verify/verify.py not-run <check> --reason "<why it cannot run>"
    python .agents/tools/verify/verify.py retire <check> --reason "<why it is no longer required>"
    python .agents/tools/verify/verify.py accept-expectation-change --reason "Phong: <his words>"
    python .agents/tools/verify/verify.py status [--markdown] [--gate]
    python .agents/tools/verify/verify.py diff-red

Global options go before the command: --ticket ELO-1234, --evidence-dir DIR, --repo DIR, --dev-root DIR, --by NAME.

_Verify.sql check format: every check is a result set with exactly the columns CheckId, Expected, Actual, one row per
check. Expected is a value (`0`, `Approved`, `NULL`) or a comparison (`>= 1`, `< 10`, `<> 0`); the runner compares
it with Actual itself. Other result sets (rows to look at) are kept in the log and ignored by the verdict.

Check names: build, sql:<file name>, ui:<plan folder name>, manual:<name> (only for not-run / retire).

Gate (status --gate): exit 0 = PASS (every required check ran on the current content and passed), 1 = FAIL (a check
failed or the evidence was edited), 2 = BLOCKED (a check is missing, NOT_RUN, STALE, or an expectation changed after
the red run without a recorded reason).

Limits: the ledger proves what this runner saw; it is not a security boundary. Anyone with a shell can rewrite the
ledger and the logs; the hash chain and the log hashes make such an edit visible, not impossible.
"""
import argparse
import collections
import datetime
import difflib
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

SCHEMA_VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DEFAULT_DEV_ROOT = r"D:\Phong\Jolly Tech\Development"
DEFAULT_SERVER = r"(LocalDB)\JollyCloud"
DEFAULT_DATABASE = "Jolly.Eventleaf.Database"
DEFAULT_PEERTEST = os.path.abspath(os.path.join(HERE, "..", "peer-test", "peertest.py"))
SOLUTION_FILE = "EventleafOnline.sln"
# The build copies the email views into the Api project; those copies are never part of a change.
DIGEST_EXCLUDED_PATHS = ("Jolly.Eventleaf.Api/Areas/Email/Views",)
DEFAULT_TIMEOUT_SECONDS = {"build": 2400, "sql": 300, "ui": 1800}
LOG_CAP_BYTES = 20 * 1024 * 1024
LOG_TAIL_LINES = 4000

STEP_TRAILER = re.compile(r"^##verify-step name=(\S+) exit_code=(\S+) timed_out=(true|false)\s*$", re.M)
CHECK_NAME = re.compile(r"^(build|sql:\S+|ui:\S+|manual:\S+)$")
TICKET_IN_BRANCH = re.compile(r"\b([A-Z]+-\d+)\b")
SECRET_VALUE = re.compile(
    r"(?i)\b(\w*(?:password|pwd|api[_-]?key|accountkey|sharedaccesssignature|secret|token)\w*)(\s*[=:]\s*)"
    r"(\"[^\"]*\"|'[^']*'|[^\s;\"']+)")
SQL_WRITE_WORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|CREATE|TRUNCATE|EXEC|EXECUTE|GRANT|REVOKE|DENY|BACKUP|RESTORE|DBCC"
    r"|COMMIT|ROLLBACK|SAVE|TRAN|TRANSACTION|OPENROWSET|OPENQUERY|OPENDATASOURCE|BULK|SHUTDOWN|KILL|RECONFIGURE"
    r"|WRITETEXT|UPDATETEXT|USE)\b|\b(xp_|sp_)\w+", re.I)
SQL_SELECT_INTO_TABLE = re.compile(r"\bINTO\s+(?!#)", re.I)
SQLCMD_COMMAND_LINE = re.compile(r"^\s*(:|!!)", re.M)
SQL_ERROR_MESSAGE = re.compile(r"^Msg \d+, Level (\d+)", re.M)
SQL_CONNECTION_ERROR = re.compile(r"Login timeout expired|Server is not found or not accessible")
LOCALDB_SERVER = re.compile(r"^\(localdb\)\\(.+)$", re.I)
NUMBER = re.compile(r"^-?\d+(\.\d+)?$")
COMPARISON = re.compile(r"^\s*(>=|<=|<>|!=|>|<|=)?\s*(.*?)\s*$", re.S)

# Wraps the _Verify.sql so whatever it might change is rolled back; the keyword check above is the first guard.
SQL_WRAPPER_HEAD = "SET NOCOUNT ON;\r\nSET XACT_ABORT ON;\r\nBEGIN TRANSACTION;\r\nGO\r\n"
SQL_WRAPPER_TAIL = "\r\nGO\r\nIF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;\r\nGO\r\n"


class UsageError(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------
# Small helpers

def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_of_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_of_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def runner_sha256():
    return sha256_of_file(os.path.abspath(__file__))


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="replace") as handle:
        return handle.read()


def slug(text):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-")[:80] or "check"


def redact(line):
    def mask(match):
        if match.group(1).lower() == "publickeytoken":  # part of an assembly name, not a secret
            return match.group(0)
        return match.group(1) + match.group(2) + "***"
    return SECRET_VALUE.sub(mask, line)


def tool_prefix(path):
    """Command prefix for a tool path; a .py tool (test doubles) runs under this Python."""
    return [sys.executable, path] if path.lower().endswith(".py") else [path]


# ---------------------------------------------------------------------------------------------------------------
# Git: what content is being verified

def run_git(repo, args, env=None):
    completed = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, encoding="utf-8",
                               errors="replace", env=env)
    return completed.returncode, completed.stdout.strip(), completed.stderr.strip()


def tree_digest(repo):
    """Git tree id of the working tree as it would be committed now (tracked + untracked, not ignored).

    Built in a copy of the index, so the real index, HEAD and the working tree are untouched (git only adds
    unreferenced objects under .git/objects). Staging or committing the same content keeps the same id; any content
    change gives a new one. The build copies under DIGEST_EXCLUDED_PATHS are left out.
    """
    code, index_path, err = run_git(repo, ["rev-parse", "--git-path", "index"])
    if code != 0:
        raise UsageError("not a git repository: %s (%s)" % (repo, err))
    if not os.path.isabs(index_path):
        index_path = os.path.join(repo, index_path)
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_index = os.path.join(temp_dir, "index")
        if os.path.exists(index_path):
            shutil.copyfile(index_path, temp_index)
        env = dict(os.environ, GIT_INDEX_FILE=temp_index)
        pathspec = ["."] + [":(exclude)" + path for path in DIGEST_EXCLUDED_PATHS]
        code, _, err = run_git(repo, ["add", "-A", "--"] + pathspec, env=env)
        if code != 0:
            raise UsageError("git add (temporary index) failed: " + err)
        code, tree_id, err = run_git(repo, ["write-tree"], env=env)
        if code != 0:
            raise UsageError("git write-tree failed: " + err)
        return tree_id


def repo_state(repo):
    _, head, _ = run_git(repo, ["rev-parse", "--verify", "-q", "HEAD"])
    _, branch, _ = run_git(repo, ["rev-parse", "--abbrev-ref", "HEAD"])
    base_code, base, _ = run_git(repo, ["merge-base", "HEAD", "origin/master"])
    _, porcelain, _ = run_git(repo, ["--no-optional-locks", "status", "--porcelain"])
    changed = [line for line in porcelain.splitlines()
               if line.strip() and not any(path in line.replace("\\", "/") for path in DIGEST_EXCLUDED_PATHS)]
    return {"head": head or None, "branch": branch or None, "base": base if base_code == 0 else None,
            "changed_files": len(changed)}


# ---------------------------------------------------------------------------------------------------------------
# Ledger: append-only JSON lines, each line carries the hash of the line before it

class Ledger:
    def __init__(self, evidence_dir):
        self.evidence_dir = evidence_dir
        self.path = os.path.join(evidence_dir, "ledger.jsonl")

    def read(self):
        """Returns (entries, chain_problem or None)."""
        if not os.path.exists(self.path):
            return [], None
        entries, previous_line_hash, problem = [], "", None
        with open(self.path, "rb") as handle:
            raw_lines = [line for line in handle.read().split(b"\n") if line.strip()]
        for number, raw in enumerate(raw_lines, 1):
            try:
                entry = json.loads(raw.decode("utf-8"))
            except ValueError:
                problem = problem or "ledger line %d is not valid JSON" % number
                continue
            if entry.get("prev", "") != previous_line_hash and problem is None:
                problem = "ledger line %d does not follow line %d (a line was edited, removed or inserted)" % (
                    number, number - 1)
            previous_line_hash = sha256_of_bytes(raw.strip())
            entries.append(entry)
        return entries, problem

    def append(self, entry):
        os.makedirs(self.evidence_dir, exist_ok=True)
        previous_line_hash = ""
        if os.path.exists(self.path):
            with open(self.path, "rb") as handle:
                lines = [line for line in handle.read().split(b"\n") if line.strip()]
            if lines:
                previous_line_hash = sha256_of_bytes(lines[-1].strip())
        entry = dict(entry, prev=previous_line_hash)
        line = json.dumps(entry, sort_keys=True, ensure_ascii=False)
        with open(self.path, "ab") as handle:
            handle.write(line.encode("utf-8") + b"\n")
        return entry


# ---------------------------------------------------------------------------------------------------------------
# Running a tool with a log, a timeout and an exit code

class CappedLog:
    """Writes redacted lines to a file; past LOG_CAP_BYTES it keeps only the last LOG_TAIL_LINES lines."""

    def __init__(self, path):
        self.handle = open(path, "w", encoding="utf-8", newline="\n")
        self.written_bytes = 0
        self.tail = collections.deque(maxlen=LOG_TAIL_LINES)
        self.truncated = False
        self.lock = threading.Lock()

    def write(self, text):
        with self.lock:
            text = redact(text)
            if not self.truncated and self.written_bytes + len(text.encode("utf-8")) <= LOG_CAP_BYTES:
                self.handle.write(text)
                self.written_bytes += len(text.encode("utf-8"))
                return
            self.truncated = True
            self.tail.append(text)

    def close(self):
        if self.truncated:
            self.handle.write("\n##verify-log truncated: only the last %d lines follow\n" % LOG_TAIL_LINES)
            self.handle.writelines(self.tail)
        self.handle.close()


def kill_process_tree(process):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    else:
        process.kill()


def run_step(step_name, command, cwd, timeout_seconds, log, echo=None):
    """Runs one command, streams its output into the log (and to the console when echo allows), writes the step
    trailer the verdict is read from, and returns (exit_code or None, timed_out)."""
    log.write("##verify-command %s\n" % subprocess.list2cmdline(command))
    try:
        process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as error:
        log.write("##verify-error could not start %s: %s\n" % (command[0], error))
        log.write("##verify-step name=%s exit_code=none timed_out=false\n" % step_name)
        print("Could not start %s: %s" % (command[0], error), flush=True)
        return None, False

    def pump_output():
        for raw_line in iter(process.stdout.readline, b""):
            line = raw_line.decode("utf-8", errors="replace").replace("\r\n", "\n")
            if not line.endswith("\n"):
                line += "\n"
            log.write(line)
            if echo is None or echo(line):
                print(redact(line), end="", flush=True)

    reader = threading.Thread(target=pump_output, daemon=True)
    reader.start()
    timed_out = False
    try:
        process.wait(timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        timed_out = True
        kill_process_tree(process)
        process.wait()
    reader.join(timeout=15)
    exit_code = process.returncode
    if timed_out:
        log.write("##verify-error timed out after %d s; process tree killed\n" % timeout_seconds)
    log.write("##verify-step name=%s exit_code=%s timed_out=%s\n" % (
        step_name, exit_code, "true" if timed_out else "false"))
    return exit_code, timed_out


def read_step_trailers(log_text):
    return [{"name": m.group(1), "exit_code": None if m.group(2) == "none" else int(m.group(2)),
             "timed_out": m.group(3) == "true"} for m in STEP_TRAILER.finditer(log_text)]


def step_problems(log_text):
    steps = read_step_trailers(log_text)
    if not steps:
        return ["no step result in the log (the run did not finish)"]
    problems = []
    for step in steps:
        if step["timed_out"]:
            problems.append("%s timed out" % step["name"])
        elif step["exit_code"] is None:
            problems.append("%s could not start" % step["name"])
        elif step["exit_code"] != 0:
            problems.append("%s exit code %d" % (step["name"], step["exit_code"]))
    return problems


def tool_version(command, pattern=None, timeout_seconds=30):
    try:
        completed = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=timeout_seconds)
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    text = completed.stdout + completed.stderr
    if pattern:
        match = re.search(pattern, text)
        return match.group(1) if match else "unknown"
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else "unknown"


# ---------------------------------------------------------------------------------------------------------------
# Verdicts, always worked out from the raw output

def judge_build(log_text):
    problems = step_problems(log_text)
    error_totals = [int(n) for n in re.findall(r"^\s*(\d+) Error\(s\)", log_text, re.M)]
    warning_totals = [int(n) for n in re.findall(r"^\s*(\d+) Warning\(s\)", log_text, re.M)]
    error_lines = len(re.findall(r": error [A-Z]+\d+", log_text))
    if not error_totals and not problems:
        problems.append("no 'Error(s)' summary in the build output")
    if any(total > 0 for total in error_totals):
        problems.append("%d Error(s)" % max(error_totals))
    if error_lines and not any(total > 0 for total in error_totals):
        problems.append("%d error lines in the output" % error_lines)
    warnings = max(warning_totals) if warning_totals else None
    details = {"errors": max(error_totals) if error_totals else None, "warnings": warnings}
    if problems:
        return "FAIL", "; ".join(problems), details
    return "PASS", "0 Error(s), %s Warning(s)" % (warnings if warnings is not None else "?"), details


def strip_sql_comments_and_literals(sql_text):
    """Removes comments and replaces string literals and bracketed or quoted names, so a keyword check sees code only."""
    kept, index, length = [], 0, len(sql_text)
    while index < length:
        two = sql_text[index:index + 2]
        char = sql_text[index]
        if two == "--":
            end = sql_text.find("\n", index)
            index = length if end < 0 else end
            continue
        if two == "/*":
            end = sql_text.find("*/", index + 2)
            index = length if end < 0 else end + 2
            kept.append(" ")
            continue
        if char == "'":
            end = index + 1
            while end < length:
                if sql_text[end] == "'":
                    if end + 1 < length and sql_text[end + 1] == "'":
                        end += 2
                        continue
                    break
                end += 1
            kept.append("''")
            index = end + 1
            continue
        if char in "[\"":
            closing = "]" if char == "[" else "\""
            end = sql_text.find(closing, index + 1)
            kept.append("[name]")
            index = length if end < 0 else end + 1
            continue
        kept.append(char)
        index += 1
    return "".join(kept)


def sql_write_problems(sql_text):
    """Reasons the file is not a read-only check script (empty list when it is)."""
    code_only = strip_sql_comments_and_literals(sql_text)
    problems = ["'%s' is not allowed in a read-only check" % match.group(0)
                for match in SQL_WRITE_WORDS.finditer(code_only)]
    problems += ["SELECT ... INTO a table (only #temp tables are allowed)" for _ in
                 SQL_SELECT_INTO_TABLE.finditer(code_only)]
    problems += ["sqlcmd command line '%s' is not allowed" % match.group(0).strip()
                 for match in SQLCMD_COMMAND_LINE.finditer(code_only)]
    return sorted(set(problems))


def is_separator_line(line):
    return bool(line.strip()) and re.fullmatch(r"[-|\s]+", line) is not None


def read_check_rows(output_text):
    """Rows of every (CheckId, Expected, Actual) result set in sqlcmd output (-W -s "|"), plus unreadable rows."""
    rows, problems = [], []
    lines = output_text.splitlines()
    index = 0
    while index < len(lines):
        cells = [cell.strip().lower() for cell in lines[index].split("|")]
        if cells != ["checkid", "expected", "actual"]:
            index += 1
            continue
        index += 1
        if index < len(lines) and is_separator_line(lines[index]):
            index += 1
        rows_before = len(rows) + len(problems)
        while index < len(lines) and lines[index].strip() and not lines[index].startswith("##verify"):
            next_is_separator = index + 1 < len(lines) and is_separator_line(lines[index + 1])
            if next_is_separator:
                break
            values = lines[index].split("|")
            if len(values) != 3:
                problems.append("cannot read check row: " + lines[index][:200])
            else:
                rows.append({"id": values[0].strip(), "expected": values[1].strip(), "actual": values[2].strip()})
            index += 1
        if len(rows) + len(problems) == rows_before:
            problems.append("a check result set returned no rows (write each check so it always returns one row, "
                            "e.g. COUNT(*) instead of GROUP BY)")
    return rows, problems


def compare_expected(expected, actual):
    """Returns (PASS | FAIL | INVALID, explanation) for one check."""
    match = COMPARISON.match(expected)
    operator, target = match.group(1), match.group(2)
    target_number = float(target) if NUMBER.match(target) else None
    actual_number = float(actual) if NUMBER.match(actual) else None
    both_numbers = target_number is not None and actual_number is not None
    if operator in (None, "="):
        same = (target_number == actual_number) if both_numbers else (actual == target)
        return ("PASS" if same else "FAIL"), "expected %s, actual %s" % (expected, actual)
    if operator in ("<>", "!="):
        different = (target_number != actual_number) if both_numbers else (actual != target)
        return ("PASS" if different else "FAIL"), "expected %s, actual %s" % (expected, actual)
    if not both_numbers:
        return "INVALID", "'%s' needs numbers on both sides, actual is '%s'" % (expected, actual)
    passed = {">=": actual_number >= target_number, "<=": actual_number <= target_number,
              ">": actual_number > target_number, "<": actual_number < target_number}[operator]
    return ("PASS" if passed else "FAIL"), "expected %s, actual %s" % (expected, actual)


def evaluate_checks(log_text):
    rows, problems = read_check_rows(log_text)
    checks = []
    for row in rows:
        verdict, explanation = compare_expected(row["expected"], row["actual"])
        checks.append(dict(row, verdict=verdict, why=explanation))
    ids = [check["id"] for check in checks]
    duplicates = sorted({check_id for check_id in ids if ids.count(check_id) > 1})
    if duplicates:
        problems.append("duplicate CheckId: " + ", ".join(duplicates))
    if any(not check["id"] for check in checks):
        problems.append("a check row has an empty CheckId")
    return checks, problems


def sql_execution_problems(log_text):
    problems = step_problems(log_text)
    levels = [int(level) for level in SQL_ERROR_MESSAGE.findall(log_text)]
    if any(level >= 11 for level in levels):
        problems.append("SQL error in the output (Msg level %d)" % max(levels))
    if SQL_CONNECTION_ERROR.search(log_text):
        problems.append("could not connect to the database (LocalDB stopped? Phong runs "
                        "..\\start-eventleaf-services.bat, not as administrator)")
    return problems


def judge_sql(log_text):
    problems = sql_execution_problems(log_text)
    checks, row_problems = evaluate_checks(log_text)
    problems += row_problems
    if not checks:
        problems.append("no check rows (result set with CheckId, Expected, Actual) in the output")
    failed = [check["id"] for check in checks if check["verdict"] != "PASS"]
    if failed:
        problems.append("%d of %d checks failed: %s" % (len(failed), len(checks), ", ".join(failed)))
    details = {"checks": checks}
    if problems:
        return "FAIL", "; ".join(problems), details
    return "PASS", "%d checks passed" % len(checks), details


def judge_sql_red(log_text):
    """Red run before the first code edit: the checks must not all pass already."""
    problems = sql_execution_problems(log_text)
    checks, row_problems = evaluate_checks(log_text)
    details = {"checks": checks}
    if problems or row_problems or not checks:
        reason = "; ".join(problems + row_problems) or "no check rows in the output"
        return "RED_ERROR", "the file did not run cleanly before the change (%s); no per-check baseline" % reason, details
    failing = [check["id"] for check in checks if check["verdict"] != "PASS"]
    passing = [check["id"] for check in checks if check["verdict"] == "PASS"]
    if not failing:
        return "RED_PROVES_NOTHING", "every check already passes before the change: they prove nothing", details
    reason = "%d of %d checks fail before the change" % (len(failing), len(checks))
    if passing:
        reason += "; already passing (regression guards only): " + ", ".join(passing)
    return "RED_OK", reason, details


def judge_ui(log_text, results_text, plan_step_ids):
    problems = step_problems(log_text)
    try:
        results = json.loads(results_text) if results_text is not None else None
    except ValueError:
        results = None
        problems.append("results.json is not valid JSON")
    if results_text is None:
        problems.append("results.json was not written by this run")
    if isinstance(results, list):
        ran_ids = [str(step.get("id")) for step in results]
        if not results:
            problems.append("no steps ran")
        missing = [step_id for step_id in plan_step_ids if step_id not in ran_ids]
        if missing:
            problems.append("plan steps without a result: " + ", ".join(missing))
        failed = [str(step.get("id")) for step in results if step.get("status") != "PASS"]
        if failed:
            problems.append("%d of %d steps failed: %s" % (len(failed), len(results), ", ".join(failed)))
        steps = [{"id": str(step.get("id")), "status": step.get("status")} for step in results]
    else:
        steps = []
        if results is not None:
            problems.append("results.json is not a list of steps")
    details = {"plan_step_ids": plan_step_ids, "steps": steps}
    if problems:
        return "FAIL", "; ".join(problems), details
    return "PASS", "%d steps passed" % len(steps), details


# ---------------------------------------------------------------------------------------------------------------
# Where things are for this ticket

class Context:
    def __init__(self, args):
        self.repo = os.path.abspath(args.repo or DEFAULT_REPO)
        self.dev_root = args.dev_root or DEFAULT_DEV_ROOT
        self.by = args.by
        self.ticket = args.ticket or self.ticket_from_branch()
        self.evidence_dir = os.path.abspath(args.evidence_dir) if args.evidence_dir else self.find_evidence_dir()
        self.sprint_dir = os.path.dirname(self.evidence_dir)
        self.default_verify_file = os.path.join(self.sprint_dir, "%s_Verify.sql" % self.ticket)
        self.ledger = Ledger(self.evidence_dir)

    def ticket_from_branch(self):
        _, branch, _ = run_git(self.repo, ["rev-parse", "--abbrev-ref", "HEAD"])
        match = TICKET_IN_BRANCH.search(branch or "")
        if not match:
            raise UsageError("no ticket id in branch '%s'; pass --ticket ELO-xxxx" % branch)
        return match.group(1)

    def find_evidence_dir(self):
        """<sprint folder of the ticket's _Verify.sql or refinement>\\<ticket>_Evidence."""
        for pattern in ("%s_Verify.sql", "%s_Refinement_*.html", "%s_*"):
            found = glob.glob(os.path.join(self.dev_root, "*", pattern % self.ticket))
            if found:
                newest = max(found, key=os.path.getmtime)
                return os.path.join(os.path.dirname(newest), "%s_Evidence" % self.ticket)
        raise UsageError("cannot find the sprint folder of %s under %s; pass --evidence-dir" % (
            self.ticket, self.dev_root))

    def new_log_path(self, check_name):
        logs_dir = os.path.join(self.evidence_dir, "logs")
        os.makedirs(logs_dir, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        path = os.path.join(logs_dir, "%s-%s.log" % (stamp, slug(check_name)))
        counter = 2
        while os.path.exists(path):
            path = os.path.join(logs_dir, "%s-%s-%d.log" % (stamp, slug(check_name), counter))
            counter += 1
        return path

    def relative(self, path):
        return os.path.relpath(path, self.evidence_dir).replace("\\", "/")

    def absolute(self, relative_path):
        return os.path.join(self.evidence_dir, relative_path)


def base_entry(context, kind, check_name):
    return {"schema": SCHEMA_VERSION, "kind": kind, "check": check_name, "ticket": context.ticket,
            "by": context.by, "recorded": now_iso()}


def record_run(context, check_name, check_type, mode, commands, run, log_path, verdict, reason, details,
               inputs, artifacts, tool):
    entry = base_entry(context, "run", check_name)
    entry.update({
        "check_type": check_type, "mode": mode, "started": run["started"], "ended": run["ended"],
        "duration_seconds": run["duration_seconds"], "cwd": context.repo, "commands": commands,
        "head": run["state"]["head"], "branch": run["state"]["branch"], "base": run["state"]["base"],
        "changed_files": run["state"]["changed_files"], "tree_before": run["tree_before"],
        "tree_after": run["tree_after"],
        "inputs": inputs,
        "log": context.relative(log_path), "log_sha256": sha256_of_file(log_path),
        "artifacts": [{"path": context.relative(path), "sha256": sha256_of_file(path)} for path in artifacts],
        "tool": tool, "runner_sha256": runner_sha256(), "python": sys.version.split()[0],
        "verdict": verdict, "reason": reason, "details": details,
    })
    return context.ledger.append(entry)


def run_steps(context, check_name, steps, timeout_seconds, echo=None):
    """Runs [(step name, command)] in order, stopping at the first failing step; returns (log path, run facts)."""
    state = repo_state(context.repo)
    tree_before = tree_digest(context.repo)
    log_path = context.new_log_path(check_name)
    log = CappedLog(log_path)
    started_clock, started = time.time(), now_iso()
    log.write("##verify-run check=%s ticket=%s started=%s tree=%s head=%s\n" % (
        check_name, context.ticket, started, tree_before, state["head"]))
    for step_name, command in steps:
        remaining = max(1, int(timeout_seconds - (time.time() - started_clock)))
        exit_code, timed_out = run_step(step_name, command, context.repo, remaining, log, echo)
        if timed_out or exit_code != 0:
            break
    log.close()
    tree_after = tree_digest(context.repo)
    run = {"state": state, "tree_before": tree_before, "tree_after": tree_after, "started": started,
           "ended": now_iso(), "duration_seconds": round(time.time() - started_clock, 1)}
    return log_path, run


# ---------------------------------------------------------------------------------------------------------------
# Commands

def find_msbuild(explicit_path):
    if explicit_path:
        return explicit_path
    if os.environ.get("MSBUILD_EXE"):
        return os.environ["MSBUILD_EXE"]
    vswhere = os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                           "Microsoft Visual Studio", "Installer", "vswhere.exe")
    if os.path.exists(vswhere):
        completed = subprocess.run([vswhere, "-latest", "-requires", "Microsoft.Component.MSBuild", "-find",
                                    r"MSBuild\**\Bin\MSBuild.exe"], capture_output=True, text=True, errors="replace")
        found = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
        if found:
            return found[0]
    return shutil.which("msbuild") or shutil.which("MSBuild.exe")


def command_build(context, args):
    msbuild = find_msbuild(args.msbuild)
    if not msbuild:
        raise UsageError("MSBuild not found (no vswhere result); pass --msbuild")
    solution = os.path.join(context.repo, SOLUTION_FILE)
    prefix = tool_prefix(msbuild)
    configuration = "/p:Configuration=" + args.configuration
    restore = prefix + [solution, "/t:Restore", "/p:RestorePackagesConfig=true", configuration, "/p:Platform=x64",
                        "/v:minimal", "/nologo"]
    build = prefix + [solution, "/t:Build", configuration, "/p:Platform=x64", "/m", "/v:minimal", "/nologo",
                      "/clp:Summary"]
    tool = {"msbuild": msbuild, "version": tool_version(prefix + ["-version", "-nologo"])}

    def shows_on_console(line):
        return re.search(r"error|Error\(s\)|Warning\(s\)|Build succeeded|Build FAILED|Time Elapsed", line) is not None

    print("Building %s (%s|x64): restore, then build. Full output goes to the log." % (
        SOLUTION_FILE, args.configuration), flush=True)
    log_path, run = run_steps(context, "build", [("restore", restore), ("build", build)],
                              args.timeout or DEFAULT_TIMEOUT_SECONDS["build"], echo=shows_on_console)
    verdict, reason, details = judge_build(read_text(log_path))
    record_run(context, "build", "build", "normal", [restore, build], run, log_path, verdict, reason, details,
               inputs={}, artifacts=[], tool=tool)
    print_run_result("build", verdict, reason, log_path, run)
    return 0 if verdict == "PASS" else 1


def resolve_localdb_server(server, sqllocaldb=None):
    """Returns (server to connect to, note). For (LocalDB)\\<instance> that is running, the instance's named pipe:
    a sqlcmd started by this runner timed out on the instance name after LocalDB restarted (2026-11-15) while the
    pipe works, as in ELO-4676_Verify.sql. Any other server is returned unchanged."""
    match = LOCALDB_SERVER.match(server)
    if not match:
        return server, None
    instance = match.group(1)
    tool = sqllocaldb or shutil.which("sqllocaldb")
    if not tool:
        return server, "sqllocaldb not found; connecting by instance name"
    try:
        completed = subprocess.run(tool_prefix(tool) + ["info", instance], capture_output=True, text=True,
                                   errors="replace", timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        return server, "sqllocaldb info failed (%s); connecting by instance name" % error
    state = re.search(r"^State:\s*(\S+)", completed.stdout, re.M)
    pipe = re.search(r"^Instance pipe name:\s*(np:\S+)", completed.stdout, re.M)
    if state and state.group(1).lower() == "running" and pipe:
        return pipe.group(1), "LocalDB %s is running; connecting through its pipe %s" % (instance, pipe.group(1))
    return server, "LocalDB %s is %s; connecting by instance name" % (instance, state.group(1) if state else
                                                                      "unknown")


def wrapped_sql_file(sql_text, temp_dir):
    path = os.path.join(temp_dir, "verify-wrapped.sql")
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        handle.write(SQL_WRAPPER_HEAD + sql_text.lstrip("\ufeff") + SQL_WRAPPER_TAIL)
    return path


def command_sql(context, args):
    verify_file = os.path.abspath(args.file or context.default_verify_file)
    if not os.path.exists(verify_file):
        raise UsageError("verify file not found: %s" % verify_file)
    check_name = "sql:" + os.path.basename(verify_file)
    sql_text = read_text(verify_file)
    refusals = sql_write_problems(sql_text)
    if refusals:
        print("REFUSED: %s is not a read-only check script:" % verify_file)
        for refusal in refusals:
            print("  - " + refusal)
        return 2
    entries, _ = context.ledger.read()
    red_runs = [entry for entry in entries if entry.get("check") == check_name and entry.get("mode") == "red"]
    if args.red and red_runs and not args.reset_red:
        raise UsageError("%s already has a red baseline from %s; a second red run would hide what changed. Use "
                         "--reset-red --reason \"...\" only when Phong agrees the old baseline is wrong."
                         % (check_name, red_runs[-1].get("started")))
    if args.reset_red and not (args.reason and len(args.reason.strip()) >= 10):
        raise UsageError("--reset-red needs --reason (at least 10 characters)")
    sqlcmd = args.sqlcmd or shutil.which("sqlcmd") or "sqlcmd"
    prefix = tool_prefix(sqlcmd)
    timeout_seconds = args.timeout or DEFAULT_TIMEOUT_SECONDS["sql"]
    inputs = {verify_file: sha256_of_file(verify_file)}
    connect_to, connection_note = resolve_localdb_server(args.server, args.sqllocaldb)
    if connection_note:
        print(connection_note, flush=True)
    with tempfile.TemporaryDirectory() as temp_dir:
        wrapped = wrapped_sql_file(sql_text, temp_dir)
        command = prefix + ["-S", connect_to, "-d", args.database, "-E", "-b", "-X", "-I", "-l", "30",
                            "-t", str(timeout_seconds), "-W", "-w", "65535", "-s", "|", "-f", "65001", "-i", wrapped]
        tool = {"sqlcmd": sqlcmd, "version": tool_version(prefix + ["-?"], r"Version (\S+)"),
                "server": args.server, "connect_to": connect_to, "connection_note": connection_note,
                "database": args.database}
        log_path, run = run_steps(context, check_name, [("sqlcmd", command)], timeout_seconds)
    log_text = read_text(log_path)
    mode = "red" if args.red else "normal"
    if args.red:
        verdict, reason, details = judge_sql_red(log_text)
        baseline_dir = os.path.join(context.evidence_dir, "baseline")
        os.makedirs(baseline_dir, exist_ok=True)
        baseline_copy = os.path.join(baseline_dir, slug(check_name) + ".red.sql")
        shutil.copyfile(verify_file, baseline_copy)
        details["baseline_copy"] = context.relative(baseline_copy)
        if args.reset_red:
            details["reset_reason"] = args.reason.strip()
    else:
        verdict, reason, details = judge_sql(log_text)
    record_run(context, check_name, "sql", mode, [command], run, log_path, verdict, reason, details,
               inputs=inputs, artifacts=[], tool=tool)
    print_run_result(check_name + (" (red run)" if args.red else ""), verdict, reason, log_path, run)
    for check in details["checks"]:
        print("   %-8s %-24s %s" % (check["verdict"], check["id"], check["why"]))
    if args.red:
        return 1 if verdict == "RED_PROVES_NOTHING" else 0
    return 0 if verdict == "PASS" else 1


def command_ui(context, args):
    plan_path = os.path.abspath(args.plan)
    with open(plan_path, encoding="utf-8-sig") as handle:
        plan = json.load(handle)
    out_dir = plan.get("out")
    if not out_dir:
        raise UsageError("the plan has no \"out\" folder")
    plan_step_ids = [str(step.get("id")) for step in plan.get("steps", [])]
    check_name = "ui:" + os.path.basename(os.path.dirname(plan_path))
    results_path = os.path.join(out_dir, "results.json")
    results_mtime_before = os.path.getmtime(results_path) if os.path.exists(results_path) else None
    peertest = os.path.abspath(args.peertest or DEFAULT_PEERTEST)
    extra = [argument for argument in args.peertest_args if argument != "--"]
    command = [sys.executable, peertest, plan_path] + extra
    tool = {"peertest": peertest, "peertest_sha256": sha256_of_file(peertest) if os.path.exists(peertest) else None}
    inputs = {plan_path: sha256_of_file(plan_path)}
    started_clock = time.time()
    log_path, run = run_steps(context, check_name, [("peertest", command)],
                              args.timeout or DEFAULT_TIMEOUT_SECONDS["ui"])
    results_text, artifacts = None, []
    if os.path.exists(results_path):
        mtime = os.path.getmtime(results_path)
        written_by_this_run = mtime >= started_clock - 2 and (results_mtime_before is None or
                                                               mtime > results_mtime_before)
        if written_by_this_run:
            snapshot = log_path[:-4] + "-results.json"
            shutil.copyfile(results_path, snapshot)
            results_text = read_text(snapshot)
            artifacts.append(snapshot)
    verdict, reason, details = judge_ui(read_text(log_path), results_text, plan_step_ids)
    details["plan_out"] = out_dir
    record_run(context, check_name, "ui", "normal", [command], run, log_path, verdict, reason, details,
               inputs=inputs, artifacts=artifacts, tool=tool)
    print_run_result(check_name, verdict, reason, log_path, run)
    return 0 if verdict == "PASS" else 1


def require_reason(reason, what):
    if not reason or len(reason.strip()) < 10:
        raise UsageError("%s needs --reason (at least 10 characters)" % what)
    return reason.strip()


def command_not_run(context, args):
    if not CHECK_NAME.match(args.check):
        raise UsageError("check name must look like build, sql:<file>, ui:<plan folder> or manual:<name>")
    entry = base_entry(context, "not-run", args.check)
    entry["reason"] = require_reason(args.reason, "not-run")
    context.ledger.append(entry)
    print("Recorded %s as NOT_RUN: %s" % (args.check, entry["reason"]))
    return 0


def command_retire(context, args):
    if not CHECK_NAME.match(args.check):
        raise UsageError("check name must look like build, sql:<file>, ui:<plan folder> or manual:<name>")
    entry = base_entry(context, "retire", args.check)
    entry["reason"] = require_reason(args.reason, "retire")
    context.ledger.append(entry)
    print("Recorded %s as no longer required: %s" % (args.check, entry["reason"]))
    return 0


def command_accept_expectation_change(context, args):
    verify_file = os.path.abspath(args.file or context.default_verify_file)
    check_name = "sql:" + os.path.basename(verify_file)
    entry = base_entry(context, "accept-expectation-change", check_name)
    entry["reason"] = require_reason(args.reason, "accept-expectation-change")
    entry["file_sha256"] = sha256_of_file(verify_file)
    context.ledger.append(entry)
    print("Recorded the expectation change of %s (file %s): %s" % (check_name, entry["file_sha256"][:12],
                                                                  entry["reason"]))
    return 0


def command_diff_red(context, args):
    verify_file = os.path.abspath(args.file or context.default_verify_file)
    check_name = "sql:" + os.path.basename(verify_file)
    baseline_copy = os.path.join(context.evidence_dir, "baseline", slug(check_name) + ".red.sql")
    if not os.path.exists(baseline_copy):
        print("No red baseline for %s." % check_name)
        return 2
    diff = list(difflib.unified_diff(read_text(baseline_copy).splitlines(), read_text(verify_file).splitlines(),
                                     "red baseline", "current", lineterm=""))
    print("\n".join(diff) if diff else "No change since the red run.")
    return 0


def print_run_result(check_name, verdict, reason, log_path, run):
    print("%s: %s - %s" % (check_name, verdict, reason))
    print("   tree %s, head %s, %s s, log %s" % (run["tree_after"][:12], (run["state"]["head"] or "none")[:10],
                                                 run["duration_seconds"], log_path), flush=True)


# ---------------------------------------------------------------------------------------------------------------
# Status and gate

def latest(entries, predicate):
    found = [entry for entry in entries if predicate(entry)]
    return found[-1] if found else None


def integrity_problems(context, entry):
    """Re-reads the raw evidence of a run and works the verdict out again."""
    problems = []
    log_path = context.absolute(entry.get("log", ""))
    if not os.path.exists(log_path):
        return ["log file missing: " + entry.get("log", "?")], None
    if sha256_of_file(log_path) != entry.get("log_sha256"):
        problems.append("log file changed after the run")
    artifact_texts = []
    for artifact in entry.get("artifacts", []):
        path = context.absolute(artifact["path"])
        if not os.path.exists(path):
            problems.append("artifact missing: " + artifact["path"])
            artifact_texts.append(None)
            continue
        if sha256_of_file(path) != artifact.get("sha256"):
            problems.append("artifact changed after the run: " + artifact["path"])
        artifact_texts.append(read_text(path))
    log_text = read_text(log_path)
    check_type = entry.get("check_type")
    if check_type == "build":
        verdict, _, details = judge_build(log_text)
    elif check_type == "sql" and entry.get("mode") == "red":
        verdict, _, details = judge_sql_red(log_text)
    elif check_type == "sql":
        verdict, _, details = judge_sql(log_text)
    elif check_type == "ui":
        plan_step_ids = (entry.get("details") or {}).get("plan_step_ids", [])
        verdict, _, details = judge_ui(log_text, artifact_texts[0] if artifact_texts else None, plan_step_ids)
    else:
        return problems + ["unknown check type %r" % check_type], None
    if verdict != entry.get("verdict"):
        problems.append("ledger says %s, the raw output says %s" % (entry.get("verdict"), verdict))
    if check_type == "sql":
        recorded_checks = [(c["id"], c["expected"], c["actual"]) for c in (entry.get("details") or {}).get("checks", [])]
        derived_checks = [(c["id"], c["expected"], c["actual"]) for c in details["checks"]]
        if recorded_checks != derived_checks:
            problems.append("ledger check rows differ from the raw output")
    return problems, details


def staleness(entry, current_tree, current_runner):
    reasons = []
    if entry.get("tree_before") != entry.get("tree_after"):
        reasons.append("the working tree changed while it ran")
    if entry.get("tree_after") != current_tree:
        reasons.append("content changed since the run")
    for path, recorded_sha in (entry.get("inputs") or {}).items():
        if not os.path.exists(path):
            reasons.append("input missing: " + os.path.basename(path))
        elif sha256_of_file(path) != recorded_sha:
            reasons.append(os.path.basename(path) + " changed since the run")
    if entry.get("runner_sha256") != current_runner:
        reasons.append("verify.py changed since the run")
    return reasons


def expectation_changes(red_checks, current_checks):
    current_by_id = {check["id"]: check for check in current_checks}
    changes = []
    for red_check in red_checks:
        now = current_by_id.get(red_check["id"])
        if now is None:
            changes.append("%s removed" % red_check["id"])
        elif now["expected"] != red_check["expected"]:
            changes.append("%s expected '%s' -> '%s'" % (red_check["id"], red_check["expected"], now["expected"]))
    return changes


def evaluate(context, current_runner=None):
    entries, chain_problem = context.ledger.read()
    current_runner = current_runner or runner_sha256()
    current_tree = tree_digest(context.repo)
    state = repo_state(context.repo)
    check_names = ["build"]
    if os.path.exists(context.default_verify_file):
        check_names.append("sql:" + os.path.basename(context.default_verify_file))
    for entry in entries:
        name = entry.get("check")
        if name and entry.get("kind") in ("run", "not-run", "retire") and name not in check_names:
            check_names.append(name)
    rows, warnings = [], []
    for name in check_names:
        decisive = latest(entries, lambda e: e.get("check") == name and (
            e.get("kind") in ("not-run", "retire") or (e.get("kind") == "run" and e.get("mode") != "red")))
        row = {"check": name, "state": "MISSING", "ran": None, "by": None,
               "detail": "required, never run", "checks": []}
        if decisive and decisive["kind"] == "retire":
            row.update(state="RETIRED", ran=decisive.get("recorded"), by=decisive.get("by"),
                       detail="not required: " + decisive.get("reason", ""))
        elif decisive and decisive["kind"] == "not-run":
            row.update(state="NOT_RUN", ran=decisive.get("recorded"), by=decisive.get("by"),
                       detail=decisive.get("reason", ""))
        elif decisive:
            problems, details = integrity_problems(context, decisive)
            stale = staleness(decisive, current_tree, current_runner)
            row.update(ran=decisive.get("started"), by=decisive.get("by"), verdict=decisive.get("verdict"),
                       checks=(details or {}).get("checks", []) if details else [])
            if problems:
                row.update(state="TAMPERED", detail="; ".join(problems))
            elif stale:
                row.update(state="STALE", detail="last run %s; %s" % (decisive.get("verdict"), "; ".join(stale)))
            else:
                row.update(state=decisive.get("verdict"), detail=decisive.get("reason", ""))
        if name.startswith("sql:") and row["state"] != "RETIRED":
            add_red_baseline_facts(context, entries, name, decisive, row, warnings)
        rows.append(row)
    gate = gate_verdict(rows, chain_problem)
    return {"ticket": context.ticket, "ledger": context.ledger.path, "tree": current_tree, "state": state,
            "runner": current_runner, "rows": rows, "warnings": warnings, "chain_problem": chain_problem,
            "gate": gate}


def add_red_baseline_facts(context, entries, name, decisive, row, warnings):
    red_entry = latest(entries, lambda e: e.get("check") == name and e.get("mode") == "red")
    if red_entry is None:
        warnings.append("%s: no red run before the change; these checks were never seen failing, so they may "
                        "prove nothing" % name)
        return
    red_problems, red_details = integrity_problems(context, red_entry)
    if red_problems:
        row.update(state="TAMPERED", detail="red baseline: " + "; ".join(red_problems))
        return
    red_verdict = red_entry.get("verdict")
    reset_reason = (red_entry.get("details") or {}).get("reset_reason")
    note = "red run %s: %s - %s" % (red_entry.get("started"), red_verdict, red_entry.get("reason"))
    if reset_reason:
        note += " (baseline reset: %s)" % reset_reason
    row["red"] = note
    if red_verdict == "RED_PROVES_NOTHING":
        warnings.append("%s: every check passed before the change; they prove nothing about it" % name)
    if red_verdict == "RED_ERROR":
        warnings.append("%s: the red run did not run cleanly; expectation changes are visible only with diff-red"
                        % name)
    if decisive and decisive.get("kind") == "run":
        verify_path = next(iter(decisive.get("inputs") or {}), None)
    elif name == "sql:" + os.path.basename(context.default_verify_file):
        verify_path = context.default_verify_file
    else:
        verify_path = None
    baseline_copy = context.absolute((red_entry.get("details") or {}).get("baseline_copy", ""))
    if verify_path and os.path.exists(verify_path) and os.path.exists(baseline_copy) and \
            sha256_of_file(verify_path) != sha256_of_file(baseline_copy):
        warnings.append("%s: the file changed since the red run (see: verify.py diff-red)" % name)
    if not (decisive and decisive.get("kind") == "run" and row["state"] in ("PASS", "FAIL", "STALE")):
        return
    changes = expectation_changes((red_details or {}).get("checks", []), row.get("checks", []))
    if not changes:
        return
    current_file_sha = (decisive.get("inputs") or {}).get(verify_path)
    accepted = latest(entries, lambda e: e.get("kind") == "accept-expectation-change" and e.get(
        "check") == name and e.get("file_sha256") == current_file_sha)
    if accepted:
        warnings.append("%s: expectations changed after the red run (%s); accepted by %s: %s" % (
            name, "; ".join(changes), accepted.get("by"), accepted.get("reason")))
        return
    if row["state"] == "PASS":
        row["state"] = "EXPECTATION_CHANGED"
    row["detail"] += "; expectations changed after the red run without a recorded reason: " + "; ".join(changes)


def gate_verdict(rows, chain_problem):
    counts = collections.Counter(row["state"] for row in rows)
    failing = counts["FAIL"] + counts["TAMPERED"] + (1 if chain_problem else 0)
    blocking = counts["MISSING"] + counts["NOT_RUN"] + counts["STALE"] + counts["EXPECTATION_CHANGED"]
    summary = ", ".join("%d %s" % (count, state) for state, count in sorted(counts.items()))
    if chain_problem:
        summary += ", ledger chain broken"
    if failing:
        return {"verdict": "FAIL", "exit_code": 1, "summary": summary}
    if blocking:
        return {"verdict": "BLOCKED", "exit_code": 2, "summary": summary}
    return {"verdict": "PASS", "exit_code": 0, "summary": summary}


def short_time(iso_text):
    return iso_text.replace("T", " ")[:16] if iso_text else "-"


def render_text(report):
    state = report["state"]
    lines = ["%s evidence - ledger %s" % (report["ticket"], report["ledger"]),
             "Content: tree %s, HEAD %s (%s), base %s, %d changed files; runner %s" % (
                 report["tree"][:12], (state["head"] or "none")[:10], state["branch"], (state["base"] or "none")[:10],
                 state["changed_files"], report["runner"][:12]),
             "",
             "%-34s %-20s %-16s %-12s %s" % ("CHECK", "STATE", "RAN", "BY", "DETAIL")]
    for row in report["rows"]:
        lines.append("%-34s %-20s %-16s %-12s %s" % (row["check"], row["state"], short_time(row["ran"]),
                                                     row["by"] or "-", row["detail"]))
        if row.get("red"):
            lines.append("    " + row["red"])
        for check in row.get("checks", []):
            lines.append("    %-8s %-26s %s" % (check["verdict"], check["id"], check["why"]))
    if report["chain_problem"]:
        lines.append("")
        lines.append("LEDGER: " + report["chain_problem"])
    if report["warnings"]:
        lines.append("")
        lines.append("Warnings:")
        lines.extend("  - " + warning for warning in report["warnings"])
    gate = report["gate"]
    lines.append("")
    lines.append("Gate: %s (%s) - exit %d" % (gate["verdict"], gate["summary"], gate["exit_code"]))
    return "\n".join(lines)


def render_markdown(report):
    state = report["state"]
    lines = ["**%s evidence** - tree `%s`, HEAD `%s`, %d changed files, gate **%s** (%s)" % (
        report["ticket"], report["tree"][:12], (state["head"] or "none")[:10], state["changed_files"],
        report["gate"]["verdict"], report["gate"]["summary"]),
        "",
        "| Check | Result | Ran | By | Detail |",
        "|---|---|---|---|---|"]
    for row in report["rows"]:
        lines.append("| %s | %s | %s | %s | %s |" % (row["check"], row["state"], short_time(row["ran"]),
                                                    row["by"] or "-", row["detail"].replace("|", "/")))
        for check in row.get("checks", []):
            lines.append("| &nbsp;&nbsp;%s | %s | | | %s |" % (check["id"], check["verdict"],
                                                                check["why"].replace("|", "/")))
    for warning in report["warnings"] + ([report["chain_problem"]] if report["chain_problem"] else []):
        lines.append("")
        lines.append("- " + warning)
    return "\n".join(lines)


def command_status(context, args):
    report = evaluate(context)
    print(render_markdown(report) if args.markdown else render_text(report))
    return report["gate"]["exit_code"] if args.gate else 0


# ---------------------------------------------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ticket")
    parser.add_argument("--evidence-dir")
    parser.add_argument("--repo")
    parser.add_argument("--dev-root")
    parser.add_argument("--by", default="builder", help="who ran it: builder (default), ef-reviewer, phong")
    commands = parser.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build")
    build.add_argument("--configuration", default="Debug", choices=["Debug", "Release"])
    build.add_argument("--msbuild")
    build.add_argument("--timeout", type=int)
    build.set_defaults(handler=command_build)

    sql = commands.add_parser("sql")
    sql.add_argument("--file", help="default: <sprint folder>\\<ticket>_Verify.sql")
    sql.add_argument("--red", action="store_true", help="baseline run before the first code edit")
    sql.add_argument("--reset-red", action="store_true")
    sql.add_argument("--reason")
    sql.add_argument("--server", default=DEFAULT_SERVER)
    sql.add_argument("--database", default=DEFAULT_DATABASE)
    sql.add_argument("--sqlcmd")
    sql.add_argument("--sqllocaldb", help="sqllocaldb used to find a running LocalDB instance's pipe")
    sql.add_argument("--timeout", type=int)
    sql.set_defaults(handler=command_sql)

    ui = commands.add_parser("ui")
    ui.add_argument("--plan", required=True)
    ui.add_argument("--peertest")
    ui.add_argument("--timeout", type=int)
    ui.add_argument("peertest_args", nargs=argparse.REMAINDER)
    ui.set_defaults(handler=command_ui)

    not_run = commands.add_parser("not-run")
    not_run.add_argument("check")
    not_run.add_argument("--reason", required=True)
    not_run.set_defaults(handler=command_not_run)

    retire = commands.add_parser("retire")
    retire.add_argument("check")
    retire.add_argument("--reason", required=True)
    retire.set_defaults(handler=command_retire)

    accept = commands.add_parser("accept-expectation-change")
    accept.add_argument("--file")
    accept.add_argument("--reason", required=True)
    accept.set_defaults(handler=command_accept_expectation_change)

    status = commands.add_parser("status")
    status.add_argument("--markdown", action="store_true")
    status.add_argument("--gate", action="store_true", help="exit 0 PASS, 1 FAIL, 2 BLOCKED")
    status.set_defaults(handler=command_status)

    diff_red = commands.add_parser("diff-red")
    diff_red.add_argument("--file")
    diff_red.set_defaults(handler=command_diff_red)
    return parser


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        context = Context(args)
        return args.handler(context, args)
    except UsageError as error:
        print("verify.py: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
