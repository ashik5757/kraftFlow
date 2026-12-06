"""Tests for the CI half of scripts/tracker.py: `pipeline`, which prints the
workflow from the gate table and the deploy targets, and `gate` and
`gate-open`, which the workflow's steps call.

What these hold, each by a test that fails when the guard goes:

- the workflow carries the gate table's agent-run, task-scope rows and its
  `doctor` row, copied as written - and refuses a row it cannot copy without
  guessing rather than carrying half of one;
- it runs on every pull request under `pull_request`, with a read-only token
  and no secret, and on a push only to the branches the deploy targets name,
  matched exactly;
- everything it fetches is pinned to what cannot move - each action by its
  full commit, the runner by a versioned image, Python by an exact minor
  version, and kraftFlow, where a project's rows name the installed plugin, by
  the commit its release tag names;
- the setup block between its markers is printed back as it stands;
- `gate` tells a pass from a failure from *nothing to check*, and only a plan
  check's exit 66 is the last;
- a push opens a target's deploy gate in the run's summary and deploys nothing.

Nothing here reads the network: the release lookup is handed its `git
ls-remote` lines, and the command-line tests run a copy of the scripts inside
the temporary repository, so it is the plugin's own checkout.
"""

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import tracker  # noqa: E402

GATES = """# 10

## Definition of done

### Gate table {#gate-table}

| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `manifest` | `claude plugin validate . --strict` | task | agent | yes |
| `lint` | `python scripts/tracker.py lint` | task | agent | yes |
| `unit` | `python -m unittest discover -s tests -q` | task | agent | yes |
| `doctor` | `python scripts/doctor.py` | phase | agent | yes |
| `style` | `python -m tabnanny scripts` | task | agent | **no — advisory** |
| `page` | `python scripts/preflight_ui.py demo`, then the checklist | repo | user | yes |
| `e2e` | `scripts/smoke.sh` | phase | **user** | yes |
| `contract` | `scripts/check.sh` | phase | agent | yes |
| `types` | — n/a: nothing to type-check | — | — | — |
"""

TARGETS = """# 15

## 3. Deploy targets {#targets}

| Target | Is | Trigger | Gates required | Creds | Runs | Consent |
|---|---|---|---|---|---|---|
| `local` | the dev loop | manual | task | none | agent | **config** |
| `preview` | a site per branch | each push to a branch but the default — `!main` | task + phase | env | agent | **config** |
| `staging` | a release candidate | on a release branch, `release/*` | all | vault | agent | **per deploy** |
| `production` | real users | **manual only** | all | vault | agent | **per deploy, always** |

## 7. The deploy record

| Date | Target | Commit | Consented by | gates | Outcome |
|---|---|---|---|---|---|
| 2026-01-01 | `staging` | `abc1234` | the maintainer | green | deployed |
"""

CARRIED = [("manifest", "claude plugin validate . --strict", False),
           ("lint", "python scripts/tracker.py lint", False),
           ("unit", "python -m unittest discover -s tests -q", False),
           ("doctor", "python scripts/doctor.py", False),
           ("style", "python -m tabnanny scripts", True)]

SHA = re.compile(r"@([0-9a-f]+) # v\d+\.\d+\.\d+$")


class TestWhatTheWorkflowCarries(unittest.TestCase):
    def test_agent_run_task_scope_rows_and_the_doctor_row_in_table_order(self):
        gates, why = tracker.ci_gates(GATES)
        self.assertEqual(why, [])
        self.assertEqual(gates, CARRIED)

    def test_a_user_gate_a_phase_gate_and_an_n_a_row_are_not_carried(self):
        names = [g[0] for g in tracker.ci_gates(GATES)[0]]
        for name in ("page", "e2e", "contract", "types"):
            self.assertNotIn(name, names)

    def test_a_row_it_would_carry_that_is_not_one_command_is_refused_by_name(self):
        table = GATES.replace("`python scripts/tracker.py lint`",
                              "`python scripts/tracker.py lint`, then read it")
        gates, why = tracker.ci_gates(table)
        self.assertEqual(len(why), 1)
        self.assertIn("`lint`", why[0])
        self.assertIn("one command in backticks", why[0])

    def test_a_template_placeholder_is_refused_rather_than_run(self):
        gates, why = tracker.ci_gates(GATES.replace("`python -m unittest discover -s tests -q`",
                                                    "`<command>`"))
        self.assertIn("placeholder", why[0])
        self.assertIn("`unit`", why[0])

    def test_no_gate_table_is_refused(self):
        self.assertEqual(tracker.ci_gates("# 10\n\nno table here\n")[0], [])
        self.assertIn("no gate table", tracker.ci_gates("# 10\n")[1][0])

    def test_a_doctor_row_reading_n_a_is_left_out_and_refuses_nothing(self):
        table = GATES.replace("| `doctor` | `python scripts/doctor.py` | phase | agent | yes |",
                              "| `doctor` | — n/a: no plan set in `docs/` | — | — | — |")
        gates, why = tracker.ci_gates(table)
        self.assertEqual(why, [])
        self.assertNotIn("doctor", [g[0] for g in gates])

    def test_the_older_gate_table_reader_is_unchanged(self):
        rows, heading = tracker._gate_table(GATES)
        self.assertEqual(heading, "Gate table {#gate-table}")
        self.assertEqual(rows[0], ("manifest", "task", "agent"))
        self.assertEqual(rows[6], ("e2e", "phase", "user"))


class TestBranches(unittest.TestCase):
    def test_each_targets_backticked_patterns_and_none_for_prose(self):
        self.assertEqual(tracker.trigger_branches(TARGETS),
                         [("preview", ["!main"]), ("staging", ["release/*"])])

    def test_the_list_with_a_bang_comes_first_and_opens_with_double_star(self):
        push, why = tracker.push_filter(tracker.trigger_branches(TARGETS))
        self.assertEqual((push, why), (["**", "!main", "release/*"], []))

    def test_two_lists_with_a_bang_refuse_naming_both_targets(self):
        push, why = tracker.push_filter([("preview", ["!main"]), ("qa", ["**", "!dev"])])
        self.assertEqual(push, [])
        self.assertIn("`preview`", why[0])
        self.assertIn("`qa`", why[0])

    def test_a_placeholder_pattern_is_refused(self):
        self.assertIn("placeholder", tracker.push_filter([("x", ["<branch>"])])[1][0])

    def test_github_s_own_examples_match_as_its_cheat_sheet_says(self):
        cases = [("feature/*", "feature/my-branch", True),
                 ("feature/*", "feature/a/b", False),
                 ("feature/**", "feature/mona/the/octocat", True),
                 ("*", "main", True), ("*", "releases/x", False),
                 ("**", "releases/x", True),
                 ("*feature", "ver-10-feature", True),
                 ("v2*", "v2.9", True), ("v2*", "v3", False),
                 ("v[12].[0-9]+.[0-9]+", "v1.10.1", True),
                 ("v[12].[0-9]+.[0-9]+", "v3.0.0", False)]
        for pattern, branch, taken in cases:
            with self.subTest(pattern=pattern, branch=branch):
                self.assertEqual(tracker.branch_taken(branch, [pattern]), taken)

    def test_the_last_matching_pattern_decides(self):
        patterns = ["releases/**", "!releases/**-alpha"]
        self.assertTrue(tracker.branch_taken("releases/10", patterns))
        self.assertFalse(tracker.branch_taken("releases/10-alpha", patterns))
        self.assertFalse(tracker.branch_taken("releases/beta/3-alpha", patterns))
        self.assertTrue(tracker.branch_taken("releases/x", patterns + ["releases/x"]))
        self.assertFalse(tracker.branch_taken("main", ["**", "!main"]))


class TestThePrintedWorkflow(unittest.TestCase):
    def setUp(self):
        self.text = tracker.pipeline_text(GATES, TARGETS)

    def test_every_pull_request_never_pull_request_target(self):
        self.assertIn("on:\n  pull_request:\n", self.text)
        self.assertNotIn("pull_request_target", self.text)
        self.assertNotIn("branches-ignore", self.text)

    def test_a_read_only_token_and_no_secret(self):
        self.assertIn("\npermissions:\n  contents: read\n", self.text)
        self.assertNotIn("secrets.", self.text)
        self.assertNotIn("write", self.text.split("jobs:")[0])
        self.assertEqual(self.text.count("persist-credentials: false"), 1)

    def test_everything_fetched_is_pinned(self):
        self.assertIn("runs-on: ubuntu-24.04\n", self.text)
        self.assertNotIn("-latest", self.text)
        self.assertRegex(self.text, r"python-version: '3\.\d+'\n")
        uses = [l for l in self.text.split("\n") if "uses:" in l]
        self.assertEqual(len(uses), 2)
        for line in uses:
            with self.subTest(line=line):
                self.assertEqual(len(SHA.search(line).group(1)), 40)

    def test_the_push_filter_is_exactly_the_targets_branches(self):
        self.assertIn("  push:\n    branches:\n      - '**'\n      - '!main'\n"
                      "      - 'release/*'\n", self.text)

    def test_no_branch_a_target_names_means_no_push_trigger(self):
        self.assertNotIn("push:", tracker.pipeline_text(GATES, ""))
        self.assertNotIn("gate-open", tracker.pipeline_text(GATES, ""))

    def test_a_push_opens_the_gate_after_the_gates_and_deploys_nothing(self):
        tail = self.text.split("- name: deploy gates")[1]
        self.assertIn("if: ${{ github.event_name == 'push' && success() }}", tail)
        self.assertIn("gate-open <<'KF_TARGETS'\n          preview '**' '!main'\n"
                      "          staging 'release/*'\n          KF_TARGETS\n", tail)
        self.assertNotIn("deploy:", self.text)

    def test_every_gate_runs_even_after_one_is_red(self):
        self.assertEqual(self.text.count("if: ${{ !cancelled() }}"), len(CARRIED))

    def test_the_commands_read_back_as_the_table_wrote_them(self):
        self.assertEqual(tracker.workflow_gates(self.text), CARRIED)
        self.assertTrue(tracker.is_generated_workflow(self.text))
        self.assertIn("gate style --advisory <<'KF_GATE'", self.text)

    def test_in_its_own_checkout_it_fetches_nothing(self):
        self.assertIn("python scripts/tracker.py gate unit", self.text)
        self.assertNotIn("CLAUDE_PLUGIN_ROOT", self.text)
        self.assertNotIn("repository:", self.text)

    def test_elsewhere_it_fetches_kraftflow_at_the_release_and_sets_the_variable(self):
        commit = "a" * 40
        text = tracker.pipeline_text(GATES, "", source=("owner/repo", "v1.2.3", commit))
        self.assertIn("    env:\n      CLAUDE_PLUGIN_ROOT: ${{ github.workspace }}/.kraftflow\n",
                      text)
        self.assertIn("          repository: owner/repo\n          ref: %s # v1.2.3\n" % commit,
                      text)
        self.assertIn('python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" gate unit', text)
        self.assertEqual(tracker.workflow_gates(text), CARRIED)
        self.assertEqual(text.count("persist-credentials: false"), 2)


class TestTheSetupBlock(unittest.TestCase):
    OWN = ("      - name: Go\n"
           "        run: sudo apt-get install -y golang\n")

    def test_the_first_time_it_is_empty_with_a_comment_saying_what_goes_there(self):
        text = tracker.pipeline_text(GATES, "")
        block = text.split("# kf:setup:begin\n")[1].split("      # kf:setup:end")[0]
        self.assertIn("the tools your gate commands need", block)
        self.assertNotIn("run:", block)

    def test_it_is_printed_back_as_it_stands(self):
        first = tracker.pipeline_text(GATES, "")
        mine = first.replace(
            "      # Your own steps go here: the tools your gate commands need on this runner.\n",
            self.OWN)
        again = tracker.pipeline_text(GATES.replace("tests -q", "tests -v"), "", existing=mine)
        self.assertIn(self.OWN, again)
        self.assertIn("discover -s tests -v", again)
        self.assertNotIn("Your own steps go here", again)

    def test_a_broken_block_is_refused(self):
        broken = tracker.pipeline_text(GATES, "").replace("      # kf:setup:end\n", "")
        why = tracker.pipeline_refusals(GATES, "", broken)
        self.assertEqual(len(why), 1)
        self.assertIn("setup block is broken", why[0])


class TestStaleness(unittest.TestCase):
    def test_the_same_commands_differ_in_nothing(self):
        self.assertIsNone(tracker.workflow_difference(CARRIED, CARRIED))

    def test_each_difference_is_named(self):
        changed = [(n, c + " -v" if n == "unit" else c, a) for n, c, a in CARRIED]
        cases = [(changed, "its `unit` runs"),
                 (CARRIED[1:], "`manifest` is not in it"),
                 (CARRIED + [("extra", "true", False)], "its `extra` is not"),
                 ([(n, c, not a) if n == "lint" else (n, c, a) for n, c, a in CARRIED],
                  "`lint` is advisory"),
                 (list(reversed(CARRIED)), "another order")]
        for held, words in cases:
            with self.subTest(words=words):
                self.assertIn(words, tracker.workflow_difference(held, CARRIED))


class TestThePushFilterReadBack(unittest.TestCase):
    def test_the_filter_reads_back_as_printed_and_absent_as_none(self):
        self.assertEqual(tracker.workflow_push(tracker.pipeline_text(GATES, TARGETS)),
                         ["**", "!main", "release/*"])
        self.assertIsNone(tracker.workflow_push(tracker.pipeline_text(GATES, "")))

    def test_a_quote_in_a_pattern_survives_the_round_trip(self):
        text = tracker.pipeline_text(GATES, TARGETS.replace("`release/*`", "`it's/*`"))
        self.assertEqual(tracker.workflow_push(text), ["**", "!main", "it's/*"])

    def test_each_difference_is_named_present_or_absent(self):
        wanted = ["**", "!main"]
        self.assertIsNone(tracker.push_difference(None, []))
        self.assertIsNone(tracker.push_difference(wanted, wanted))
        cases = [(None, wanted, "no push trigger"),
                 (wanted, [], "no deploy target's Trigger cell names a branch"),
                 (["**", "!dev"], wanted, "its push filter reads `**`, `!dev`")]
        for held, want, words in cases:
            with self.subTest(words=words):
                self.assertIn(words, tracker.push_difference(held, want))


class TestTheReleasePinned(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.manifest({"name": "kf", "version": "1.2.3",
                       "repository": "https://github.com/owner/repo"})

    def manifest(self, data):
        os.makedirs(os.path.join(self.root, ".claude-plugin"), exist_ok=True)
        with io.open(os.path.join(self.root, ".claude-plugin", "plugin.json"), "w",
                     encoding="utf-8") as fh:
            json.dump(data, fh)

    def test_an_annotated_tag_pins_the_commit_it_names(self):
        lines = ["%s\trefs/tags/v1.2.3" % ("1" * 40), "%s\trefs/tags/v1.2.3^{}" % ("2" * 40)]
        asked = []
        source, why = tracker.kraftflow_release(
            self.root, lambda url, tag: asked.append((url, tag)) or lines)
        self.assertEqual((source, why), (("owner/repo", "v1.2.3", "2" * 40), None))
        self.assertEqual(asked, [("https://github.com/owner/repo", "v1.2.3")])

    def test_a_lightweight_tag_pins_its_own_line(self):
        source, _ = tracker.kraftflow_release(
            self.root, lambda url, tag: ["%s\trefs/tags/v1.2.3" % ("3" * 40), ""])
        self.assertEqual(source[2], "3" * 40)

    def test_no_tag_and_no_git_each_refuse_and_never_float(self):
        self.assertIn("no tag v1.2.3", tracker.kraftflow_release(self.root, lambda u, t: [""])[1])
        self.assertIn("could not read", tracker.kraftflow_release(self.root, lambda u, t: None)[1])

    def test_a_manifest_naming_no_github_repository_refuses(self):
        self.manifest({"name": "kf", "version": "1.2.3"})
        self.assertIn("no GitHub repository", tracker.kraftflow_release(self.root, None)[1])


class TestTheGateRunner(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.summary = os.path.join(self.dir, "summary.md")
        self.env = dict(os.environ, GITHUB_STEP_SUMMARY=self.summary)
        for name in ("CLAUDE_PLUGIN_ROOT", "GITHUB_ACTIONS"):
            self.env.pop(name, None)

    def script(self, name, code):
        path = os.path.join(self.dir, name)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write("import sys\nsys.exit(%d)\n" % code)
        return '"%s" "%s"' % (sys.executable, path)

    def run_gate(self, name, command, advisory=False, env=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tracker.run_gate(name, command, advisory, env or self.env)
        said = ""
        if os.path.isfile(self.summary):
            with io.open(self.summary, encoding="utf-8") as fh:
                said = fh.read()
        return code, out.getvalue(), said

    def test_the_outcomes_are_told_apart(self):
        cases = [(0, "anything", "passed"),
                 (66, "python scripts/doctor.py", "nothing to check"),
                 (66, 'python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"', "nothing to check"),
                 (66, "python scripts/tracker.py lint", "nothing to check"),
                 (66, "go test ./...", "failed"),
                 (127, "nope", "unrunnable"), (9009, "nope", "unrunnable"),
                 (1, "python scripts/doctor.py", "failed")]
        for code, command, outcome in cases:
            with self.subTest(code=code, command=command):
                self.assertEqual(tracker.gate_outcome(code, command), outcome)

    def test_a_pass_exits_zero(self):
        code, out, said = self.run_gate("unit", self.script("ok.py", 0))
        self.assertEqual(code, 0)
        self.assertIn("unit passed", out)
        self.assertIn("`unit` passed", said)

    def test_a_plan_check_with_no_plan_set_is_named_and_does_not_fail(self):
        code, out, said = self.run_gate("doctor", self.script("doctor.py", 66))
        self.assertEqual(code, 0)
        self.assertIn("nothing to check", said)
        self.assertIn("neither a pass nor a failure", said)
        self.assertNotIn("passed", said)

    def test_any_other_command_exiting_66_has_failed(self):
        code, _, said = self.run_gate("unit", self.script("suite.py", 66))
        self.assertEqual(code, 1)
        self.assertIn("is red", said)

    def test_a_required_red_fails_and_an_advisory_one_is_said_and_does_not(self):
        self.assertEqual(self.run_gate("unit", self.script("bad.py", 3))[0], 1)
        code, _, said = self.run_gate("style", self.script("bad.py", 3), advisory=True)
        self.assertEqual(code, 0)
        self.assertIn("advisory, so it does not block", said)

    def test_the_plugin_root_is_filled_in_and_refused_when_unset(self):
        command = self.script("doctor.py", 0).replace(self.dir, "${CLAUDE_PLUGIN_ROOT}")
        code, _, said = self.run_gate("doctor", command)
        self.assertEqual(code, 1)
        self.assertIn("the variable is not set", said)
        os.remove(self.summary)
        env = dict(self.env, CLAUDE_PLUGIN_ROOT=self.dir)
        self.assertEqual(self.run_gate("doctor", command, env=env)[0], 0)

    def test_on_github_each_outcome_but_a_pass_is_an_annotation(self):
        env = dict(self.env, GITHUB_ACTIONS="true")
        self.assertIn("::notice title=doctor::",
                      self.run_gate("doctor", self.script("doctor.py", 66), env=env)[1])
        self.assertIn("::error title=unit::",
                      self.run_gate("unit", self.script("bad.py", 2), env=env)[1])
        self.assertNotIn("::", self.run_gate("unit", self.script("ok.py", 0), env=env)[1])


class TestADeployGateOpened(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.summary = os.path.join(self.dir, "summary.md")
        self.env = {"GITHUB_STEP_SUMMARY": self.summary}
        self.lines = ["preview '**' '!main'", "staging 'release/*'"]

    def opened(self, branch):
        with contextlib.redirect_stdout(io.StringIO()):
            return tracker.open_gates(self.lines, branch, "f" * 40, self.env)

    def test_the_matching_target_is_named_with_the_skill_that_deploys(self):
        self.assertEqual(self.opened("release/1"), ["preview", "staging"])
        with io.open(self.summary, encoding="utf-8") as fh:
            said = fh.read()
        self.assertIn("`/kf:deploy staging`", said)
        self.assertIn("this run deploys nothing", said)
        self.assertIn("`fffffff`", said)

    def test_a_branch_no_target_names_opens_nothing(self):
        self.assertEqual(self.opened("main"), [])
        self.assertFalse(os.path.isfile(self.summary))


class TestFromTheCommandLine(unittest.TestCase):
    """The scripts are copied into the temporary repository, so it is the
    plugin's own checkout and nothing is fetched or looked up."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "scripts"))
        for name in ("tracker.py", "doctor.py"):
            shutil.copy(os.path.join(ROOT, "scripts", name), os.path.join(self.root, "scripts"))
        os.makedirs(os.path.join(self.root, "docs"))
        self.write("docs/00-README.md", "# 00\n")
        self.write("docs/10-PROGRESS-TRACKER.md", GATES)
        self.write("docs/15-DEPLOYMENT.md", TARGETS)

    def write(self, rel, body):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)

    def run_tracker(self, *argv, **kw):
        # Run where GitHub runs this suite too, so none of its variables may
        # reach the script: a summary line or an annotation would land in the
        # real run's report.
        env = dict((k, v) for k, v in os.environ.items()
                   if not k.startswith("GITHUB_") and k != "CLAUDE_PLUGIN_ROOT")
        return subprocess.run([sys.executable, os.path.join("scripts", "tracker.py")]
                              + list(argv), cwd=self.root, input=kw.get("stdin", ""),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
                              encoding="utf-8", errors="replace")

    def test_pipeline_prints_and_writes_nothing(self):
        before = sorted(os.listdir(self.root))
        proc = self.run_tracker("pipeline")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertEqual(proc.stdout, tracker.pipeline_text(GATES, TARGETS))
        self.assertEqual(sorted(os.listdir(self.root)), before)

    def test_pipeline_reads_the_setup_block_from_the_workflow_beside_the_plan_set(self):
        own = "      - run: echo mine\n"
        printed = tracker.pipeline_text(GATES, TARGETS).replace(
            "      # Your own steps go here: the tools your gate commands need on this runner.\n",
            own)
        self.write(".github/workflows/gates.yml", printed)
        self.assertIn(own, self.run_tracker("pipeline").stdout)

    def test_pipeline_refuses_with_a_sentence_per_reason_and_prints_nothing(self):
        self.write("docs/10-PROGRESS-TRACKER.md", GATES.replace("`claude plugin validate . "
                                                                "--strict`", "see 11"))
        proc = self.run_tracker("pipeline")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "")
        self.assertIn("`manifest` row", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_gate_reads_one_command_and_refuses_anything_else(self):
        proc = self.run_tracker("gate", "unit", stdin="true\ntrue\n")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("one line", proc.stderr)

    def test_gate_open_needs_a_branch(self):
        proc = self.run_tracker("gate-open", stdin="preview '**' '!main'\n")
        self.assertEqual(proc.returncode, 2)
        proc = self.run_tracker("gate-open", "--branch", "feature/x",
                                stdin="preview '**' '!main'\n")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("/kf:deploy preview", proc.stdout)


if __name__ == "__main__":
    unittest.main()
