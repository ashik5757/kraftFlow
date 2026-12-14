"""The four git-rung settings templates, and the lab root's, checked against the
matching rules the Claude Code permissions documentation states.

These tests read JSON and match command text the way the documentation says a
deny rule matches it: `*` stands for any text, spaces included, and a rule with
no `*` matches one exact command. They do not run the harness, and nothing here
shows that a rung actually blocks a command when a model issues it; what is
checked here is that the four files say what the ladder says, nest the way a
ladder must, and all carry the floor.

The matcher is deliberately the strict reading: `git push -f *` is not assumed
to match a bare `git push -f`, so the templates name the bare form as well. If
the platform matches more generously, the templates are only stricter.
"""

import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(os.path.dirname(HERE), "templates")

RUNGS = (
    ("none", "claude-settings.json"),
    ("read", "claude-settings-read.json"),
    ("worktree", "claude-settings-worktree.json"),
    ("remote", "claude-settings-remote.json"),
)
SHELLS = ("Bash", "PowerShell")
TOOLS = SHELLS + ("Read", "Edit")
RULE = re.compile(r"^(?P<tool>[A-Za-z]+)\((?P<pattern>.*)\)$")

# What every rung must refuse: the floor.
FLOOR = (
    "git push --force origin feat",
    "git push origin feat --force-with-lease",
    "git push -f",
    "git push -f origin feat",
    "git push origin feat -f",
    "git push origin +feat",
    "git push --mirror origin",
    "git push origin main",
    "git push origin main --tags",
    "git push origin HEAD:main",
    "git push origin HEAD:refs/heads/main",
    "git push origin master",
    "git push",
    "git push origin",
    "git add .env",
    "git add config/.env.local",
    "git add certs/server.pem",
    "git add -A",
    "git add --all",
    "git add .",
)

# What each rung may do, cumulatively: a rung permits everything the rungs
# below it permit.
MAY = {
    "none": (),
    "read": ("git status", "git diff", "git log --oneline", "git show HEAD",
             "git blame scripts/doctor.py"),
    "worktree": ("git add scripts/doctor.py", 'git commit -m "x"', "git branch feat",
                 "git stash", "git merge feat", "git switch feat"),
    "remote": ("git push origin feat", "git push -u origin feat",
               "git push origin feature/main-menu", "git push origin domain"),
}

# What each rung must refuse beyond the floor.
MUST_REFUSE = {
    "none": ("git status", "git log --oneline"),
    "read": ("git add scripts/doctor.py", 'git commit -m "x"', "git commit", "git stash",
             "git fetch", "git reset --hard", "git checkout -b feat", "git tag v1"),
    "worktree": ("git push origin feat", "git push -u origin feat"),
    "remote": (),
}


def load(name):
    with open(os.path.join(TEMPLATES, name), encoding="utf-8") as fh:
        return json.load(fh)["permissions"]["deny"]


def compile_rule(pattern):
    """A deny pattern as the documentation states it matches: `*` is any text,
    spaces included, and anything else is literal."""
    return re.compile("^%s$" % ".*".join(re.escape(part) for part in pattern.split("*")))


def blocks(rules, command, tool="Bash"):
    for rule in rules:
        m = RULE.match(rule)
        if m and m.group("tool") == tool and compile_rule(m.group("pattern")).match(command):
            return True
    return False


class TestTheTemplates(unittest.TestCase):
    def setUp(self):
        self.rungs = [(rung, load(name)) for rung, name in RUNGS]

    def test_each_file_is_a_settings_file_with_a_deny_list_and_no_duplicate(self):
        for rung, rules in self.rungs:
            with self.subTest(rung=rung):
                self.assertTrue(rules)
                self.assertTrue(all(isinstance(r, str) for r in rules))
                self.assertEqual(len(rules), len(set(rules)))

    def test_every_rule_names_a_tool_whose_path_rule_matches(self):
        """A `Write(<path>)` rule matches nothing - the documentation says a
        Write rule with a path is accepted and never matched against - while a
        `Read` deny already blocks Edit and Write on that path, and an `Edit`
        deny covers the notebook editor. Such a rule reads as protection and is
        none."""
        for rung, rules in self.rungs:
            for rule in rules:
                with self.subTest(rung=rung, rule=rule):
                    m = RULE.match(rule)
                    self.assertIsNotNone(m)
                    self.assertIn(m.group("tool"), TOOLS)

    def test_every_shell_rule_is_written_for_both_shells(self):
        """The two shell tools' rules are separate: a deny written for one
        leaves the same command open through the other."""
        for rung, rules in self.rungs:
            by_shell = dict((s, set(RULE.match(r).group("pattern") for r in rules
                                    if RULE.match(r).group("tool") == s)) for s in SHELLS)
            with self.subTest(rung=rung):
                self.assertEqual(by_shell["Bash"], by_shell["PowerShell"])

    def test_the_secret_paths_are_the_same_in_every_rung_for_reading_and_editing(self):
        paths = None
        for rung, rules in self.rungs:
            read = set(RULE.match(r).group("pattern") for r in rules if r.startswith("Read("))
            edit = set(RULE.match(r).group("pattern") for r in rules if r.startswith("Edit("))
            with self.subTest(rung=rung):
                self.assertTrue(read)
                self.assertEqual(read, edit)
                if paths is not None:
                    self.assertEqual(read, paths)
                paths = read

    def test_the_default_template_is_the_none_rung(self):
        rules = load("claude-settings.json")
        self.assertIn("Bash(git *)", rules)
        self.assertIn("PowerShell(git *)", rules)


class TestTheLadder(unittest.TestCase):
    def setUp(self):
        self.rungs = [(rung, load(name)) for rung, name in RUNGS]

    def test_the_floor_holds_at_every_rung_on_both_shells(self):
        for rung, rules in self.rungs:
            for shell in SHELLS:
                for command in FLOOR:
                    with self.subTest(rung=rung, shell=shell, command=command):
                        self.assertTrue(blocks(rules, command, shell))

    def test_each_rung_permits_what_it_says_and_everything_below_it(self):
        allowed = []
        for rung, rules in self.rungs:
            allowed += MAY[rung]
            for command in allowed:
                with self.subTest(rung=rung, command=command):
                    self.assertFalse(blocks(rules, command))

    def test_each_rung_refuses_what_the_rung_above_it_adds(self):
        for rung, rules in self.rungs:
            for command in MUST_REFUSE[rung]:
                with self.subTest(rung=rung, command=command):
                    self.assertTrue(blocks(rules, command))

    def test_a_lower_rung_refuses_everything_a_higher_one_refuses(self):
        """A ladder rather than toggles: each rung contains the one above it,
        so a command refused higher up is refused lower down."""
        corpus = set(FLOOR)
        for rung in MAY:
            corpus.update(MAY[rung])
            corpus.update(MUST_REFUSE[rung])
        for (low, low_rules), (high, high_rules) in zip(self.rungs, self.rungs[1:]):
            for command in sorted(corpus):
                if blocks(high_rules, command):
                    with self.subTest(lower=low, higher=high, command=command):
                        self.assertTrue(blocks(low_rules, command))


class TestWhatTheFloorCannotSee(unittest.TestCase):
    """The limits the git ladder's reference states, held true here. A pattern
    matches a command's text, so none of these is refused at `remote`. If a
    pattern ever closes one, the reference's statement of the limit has to
    change with it - which is why each is asserted rather than assumed."""

    def setUp(self):
        self.rules = load("claude-settings-remote.json")

    def test_a_global_option_ahead_of_the_verb_escapes(self):
        self.assertFalse(blocks(self.rules, "git -C . push --force origin feat"))

    def test_a_commit_that_stages_for_itself_is_not_seen(self):
        self.assertFalse(blocks(self.rules, 'git commit -a -m "x"'))

    def test_a_directory_added_by_name_is_not_looked_inside(self):
        self.assertFalse(blocks(self.rules, "git add config/"))

    def test_a_bare_push_to_a_remote_not_named_origin_is_not_seen(self):
        self.assertFalse(blocks(self.rules, "git push upstream"))


# The lab root's template. It is not a rung: `rules lab <lab root>` adds it to
# the project's `.claude/settings.local.json`, beside whatever rung the tracked
# file holds, with `<lab-root>` filled in. Its secret denies are the rungs',
# moved from the directory a session starts in to the lab root's absolute path,
# because the rungs' relative patterns stop at the repository.
LAB = "claude-settings-lab.json"
LAB_ROOT = "//<lab-root>/"

LAB_PUSHES = (
    "git push origin lab/prod",
    "git push -u origin lab/prod",
    "git push origin lab/prod --tags",
    "git push origin HEAD:lab/prod",
    "git push origin HEAD:refs/heads/lab/prod",
    "git push origin refs/heads/lab/prod",
)
NOT_LAB_PUSHES = (
    "git push origin feat",
    "git push origin feature/lab-notes",
    "git push origin collab/prod",
    "git push origin feature/lab/prod",
)


class TestTheLabTemplate(unittest.TestCase):
    def setUp(self):
        self.rules = load(LAB)

    def test_it_is_a_deny_list_of_tools_whose_path_rules_match_and_no_duplicate(self):
        self.assertTrue(self.rules)
        self.assertEqual(len(self.rules), len(set(self.rules)))
        for rule in self.rules:
            with self.subTest(rule=rule):
                m = RULE.match(rule)
                self.assertIsNotNone(m)
                self.assertIn(m.group("tool"), TOOLS)

    def test_its_secret_paths_are_every_rungs_path_for_path_at_the_lab_root(self):
        """The rungs write `./**/<name>`; the lab template writes the same
        names under `//<lab-root>/**/`, for reading and for editing, and no
        other path."""
        rung = set(RULE.match(r).group("pattern") for r in load("claude-settings.json")
                   if r.startswith("Read("))
        expected = set(LAB_ROOT + p[len("./"):] for p in rung)
        for tool in ("Read", "Edit"):
            with self.subTest(tool=tool):
                paths = set(RULE.match(r).group("pattern") for r in self.rules
                            if r.startswith(tool + "("))
                self.assertTrue(all(p.startswith("./**/") for p in rung))
                self.assertEqual(paths, expected)

    def test_every_shell_rule_is_written_for_both_shells(self):
        by_shell = dict((s, set(RULE.match(r).group("pattern") for r in self.rules
                                if RULE.match(r).group("tool") == s)) for s in SHELLS)
        self.assertTrue(by_shell["Bash"])
        self.assertEqual(by_shell["Bash"], by_shell["PowerShell"])

    def test_a_lab_branch_pushed_by_name_is_refused_on_both_shells(self):
        for shell in SHELLS:
            for command in LAB_PUSHES:
                with self.subTest(shell=shell, command=command):
                    self.assertTrue(blocks(self.rules, command, shell))

    def test_a_branch_that_only_contains_lab_is_not_refused(self):
        for shell in SHELLS:
            for command in NOT_LAB_PUSHES:
                with self.subTest(shell=shell, command=command):
                    self.assertFalse(blocks(self.rules, command, shell))

    def test_a_push_whose_target_is_implied_is_not_seen(self):
        """The limit the lab reference states: from a lab's worktree, a push
        naming no `lab/` branch passes the pattern, which matches text."""
        self.assertFalse(blocks(self.rules, "git push origin HEAD"))

    def test_it_carries_no_absolute_path(self):
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
        import doctor
        with open(os.path.join(TEMPLATES, LAB), encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(doctor.scan_text(text), [])
        self.assertIn("<lab-root>", text)


if __name__ == "__main__":
    unittest.main()
