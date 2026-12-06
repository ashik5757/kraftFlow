"""Tests for the contribution guide and the community files beside it.

Two things, each read from files that ship, so both run on a clone as they do
here:

- **the guide's commands are the workflow's.** What `CONTRIBUTING.md` tells a
  contributor to run is exactly what CI runs - read from the workflow
  `tracker.py pipeline` printed, the gate steps as `tracker.workflow_gates`
  reads them. A guide naming a check CI does not run sends a contributor after
  a result nobody else looks at; CI running one the guide leaves out fails a
  pull request on a check its author was never told about.
- **no community file cites a register id.** The guide, the public plan, the
  security policy and every file under `.github/` are read by people who never
  see the plan they would point into, and their history is
  published with them, so an id written once stays readable after any later
  commit removes it. Each file is read where it exists.

What a pattern cannot catch is left to review, and said here rather than
hidden: a task id reads like a version number, so no task id is looked for.
"""

import io
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import tracker  # noqa: E402

GUIDE = os.path.join(ROOT, "CONTRIBUTING.md")
WORKFLOW = os.path.join(ROOT, ".github", "workflows", "gates.yml")
COMMUNITY = ("CONTRIBUTING.md", "ROADMAP.md", "SECURITY.md")

# A decision, question, deferral, amendment or rule id: one of the prefixes D, Q,
# QS, DEF, A or R, a hyphen and a number - a question's hyphen optional.
REGISTER_ID = re.compile(r"\b(?:DEF|QS|Q|D|A|R)-\d+\b|\bQS?\d+\b")


def an_id(prefix, number, hyphen="-"):
    """A register id, built when the test runs. This file is published too, so a
    sample spelled out here would be the citation the check exists to stop."""
    return "%s%s%d" % (prefix, hyphen, number)


def read(path):
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


def guide_commands(text):
    """The commands in the first fenced block under the guide's `## What to run`,
    one a line."""
    section = text.split("\n## What to run", 1)[1].split("\n## ", 1)[0]
    block = section.split("```", 2)[1]
    return [line.strip() for line in block.split("\n")[1:] if line.strip()]


def community_files():
    """{path relative to the root: text} for every community file that exists."""
    out = {}
    for name in COMMUNITY:
        path = os.path.join(ROOT, name)
        if os.path.isfile(path):
            out[name] = read(path)
    for base, _dirs, names in os.walk(os.path.join(ROOT, ".github")):
        for name in names:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            try:
                out[rel] = read(path)
            except UnicodeDecodeError:
                out[rel] = ""          # not text; nothing in it is cited by a reader
    return out


class TestTheGuidesCommandsAreTheWorkflows(unittest.TestCase):
    def test_the_workflow_is_one_the_generator_printed(self):
        text = read(WORKFLOW)
        self.assertTrue(tracker.is_generated_workflow(text))
        self.assertTrue(tracker.workflow_gates(text))

    def test_each_command_in_the_guide_is_one_ci_runs_and_none_is_missing(self):
        ci = sorted(command for _, command, _ in tracker.workflow_gates(read(WORKFLOW)))
        guide = sorted(guide_commands(read(GUIDE)))
        self.assertTrue(guide)
        self.assertEqual(guide, ci)

    def test_the_reader_finds_the_block_and_nothing_after_it(self):
        text = ("# Guide\n\n## What to run\n\nRun:\n\n```\na --x\nb\n```\n\nnot `c`\n\n"
                "## Rules\n\n```\nd\n```\n")
        self.assertEqual(guide_commands(text), ["a --x", "b"])


class TestNoCommunityFileCitesARegisterId(unittest.TestCase):
    def test_the_pattern_finds_ids_and_leaves_versions_alone(self):
        for text in (an_id("D", 12), "see %s." % an_id("DEF", 6), "(%s)" % an_id("Q", 16, ""),
                     an_id("Q", 3), an_id("QS", 1), an_id("A", 31), an_id("R", 9)):
            with self.subTest(text=text):
                self.assertRegex(text, REGISTER_ID)
        for text in ("Keep a Changelog 1.1.0", "v0.5", "ubuntu-24.04", "dev/v0.5",
                     "Python 3.11", "a QR code", "AD-HOC", "persist-credentials"):
            with self.subTest(text=text):
                self.assertNotRegex(text, REGISTER_ID)

    def test_the_guide_and_the_workflow_are_among_the_files_read(self):
        files = community_files()
        self.assertIn("CONTRIBUTING.md", files)
        self.assertIn(".github/workflows/gates.yml", files)

    def test_no_community_file_cites_one(self):
        for rel, text in sorted(community_files().items()):
            with self.subTest(file=rel):
                found = REGISTER_ID.findall(text)
                self.assertEqual(found, [], "%s cites %s" % (rel, ", ".join(found)))


if __name__ == "__main__":
    unittest.main()
