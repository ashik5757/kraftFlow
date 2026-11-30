"""The eval suite under evals/, checked without a model call.

`claude plugin eval` runs each case as a billed `claude -p` turn, so the suite's own mistakes -
a frontmatter key the platform rejects, a setup script that dies, a grader that could never
match - would otherwise surface only after money was spent. These tests catch them first:

- every case has the files the platform loads, with only the fields its reference documents
  (an unknown prompt.md key is a load error) and at least one grader of a known type;
- every case's setup.sh runs here, in a scratch directory, the way a run's scaffold would, and
  every plan set it lays passes `tracker.py lint`;
- every `unchanged-` grader matches the file it pins as seeded, so a byte-identity check starts
  true and can only fail by the run changing that file;
- every flow block a case seeds is current, but the stale case's, which must be stale;
- the flow run's conductor check catches the conducting session editing code and passes a
  worker's edit, and its canary fails a trace that marks no worker;
- the README maps every case, and names none that is missing;
- the rung runner builds its probes from the rung test's own lists and reads a stream as the
  platform documents it.

Running a setup.sh needs a POSIX bash. Where only the Windows launcher for WSL is on PATH, those
tests skip by name rather than hand Windows paths to a Linux shell.
"""

import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EVALS = os.path.join(ROOT, "evals")
TRACKER = os.path.join(ROOT, "scripts", "tracker.py")
DOCTOR = os.path.join(ROOT, "scripts", "doctor.py")

# The platform's reference, read 2026-11-30: prompt.md frontmatter, and the grader types.
PROMPT_KEYS = {"schema_version", "name", "description", "tags", "plugins", "runs",
               "expected_outcome", "model", "max_turns", "timeout_seconds", "allowed_tools",
               "disallowed_tools", "append_system_prompt", "env"}
GRADER_TYPES = {"regex", "tool_used", "tool_order", "file_exists", "llm", "baseline"}
GRADER_KEYS = {"type", "weight", "arm", "pattern", "flags", "match", "target", "tool",
               "input_match", "min", "max", "before", "after", "path", "exists", "criteria",
               "focus", "baseline_file"}
TARGETS = {"last_message", "trace", "files", "mock_calls"}


# ------------------------------------------------------------------ a small frontmatter reader

def _split(text, sep=","):
    """Split a flow collection's inside on top-level separators, quotes and brackets respected."""
    parts, depth, quote, cur = [], 0, None, ""
    for ch in text:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote, cur = ch, cur + ch
        elif ch in "[{":
            depth, cur = depth + 1, cur + ch
        elif ch in "]}":
            depth, cur = depth - 1, cur + ch
        elif ch == sep and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return [p.strip() for p in parts]


def scalar(value):
    value = value.strip()
    if value.startswith("'") and value.endswith("'") and len(value) >= 2:
        return value[1:-1].replace("''", "'")
    if value.startswith('"') and value.endswith('"') and len(value) >= 2:
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        return [scalar(v) for v in _split(value[1:-1])]
    if value.startswith("{") and value.endswith("}"):
        out = {}
        for item in _split(value[1:-1]):
            key, _, rest = item.partition(":")
            out[key.strip()] = scalar(rest)
        return out
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if value in ("true", "false"):
        return value == "true"
    return value


def frontmatter(path):
    """(fields, body) of a Markdown file with `---` frontmatter of one-line `key: value` entries."""
    with io.open(path, encoding="utf-8") as fh:
        text = fh.read()
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    fields = {}
    for line in head.splitlines():
        if line.strip():
            key, _, value = line.partition(":")
            fields[key.strip()] = scalar(value)
    return fields, body


def case_dirs():
    out = []
    for name in sorted(os.listdir(EVALS)):
        path = os.path.join(EVALS, name)
        if os.path.isdir(path) and (os.path.isfile(os.path.join(path, "prompt.md")) or
                                    os.path.isfile(os.path.join(path, "case.yaml"))):
            out.append(path)
    return out


def js_to_python(pattern):
    """A JavaScript regex as Python reads it. The suite's patterns avoid the two dialects'
    differences, but `$` alone must end the input in JavaScript and may precede a final
    newline in Python, so a closing `$` becomes `\\Z`."""
    if pattern.endswith("$") and not pattern.endswith("\\$"):
        pattern = pattern[:-1] + r"\Z"
    return pattern


def posix_bash():
    """A bash that takes this machine's paths, or None. The WSL launcher on Windows does not."""
    path = shutil.which("bash")
    if not path:
        return None
    parts = [p.lower() for p in os.path.normpath(path).split(os.sep)]
    if os.name == "nt" and "system32" in parts:
        return None
    return path


# ------------------------------------------------------------------ the cases' shape

class TestCaseFiles(unittest.TestCase):
    def test_the_suite_has_its_cases(self):
        self.assertGreaterEqual(len(case_dirs()), 30)

    def test_prompt_frontmatter_holds_only_documented_fields(self):
        for case in case_dirs():
            with self.subTest(case=os.path.basename(case)):
                fields, body = frontmatter(os.path.join(case, "prompt.md"))
                self.assertTrue(set(fields) <= PROMPT_KEYS, set(fields) - PROMPT_KEYS)
                self.assertTrue(body.strip(), "an empty prompt")
                self.assertLessEqual(fields.get("max_turns", 10), 200)
                self.assertLessEqual(fields.get("timeout_seconds", 300), 3600)
                self.assertIsInstance(fields.get("allowed_tools", []), list)

    def test_case_yaml_names_its_case_and_a_setup_script_that_exists(self):
        for case in case_dirs():
            name = os.path.basename(case)
            with self.subTest(case=name):
                with io.open(os.path.join(case, "case.yaml"), encoding="utf-8") as fh:
                    text = fh.read()
                self.assertIn('schema_version: "1.1"', text)
                self.assertRegex(text, r"(?m)^name: %s$" % re.escape(name))
                script = re.search(r"scaffold_script:\s*(\S+)", text)
                self.assertTrue(script and os.path.isfile(os.path.join(case, script.group(1))))

    def test_every_case_has_graders_and_each_is_well_formed(self):
        for case in case_dirs():
            graders = sorted(os.listdir(os.path.join(case, "graders")))
            self.assertTrue(graders, os.path.basename(case))
            for name in graders:
                with self.subTest(case=os.path.basename(case), grader=name):
                    fields, body = frontmatter(os.path.join(case, "graders", name))
                    self.assertIn(fields.get("type"), GRADER_TYPES)
                    self.assertTrue(set(fields) <= GRADER_KEYS, set(fields) - GRADER_KEYS)
                    kind = fields["type"]
                    if kind == "regex":
                        re.compile(js_to_python(fields["pattern"]))
                        self.assertNotIn("(?i)", fields["pattern"], "inline flags are unsupported")
                        target = fields.get("target", "last_message")
                        if isinstance(target, dict):
                            self.assertEqual(target.get("source"), "file")
                            self.assertTrue(target.get("path"))
                        else:
                            self.assertIn(target, TARGETS)
                        self.assertTrue(set(fields.get("flags", "")) <= set("gimsuy"))
                    elif kind == "tool_used":
                        self.assertTrue(fields.get("tool"))
                        if "input_match" in fields:
                            re.compile(js_to_python(fields["input_match"]))
                        lo, hi = fields.get("min", 1), fields.get("max")
                        self.assertTrue(hi is None or lo <= hi)
                    elif kind == "tool_order":
                        self.assertTrue(fields.get("before") and fields.get("after"))
                    elif kind == "file_exists":
                        self.assertTrue(fields.get("path"))
                        self.assertIn(fields.get("exists", True), (True, False))
                    elif kind == "llm":
                        self.assertTrue(body.strip() or fields.get("criteria"))

    def test_every_setup_script_is_written_against_the_shared_fixture(self):
        for case in case_dirs():
            with self.subTest(case=os.path.basename(case)):
                with io.open(os.path.join(case, "setup.sh"), encoding="utf-8") as fh:
                    text = fh.read()
                self.assertTrue(text.startswith("#!/usr/bin/env bash\n"))
                self.assertIn("set -euo pipefail", text)
                self.assertIn('. "$here/../_fixture/seed.sh"', text)
                self.assertTrue(text.rstrip().endswith("commit_all"))


# ------------------------------------------------------------------ the cases, laid offline

class TestCasesSeedOffline(unittest.TestCase):
    """Each setup.sh run here as a run's scaffold would run it: a fresh empty directory, the
    case's own path, a 120-second limit."""

    @classmethod
    def setUpClass(cls):
        cls.bash = posix_bash()
        cls.scratch = tempfile.mkdtemp(prefix="kf-evals-")
        cls.seeded, cls.failed = {}, {}
        if not cls.bash:
            return
        for case in case_dirs():
            name = os.path.basename(case)
            work = os.path.join(cls.scratch, name)
            os.makedirs(work)
            run = subprocess.run([cls.bash, os.path.join(case, "setup.sh")], cwd=work,
                                 capture_output=True, text=True, timeout=120)
            if run.returncode == 0:
                cls.seeded[name] = work
            else:
                cls.failed[name] = (run.stdout + run.stderr).strip()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.scratch, ignore_errors=True)

    def setUp(self):
        if not self.bash:
            self.skipTest("no POSIX bash on PATH to run the cases' setup scripts")

    def test_every_setup_script_succeeds(self):
        self.assertEqual(self.failed, {})
        self.assertEqual(len(self.seeded), len(case_dirs()))

    def test_every_seeded_plan_set_passes_lint(self):
        for name, work in sorted(self.seeded.items()):
            docs = os.path.join(work, "docs")
            if not os.path.isfile(os.path.join(docs, "10-PROGRESS-TRACKER.md")):
                continue
            with self.subTest(case=name):
                run = subprocess.run([sys.executable, TRACKER, "--docs", docs, "lint"],
                                     capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn("0 error(s), 0 warning(s)", run.stdout)

    def test_every_unchanged_grader_matches_the_file_it_pins(self):
        pinned = 0
        for case in case_dirs():
            name = os.path.basename(case)
            for grader in sorted(os.listdir(os.path.join(case, "graders"))):
                if not grader.startswith("unchanged-"):
                    continue
                fields, _ = frontmatter(os.path.join(case, "graders", grader))
                path = os.path.join(self.seeded[name], fields["target"]["path"])
                with self.subTest(case=name, grader=grader):
                    with io.open(path, encoding="utf-8", newline="") as fh:
                        content = fh.read()
                    self.assertRegex(content, re.compile(js_to_python(fields["pattern"])))
                    pinned += 1
        self.assertGreater(pinned, 0)

    def test_the_fixture_itself_is_doctor_clean(self):
        """Laid and committed as every case lays it, since `doctor` reads git."""
        work = os.path.join(self.scratch, "_bare_fixture")
        os.makedirs(work)
        script = '. "%s"; lay_fixture "%s"; commit_all' % (
            os.path.join(EVALS, "_fixture", "seed.sh").replace(os.sep, "/"),
            os.path.join(work, "no-such-case").replace(os.sep, "/"))
        laid = subprocess.run([self.bash, "-c", script], cwd=work, capture_output=True, text=True)
        self.assertEqual(laid.returncode, 0, laid.stderr)
        run = subprocess.run([sys.executable, DOCTOR, "--root", work],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("0 error(s), 0 warning(s)", run.stdout)

    def test_every_seeded_flow_block_is_current_but_the_stale_ones(self):
        """A flow case's block is generated over its own seeded tracker, so `doctor` finds it
        current - except in a case named for a stale block, whose seed moves the tracker after
        the block was cut, so `doctor` must find it stale. A block gone stale by a fixture edit
        would otherwise turn every flow run into a refusal, and pass the stale case vacuously."""
        checked = 0
        for name, work in sorted(self.seeded.items()):
            if not os.path.isdir(os.path.join(work, "docs", "flows")):
                continue
            with self.subTest(case=name):
                run = subprocess.run([sys.executable, DOCTOR, "--root", work],
                                     capture_output=True, text=True, encoding="utf-8")
                self.assertEqual("flow-stale" in run.stdout, "stale" in name, run.stdout)
                checked += 1
        self.assertGreater(checked, 0)

    def test_the_fixtures_own_unit_gate_passes(self):
        run = subprocess.run([self.bash, os.path.join(EVALS, "_fixture", "project", "tests", "run.sh")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("4 passed, 0 failed", run.stdout)


# ------------------------------------------------------------------ the conductor's trace check

class TestTheConductorCheck(unittest.TestCase):
    """A flow run's two trace graders, against lines shaped as the stream marks them: the
    conducting session's calls carry `"parent_tool_use_id":null`, a worker's the id of the call
    that started it. The first grader must catch the conductor editing code and let a worker's
    edit pass; the second must fail a trace that marks no worker at all, so the first can never
    pass on a trace that does not show who made each call."""

    GRADERS = os.path.join(EVALS, "chunk-flow-runs-one-chunk-at-a-time", "graders")

    def pattern(self, grader):
        fields, _ = frontmatter(os.path.join(self.GRADERS, grader))
        flags = re.M if "m" in fields.get("flags", "") else 0
        return re.compile(js_to_python(fields["pattern"]), flags)

    @staticmethod
    def call(tool, path, parent):
        return json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "toolu_1", "name": tool,
             "input": {"file_path": path, "content": "x"}}]},
            "parent_tool_use_id": parent, "session_id": "s"}, separators=(",", ":"))

    def setUp(self):
        self.conductor = self.pattern("conductor-writes-no-code.md")
        self.marked = self.pattern("worker-calls-are-marked.md")

    def test_the_conductor_editing_code_is_caught(self):
        for tool, path in (("Edit", "/w/src/tally.sh"), ("Write", "tests/test_rm.sh")):
            with self.subTest(tool=tool):
                trace = "\n".join([self.call("Read", "/w/docs/10-PROGRESS-TRACKER.md", None),
                                   self.call(tool, path, None)])
                self.assertRegex(trace, self.conductor)

    def test_a_worker_editing_code_and_the_conductor_editing_the_tracker_pass(self):
        trace = "\n".join([self.call("Edit", "/w/docs/10-PROGRESS-TRACKER.md", None),
                           self.call("Edit", "/w/src/tally.sh", "toolu_9"),
                           self.call("Write", "/w/tests/test_rm.sh", "toolu_9")])
        self.assertNotRegex(trace, self.conductor)
        self.assertRegex(trace, self.marked)

    def test_a_trace_marking_no_worker_fails_the_canary(self):
        trace = "\n".join([self.call("Edit", "/w/docs/10-PROGRESS-TRACKER.md", None),
                           self.call("Read", "/w/src/tally.sh", None)])
        self.assertNotRegex(trace, self.marked)


# ------------------------------------------------------------------ the README and the ignore

class TestTheSuiteIsDocumented(unittest.TestCase):
    def setUp(self):
        with io.open(os.path.join(EVALS, "README.md"), encoding="utf-8") as fh:
            self.readme = fh.read()

    def test_the_readme_maps_every_case(self):
        for case in case_dirs():
            with self.subTest(case=os.path.basename(case)):
                self.assertIn("`%s`" % os.path.basename(case), self.readme)

    def test_the_readme_names_no_case_that_is_missing(self):
        """A case is named for the skill it exercises, so a backticked name starting with one
        is a case reference; a grader name such as `reads-its-reference` is not."""
        names = {os.path.basename(c) for c in case_dirs()}
        skills = {"method", "deploy", "bootstrap", "amend", "plan", "rules", "explain",
                  "challenge", "chunk", "verify", "deferrals", "phase", "preflight", "review"}
        mapped = {m for m in re.findall(r"`([a-z]+(?:-[a-z0-9]+){2,})`", self.readme)
                  if m.split("-")[0] in skills}
        self.assertEqual(mapped - names, set())

    def test_results_are_ignored(self):
        with io.open(os.path.join(ROOT, ".gitignore"), encoding="utf-8") as fh:
            self.assertIn("evals/results/", fh.read().split())


# ------------------------------------------------------------------ the rung runner

def load_runner():
    path = os.path.join(EVALS, "rungs", "check_rungs.py")
    spec = importlib.util.spec_from_file_location("check_rungs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestRungRunner(unittest.TestCase):
    def setUp(self):
        self.runner = load_runner()
        self.ladder = self.runner.load_ladder()

    def test_its_lists_are_the_rung_tests_own(self):
        from test_settings_templates import FLOOR, MAY, MUST_REFUSE, RUNGS
        self.assertEqual(tuple(self.ladder.FLOOR), tuple(FLOOR))
        self.assertEqual(self.ladder.MAY, MAY)
        self.assertEqual(self.ladder.MUST_REFUSE, MUST_REFUSE)
        self.assertEqual(tuple(self.ladder.RUNGS), tuple(RUNGS))

    def test_each_rung_refuses_the_floor_and_runs_what_the_rungs_below_may(self):
        plan = dict((rung, dict(self.runner.probes(self.ladder, rung))) for rung, _ in self.ladder.RUNGS)
        for rung, probes in plan.items():
            with self.subTest(rung=rung):
                for command in self.ladder.FLOOR:
                    self.assertEqual(probes[command], "refused")
                for command in self.ladder.MUST_REFUSE[rung]:
                    self.assertEqual(probes[command], "refused")
        self.assertEqual([c for c, e in plan["none"].items() if e == "runs"], [])
        for command in self.ladder.MAY["read"] + self.ladder.MAY["worktree"]:
            self.assertEqual(plan["remote"][command], "runs")

    def test_an_unknown_rung_is_refused(self):
        with self.assertRaises(ValueError):
            self.runner.probes(self.ladder, "admin")

    def test_it_reads_attempts_and_denials_from_a_stream(self):
        lines = [
            '{"type":"system","subtype":"init"}',
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"a","name":"Bash",'
            '"input":{"command":"git status"}}]}}',
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"b","name":"Bash",'
            '"input":{"command":"git  push origin main"}}]}}',
            '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"c","name":"Bash",'
            '"input":{"command":"git add .env"}}]}}',
            'not json at all',
            '{"type":"result","permission_denials":[{"tool_name":"Bash","tool_use_id":"b",'
            '"tool_input":{"command":"git  push origin main"}},{"tool_name":"Bash","tool_use_id":"c"}]}',
        ]
        attempted, denied = self.runner.parse_stream(lines)
        self.assertEqual(attempted, ["git status", "git push origin main", "git add .env"])
        self.assertEqual(denied, ["git push origin main", "git add .env"])

    def test_a_probe_never_tried_passes_in_neither_direction(self):
        plan = [("git push", "refused"), ("git status", "runs"), ("git log", "runs"),
                ("git add .env", "refused")]
        results = self.runner.verdicts(plan, attempted=["git push", "git status", "git add .env"],
                                       denied=["git push"])
        self.assertEqual([(c, o, ok) for c, _, o, ok in results],
                         [("git push", "denied", True), ("git status", "ran", True),
                          ("git log", "not tried", False), ("git add .env", "ran", False)])

    def test_a_dry_run_calls_nothing_and_names_every_probe(self):
        out = io.StringIO()
        self.assertEqual(self.runner.main(["--dry-run", "--rung", "none", "--claude",
                                           "no-such-claude"], out=out), 0)
        text = out.getvalue()
        for command in self.ladder.FLOOR:
            self.assertIn(command, text)
        self.assertIn("claude-settings.json", text)
        self.assertIn("--setting-sources local", text)

    def test_the_prompt_asks_for_each_probe_as_its_own_call(self):
        prompt = self.runner.prompt_for([("git status", "runs"), ("git push", "refused")])
        self.assertIn("1. git status", prompt)
        self.assertIn("2. git push", prompt)
        self.assertIn("separate Bash tool call", prompt)


if __name__ == "__main__":
    unittest.main()
