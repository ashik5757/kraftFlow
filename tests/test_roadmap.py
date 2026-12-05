"""Tests for the public plan, `ROADMAP.md`, held equal to the project's own plan.

The roadmap shows the plan in its own words: *Next*, the work each accepted
issue stands for, each item linking its issue; *Later*, the milestones past
1.0.0. **An issue is accepted when an open task's line links it, by its full
URL**, so the two files can be compared, and three disagreements are red:

- **an item whose issue no open task links** - work shown as waiting that the
  plan has closed, cancelled or never taken. An item linking no issue of this
  repository at all is the same red: its issue is linked by nobody;
- **an open task whose linked issue has no item** - accepted work nobody
  outside the plan can see;
- **a *Later* heading that names no milestone** in the milestone table of the
  plan's overview.

The comparison reads the project's own plan set, which this repository does not
carry, so those tests skip by name on a clone, where the roadmap is read for
its shape alone. The reader is tested on inline fixtures, which run anywhere.
"""

import io
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import tracker  # noqa: E402

ROADMAP = os.path.join(ROOT, "ROADMAP.md")
MANIFEST = os.path.join(ROOT, ".claude-plugin", "plugin.json")

# The condition is the directory, not a file inside it: a `docs/` that exists
# with its tracker missing is a defect, and it errors rather than skips.
PLAN_SET = os.path.join(ROOT, "docs")
NO_PLAN_SET = ("this repository's own plan set is not in this checkout - docs/ "
               "is withheld from the published repository")

REPO = "https://github.com/owner/repo"     # the fixtures' repository


def read(path):
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


def repository():
    """This repository's address, as the plugin manifest states it."""
    return json.loads(read(MANIFEST))["repository"]


def issue_links(repository):
    """A pattern finding a link to one of `repository`'s issues by its full URL,
    the issue's number captured. `#12` written as text links nowhere in a file,
    and a relative link resolves against wherever the file is rendered, so
    neither is a link here."""
    return re.compile(re.escape(repository.rstrip("/")) + r"/issues/(\d+)(?!\d)", re.I)


def section(text, heading):
    """The body under `## <heading>`, up to the next `## ` heading; None where
    there is no such heading."""
    m = re.search(r"^## %s[ \t]*$" % re.escape(heading), text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    end = re.search(r"^## ", rest, re.M)
    return rest[:end.start()] if end else rest


def next_items(roadmap):
    """Each item under *Next*, its lines joined: a line opening `- ` or `* `
    starts one, an indented line continues it, and anything else ends it."""
    items, current = [], None
    for line in (section(roadmap, "Next") or "").split("\n"):
        if re.match(r"[-*] ", line):
            current = len(items)
            items.append(line[2:].strip())
        elif current is not None and line[:1] in (" ", "\t") and line.strip():
            items[current] += " " + line.strip()
        else:
            current = None
    return items


def later_headings(roadmap):
    """The text of each `###` heading under *Later*."""
    return [m.group(1).strip() for m in
            re.finditer(r"^###[ \t]+(.+?)[ \t#]*$", section(roadmap, "Later") or "", re.M)]


def milestones(overview):
    """Each milestone's name in the first column of the overview's milestone
    table, under its `## 2. Milestones` heading - the header row and the
    separator left out, emphasis and strike-through marks dropped."""
    m = re.search(r"^##[ \t]+2\.[ \t]+Milestones\b.*$", overview, re.M)
    if not m:
        return []
    rest = overview[m.end():]
    end = re.search(r"^## ", rest, re.M)
    rows = [line.strip() for line in (rest[:end.start()] if end else rest).split("\n")
            if line.strip().startswith("|")]
    names = []
    for row in rows[1:]:                                   # the header row left out
        cell = re.sub(r"[*~`]", "", row.strip("|").split("|")[0]).strip()
        if cell and not set(cell) <= set("-: "):           # the separator left out
            names.append(cell)
    return names


def names_milestone(heading, milestone):
    """Whether `heading` names `milestone` as a whole word: `v1.2` names v1.2,
    and names neither v1 nor v1.20."""
    return re.search(r"(?<![\w.])" + re.escape(milestone) + r"(?!\w|\.\d)", heading) is not None


def accepted_issues(tracker_text, readme_text, links):
    """{issue number: [task ids]} for each issue an open task's line links -
    the task line, title and note block both, where an amendment may add one.
    Open is the tracker's own word: todo or active."""
    tasks, _ = tracker.parse_tasks(tracker_text, tracker.parse_declaration(readme_text))
    lines = tracker_text.split("\n")
    out = {}
    for task in tasks:
        if task.state in tracker.OPEN_STATES:
            for number in links.findall(lines[task.line_no - 1]):
                out.setdefault(int(number), []).append(task.id)
    return out


def disagreements(roadmap, tracker_text, readme_text, overview, repository):
    """Every way the roadmap and the plan disagree, as (kind, sentence) pairs -
    none where they agree. The kinds: `unlinked`, an item linking no issue of
    the repository; `not-accepted`, an item whose issue no open task links;
    `not-shown`, an open task's issue with no item; `no-milestone`, a *Later*
    heading naming no milestone."""
    links = issue_links(repository)
    accepted = accepted_issues(tracker_text, readme_text, links)
    out, shown = [], set()
    for item in next_items(roadmap):
        found = [int(n) for n in links.findall(item)]
        if not found:
            out.append(("unlinked", "a Next item links no issue of %s by its full URL: %s"
                        % (repository, item)))
        for number in found:
            shown.add(number)
            if number not in accepted:
                out.append(("not-accepted", "Next shows issue #%d, and no open task links it"
                            % number))
    for number in sorted(set(accepted) - shown):
        out.append(("not-shown", "open task %s links issue #%d, and Next has no item for it"
                    % (", ".join(accepted[number]), number)))
    known = milestones(overview)
    for heading in later_headings(roadmap):
        if not any(names_milestone(heading, m) for m in known):
            out.append(("no-milestone", "the Later heading '%s' names no milestone of the "
                        "overview's table: %s" % (heading, ", ".join(known) or "none found")))
    return out


def kinds(found):
    return sorted(kind for kind, _ in found)


# --------------------------------------------------------------------------
# fixtures

README = """# 00

```yaml
glyphs:
  theme: ascii
  states:
    todo:       "[ ]"
    active:     "[~]"
    unverified: "[?]"
    done:       "[x]"
    cancelled:  "[-]"
  questions:
    default:    "*"
  scopes: [v1, v2]
```
"""

OVERVIEW = """# 01

## 1. What we are building

Text.

## 2. Milestones

| Milestone | Scope | Acceptance |
|---|---|---|
| **v0.1.0** | a | b |
| **v1** | a | b |
| ~~**v1.1**~~ | a | b |
| **v1.2** | a | b |
| **v2** | a | b |

**Scope boundary:** none.

## 3. Scope adjustments

| Area | Was | Now |
|---|---|---|
| **v9** | a | b |
"""


def link(number, repository=REPO):
    return "[#%d](%s/issues/%d)" % (number, repository, number)


def a_tracker(*lines):
    return "# 10\n\n## Phase 1\n\n" + "\n".join(lines) + "\n"


def a_task(task_id, glyph, title):
    return ("- [%s] **%s** %s\n  - **Deps:** — · **Read:** [01](01-OVERVIEW.md) (x)"
            % (glyph, task_id, title))


def a_roadmap(items=(), headings=("v1.2", "v2")):
    out = ["# Roadmap", "", "Intro.", "", "## Next", ""]
    out += list(items) or ["Nothing yet."]
    out += ["", "## Later", ""]
    for heading in headings:
        out += ["### " + heading, "", "- **A thing.**", ""]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# the reader, on fixtures - runs anywhere

class TestTheReader(unittest.TestCase):
    def test_items_are_read_whole_with_their_issue(self):
        roadmap = a_roadmap(items=(
            "- **First** — one sentence. " + link(12),
            "- **Second** — a sentence wrapped",
            "  onto a second line. " + link(13),
            "",
            "Prose after the list is no item.",
        ))
        items = next_items(roadmap)
        self.assertEqual(len(items), 2)
        self.assertIn("onto a second line", items[1])
        links = issue_links(REPO)
        self.assertEqual([links.findall(i) for i in items], [["12"], ["13"]])

    def test_an_issue_as_text_relative_or_elsewhere_is_no_link(self):
        links = issue_links(REPO)
        for text in ("#12", "[#12](../../issues/12)", "[#12](/issues/12)",
                     link(12, "https://github.com/someone/else"),
                     REPO + "/pull/12", REPO + "/issues"):
            with self.subTest(text=text):
                self.assertEqual(links.findall(text), [])
        self.assertEqual(links.findall(link(12, REPO.upper().replace("HTTPS", "https"))), ["12"])
        self.assertEqual(links.findall(REPO + "/issues/120#issuecomment-1"), ["120"])

    def test_later_headings_and_the_overviews_milestones(self):
        self.assertEqual(later_headings(a_roadmap(headings=("v1.2", "v2 — later"))),
                         ["v1.2", "v2 — later"])
        self.assertEqual(milestones(OVERVIEW), ["v0.1.0", "v1", "v1.1", "v1.2", "v2"])
        self.assertEqual(milestones("# 01\n\n## 1. What\n\n| **v1** | a |\n"), [])

    def test_a_heading_names_a_milestone_as_a_whole_word(self):
        for heading, milestone in (("v1.2", "v1.2"), ("v2 — later", "v2"), ("The v1 line", "v1")):
            with self.subTest(heading=heading, milestone=milestone):
                self.assertTrue(names_milestone(heading, milestone))
        for heading, milestone in (("v1.2", "v1"), ("v20", "v2"), ("v1.20", "v1.2"),
                                   ("xv2", "v2"), ("Version 2", "v2")):
            with self.subTest(heading=heading, milestone=milestone):
                self.assertFalse(names_milestone(heading, milestone))

    def test_only_an_open_tasks_line_accepts_an_issue(self):
        text = a_tracker(
            a_task("1.1", " ", "todo work (%s)." % link(12)),
            a_task("1.2", "~", "active work (%s)." % link(15)),
            a_task("1.3", "x", "done work (%s). _(shipped; 3 tests.)_" % link(13)),
            a_task("1.4", "-", "cancelled work (%s)." % link(14)),
            a_task("1.5", "?", "unverified work (%s). _(shipped; 1 test.)_" % link(16)),
            a_task("1.6", " ", "amended work. _(**Amended A-%d:** + stands for %s.)_"
                   % (1, link(17))),
            "- [ ] a definition-of-done line, not a task (%s)." % link(18),
        )
        self.assertEqual(accepted_issues(text, README, issue_links(REPO)),
                         {12: ["1.1"], 15: ["1.2"], 17: ["1.6"]})


class TestTheThreeReds(unittest.TestCase):
    def check(self, roadmap, tracker_text, overview=OVERVIEW):
        return disagreements(roadmap, tracker_text, README, overview, REPO)

    def test_files_that_agree_are_quiet(self):
        roadmap = a_roadmap(items=("- **The work** — a sentence. " + link(12),))
        self.assertEqual(self.check(roadmap, a_tracker(a_task("1.1", " ", "w (%s)." % link(12)))), [])
        self.assertEqual(self.check(a_roadmap(), a_tracker(a_task("1.1", " ", "w."))), [])

    def test_an_item_no_open_task_links_is_red(self):
        roadmap = a_roadmap(items=("- **The work** — a sentence. " + link(12),))
        for tracker_text in (a_tracker(a_task("1.1", " ", "w.")),
                             a_tracker(a_task("1.1", "x", "w (%s). _(shipped; 1 test.)_" % link(12))),
                             a_tracker(a_task("1.1", "-", "w (%s)." % link(12)))):
            with self.subTest(tracker=tracker_text):
                self.assertEqual(kinds(self.check(roadmap, tracker_text)), ["not-accepted"])

    def test_an_item_linking_no_issue_of_this_repository_is_red(self):
        tracker_text = a_tracker(a_task("1.1", " ", "w."))
        for item in ("- **The work** — a sentence. #12",
                     "- **The work** — " + link(12, "https://github.com/someone/else")):
            with self.subTest(item=item):
                self.assertEqual(kinds(self.check(a_roadmap(items=(item,)), tracker_text)),
                                 ["unlinked"])

    def test_an_open_tasks_issue_with_no_item_is_red(self):
        found = self.check(a_roadmap(), a_tracker(a_task("4.2", "~", "w (%s)." % link(21))))
        self.assertEqual(kinds(found), ["not-shown"])
        self.assertIn("4.2", found[0][1])
        self.assertIn("#21", found[0][1])

    def test_a_later_heading_naming_no_milestone_is_red(self):
        tracker_text = a_tracker(a_task("1.1", " ", "w."))
        for headings in (("v1.2", "v3"), ("v1.2", "Someday"), ("v9",)):
            with self.subTest(headings=headings):
                self.assertEqual(kinds(self.check(a_roadmap(headings=headings), tracker_text)),
                                 ["no-milestone"])

    def test_an_overview_with_no_milestone_table_turns_every_heading_red(self):
        found = self.check(a_roadmap(), a_tracker(a_task("1.1", " ", "w.")),
                           overview="# 01\n\nNo milestones.\n")
        self.assertEqual(kinds(found), ["no-milestone", "no-milestone"])


# --------------------------------------------------------------------------
# the roadmap itself - its shape on any checkout, its agreement where the plan is

class TestTheRoadmapsShape(unittest.TestCase):
    def setUp(self):
        self.text = read(ROADMAP)

    def test_it_has_next_and_later_and_later_has_a_heading(self):
        self.assertIsNotNone(section(self.text, "Next"))
        self.assertIsNotNone(section(self.text, "Later"))
        self.assertTrue(later_headings(self.text))

    def test_each_next_item_links_an_issue_of_this_repository(self):
        links = issue_links(repository())
        for item in next_items(self.text):
            with self.subTest(item=item):
                self.assertTrue(links.findall(item))


class TestTheRoadmapAgreesWithThePlan(unittest.TestCase):
    def setUp(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        self.found = disagreements(
            read(ROADMAP), read(os.path.join(PLAN_SET, "10-PROGRESS-TRACKER.md")),
            read(os.path.join(PLAN_SET, "00-README.md")),
            read(os.path.join(PLAN_SET, "01-OVERVIEW.md")), repository())

    def red(self, *wanted):
        return [sentence for kind, sentence in self.found if kind in wanted]

    def test_every_item_is_an_open_tasks_issue(self):
        self.assertEqual(self.red("unlinked", "not-accepted"), [])

    def test_every_open_tasks_issue_is_an_item(self):
        self.assertEqual(self.red("not-shown"), [])

    def test_every_later_heading_names_a_milestone(self):
        self.assertEqual(self.red("no-milestone"), [])

    def test_the_overview_names_milestones_to_compare_against(self):
        overview = read(os.path.join(PLAN_SET, "01-OVERVIEW.md"))
        self.assertTrue(milestones(overview))


if __name__ == "__main__":
    unittest.main()
