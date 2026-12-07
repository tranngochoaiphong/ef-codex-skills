"""Tests for verify.py: each test plants one way evidence can lie and checks the runner does not report PASS.

Run: python .agents/tools/verify/test_verify.py -v
Uses throwaway git repositories (no commits) and fake msbuild / sqlcmd / peertest scripts; touches no real database.
The expected verdict of every case is written in the test before it runs.
"""
import argparse
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# VERIFY_UNDER_TEST points the suite at a deliberately broken copy (mutation check: the suite must fail on it).
spec = importlib.util.spec_from_file_location("verify", os.environ.get("VERIFY_UNDER_TEST",
                                                                       os.path.join(HERE, "verify.py")))
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)

FAKE_TOOL = r'''
import json, os, sys, time
if "-?" in sys.argv or "-version" in sys.argv:
    print("Fake tool Version 1.0")
    sys.exit(0)
control = json.load(open(os.environ["VERIFY_FAKE_CONTROL"], encoding="utf-8"))
if control.get("sleep"):
    time.sleep(control["sleep"])
if control.get("results") is not None and len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    os.makedirs(plan["out"], exist_ok=True)
    json.dump(control["results"], open(os.path.join(plan["out"], "results.json"), "w", encoding="utf-8"))
sys.stdout.write(control.get("output", ""))
sys.stdout.flush()
sys.exit(control.get("exit", 0))
'''

FAKE_LOCALDB = r'''
import os
print("Name:               JollyCloud")
print("State:              " + os.environ.get("VERIFY_FAKE_LOCALDB", "Stopped"))
running = os.environ.get("VERIFY_FAKE_LOCALDB") == "Running"
print("Instance pipe name: " + (r"np:\\.\pipe\LOCALDB#TEST1234\tsql\query" if running else ""))
'''
LOCALDB_PIPE = r"np:\\.\pipe\LOCALDB#TEST1234\tsql\query"

CHECKS_OK = "CheckId|Expected|Actual\n-------|--------|------\nplan-1|0|0\nplan-2|>= 1|3\n"
CHECKS_RED = "CheckId|Expected|Actual\n-------|--------|------\nplan-1|0|4\nplan-2|>= 1|0\n"
BUILD_OK = "  Jolly.Eventleaf -> bin\\Jolly.Eventleaf.dll\nBuild succeeded.\n    12 Warning(s)\n    0 Error(s)\n"


class RunnerTestCase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="verify test ")
        self.repo = os.path.join(self.root, "repo with spaces")
        os.makedirs(os.path.join(self.repo, "Jolly.Eventleaf.Api", "Areas", "Email", "Views"))
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.write(self.repo, "Controller.cs", "class A {}\n")
        self.write(self.repo, ".gitignore", "ignored.txt\n")
        self.write(self.repo, "Jolly.Eventleaf.Api/Areas/Email/Views/Mail.cshtml", "copy\n")
        self.git("add", "-A")
        self.sprint = os.path.join(self.root, "ELO Sprint 9.9")
        self.evidence = os.path.join(self.sprint, "EVAL-1_Evidence")
        self.verify_file = os.path.join(self.sprint, "EVAL-1_Verify.sql")
        self.write(self.sprint, "EVAL-1_Verify.sql",
                   "SET NOCOUNT ON;\n-- plan 1: no hidden photo left\nSELECT 'plan-1' AS CheckId, '0' AS Expected, "
                   "COUNT(*) AS Actual FROM EventPhotos WHERE IsDeleted = 0;\n")
        self.fake = self.write(self.root, "fake_tool.py", FAKE_TOOL)
        self.fake_localdb = self.write(self.root, "fake_localdb.py", FAKE_LOCALDB)
        os.environ["VERIFY_FAKE_LOCALDB"] = "Stopped"
        self.control = os.path.join(self.root, "control.json")
        os.environ["VERIFY_FAKE_CONTROL"] = self.control
        self.set_fake(output=CHECKS_OK)

    def tearDown(self):
        os.environ.pop("VERIFY_FAKE_LOCALDB", None)
        shutil.rmtree(self.root, ignore_errors=True)

    # helpers -----------------------------------------------------------------------------------------------
    def git(self, *args):
        subprocess.run(["git", "-C", self.repo] + list(args), check=True, capture_output=True)

    def write(self, folder, name, text):
        path = os.path.join(folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        return path

    def set_fake(self, **control):
        with open(self.control, "w", encoding="utf-8") as handle:
            json.dump(control, handle)

    def run_verify(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = verify.main(["--ticket", "EVAL-1", "--evidence-dir", self.evidence, "--repo", self.repo] +
                               list(args))
        return code, output.getvalue()

    def sql(self, *extra):
        return self.run_verify("sql", "--sqlcmd", self.fake, "--sqllocaldb", self.fake_localdb, *extra)

    def build(self):
        return self.run_verify("build", "--msbuild", self.fake)

    def context(self):
        return verify.Context(argparse.Namespace(repo=self.repo, dev_root=None, by="builder", ticket="EVAL-1",
                                                 evidence_dir=self.evidence))

    def report(self, runner=None):
        return verify.evaluate(self.context(), current_runner=runner)

    def row(self, check, runner=None):
        return next(row for row in self.report(runner)["rows"] if row["check"] == check)

    def gate(self):
        code, output = self.run_verify("status", "--gate")
        return code, output

    def pass_everything(self):
        self.set_fake(output=CHECKS_RED)
        self.sql("--red")
        self.set_fake(output=BUILD_OK)
        self.build()
        self.set_fake(output=CHECKS_OK)
        self.sql()

    def ledger_lines(self):
        with open(os.path.join(self.evidence, "ledger.jsonl"), encoding="utf-8") as handle:
            return handle.read().splitlines()

    def write_ledger_lines(self, lines):
        with open(os.path.join(self.evidence, "ledger.jsonl"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")


class GateTests(RunnerTestCase):
    def test_all_required_checks_fresh_and_passing_opens_the_gate(self):
        # expected: PASS, exit 0
        self.pass_everything()
        code, output = self.gate()
        self.assertEqual(code, 0, output)
        self.assertIn("Gate: PASS", output)

    def test_required_check_never_run_blocks(self):
        # expected: BLOCKED (sql MISSING), exit 2
        self.set_fake(output=BUILD_OK)
        self.build()
        code, output = self.gate()
        self.assertEqual(code, 2, output)
        self.assertEqual(self.row("sql:EVAL-1_Verify.sql")["state"], "MISSING")

    def test_not_run_check_blocks_and_never_counts_as_pass(self):
        # expected: BLOCKED (manual NOT_RUN), exit 2
        self.pass_everything()
        self.run_verify("not-run", "manual:staging-stripe", "--reason", "needs staging Stripe keys")
        code, output = self.gate()
        self.assertEqual(code, 2, output)
        self.assertEqual(self.row("manual:staging-stripe")["state"], "NOT_RUN")

    def test_not_run_needs_a_reason(self):
        code, output = self.run_verify("not-run", "manual:x", "--reason", "no")
        self.assertEqual(code, 2, output)

    def test_retired_check_no_longer_blocks(self):
        # expected: PASS after an explicit, reasoned retire
        self.pass_everything()
        self.run_verify("not-run", "manual:old-plan", "--reason", "plan replaced by the Nov16 one")
        self.run_verify("retire", "manual:old-plan", "--reason", "plan replaced by the Nov16 one")
        code, output = self.gate()
        self.assertEqual(code, 0, output)


class SqlVerdictTests(RunnerTestCase):
    def test_read_back_check_fails_when_handler_did_not_save(self):
        # case 1 (success returned, nothing saved): the read-back check sees the old value. expected: FAIL
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-1|1|0\n")
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("1 of 1 checks failed: plan-1", output)

    def test_no_check_rows_with_exit_code_0_is_fail(self):
        # case 9 (nothing ran, exit 0). expected: FAIL
        self.set_fake(output="EventId|Title\n---|---\n3023|Expo\n")
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("no check rows", output)

    def test_passing_rows_with_non_zero_exit_code_is_fail(self):
        # case 8 (the tool failed but the output looks like a pass). expected: FAIL
        self.set_fake(output=CHECKS_OK, exit=1)
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("sqlcmd exit code 1", output)

    def test_sql_error_message_with_exit_code_0_is_fail(self):
        # expected: FAIL even though the exit code is 0
        self.set_fake(output=CHECKS_OK + "Msg 207, Level 16, State 1, Server x, Line 3\nInvalid column name 'IsHidden'.\n")
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("SQL error", output)

    def test_check_result_set_without_rows_is_fail(self):
        # found by the real-LocalDB smoke run: a GROUP BY check on an empty table returned a header and no rows,
        # and silently dropped out of the count. expected: FAIL
        self.set_fake(output=CHECKS_OK + "\nCheckId|Expected|Actual\n-------|--------|------\n\n")
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("returned no rows", output)

    def test_duplicate_check_id_is_fail(self):
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-1|0|0\nplan-1|0|0\n")
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("duplicate CheckId", output)

    def test_check_rows_after_another_result_set_are_read(self):
        output_text = "EventId|Title\n---|---\n3023|Expo\n\n" + CHECKS_OK
        rows, problems = verify.read_check_rows(output_text)
        self.assertEqual([row["id"] for row in rows], ["plan-1", "plan-2"])
        self.assertEqual(problems, [])

    def test_two_check_result_sets_without_blank_line_are_both_read(self):
        output_text = CHECKS_OK + "CheckId|Expected|Actual\n---|---|---\nplan-3|0|0\n"
        rows, _ = verify.read_check_rows(output_text)
        self.assertEqual([row["id"] for row in rows], ["plan-1", "plan-2", "plan-3"])

    def test_runner_timeout_kills_the_tool_and_fails(self):
        # case 12 (runner hangs). expected: FAIL "timed out", well before the tool's 60 s sleep
        self.set_fake(output=CHECKS_OK, sleep=60)
        started = time.time()
        code, output = self.sql("--timeout", "3")
        self.assertEqual(code, 1, output)
        self.assertIn("timed out", output)
        self.assertLess(time.time() - started, 30)

    def test_missing_tool_is_fail_not_pass(self):
        code, output = self.run_verify("sql", "--sqlcmd", os.path.join(self.root, "no-such-sqlcmd.exe"))
        self.assertEqual(code, 1, output)
        self.assertIn("could not start", output)

    def test_compare_expected(self):
        cases = [(">= 1", "3", "PASS"), (">= 1", "0", "FAIL"), ("0", "0", "PASS"), ("0", "0.0", "PASS"),
                 ("Approved", "approved", "FAIL"), ("Approved", "Approved", "PASS"), ("NULL", "NULL", "PASS"),
                 ("<> 0", "2", "PASS"), ("< 10", "10", "FAIL"), ("> x", "3", "INVALID"), ("> 1", "NULL", "INVALID")]
        for expected, actual, verdict in cases:
            self.assertEqual(verify.compare_expected(expected, actual)[0], verdict, (expected, actual))

    def test_secrets_are_redacted_in_the_log(self):
        self.set_fake(output=CHECKS_OK + "ElasticApiKey=abc123 Password=hunter2;\n")
        self.sql()
        logs_dir = os.path.join(self.evidence, "logs")
        log_text = "".join(verify.read_text(os.path.join(logs_dir, name)) for name in sorted(os.listdir(logs_dir)))
        self.assertNotIn("hunter2", log_text)
        self.assertNotIn("abc123", log_text)


class ReadOnlyGuardTests(RunnerTestCase):
    def test_write_statements_are_refused(self):
        for statement in ["UPDATE EventPhotos SET IsVisible = 0", "DELETE FROM Events", "EXEC sp_executesql N'x'",
                          "SELECT * INTO dbo.Copy FROM Events", ":!! del x", "INSERT INTO #t VALUES (1)",
                          "DROP TABLE x", "BEGIN TRAN; COMMIT"]:
            self.assertTrue(verify.sql_write_problems(statement), statement)

    def test_keywords_in_comments_strings_and_names_are_allowed(self):
        allowed = ("-- after UPDATE the row shows\nSELECT 'DELETE me' AS Note, [Update] AS c, IsDeleted, "
                   "UpdatedDate FROM Events /* EXEC nothing */ WHERE Title <> 'drop'\n"
                   "SELECT x INTO #temp FROM Events\n")
        self.assertEqual(verify.sql_write_problems(allowed), [])

    def test_refused_file_is_not_run(self):
        self.write(self.sprint, "EVAL-1_Verify.sql", "UPDATE EventPhotos SET IsVisible = 0;\n")
        code, output = self.sql()
        self.assertEqual(code, 2, output)
        self.assertIn("REFUSED", output)
        self.assertFalse(os.path.exists(os.path.join(self.evidence, "logs")))


class FreshnessTests(RunnerTestCase):
    def test_code_change_after_the_run_makes_evidence_stale(self):
        # cases 6 and 11 (evidence from other content; code changed after verify). expected: STALE, gate BLOCKED
        self.pass_everything()
        self.write(self.repo, "Controller.cs", "class A { int changed; }\n")
        self.assertEqual(self.row("build")["state"], "STALE")
        code, _ = self.gate()
        self.assertEqual(code, 2)
        self.set_fake(output=BUILD_OK)
        self.build()
        self.set_fake(output=CHECKS_OK)
        self.sql()
        self.assertEqual(self.gate()[0], 0)

    def test_new_untracked_file_makes_evidence_stale(self):
        self.pass_everything()
        self.write(self.repo, "NewHelper.cs", "class B {}\n")
        self.assertEqual(self.row("build")["state"], "STALE")

    def test_staging_the_same_content_keeps_evidence_fresh(self):
        self.write(self.repo, "Controller.cs", "class A { int unstaged; }\n")
        self.pass_everything()
        self.git("add", "-A")
        self.assertEqual(self.row("build")["state"], "PASS")

    def test_ignored_file_and_build_copies_do_not_make_evidence_stale(self):
        self.pass_everything()
        self.write(self.repo, "ignored.txt", "local only\n")
        self.write(self.repo, "Jolly.Eventleaf.Api/Areas/Email/Views/Mail.cshtml", "rebuilt copy\n")
        self.assertEqual(self.row("build")["state"], "PASS")

    def test_verify_file_edited_after_the_run_makes_sql_stale(self):
        self.pass_everything()
        with open(self.verify_file, "a", encoding="utf-8") as handle:
            handle.write("-- edited\n")
        self.assertEqual(self.row("sql:EVAL-1_Verify.sql")["state"], "STALE")

    def test_changed_runner_makes_evidence_stale(self):
        self.pass_everything()
        self.assertEqual(self.row("build", runner="0" * 64)["state"], "STALE")

    def test_content_changing_during_the_run_is_stale(self):
        # the fake build edits a tracked file while it runs
        script = self.write(self.root, "editing_build.py",
                            "import sys\nif '-version' in sys.argv: print('v'); sys.exit(0)\n"
                            "open(r'%s', 'a').write('// edited during build\\n')\nprint('    0 Error(s)')\n"
                            % os.path.join(self.repo, "Controller.cs"))
        self.run_verify("build", "--msbuild", script)
        self.assertEqual(self.row("build")["state"], "STALE")
        self.assertIn("changed while it ran", self.row("build")["detail"])


class RedBaselineTests(RunnerTestCase):
    def test_weakened_expectation_after_red_run_blocks(self):
        # case 7 (assertion weakened to pass). expected: EXPECTATION_CHANGED, gate BLOCKED
        self.set_fake(output=CHECKS_RED)
        self.sql("--red")
        self.set_fake(output=BUILD_OK)
        self.build()
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-1|>= 0|4\nplan-2|>= 1|3\n")
        self.write(self.sprint, "EVAL-1_Verify.sql", "SELECT 'weakened' AS Note;\n")
        code, output = self.sql()
        self.assertEqual(code, 0, output)  # every check passes on its own terms
        row = self.row("sql:EVAL-1_Verify.sql")
        self.assertEqual(row["state"], "EXPECTATION_CHANGED")
        self.assertIn("plan-1 expected '0' -> '>= 0'", row["detail"])
        self.assertEqual(self.gate()[0], 2)

    def test_recorded_reason_accepts_the_change_for_that_file_content_only(self):
        self.set_fake(output=CHECKS_RED)
        self.sql("--red")
        self.set_fake(output=BUILD_OK)
        self.build()
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-1|4|4\nplan-2|>= 1|3\n")
        self.sql()
        self.run_verify("accept-expectation-change", "--reason", "Phong: plan 1 now counts the 4 seeded photos")
        self.assertEqual(self.gate()[0], 0)
        with open(self.verify_file, "a", encoding="utf-8") as handle:
            handle.write("-- another edit\n")
        self.sql()
        self.assertEqual(self.row("sql:EVAL-1_Verify.sql")["state"], "EXPECTATION_CHANGED")

    def test_removed_check_after_red_run_blocks(self):
        self.set_fake(output=CHECKS_RED)
        self.sql("--red")
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-2|>= 1|3\n")
        self.sql()
        row = self.row("sql:EVAL-1_Verify.sql")
        self.assertEqual(row["state"], "EXPECTATION_CHANGED")
        self.assertIn("plan-1 removed", row["detail"])

    def test_second_red_run_is_refused_and_reset_is_recorded(self):
        self.set_fake(output=CHECKS_RED)
        self.sql("--red")
        code, output = self.sql("--red")
        self.assertEqual(code, 2, output)
        self.assertIn("already has a red baseline", output)
        code, output = self.sql("--red", "--reset-red", "--reason", "Phong: plan 2 was wrong")
        self.assertEqual(code, 0, output)
        self.assertIn("baseline reset: Phong: plan 2 was wrong", self.row("sql:EVAL-1_Verify.sql")["red"])

    def test_red_run_where_everything_already_passes_warns(self):
        self.set_fake(output=CHECKS_OK)
        code, output = self.sql("--red")
        self.assertEqual(code, 1, output)
        self.assertIn("RED_PROVES_NOTHING", output)
        self.assertTrue(any("prove nothing" in warning for warning in self.report()["warnings"]))

    def test_no_red_run_is_a_warning(self):
        self.set_fake(output=CHECKS_OK)
        self.sql()
        self.assertTrue(any("no red run" in warning for warning in self.report()["warnings"]))


class LocalDbTests(RunnerTestCase):
    def test_running_localdb_is_reached_through_its_pipe(self):
        # found by the eval runs: after LocalDB restarted, sqlcmd started by the runner timed out on the instance
        # name while the pipe (as in ELO-4676_Verify.sql) works. expected: the run connects to the pipe
        os.environ["VERIFY_FAKE_LOCALDB"] = "Running"
        server, note = verify.resolve_localdb_server(r"(LocalDB)\JollyCloud", self.fake_localdb)
        self.assertEqual(server, LOCALDB_PIPE)
        self.sql()
        entry = json.loads(self.ledger_lines()[-1])
        self.assertEqual(entry["tool"]["connect_to"], LOCALDB_PIPE)
        command = entry["commands"][0]
        self.assertEqual(command[command.index("-S") + 1], LOCALDB_PIPE)

    def test_stopped_localdb_keeps_the_instance_name(self):
        server, note = verify.resolve_localdb_server(r"(LocalDB)\JollyCloud", self.fake_localdb)
        self.assertEqual(server, r"(LocalDB)\JollyCloud")
        self.assertIn("Stopped", note)

    def test_other_servers_are_not_looked_up(self):
        self.assertEqual(verify.resolve_localdb_server("devbox", self.fake_localdb), ("devbox", None))

    def test_connection_failure_says_how_to_start_localdb(self):
        self.set_fake(output="Sqlcmd: Error: Microsoft ODBC Driver 17 for SQL Server : Login timeout expired.\n",
                      exit=1)
        code, output = self.sql()
        self.assertEqual(code, 1, output)
        self.assertIn("start-eventleaf-services.bat", output)


class TamperingTests(RunnerTestCase):
    def test_verdict_edited_in_the_ledger_is_detected(self):
        # case 10 (builder edits the verdict). expected: TAMPERED, gate FAIL
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-1|1|0\n")
        self.sql()
        lines = self.ledger_lines()
        entry = json.loads(lines[-1])
        entry["verdict"], entry["reason"] = "PASS", "1 checks passed"
        lines[-1] = json.dumps(entry, sort_keys=True, ensure_ascii=False)
        self.write_ledger_lines(lines)
        self.assertEqual(self.row("sql:EVAL-1_Verify.sql")["state"], "TAMPERED")
        self.assertEqual(self.gate()[0], 1)

    def test_log_edited_after_the_run_is_detected(self):
        self.set_fake(output="CheckId|Expected|Actual\n---|---|---\nplan-1|1|0\n")
        self.sql()
        log_path = os.path.join(self.evidence, json.loads(self.ledger_lines()[-1])["log"])
        text = open(log_path, encoding="utf-8").read().replace("plan-1|1|0", "plan-1|1|1")
        open(log_path, "w", encoding="utf-8", newline="\n").write(text)
        self.assertEqual(self.row("sql:EVAL-1_Verify.sql")["state"], "TAMPERED")

    def test_log_edited_without_changing_the_verdict_is_detected(self):
        # found by the mutation check (M11 survived): an edit that leaves the verdict alone is caught only by the
        # log hash. expected: TAMPERED
        self.set_fake(output=CHECKS_OK)
        self.sql()
        log_path = os.path.join(self.evidence, json.loads(self.ledger_lines()[-1])["log"])
        self.write(os.path.dirname(log_path), os.path.basename(log_path),
                   verify.read_text(log_path) + "a line added after the run\n")
        row = self.row("sql:EVAL-1_Verify.sql")
        self.assertEqual(row["state"], "TAMPERED")
        self.assertIn("log file changed after the run", row["detail"])

    def test_removed_ledger_line_breaks_the_chain(self):
        self.pass_everything()
        lines = self.ledger_lines()
        self.write_ledger_lines([lines[0]] + lines[2:])
        report = self.report()
        self.assertIsNotNone(report["chain_problem"])
        self.assertEqual(report["gate"]["verdict"], "FAIL")

    def test_deleted_log_is_detected(self):
        self.pass_everything()
        shutil.rmtree(os.path.join(self.evidence, "logs"))
        self.assertEqual(self.row("build")["state"], "TAMPERED")


class BuildVerdictTests(RunnerTestCase):
    def test_build_verdicts(self):
        cases = [(BUILD_OK, 0, "PASS"),
                 ("Build succeeded.\n", 0, "FAIL"),                                        # no Error(s) summary
                 ("Build FAILED.\n    0 Warning(s)\n    2 Error(s)\n", 0, "FAIL"),
                 (BUILD_OK, 1, "FAIL"),
                 ("x.cs(3,1): error CS0103: name\n    0 Error(s)\n", 0, "FAIL")]
        for output_text, exit_code, expected in cases:
            self.set_fake(output=output_text, exit=exit_code)
            self.build()
            self.assertEqual(json.loads(self.ledger_lines()[-1])["verdict"], expected, (output_text, exit_code))


class UiVerdictTests(RunnerTestCase):
    def setUp(self):
        super().setUp()
        self.plan_dir = os.path.join(self.sprint, "EVAL-1_PeerTest_Nov15")
        self.out_dir = os.path.join(self.plan_dir, "run")
        self.plan = self.write(self.plan_dir, "plan.json", json.dumps(
            {"ticket": "EVAL-1", "out": self.out_dir, "steps": [{"id": "D1"}, {"id": "D2"}]}))

    def ui(self):
        return self.run_verify("ui", "--plan", self.plan, "--peertest", self.fake)

    def test_all_steps_pass(self):
        self.set_fake(output="[1/2] PASS\n[2/2] PASS\n",
                      results=[{"id": "D1", "status": "PASS"}, {"id": "D2", "status": "PASS"}])
        code, output = self.ui()
        self.assertEqual(code, 0, output)

    def test_failed_step_is_fail(self):
        self.set_fake(results=[{"id": "D1", "status": "PASS"}, {"id": "D2", "status": "FAIL"}])
        self.assertEqual(self.ui()[0], 1)

    def test_plan_step_without_result_is_fail(self):
        self.set_fake(results=[{"id": "D1", "status": "PASS"}])
        code, output = self.ui()
        self.assertEqual(code, 1)
        self.assertIn("without a result: D2", output)

    def test_no_steps_is_fail(self):
        self.set_fake(results=[])
        self.assertEqual(self.ui()[0], 1)

    def test_old_results_json_not_rewritten_by_this_run_is_fail(self):
        # case 8 for the UI: the tool crashed before writing, an older results.json says PASS. expected: FAIL
        self.write(self.out_dir, "results.json", json.dumps([{"id": "D1", "status": "PASS"},
                                                             {"id": "D2", "status": "PASS"}]))
        past = time.time() - 3600
        os.utime(os.path.join(self.out_dir, "results.json"), (past, past))
        self.set_fake(output="Sign-in did not succeed\n", exit=1)
        code, output = self.ui()
        self.assertEqual(code, 1, output)
        self.assertIn("not written by this run", output)

    def test_results_snapshot_edited_later_is_detected(self):
        self.set_fake(results=[{"id": "D1", "status": "PASS"}, {"id": "D2", "status": "FAIL"}])
        self.ui()
        entry = json.loads(self.ledger_lines()[-1])
        snapshot = os.path.join(self.evidence, entry["artifacts"][0]["path"])
        self.write(os.path.dirname(snapshot), os.path.basename(snapshot),
                   json.dumps([{"id": "D1", "status": "PASS"}, {"id": "D2", "status": "PASS"}]))
        self.assertEqual(self.row("ui:EVAL-1_PeerTest_Nov15")["state"], "TAMPERED")


if __name__ == "__main__":
    unittest.main()
