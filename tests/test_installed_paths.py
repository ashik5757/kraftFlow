"""The paths and commands the skills name, checked against an installed copy.

A skill reaches the plugin's own files through `${CLAUDE_PLUGIN_ROOT}`, which
the platform replaces with the installed folder before the skill's text is
read. A path written any other way - `scripts/tracker.py`, say - resolves
against the project the skill is used in, where it does not exist, so the
skill works inside a clone of this repository and nowhere else. A reference is
read as a file, nothing is substituted in it, and it names the plugin's
`scripts/` in words instead.

Three checks, all reading text and none running a skill:

- every `${CLAUDE_PLUGIN_ROOT}/<path>` a skill names exists here, because this
  tree is what gets installed. A path carrying a placeholder - `<name>`, a
  standalone `NN`, or a glob - is read as a pattern and must match at least one
  file, so a placeholder can stand for a family but never for nothing;
- no skill names one of the plugin's scripts by any other path, and a skill
  that runs one writes `python "${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py"`,
  quoted, because an installed folder can sit under a path with spaces in it;
- every `tracker.py <subcommand>` a skill or reference names is one the
  script's own argument parser accepts. The set is read from the parser, never
  listed here, so a subcommand renamed in the script fails this test rather
  than leaving a skill pointing at nothing. A placeholder in the subcommand's
  place - `tracker.py <command>` - names no subcommand and is not checked.

They read `skills/`, `references/` and `scripts/` only, so they run the same on
a clone that does not carry the plan set.
"""

import argparse
import glob
import importlib.util
import io
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
REFERENCES = os.path.join(ROOT, "references")
SCRIPTS = os.path.join(ROOT, "scripts")

VAR = "${CLAUDE_PLUGIN_ROOT}"

# A path ends where Markdown or a command line would end it: whitespace, a
# backtick, a quote, a bracket. Trailing sentence punctuation is not part of it.
PLUGIN_PATH = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`\"'()\[\]]*)")
TRAILING = ".,;:!?"

# What makes a path a pattern rather than a file: an angle-bracket placeholder,
# a standalone `NN` (the numbered-file placeholder, never the `NN` inside a
# word), or a glob character.
PLACEHOLDER = re.compile(r"<[^<>/]+>|(?<![A-Za-z0-9])NN(?![A-Za-z0-9])")

# `python` and the token it runs. The token is read whole, quotes included, so
# the check below can insist on the exact quoted form.
PYTHON_RUN = re.compile(r"\bpython3?\s+(\"[^\"\n]*\"|[^\s`\"]+)")

# `tracker.py`, an optional closing quote, an optional `--docs DIR`, then the
# subcommand. Whitespace includes a line break, so a mention wrapped across two
# lines is still read.
SUBCOMMAND = re.compile(
    r"\btracker\.py\"?(?:\s+--docs(?:=|\s+)\S+)?\s+(?P<command>[a-z][a-z0-9-]*)\b")


def _markdown(directory):
    """(path relative to the root, text) for every Markdown file under one directory."""
    found = []
    for folder, dirs, files in os.walk(directory):
        dirs.sort()
        for name in sorted(files):
            if name.endswith(".md"):
                path = os.path.join(folder, name)
                with io.open(path, encoding="utf-8") as handle:
                    found.append((os.path.relpath(path, ROOT).replace(os.sep, "/"),
                                  handle.read()))
    return found


def _line(text, offset):
    return text.count("\n", 0, offset) + 1


def _resolve(relative):
    """The files a `${CLAUDE_PLUGIN_ROOT}` path names: itself, or what its pattern matches."""
    parts = relative.split("/")
    if ".." in parts:
        return []  # an installed copy holds nothing above its own folder
    wants_dir = relative.endswith("/")
    if "*" in relative or "?" in relative or PLACEHOLDER.search(relative):
        pattern = PLACEHOLDER.sub("*", relative)
        matches = glob.glob(os.path.join(ROOT, *pattern.split("/")))
    else:
        full = os.path.join(ROOT, *parts)
        matches = [full] if os.path.exists(full) else []
    if wants_dir:
        matches = [m for m in matches if os.path.isdir(m)]
    return matches


def _script_names():
    return sorted(name for name in os.listdir(SCRIPTS) if name.endswith(".py"))


def _tracker_subcommands():
    """The subcommands `scripts/tracker.py`'s own parser accepts."""
    spec = importlib.util.spec_from_file_location(
        "tracker_for_installed_paths", os.path.join(SCRIPTS, "tracker.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parser = module.build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return set(action.choices)
    raise AssertionError("scripts/tracker.py's parser declares no subcommands")


class InstalledPathsTest(unittest.TestCase):

    def test_every_plugin_root_path_a_skill_names_exists(self):
        named, missing = 0, []
        for path, text in _markdown(SKILLS):
            for match in PLUGIN_PATH.finditer(text):
                relative = match.group(1).rstrip(TRAILING)
                named += 1
                if not _resolve(relative):
                    missing.append("%s:%d: %s/%s"
                                   % (path, _line(text, match.start()), VAR, relative))
        self.assertGreater(named, 0, "no skill names a %s path - the scan read nothing" % VAR)
        self.assertEqual(missing, [], "a skill names a plugin path that does not exist")

    def test_no_skill_names_a_script_except_through_the_plugin_root(self):
        names = _script_names()
        self.assertTrue(names, "scripts/ holds no script to check for")
        alternatives = "|".join(re.escape(name) for name in names)
        in_scripts = re.compile(r"scripts[/\\](?:%s)\b" % alternatives)
        prefix = VAR + "/"
        wrong = []
        for path, text in _markdown(SKILLS):
            for match in in_scripts.finditer(text):
                start = match.start()
                if (text[start - len(prefix):start] != prefix
                        or text[start + len("scripts")] != "/"):
                    wrong.append("%s:%d: %s" % (path, _line(text, start), match.group(0)))
            for match in PYTHON_RUN.finditer(text):
                token = match.group(1)
                script = re.split(r"[/\\]", token.strip('"'))[-1]
                if script in names and token != '"%s/scripts/%s"' % (VAR, script):
                    wrong.append("%s:%d: python %s"
                                 % (path, _line(text, match.start()), token))
        self.assertEqual(wrong, [],
                         'a skill names a script other than as python "%s/scripts/<script>.py"'
                         % VAR)

    def test_every_tracker_subcommand_named_exists(self):
        known = _tracker_subcommands()
        self.assertTrue(known, "scripts/tracker.py's parser declares no subcommands")
        named, unknown = 0, []
        for path, text in _markdown(SKILLS) + _markdown(REFERENCES):
            for match in SUBCOMMAND.finditer(text):
                named += 1
                if match.group("command") not in known:
                    unknown.append("%s:%d: tracker.py %s"
                                   % (path, _line(text, match.start()), match.group("command")))
        self.assertGreater(named, 0, "no skill or reference names a tracker.py subcommand")
        self.assertEqual(unknown, [],
                         "named but not in tracker.py's parser (%s)" % ", ".join(sorted(known)))


if __name__ == "__main__":
    unittest.main()
