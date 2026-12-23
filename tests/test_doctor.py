"""Tests for scripts/doctor.py."""

import io
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import doctor  # noqa: E402

SCRIPT = os.path.join(ROOT, "scripts", "doctor.py")

# This repository's own plan set. It is withheld from the published
# repository, so a clone has no `docs/` at all, and a test about *this* plan set
# skips there by name rather than passing on nothing. The condition is the
# directory, not a file inside it: a `docs/` that exists with its tracker missing
# is a defect, and it errors rather than skips.
PLAN_SET = os.path.join(ROOT, "docs")
NO_PLAN_SET = ("this repository's own plan set is not in this checkout - docs/ "
               "is withheld from the published repository")


def files(**kw):
    return dict((k.replace("__", "-").replace("_", "-") + ".md", v)
                for k, v in kw.items())


def checks(findings, name=None, severity=None):
    return sorted(f.check for f in findings
                  if (name is None or f.check == name)
                  and (severity is None or f.severity == severity))


class TestAnchors(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def test_a_resolving_anchor_is_silent(self):
        fs = {"00.md": "see [x](01.md#here)", "01.md": "## Here {#here}"}
        self.assertEqual(doctor.check_anchors(fs, self.dir), [])

    def test_a_heading_slug_counts_as_an_anchor(self):
        fs = {"00.md": "see [x](01.md#the-ladder)", "01.md": "## The ladder"}
        self.assertEqual(doctor.check_anchors(fs, self.dir), [])

    def test_a_dead_fragment_is_an_error(self):
        fs = {"00.md": "see [x](01.md#gone)", "01.md": "## Here {#here}"}
        self.assertEqual(checks(doctor.check_anchors(fs, self.dir)), ["anchor"])

    def test_a_missing_target_file_is_an_error(self):
        fs = {"00.md": "see [x](99.md#here)"}
        self.assertEqual(checks(doctor.check_anchors(fs, self.dir)), ["anchor"])

    def test_a_link_inside_code_is_an_example_not_a_reference(self):
        fs = {"00.md": "`[x](99.md#nope)`\n\n```\n[y](98.md#nope)\n```\n"}
        self.assertEqual(doctor.check_anchors(fs, self.dir), [])


class TestGithubSlugs(unittest.TestCase):
    """A file that ships is read on GitHub, so an anchor into one is the slug
    GitHub renders for a heading - modelled on the heading as a reader sees it."""

    def test_the_slugs_a_readers_click_lands_on(self):
        for heading, anchor in (
                ("6. CI/CD", "6-cicd"),
                ("00 — README", "00--readme"),
                ("`PROJECT_PHASE = development`", "project_phase--development"),
                ("Where a value ends — SENTENCE-END {#sentence-end}",
                 "where-a-value-ends--sentence-end-sentence-end")):
            with self.subTest(heading=heading):
                self.assertEqual(doctor.github_slug(heading), anchor)

    def test_emphasis_and_link_syntax_are_dropped_and_their_text_kept(self):
        self.assertEqual(doctor.github_slug("The **bold**, _em_ and [a link](x.md#y)"),
                         "the-bold-em-and-a-link")
        self.assertEqual(doctor.github_slug("`a_b` and snake_case"), "a_b-and-snake_case")

    def test_a_letter_outside_ascii_is_a_letter(self):
        self.assertEqual(doctor.github_slug("Café über alles"), "café-über-alles")

    def test_a_repeated_slug_is_numbered_in_document_order(self):
        text = "# Notes\n\n## Notes\n\n### Notes ###\n\n## Notes-1\n"
        self.assertEqual(sorted(doctor.github_anchors(text)),
                         ["notes", "notes-1", "notes-1-1", "notes-2"])

    def test_a_heading_inside_a_fence_is_not_a_heading(self):
        text = "```markdown\n## Notes\n```\n\n~~~\n# Notes\n~~~\n\n## Notes\n"
        self.assertEqual(doctor.github_anchors(text), {"notes"})
        # One line of three backticks each side is a code span, not a fence.
        self.assertEqual(doctor.github_anchors("```x```\n\n## After\n"), {"after"})

    def test_an_explicit_id_is_text_on_github(self):
        anchors = doctor.github_anchors("## Here {#here}\n")
        self.assertEqual(anchors, {"here-here"})
        self.assertIn("here", doctor.anchors_of("## Here {#here}\n"))


class TestLinksLeavingThePlanSet(unittest.TestCase):
    """A link out of the plan set lands in a file that ships, and resolves as a
    reader's click on GitHub does. A link that stays inside resolves as it
    always has - explicit `{#id}` and the set's own slug."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.docs = os.path.join(self.root, "docs")
        os.makedirs(self.docs)
        os.makedirs(os.path.join(self.root, "references"))
        with io.open(os.path.join(self.root, "references", "ops.md"), "w",
                     encoding="utf-8") as fh:
            fh.write("# Ops\n\n## 6. CI/CD\n\n## Where it ends {#end}\n")

    def found(self, link):
        fs = {"10.md": "read %s\n" % link, "01.md": "## Here {#here}\n"}
        return [f.message for f in doctor.check_anchors(fs, self.docs)]

    def test_a_fragment_leaving_the_plan_set_is_githubs_slug(self):
        self.assertEqual(self.found("[ops](../references/ops.md#6-cicd)"), [])
        found = self.found("[ops](../references/ops.md#gone)")
        self.assertEqual(len(found), 1)
        self.assertIn("GitHub renders no such anchor", found[0])

    def test_an_explicit_id_does_not_count_where_the_link_leaves(self):
        self.assertEqual(len(self.found("[ops](../references/ops.md#end)")), 1)
        self.assertEqual(self.found("[ops](../references/ops.md#where-it-ends-end)"), [])
        self.assertEqual(self.found("[here](01.md#here)"), [])        # inside, as before

    def test_a_leaving_link_with_no_fragment_needs_only_its_file(self):
        self.assertEqual(self.found("[ops](../references/ops.md)"), [])
        self.assertEqual(len(self.found("[ops](../references/gone.md#x)")), 1)
        self.assertEqual(len(self.found("[ops](../references/ops.md#x)")), 1)


class TestReferenceLinks(unittest.TestCase):
    """The references ship and no plan set holds them, so until this check no
    gate read a link written inside one."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def write(self, name, body):
        path = os.path.join(self.root, "references", name)
        if not os.path.isdir(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def found(self):
        return [(f.severity, f.check, f.where, f.message.split()[0])
                for f in doctor.check_reference_links(self.root)]

    def test_a_link_that_resolves_is_silent(self):
        self.write("a.md", "## Where it ends {#end}\n\nSee [the end](#where-it-ends-end), "
                           "[b](b.md), [b's part](b.md#6-cicd) and [c](https://example.com).\n")
        self.write("b.md", "## 6. CI/CD\n")
        self.assertEqual(self.found(), [])

    def test_a_missing_target_is_an_error(self):
        self.write("a.md", "See [gone](gone.md).\n")
        self.assertEqual(self.found(), [("error", "anchor", "references/a.md", "gone.md")])

    def test_a_fragment_github_does_not_render_is_an_error(self):
        self.write("a.md", "## Where it ends {#end}\n\n[x](#end) · [y](b.md#nope)\n")
        self.write("b.md", "## 6. CI/CD\n")
        self.assertEqual(self.found(), [("error", "anchor", "references/a.md", "#end"),
                                        ("error", "anchor", "references/a.md", "b.md#nope")])

    def test_a_link_inside_code_is_an_example(self):
        self.write("a.md", "`[x](#nope)`\n\n```\n[y](gone.md)\n```\n")
        self.assertEqual(self.found(), [])

    def test_the_check_runs_by_default_where_references_exist(self):
        self.write("a.md", "[gone](gone.md)\n")
        os.makedirs(os.path.join(self.root, "docs"))
        with io.open(os.path.join(self.root, "docs", "10-PROGRESS-TRACKER.md"), "w",
                     encoding="utf-8") as fh:
            fh.write("# 10\n")
        _, findings = doctor.run(os.path.join(self.root, "docs"), self.root)
        self.assertEqual([(f.check, f.where) for f in findings if f.severity == "error"],
                         [("anchor", "references/a.md")])
        shutil.rmtree(os.path.join(self.root, "references"))
        _, findings = doctor.run(os.path.join(self.root, "docs"), self.root)
        self.assertEqual([f for f in findings if f.severity == "error"], [])


class TestForbiddenSources(unittest.TestCase):
    def test_a_link_into_scratch(self):
        fs = {"10.md": "read [notes](temp/gap-analysis.md)"}
        self.assertEqual(checks(doctor.check_temp_and_prior(fs)), ["forbidden-source"])

    def test_a_link_into_the_projects_own_past(self):
        fs = {"10.md": "read [old](docs/_prior/architecture.md)"}
        self.assertEqual(checks(doctor.check_temp_and_prior(fs)), ["forbidden-source"])

    def test_a_link_into_the_labs_records(self):
        """Local to one clone: it resolves where it was written and nowhere else."""
        for href in ("_lab/STATE.md", "docs/_lab/README.md#labs", "../_lab/STATE.md"):
            with self.subTest(href=href):
                fs = {"10.md": "the replica [as it stands](%s)" % href}
                self.assertEqual(checks(doctor.check_temp_and_prior(fs)), ["forbidden-source"])

    def test_a_name_that_only_contains_lab_is_not_the_labs_records(self):
        fs = {"10.md": "see [x](plans/PLAN-LABELS.md) and [y](collab/notes.md)"}
        self.assertEqual(doctor.check_temp_and_prior(fs), [])


class TestRegisters(unittest.TestCase):
    def test_a_cited_id_that_exists(self):
        fs = {"10.md": "| **D-1** | a decision | handled |\n\nSee D-1 for why."}
        self.assertEqual(doctor.check_registers(fs), [])

    def test_a_cited_id_that_does_not_exist(self):
        fs = {"10.md": "See D-9 for why."}
        self.assertEqual(checks(doctor.check_registers(fs)), ["register-dangling"])

    def test_an_id_defined_in_two_files(self):
        fs = {"10.md": "| **A-1** | x | y |", "12.md": "### A-1 — a change {#a-1}\n"}
        self.assertIn("register-duplicate", checks(doctor.check_registers(fs)))

    def test_an_id_inside_code_is_an_example(self):
        fs = {"10.md": "the form is `DEF-7` and ```\nDEF-8\n```"}
        self.assertEqual(doctor.check_registers(fs), [])

    def test_amendment_records_of_their_own_file_are_defined_at_level_two(self):
        """A separate `12-AMENDMENTS` keeps its records at `## A-<n> —`, the
        level its template writes, where the folded layout keeps them a level
        deeper. Both define the id."""
        fs = {"10.md": "Applied A-1, then A-2; A-3 is folded.\n\n### A-3 — folded {#a-3}\n",
              "12.md": "# 12\n\n## A-1 — a change {#a-1} · 2026-01-01\n\n"
                       "## **A-2** — another {#a-2} · 2026-01-02\n"}
        self.assertEqual(doctor.check_registers(fs), [])

    def test_a_folded_record_and_its_own_file_record_are_one_id_twice(self):
        fs = {"10.md": "### A-1 — a change {#a-1}\n", "12.md": "## A-1 — a change {#a-1}\n"}
        self.assertEqual(checks(doctor.check_registers(fs)), ["register-duplicate"])

    def test_only_an_amendment_is_defined_at_level_two(self):
        """No template puts a decision, a question or a deferral at `##`, so
        one written there is a record a level too high, and stays undefined."""
        for rid in ("D-1", "Q-1", "DEF-1"):
            with self.subTest(rid=rid):
                fs = {"10.md": "See %s.\n" % rid, "08.md": "## %s — too high\n" % rid}
                found = doctor.check_registers(fs)
                self.assertEqual(set(checks(found)), {"register-dangling"})
                self.assertIn("10.md", [f.where for f in found])

    def test_a_twelve_in_the_templates_exact_shape_defines_what_it_holds(self):
        """The shipped template, copied as it stands into a plan set whose
        tracker cites its records. Read only at `###` and `####`, every
        amendment it held was reported as cited and never defined."""
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        docs = os.path.join(root, "docs")
        os.makedirs(docs)
        shutil.copy(os.path.join(ROOT, "templates", "docs", "12-AMENDMENTS.md"), docs)
        with io.open(os.path.join(docs, "10-PROGRESS-TRACKER.md"), "w", encoding="utf-8") as fh:
            fh.write("# 10\n\n- [x] **1.1** done. _(Amended [A-1](12-AMENDMENTS.md#a-1), "
                     "then [A-2](12-AMENDMENTS.md#a-2).)_\n")
        _, found = doctor.run(docs, root)
        self.assertEqual([str(f) for f in found if f.check.startswith("register")], [])
        self.assertEqual([str(f) for f in found if f.check == "anchor"], [])


# A made-up decision register: one decision retired whole, one retired in
# part, one untouched, and one whose struck clause was revised rather than
# retired. The tests below add the decisions that cite them.
DECISIONS = """## Decision register {#decision-register}

| # | Decision | How it is handled |
|---|---|---|
| **D-1** | ~~Cache every lookup for an hour.~~ | ~~A TTL in the config.~~ **Retired 2026-03-01 (A-1):** the cache served links after they were deleted. |
| **D-2** | **A code is five characters ~~drawn from base36~~.** **Clause retired by [A-2](#a-2):** base62 since. | The length survives unchanged. |
| **D-3** | **Every write goes through one function.** | Nothing about it has moved. |
| **D-4** | **Links live in one file, ~~hand-sorted~~.** **Clause revised 2026-03-02, before anything rested on it: sorted by the build:** a script orders it. | One file still. |
%s
"""


def decisions(*rows):
    return {"10-PROGRESS-TRACKER.md": DECISIONS % "\n".join(rows)}


class TestStaleRationale(unittest.TestCase):
    """Only the retired-decision half of staleness is mechanical, and even that
    half warns: whether a citation is a reason or a mention is a judgment."""

    def found(self, fs):
        return [f for f in doctor.check_stale_rationale(fs)]

    def test_a_decision_resting_on_a_fully_retired_one_is_warned(self):
        """The v1 bar's case: a seeded decision whose rationale rests on a
        decision retired in full."""
        fs = decisions("| **D-5** | **Lookups stay fast.** | Because of D-1. |")
        found = self.found(fs)
        self.assertEqual([(f.severity, f.check, f.where) for f in found],
                         [("warn", "stale-rationale", "D-5")])
        self.assertIn("cites D-1", found[0].message)
        # Both struck cells are named, and the label they share once.
        self.assertIn('"Cache every lookup for an hour." / "A TTL in the config." '
                      "(Retired 2026-03-01 (A-1))", found[0].message)
        self.assertEqual(found[0].message.count("Retired 2026-03-01"), 1)

    def test_a_partly_retired_citation_names_the_clause(self):
        fs = decisions("| **D-5** | **Codes are short.** | "
                       "As [D-2](#decision-register) says. |")
        found = self.found(fs)
        self.assertEqual(len(found), 1)
        self.assertIn('"drawn from base36"', found[0].message)
        self.assertIn("Clause retired by A-2", found[0].message)    # link reduced
        self.assertNotIn("five characters", found[0].message)     # the half that survives

    def test_a_mention_of_a_retirement_is_not_a_mark_on_the_decision_named(self):
        """A sentence saying a decision retired something is that sentence's,
        and marks nothing on the decision it names."""
        fs = decisions(
            "| **D-5** | **One list.** | It rebuilds nothing of the set D-3 retired. |",
            "| **D-6** | **Writes are logged.** | Because of D-3. |")
        self.assertEqual(self.found(fs), [])

    def test_a_citation_of_an_unretired_decision_is_silent(self):
        fs = decisions("| **D-5** | **Writes are logged.** | Because of D-3. |")
        self.assertEqual(self.found(fs), [])

    def test_a_struck_clause_that_was_revised_is_not_a_retirement(self):
        fs = decisions("| **D-5** | **The build sorts.** | Because of D-4. |")
        self.assertEqual(self.found(fs), [])

    def test_a_retired_decision_citing_itself_is_silent(self):
        fs = decisions()
        fs["10-PROGRESS-TRACKER.md"] = fs["10-PROGRESS-TRACKER.md"].replace(
            "the cache served", "D-1 cached; the cache served")
        self.assertIn("D-1 cached", fs["10-PROGRESS-TRACKER.md"])
        self.assertEqual(self.found(fs), [])

    def test_an_id_or_a_mark_inside_code_is_an_example(self):
        fs = decisions(
            "| **D-5** | **Quote `D-1` freely.** | The form is `~~x~~ **Retired:**`. |",
            "| **D-6** | **Writes are logged.** | Because of D-5. |")
        self.assertEqual(self.found(fs), [])

    def test_a_label_before_the_struck_text_still_retires_it(self):
        fs = decisions(
            "| **D-5** | **Retired 2026-04-01 (A-3):** replaced. ~~Links expire.~~ | - |",
            "| **D-6** | **Old links are kept.** | Unlike D-5. |")
        found = self.found(fs)
        self.assertEqual([f.where for f in found], ["D-6"])
        self.assertIn('"Links expire."', found[0].message)

    def test_a_graduated_section_is_read_both_ways(self):
        """A citation in a decision's own section counts, its rejected
        alternatives included; a mark made in a section counts; and a section
        stops at the next one, so a neighbour's citation is not its own."""
        fs = decisions(
            "| **D-5** | **Codes are checked.** | Section below. |",
            "| **D-6** | **Codes expire.** | Section below. |",
            "| **D-7** | **Expiry is daily.** | Because of D-6. |")
        fs["10-PROGRESS-TRACKER.md"] += """
### D-5 — codes are checked {#d-5}

**The decision.** A scan before every write.

#### Rejected alternatives

**A hash of the URL** — raised by the team, 2026-03-03.
**Loses on Correctness:** it leans on D-2 for its length.

### D-6 — codes expire {#d-6}

**The decision.** ~~A code expires after a year.~~ **Retired 2026-05-01 (A-4):**
nobody wanted it. It used D-1 as well.

## Open questions {#open-questions}

A question leaning on D-2 is not part of any decision.
"""
        found = self.found(fs)
        self.assertEqual([(f.where, f.message.split(",")[0]) for f in found],
                         [("D-5", "cites D-2"), ("D-6", "cites D-1"),
                          ("D-7", "cites D-6")])
        self.assertIn("A code expires after a year.", found[2].message)

    def test_a_register_in_its_own_traceability_file_is_read(self):
        text = DECISIONS.replace("## Decision register {#decision-register}",
                                 "## 3. Decision register {#decisions}")
        fs = {"08-TRACEABILITY.md":
              text % "| **D-5** | **Lookups stay fast.** | Because of D-1. |",
              "10-PROGRESS-TRACKER.md": "# 10\n"}
        self.assertEqual([f.where for f in self.found(fs)], ["D-5"])

    def test_the_check_runs_by_default(self):
        """Present in the list and in the run: a check that exists and is never
        called reports clean forever."""
        self.assertIn("stale-rationale", doctor.CHECKS)
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "docs"))
        with io.open(os.path.join(root, "docs", "10-PROGRESS-TRACKER.md"), "w",
                     encoding="utf-8") as fh:
            fh.write(decisions("| **D-5** | **Fast.** | Because of D-1. |")
                     ["10-PROGRESS-TRACKER.md"])
        _, findings = doctor.run(os.path.join(root, "docs"), root)
        self.assertEqual([f.where for f in findings if f.check == "stale-rationale"],
                         ["D-5"])


REGISTER = """# 13

## Open

### DEF-1 — a silent one {#def-1} · opened 2026-01-01 by task 1.1

**Class.** `silent-wrong` · **Reversibility.** cheap-later

**Carrier.** task **9.9** · **Status.** scheduled

### DEF-2 — an absent one {#def-2} · opened 2026-01-01 by task 1.2

**Class.** `absent` · **Reversibility.** cheap-later

**Carrier.** unscheduled · **Status.** open

## Closed

### DEF-3 — a closed one {#def-3} · opened 2026-01-01 by task 1.3

**Class.** `security` · **Reversibility.** cheap-later

**Carrier.** task **1.9** · **Status.** closed
"""


def tag(n):
    """A deferral tag, built when a test runs. `tests/` is source `doctor`
    scans for tags, so a fixture spelling one out would be reported against
    the real register every run - three warnings for as long as it stood.
    Built from parts, as `doctor.py` builds its own patterns, no tag stands in
    this file."""
    return "DEF-%d:" % n


class TestDeferralTags(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.fs = {"13-DEFERRALS.md": REGISTER}

    def write(self, name, body):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(body)

    def test_an_untagged_entry_with_a_carrier_is_a_warning(self):
        found = doctor.check_deferral_tags(self.fs, self.dir)
        hit = [f for f in found if f.check == "deferral-untagged"]
        self.assertEqual(len(hit), 1)
        self.assertEqual(hit[0].severity, "warn")
        self.assertIn("9.9", hit[0].message)

    def test_an_untagged_entry_with_no_carrier_is_an_error(self):
        fs = {"13-DEFERRALS.md": REGISTER.replace(
            "**Carrier.** task **9.9**", "**Carrier.** unscheduled")}
        hit = [f for f in doctor.check_deferral_tags(fs, self.dir)
               if f.check == "deferral-untagged"]
        self.assertEqual(hit[0].severity, "error")

    def test_a_tagged_entry_is_silent(self):
        self.write("a.py", 'def t():\n    skip("%s not covered yet")\n' % tag(1))
        self.assertEqual(
            [f for f in doctor.check_deferral_tags(self.fs, self.dir)
             if f.check == "deferral-untagged"], [])

    def test_a_tag_whose_entry_is_closed(self):
        self.write("a.py", 'skip("%s x")\nskip("%s x")\n' % (tag(1), tag(3)))
        hit = [f for f in doctor.check_deferral_tags(self.fs, self.dir)
               if f.check == "deferral-stale-tag"]
        self.assertEqual(len(hit), 1)
        self.assertEqual(hit[0].severity, "warn")

    def test_a_tag_whose_entry_does_not_exist(self):
        self.write("a.py", 'skip("%s x")\nskip("%s x")\n' % (tag(1), tag(99)))
        hit = [f for f in doctor.check_deferral_tags(self.fs, self.dir)
               if f.check == "deferral-orphan-tag"]
        self.assertEqual(len(hit), 1)
        self.assertEqual(hit[0].severity, "warn")


LOCK = """# 01

### 4.1 Vocabulary lock {#vocabulary-lock}

| Term | Locked meaning | What it is **not** |
|---|---|---|
| **alpha** | a thing | **not** another thing |
| **beta** | a thing | **not** another thing |
| **gamma** | a thing | **not** another thing |
| **delta** | a thing | **not** another thing |
| **epsilon** | a thing | **not** another thing |

## 5. Something else

| **NFR-1** | not part of the lock |
"""


class TestVocabulary(unittest.TestCase):
    def test_a_five_noun_lock_passes(self):
        self.assertEqual(doctor.check_retired_vocabulary({"01.md": LOCK}), [])

    def test_the_lock_section_stops_at_the_next_heading(self):
        """The bug this test exists for: the NFR table below the lock was
        being counted as fifteen locked nouns."""
        found = doctor.check_retired_vocabulary({"01.md": LOCK})
        self.assertNotIn("NFR-1", " ".join(f.message for f in found))

    def test_too_many_nouns_is_an_error(self):
        rows = "\n".join("| **t%d** | x | **not** y |" % i for i in range(14))
        text = LOCK.replace("| **alpha** | a thing | **not** another thing |", rows)
        found = doctor.check_retired_vocabulary({"01.md": text})
        self.assertEqual(checks(found, severity="error"), ["vocabulary"])

    def test_a_term_with_no_what_it_is_not_clause(self):
        text = LOCK.replace("| **alpha** | a thing | **not** another thing |",
                            "| **alpha** | a thing | |")
        found = doctor.check_retired_vocabulary({"01.md": text})
        self.assertIn("alpha", " ".join(f.message for f in found))

    def test_no_lock_at_all_is_a_warning_not_a_crash(self):
        found = doctor.check_retired_vocabulary({"01.md": "# 01\n"})
        self.assertEqual(checks(found, severity="warn"), ["vocabulary"])


# A plan set's index with a file table that lists six numbers. Real tables list
# all sixteen; a short one lets a number with no row stand for "not in the set".
README = """# 00 — README

## How to read this plan {#the-set}

| # | File | The one question it answers | Here? |
|---|---|---|---|
| 00 | `README.md` | How do I read this plan? | ● this file |
| 01 | [`OVERVIEW.md`](01-OVERVIEW.md) | What are we building? | ● |
| 02 | `ARCHITECTURE.md` | What are the parts? | ○ on first need |
| 05 | `COMMANDS-AND-FLAGS.md` | What can the outside call? | ○ on first need |
| 10 | [`PROGRESS-TRACKER.md`](10-PROGRESS-TRACKER.md) | What is next? | ● |
| 15 | [`DEPLOYMENT.md`](15-DEPLOYMENT.md) | Where does this run? | ● |

## Who reads this plan {#roles}

%s
---

## Guiding principles {#principles}
"""

ROLE_DEFAULTS = (
    ("Owns", "`shrt` and the store."),
    ("Consumes", "The host's upload call, read from its own documentation."),
    ("Reads, in order", "[01 §4.1](01-OVERVIEW.md#vocabulary-lock) → "
                        "[10](10-PROGRESS-TRACKER.md) →\n`15` before any publish."),
    ("Never needs", "`05`'s client-side states, and the host's DNS guide."),
    ("Vocabulary", "Says *first* for the lock's **alpha**."),
    ("Cares about", "Whether a code can point at the wrong target."),
)


def role(name, **fields):
    """One role block. A field passed as None is left out; the rest replace
    the defaults, keyed by label with spaces and commas as underscores."""
    lines = ["### Role: `%s` {#role-%s}" % (name, name)]
    for label, value in ROLE_DEFAULTS:
        key = label.replace(", ", "_").replace(" ", "_").lower()
        value = fields.get(key, value)
        if value is not None:
            lines.append(("**%s.** %s" % (label, value)).rstrip())
    return "\n".join(lines) + "\n\n"


def plan(*roles, **extra):
    out = {"00-README.md": README % "".join(roles), "01-OVERVIEW.md": LOCK}
    out.update(extra)
    return out


class TestRoles(unittest.TestCase):
    def found(self, fs, name=None, severity=None):
        return [f for f in doctor.check_roles(fs)
                if (name is None or f.check == name)
                and (severity is None or f.severity == severity)]

    def test_a_valid_role_is_silent(self):
        self.assertEqual([str(f) for f in doctor.check_roles(plan(role("maintainer")))], [])

    def test_a_considered_nothing_is_a_value(self):
        fs = plan(role("maintainer", never_needs="Nothing — this reader needs every file.",
                       consumes="None — `shrt` calls no service."))
        self.assertEqual(self.found(fs), [])

    def test_a_missing_label_is_an_error(self):
        found = self.found(plan(role("maintainer", cares_about=None)))
        self.assertEqual(checks(found, severity="error"), ["role-fields"])
        self.assertIn("no `Cares about` field", found[0].message)
        self.assertEqual(found[0].where, "00-README.md#role-maintainer")

    def test_a_blank_label_is_an_error(self):
        found = self.found(plan(role("maintainer", never_needs="")))
        self.assertEqual(checks(found, severity="error"), ["role-fields"])
        self.assertIn("nothing after it", found[0].message)

    def test_a_bare_nothing_without_its_reason_is_an_error(self):
        found = self.found(plan(role("maintainer", never_needs="Nothing.")))
        self.assertEqual(checks(found, severity="error"), ["role-fields"])
        self.assertIn("without saying why", found[0].message)

    def test_a_field_runs_to_the_next_label_and_no_further(self):
        """The continuation line belongs to its field; the blockquote after the
        blank line belongs to no field, so its file is never read as named."""
        fs = plan(role("maintainer") + "> A note naming `07`, which has no row.\n\n")
        parsed = doctor.roles_in("00-README.md", fs["00-README.md"])
        self.assertTrue(parsed[0]["fields"]["Reads, in order"].endswith(
            "`15` before any publish."))
        self.assertEqual(self.found(fs), [])

    def test_a_file_both_read_and_never_needed_is_an_error(self):
        found = self.found(plan(role("maintainer", never_needs="[10](10-PROGRESS-TRACKER.md).")))
        self.assertEqual(checks(found, severity="error"), ["role-files"])
        self.assertIn("`10` is in both", found[0].message)

    def test_a_part_of_a_file_read_is_not_a_file_in_common(self):
        """The shipped presets read `06` and never need `06`'s scheduled jobs:
        that is the rest of the file being read, not a contradiction."""
        fs = plan(role("maintainer",
                       reads_in_order="`01`'s lock → `05` → `15`",
                       never_needs="`05`'s client-side states · `15` beyond the run path "
                                   "· [05 §4](05-COMMANDS-AND-FLAGS.md#errors)"))
        self.assertEqual(self.found(fs), [])

    def test_one_section_in_both_is_an_error(self):
        fs = plan(role("maintainer",
                       reads_in_order="[05 §4](05-COMMANDS-AND-FLAGS.md#errors) → `10`",
                       never_needs="[the errors](05-COMMANDS-AND-FLAGS.md#errors)"))
        found = self.found(fs)
        self.assertEqual(checks(found, severity="error"), ["role-files"])
        self.assertIn("`05#errors`", found[0].message)

    def test_a_file_with_no_row_is_an_error(self):
        found = self.found(plan(role("maintainer", cares_about="What `07` permits.")))
        self.assertEqual(checks(found, severity="error"), ["role-files"])
        self.assertIn("`07`", found[0].message)

    def test_a_file_waiting_for_its_trigger_still_has_its_row(self):
        fs = plan(role("maintainer", reads_in_order="`02` → 05 §3 → `10`"))
        self.assertEqual(self.found(fs), [])

    def test_a_spelled_name_with_a_stale_title_is_an_error(self):
        fs = plan(role("maintainer", consumes="The surface in `05-PUBLIC-SURFACE.md`."))
        found = self.found(fs)
        self.assertEqual(checks(found, severity="error"), ["role-files"])
        self.assertIn("05-COMMANDS-AND-FLAGS.md", found[0].message)

    def test_a_link_within_the_index_names_the_index(self):
        fs = plan(role("maintainer", consumes="The ladder, [above](#the-set)."))
        self.assertEqual(self.found(fs), [])

    def test_no_file_table_is_reported_rather_than_passed(self):
        fs = {"00-README.md": "# 00\n\n## Who reads this plan\n\n" + role("maintainer"),
              "01-OVERVIEW.md": LOCK}
        self.assertEqual(checks(self.found(fs)), ["role-files"])
        self.assertEqual(checks(self.found(fs), severity="warn"), ["role-files"])

    def test_a_cited_term_the_lock_does_not_hold_is_an_error(self):
        found = self.found(plan(role("maintainer", vocabulary="Says *last* for the lock's **omega**.")))
        self.assertEqual(checks(found, severity="error"), ["role-vocabulary"])
        self.assertIn("'omega'", found[0].message)

    def test_a_cited_term_is_matched_whatever_its_case_or_number(self):
        fs = plan(role("maintainer", vocabulary="Says *firsts* for the lock's **Alphas**; "
                                                "*second* for the locked term `beta`."))
        self.assertEqual(self.found(fs), [])

    def test_a_substitution_citing_no_locked_term_is_a_warning(self):
        found = self.found(plan(role("maintainer", vocabulary="Says *box* for a container.")))
        self.assertEqual(checks(found), ["role-vocabulary"])
        self.assertEqual(found[0].severity, "warn")

    def test_an_unmarked_word_is_a_citation_only_when_it_is_locked(self):
        """Marked, a term claims to be locked and a wrong one is certain; bare,
        a word after *the lock's* may be no citation at all, so it can warn
        and never error."""
        self.assertEqual(self.found(plan(role(
            "maintainer", vocabulary="Says *first* for the lock's alpha."))), [])
        found = self.found(plan(role("maintainer", vocabulary="Says *last* for the lock's omega.")))
        self.assertEqual([(f.check, f.severity) for f in found], [("role-vocabulary", "warn")])

    def test_none_declares_no_substitution(self):
        fs = plan(role("maintainer", vocabulary="None — this reader uses the lock's words."))
        self.assertEqual(self.found(fs), [])

    def test_two_roles_owning_one_module_is_a_warning(self):
        fs = plan(role("maintainer"), role("operator", owns="`shrt/` and the published map."))
        found = self.found(fs)
        self.assertEqual([(f.check, f.severity, f.where) for f in found],
                         [("role-owns", "warn", "00-README.md#role-operator")])
        self.assertIn("`shrt`", found[0].message)

    def test_more_than_four_roles_is_a_warning(self):
        names = ["r%d" % i for i in range(5)]
        owned = dict((n, "`%s`" % n) for n in names)
        four = plan(*[role(n, owns=owned[n]) for n in names[:4]])
        five = plan(*[role(n, owns=owned[n]) for n in names])
        self.assertEqual(self.found(four), [])
        self.assertEqual([(f.check, f.severity, f.where) for f in self.found(five)],
                         [("role-count", "warn", "00-README.md")])

    def test_roles_in_14_are_checked_and_not_counted(self):
        """Graduated roles are past the bound by design, and still held to the
        format: a blank field there is the same error."""
        names = ["r%d" % i for i in range(5)]
        graduated = "# 14 — Roles\n\n" + "".join(
            role(n, owns="`%s`" % n, never_needs="" if n == "r4" else "`02`'s hot path.")
            for n in names)
        found = self.found(plan(**{"14-ROLES.md": graduated}))
        self.assertEqual([(f.check, f.where) for f in found],
                         [("role-fields", "14-ROLES.md#role-r4")])

    def test_no_roles_is_no_finding(self):
        self.assertEqual(self.found(plan()), [])
        self.assertEqual(self.found({"01-OVERVIEW.md": LOCK}), [])

    def test_a_role_inside_a_comment_or_a_fence_is_an_example(self):
        fs = plan("<!--\n" + role("example", owns="") + "-->\n\n"
                  "```\n" + role("fenced", owns="") + "```\n\n")
        self.assertEqual(self.found(fs), [])

    def test_the_check_runs_by_default(self):
        self.assertIn("roles", doctor.CHECKS)
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "docs"))
        for name, text in plan(role("maintainer", owns="")).items():
            with io.open(os.path.join(root, "docs", name), "w", encoding="utf-8") as fh:
                fh.write(text)
        with io.open(os.path.join(root, "docs", "10-PROGRESS-TRACKER.md"), "w",
                     encoding="utf-8") as fh:
            fh.write("# 10\n")
        _, findings = doctor.run(os.path.join(root, "docs"), root)
        self.assertEqual([(f.check, f.severity) for f in findings
                          if f.check.startswith("role-")], [("role-fields", "error")])


AUTHORITY = """## Authority register {#authority-register}

| Area | State | Crossed | Verified by |
|---|---|---|---|
| `billing` | `observed` | - | - |
| `catalog` | `planned` | `2026-01-04` | `3.2` - replayed 400 production requests |

| State | Means | A conflict resolves to |
|---|---|---|
| `planned` | Verified against observed behaviour. | the docs |
"""


class TestReadSources(unittest.TestCase):
    """The link form is `forbidden-source`'s; a Read: value is a bare path
    as often as it is a link, which is the half the link scan cannot see."""

    def test_a_bare_path_into_our_own_past(self):
        fs = {"10.md": """- [ ] **1.1** x
  - **Deps:** - · **Read:** docs/_prior/02.md
"""}
        self.assertEqual(checks(doctor.check_read_sources(fs)), ["forbidden-read"])

    def test_a_bare_path_into_scratch(self):
        fs = {"10.md": """- [ ] **1.1** x
  - **Deps:** - · **Read:** temp/notes.md
"""}
        self.assertEqual(checks(doctor.check_read_sources(fs)), ["forbidden-read"])

    def test_a_linked_path_into_our_own_past(self):
        fs = {"10.md": """- [ ] **1.1** x
  - **Read:** [old](docs/_prior/02.md#x)
"""}
        self.assertEqual(checks(doctor.check_read_sources(fs)), ["forbidden-read"])

    def test_a_read_into_the_labs_records_bare_or_linked(self):
        for value in ("_lab/STATE.md", "[the replica](_lab/STATE.md#prod) (as it stands)"):
            with self.subTest(value=value):
                fs = {"10.md": "- [ ] **1.1** x\n  - **Deps:** - · **Read:** %s\n" % value}
                self.assertEqual(checks(doctor.check_read_sources(fs)), ["forbidden-read"])

    def test_an_ordinary_read_list_is_silent(self):
        fs = {"10.md": """- [ ] **1.1** x
  - **Deps:** - · **Read:** [02](02.md#parts)
"""}
        self.assertEqual(doctor.check_read_sources(fs), [])

    def test_only_the_read_key_is_checked(self):
        """Writes: naming a scratch path is a different claim, and not this
        check's business - nothing is dispatched to read it."""
        fs = {"10.md": """- [ ] **1.1** x
  - **Writes:** temp/scratch.md
"""}
        self.assertEqual(doctor.check_read_sources(fs), [])


class TestAuthorityRegister(unittest.TestCase):
    """`planned` hands authority over a live area to the docs, so a row that
    claims it on nothing is not a tidiness problem."""

    def test_a_verified_planned_row_is_silent(self):
        self.assertEqual(doctor.check_authority_register({"00.md": AUTHORITY}), [])

    def test_observed_rows_are_never_checked(self):
        text = AUTHORITY.replace("`planned`", "`mapped`")
        self.assertEqual(doctor.check_authority_register({"00.md": text}), [])

    def test_planned_with_nothing_on_record_is_an_error(self):
        text = AUTHORITY.replace("`3.2` - replayed 400 production requests", "-")
        found = doctor.check_authority_register({"00.md": text})
        self.assertEqual(checks(found, severity="error"), ["authority-unverified"])

    def test_planned_with_no_task_id_is_a_warning(self):
        text = AUTHORITY.replace("`3.2` - replayed 400 production requests",
                                "the team looked at it")
        found = doctor.check_authority_register({"00.md": text})
        self.assertEqual(checks(found, severity="warn"), ["authority-unverified"])

    def test_planned_with_a_task_id_and_no_evidence_is_a_warning(self):
        text = AUTHORITY.replace("`3.2` - replayed 400 production requests", "`3.2`")
        found = doctor.check_authority_register({"00.md": text})
        self.assertEqual(checks(found, severity="warn"), ["authority-unverified"])

    def test_an_unfilled_placeholder_row_is_skipped(self):
        text = AUTHORITY.replace("| `catalog` | `planned` | `2026-01-04` | "
                                "`3.2` - replayed 400 production requests |",
                                "| `<area>` | `planned` | `<YYYY-MM-DD>` | `<task id>` |")
        self.assertEqual(doctor.check_authority_register({"00.md": text}), [])

    def test_a_greenfield_plan_with_no_register_is_a_no_op(self):
        self.assertEqual(doctor.check_authority_register({"00.md": "# 00"}), [])


class TestThisRepository(unittest.TestCase):
    def test_the_real_plan_set_is_clean_of_errors(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        _, findings = doctor.run(PLAN_SET, ROOT)
        errors = [str(f) for f in findings if f.severity == "error"]
        self.assertEqual(errors, [])

    def test_the_real_register_carries_marks_the_stale_check_can_read(self):
        """The fixtures prove the reading; this proves the shape. A register
        whose marks stopped matching would leave the check reporting clean on
        every citation of a retired decision, which looks exactly like a
        register where nothing was ever retired."""
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        texts = doctor.decision_texts(doctor.collect(PLAN_SET))
        marked = [rid for rid, pieces in texts.items()
                  if any(doctor.retirement_marks(raw, blanked)
                         for raw, blanked in pieces)]
        self.assertTrue(marked)

    def test_the_real_roles_read_clean(self):
        """The fixtures prove each rule fires; this proves the real role reads
        as a role - all six fields found - and breaks none of them."""
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        fs = doctor.collect(PLAN_SET)
        roles = doctor.roles_in("00-README.md", fs["00-README.md"])
        self.assertTrue(roles)
        self.assertEqual([sorted(r["fields"]) for r in roles],
                         [sorted(doctor.ROLE_FIELDS)] * len(roles))
        self.assertEqual([str(f) for f in doctor.check_roles(fs)], [])

    def test_the_worked_examples_roles_read_clean(self):
        fs = doctor.collect(os.path.join(ROOT, "examples", "url-shortener", "docs"))
        roles = doctor.roles_in("00-README.md", fs["00-README.md"])
        self.assertTrue(roles)
        self.assertEqual([sorted(r["fields"]) for r in roles],
                         [sorted(doctor.ROLE_FIELDS)] * len(roles))
        self.assertEqual([str(f) for f in doctor.check_roles(fs)], [])

    def test_no_reference_is_orphaned(self):
        found = doctor.check_orphans(ROOT)
        self.assertEqual([str(f) for f in found], [])

    def test_every_link_inside_the_references_resolves_on_github(self):
        """The references ship, so their links are read where GitHub renders
        them. Two pointed at an explicit `{#id}`, which GitHub renders as text."""
        self.assertEqual([str(f) for f in doctor.check_reference_links(ROOT)], [])

    def test_no_published_file_carries_an_absolute_path(self):
        """No absolute path, as a standing check rather than one afternoon's sweep."""
        errors = [str(f) for f in doctor.check_absolute_paths(ROOT)
                  if f.severity == "error"]
        self.assertEqual(errors, [])

    def test_the_published_file_set_comes_from_git(self):
        """The set this repository's index holds today is one file, so a check
        reading only the committed set would scan one file and report clean
        for the whole of v1 — a gate that did not run, reporting green.

        **This repository's own `docs/` is withheld, and this test
        is what notices if it stops being.** The exclusion is an anchored
        `/docs/` in `.git/info/exclude`, which a re-initialised `.git` does not
        keep, and nothing else would say the directory had come back. The
        anchoring half matters as much: unanchored, `docs/` also matches
        `templates/docs/` and the worked example's plan set, which are the
        product - and the set shrinking is silent, because every check over a
        smaller set still passes. On a clone the directory is absent, so the
        first assertion holds by absence; the two product `docs/` directories
        are checked everywhere."""
        paths, degraded = doctor.publishable_files(ROOT)
        if degraded:
            self.skipTest(degraded)
        self.assertEqual([p for p in paths if p.startswith("docs/")], [])
        self.assertIn("templates/docs/00-README.md", paths)
        self.assertIn("examples/url-shortener/docs/10-PROGRESS-TRACKER.md", paths)
        self.assertIn("scripts/doctor.py", paths)
        self.assertEqual([p for p in paths if p.endswith(".pyc")], [])



class TestSourceScope(unittest.TestCase):
    """`examples/` is another project's source, and its register ids restart
    at DEF-1 like everyone else's."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def _write(self, rel, body=""):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
        return path

    def test_the_projects_own_source_is_scanned(self):
        self._write("src/app.py", "x = 1\n")
        found = [p.replace(os.sep, "/") for p in doctor.source_files(self.root)]
        self.assertTrue(any(f.endswith("src/app.py") for f in found))

    def test_examples_are_not_this_projects_source(self):
        self._write("examples/toy/main.go", "package main\n")
        found = [p.replace(os.sep, "/") for p in doctor.source_files(self.root)]
        self.assertEqual([f for f in found if "examples" in f], [])

    def test_an_examples_deferral_tag_cannot_satisfy_this_register(self):
        """The half that matters: a foreign tag silencing a real finding."""
        self._write("examples/toy/main.go",
                    'func f() {} // skip("%s not built here")\n' % tag(1))
        tagged = []
        for path in doctor.source_files(self.root):
            with io.open(path, encoding="utf-8") as fh:
                tagged += doctor.DEF_TAG.findall(fh.read())
        self.assertEqual(tagged, [])

HAS_GIT = shutil.which("git") is not None

# Every machine path below is assembled at runtime and none is ever
# written as a literal, because `tests/` is inside the set `check_absolute_paths`
# reads: a fixture spelling one out would be a finding against this very file,
# and TestThisRepository two classes down would go red on it. **The answer is
# structural rather than careful** - the string never exists in the file at all,
# which is the same answer `doctor.py` gives for its own patterns and the one
# `DEF_TAG`'s comment gives for deferral tags.


def posix_path(*parts):
    return "/" + "/".join(parts)


def windows_path(drive, *parts):
    return drive + ":" + "\\" + "\\".join(parts)


def host_path(host, *parts):
    return "\\" + "\\" + host + "\\" + "\\".join(parts)


class TestAbsolutePaths(unittest.TestCase):
    """A one-time sweep is a fact about one afternoon, and the next
    contributor's machine has a different directory layout."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def _at(self, rel):
        path = os.path.join(self.root, *rel.split("/"))
        parent = os.path.dirname(path)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        return path

    def _write(self, rel, body):
        with io.open(self._at(rel), "w", encoding="utf-8") as fh:
            fh.write(body)

    def _write_bytes(self, rel, body):
        with io.open(self._at(rel), "wb") as fh:
            fh.write(body)

    def _git(self, *args):
        subprocess.check_call(["git", "-C", self.root] + list(args),
                              stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)

    def _found(self, severity):
        return [f for f in doctor.check_absolute_paths(self.root)
                if f.severity == severity]

    # -- the three shapes --------------------------------------------------

    def test_a_drive_letter_path_is_an_error(self):
        self._write("a.py", "BUILD = " +
                    windows_path("C", "Users", "ashik", "kf") + "\n")
        found = self._found("error")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].check, "absolute-path")
        self.assertEqual(found[0].where, "a.py")
        self.assertIn("drive-letter", found[0].message)

    def test_an_escaped_drive_path_in_source_is_still_found(self):
        """The form a leak actually takes: inside a string literal, where the
        separator is doubled. A pattern that knew only the single separator
        would pass every Windows path ever written in Python or JSON."""
        self._write("a.py", "BUILD = %r\n"
                    % windows_path("C", "Users", "ashik", "kf"))
        self.assertEqual(len(self._found("error")), 1)

    def test_a_host_and_share_path_is_an_error(self):
        self._write("a.py", "SHARE = " + host_path("buildsrv", "drop", "kf") + "\n")
        self.assertIn("host-and-share", self._found("error")[0].message)

    def test_a_posix_home_path_is_an_error(self):
        self._write("a.md", "built in " + posix_path("home", "ashik", "kf", "docs"))
        self.assertIn("user-home", self._found("error")[0].message)

    def test_a_macos_user_path_is_an_error(self):
        self._write("a.md", posix_path("Users", "ashik", "kf") + "\n")
        self.assertEqual(len(self._found("error")), 1)

    # -- what is deliberately not matched ----------------------------------

    def test_a_repository_relative_path_is_silent(self):
        self._write("a.md", "see scripts/doctor.py and docs/01-OVERVIEW.md\n")
        self.assertEqual(self._found("error"), [])

    def test_a_site_root_relative_link_is_silent(self):
        """One segment under a user-home root is a route, not a home
        directory. The third segment is the whole difference, and a route
        reported as a leak is how a check stops being read."""
        self._write("a.md", "[home](" + posix_path("home", "index.html") + ")\n")
        self.assertEqual(self._found("error"), [])

    def test_a_url_path_is_silent(self):
        self._write("a.md", "see https://example.com"
                    + posix_path("home", "ashik", "profile") + " for more\n")
        self.assertEqual(self._found("error"), [])

    def test_a_system_path_is_silent(self):
        """A system path is identical on every machine and names nobody.
        Matching it would report the env shebang at the head of both of this
        repository's own scripts, on every single run."""
        self._write("a.py", "#!" + posix_path("usr", "bin", "env") + " python3\n")
        self.assertEqual(self._found("error"), [])

    # -- scope: what is read, and what is not ------------------------------

    def test_a_path_inside_a_code_fence_is_still_a_finding(self):
        """*An example is not a reference* holds for a link and does not hold
        here: the no-absolute-path rule names a test fixture explicitly, and a
        machine path quoted as an example is still the author's machine."""
        self._write("a.md", "```\n" +
                    windows_path("C", "Users", "ashik", "kf") + "\n```\n")
        self.assertEqual(len(self._found("error")), 1)

    def test_a_doc_is_scanned_although_the_source_scan_skips_it(self):
        """`source_files` skips `docs/` because a plan set carries no deferral
        tags. A `docs/` is in the published set unless something excludes it -
        this repository excludes its own - and whatever is in the
        set carries this rule in full."""
        self._write("docs/01.md", posix_path("home", "ashik", "kf", "spec") + "\n")
        self.assertEqual(len(self._found("error")), 1)

    def test_an_example_project_is_scanned_too(self):
        """The deferral scan keeps `examples/` out because a
        foreign `DEF-1` means something else. **An absolute path means the
        same thing in every repository**, so that argument does not carry, and
        an example ships to adopters with the leak in it."""
        self._write("examples/toy/main.py", "P = " +
                    windows_path("D", "work", "toy") + "\n")
        self.assertEqual(len(self._found("error")), 1)

    def test_a_binary_is_reported_and_never_decoded(self):
        """The one-time sweep's five binaries were all compiled artifacts, which
        `.gitignore` now keeps out of the set. A tracked one is a warning,
        because guessing at a container this check does not understand would
        turn a miss inside a compressed stream into a clean report."""
        self._write_bytes("logo.bin", b"\xff\xfe\x00asset\x00")
        self.assertEqual(self._found("error"), [])
        hit = [f for f in self._found("warn") if f.where == "logo.bin"]
        self.assertEqual(len(hit), 1)
        self.assertIn("not scanned", hit[0].message)

    def test_one_leak_repeated_is_one_finding(self):
        leak = windows_path("C", "Users", "ashik", "kf")
        self._write("a.py", "".join("P%d = %s\n" % (i, leak) for i in range(40)))
        found = self._found("error")
        self.assertEqual(len(found), 1)
        self.assertIn("40 times", found[0].message)

    def test_the_finding_names_the_line(self):
        self._write("a.py", "x = 1\ny = 2\nP = " +
                    windows_path("C", "Users", "ashik", "kf") + "\n")
        self.assertIn("line 3", self._found("error")[0].message)

    # -- git, present and absent -------------------------------------------

    def _no_git(self, answer):
        """Stand in for git rather than hope the fixture is outside a
        repository: whether a temporary directory happens to sit inside one is
        the tester's machine talking, and this behaviour has to be the same on
        every machine."""
        real = doctor._git_files
        doctor._git_files = lambda root: answer
        self.addCleanup(setattr, doctor, "_git_files", real)

    def test_git_unreadable_falls_back_and_says_so(self):
        """**A check that silently scans nothing and reports clean is the
        worst available outcome** for a tool whose job is finding something,
        so the degraded file set is reported as a finding of its own."""
        self._no_git(None)
        self._write("a.py", "P = " + windows_path("C", "Users", "ashik", "x") + "\n")
        degraded = [f for f in self._found("warn") if f.where is None]
        self.assertEqual(len(degraded), 1)
        self.assertIn("could not be read", degraded[0].message)
        self.assertIn("filesystem", degraded[0].message)
        self.assertEqual(len(self._found("error")), 1)      # and it still scans

    def test_git_listing_nothing_is_reported_rather_than_believed(self):
        """An empty answer is not a clean answer. Believing it is how a check
        reports green on a repository it never opened."""
        self._no_git([])
        self._write("a.py", "P = " + windows_path("C", "Users", "ashik", "x") + "\n")
        degraded = [f for f in self._found("warn") if f.where is None]
        self.assertIn("listed no file", degraded[0].message)
        self.assertEqual(len(self._found("error")), 1)

    @unittest.skipUnless(HAS_GIT, "git is not on PATH")
    def test_an_ignored_file_is_not_scanned(self):
        """The sweep's case: the only carriers were compiled artifacts, and
        `.gitignore` is what keeps them out. The check holds no ignore list of
        its own, so there is no second set of rules to drift."""
        self._git("init")
        self._write(".gitignore", "*.pyc\n")
        self._write("a.py", "x = 1\n")
        self._write("build.pyc", "P = " + windows_path("C", "build", "kf") + "\n")
        self._git("add", "-A")
        paths, degraded = doctor.publishable_files(self.root)
        self.assertIsNone(degraded)
        self.assertEqual([p for p in paths if p.endswith(".pyc")], [])
        self.assertEqual(doctor.check_absolute_paths(self.root), [])

    @unittest.skipUnless(HAS_GIT, "git is not on PATH")
    def test_a_file_not_committed_yet_is_still_scanned(self):
        """The design decision of this check. The moment this rule exists for is
        the first commit of a public repository, and a file staged for that
        commit is not tracked yet — **a check that waits for git to agree
        finds the leak one commit too late.**"""
        self._git("init")
        self._write("leak.py", "P = " +
                    windows_path("C", "Users", "ashik", "kf") + "\n")
        paths, degraded = doctor.publishable_files(self.root)
        self.assertIsNone(degraded)                 # git answered
        self.assertIn("leak.py", paths)
        self.assertEqual(len(self._found("error")), 1)


class TestOrphans(unittest.TestCase):
    """A reference is cited when something that ships cites it. Read from the
    disk, a citation in a withheld directory counted, and the reference it
    named was orphaned on every public clone while this check said otherwise."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def _write(self, rel, body):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def _orphans(self):
        return sorted(f.where for f in doctor.check_orphans(self.root) if f.where)

    def _no_git(self, answer):
        real = doctor._git_files
        doctor._git_files = lambda root: answer
        self.addCleanup(setattr, doctor, "_git_files", real)

    @unittest.skipUnless(HAS_GIT, "git is not on PATH")
    def test_a_reference_cited_only_from_a_withheld_directory_is_orphaned(self):
        subprocess.check_call(["git", "-C", self.root, "init"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with io.open(os.path.join(self.root, ".git", "info", "exclude"), "a",
                     encoding="utf-8") as fh:
            fh.write("\n/docs/\n")
        self._write("references/withheld.md", "# cited only from the plan set\n")
        self._write("references/shipped.md", "# cited from a skill\n")
        self._write("docs/10-PROGRESS-TRACKER.md", "read references/withheld.md\n")
        self._write("skills/x/SKILL.md", "read references/shipped.md\n")
        self.assertEqual(self._orphans(), ["references/withheld.md"])
        self.assertEqual([f for f in doctor.check_orphans(self.root) if f.where is None], [])

    @unittest.skipUnless(HAS_GIT, "git is not on PATH")
    def test_a_citation_from_a_shipped_dot_directory_counts(self):
        """The manifest ships from a directory whose name starts with a dot,
        and the walk this replaces skipped every such directory."""
        subprocess.check_call(["git", "-C", self.root, "init"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._write("references/loaded.md", "# loaded by the manifest\n")
        self._write(".claude-plugin/plugin.json", '{"see": "references/loaded.md"}\n')
        self.assertEqual(self._orphans(), [])

    def test_git_unreadable_falls_back_and_says_so(self):
        """**A check that silently reads the wrong set and reports clean is the
        failure this one exists to prevent**, so the degraded set is a finding
        of its own - and the check still runs over it."""
        self._no_git(None)
        self._write("references/cited.md", "# x\n")
        self._write("references/alone.md", "# y\n")
        self._write("skills/x/SKILL.md", "read references/cited.md\n")
        degraded = [f for f in doctor.check_orphans(self.root) if f.where is None]
        self.assertEqual([(f.severity, f.check) for f in degraded],
                         [("warn", "orphan-reference")])
        self.assertIn("could not be read", degraded[0].message)
        self.assertIn("filesystem", degraded[0].message)
        self.assertEqual(self._orphans(), ["references/alone.md"])

    def test_git_listing_nothing_is_reported_rather_than_believed(self):
        self._no_git([])
        self._write("references/alone.md", "# y\n")
        degraded = [f for f in doctor.check_orphans(self.root) if f.where is None]
        self.assertEqual(len(degraded), 1)
        self.assertIn("listed no file", degraded[0].message)


class TestWhereThereIsNoPlanSet(unittest.TestCase):
    """A public clone has no plan set when the repository withholds it, and
    neither has an adopter's repository before `bootstrap`. That is *nothing to
    check*, which a pipeline has to tell from a failed check, so it exits 66 -
    under `--strict` too. Two plan sets is a question only the person can
    answer, so it exits 65. A directory `--docs` names that is there without
    its tracker is a broken one, and it exits 1. **None may be a traceback**,
    and a broken one may no longer pass as *0 file(s) checked*.

    The script runs as a subprocess in a fresh temporary directory, so `.` is
    the default root, the search reads it, and nothing here depends on this
    checkout."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def run_doctor(self, *argv):
        return subprocess.run([sys.executable, SCRIPT] + list(argv), cwd=self.dir,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")

    def write(self, rel, body):
        path = os.path.join(self.dir, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def assertOneSentence(self, proc, code, *words):
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(proc.returncode, code, proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(len(proc.stderr.splitlines()), 1, proc.stderr)
        self.assertNotIn(self.dir, proc.stderr)          # the path as given, never absolute
        for word in words:
            self.assertIn(word, proc.stderr)

    def test_no_plan_set_found_is_nothing_to_check_with_a_code_of_its_own(self):
        self.assertOneSentence(self.run_doctor(), 66,
                               "no plan set found here", "10-PROGRESS-TRACKER.md",
                               "nothing to check", "/kf:bootstrap", "--docs")

    def test_a_docs_directory_without_a_tracker_is_a_projects_own_docs(self):
        """Found by search, a `docs/` with no tracker in it is the project's own
        documentation - a site, an older plan - and not a broken plan set, even
        where it holds a file a plan set might."""
        self.write("docs/index.md", "# Our documentation\n")
        self.write("docs/13-DEFERRALS.md", REGISTER)
        for argv in ([], ["--strict"]):
            with self.subTest(argv=argv):
                self.assertOneSentence(self.run_doctor(*argv), 66, "no plan set found")

    def test_a_plan_set_in_another_top_level_directory_is_found(self):
        """Beside a `docs/` that is the project's own, the plan set is read from
        the directory holding the tracker - and only that one is checked."""
        self.write("docs/index.md", "# Our documentation\n")
        self.write("docs/guide.md", "# A guide\n")
        self.write("plan/10-PROGRESS-TRACKER.md", "# 10\n")
        proc = self.run_doctor()
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertIn("1 file(s) checked · 0 error(s)", proc.stdout)

    def test_two_plan_sets_are_named_and_neither_is_checked(self):
        """A tracker in `docs/` does not end the search: every top-level
        directory is checked, `docs/` is named first and the rest in order, and
        the code is its own - under `--strict` too."""
        for directory in ("zeta", "docs", "alpha"):
            self.write(directory + "/10-PROGRESS-TRACKER.md", "# 10\n")
        expected = self.run_doctor().stderr
        for argv in ([], ["--strict"]):
            with self.subTest(argv=argv):
                proc = self.run_doctor(*argv)
                self.assertOneSentence(proc, 65, "3 plan sets found here", "--docs")
                self.assertEqual(proc.stderr, expected)
        names = [expected.index("'%s'" % d) for d in ("docs", "alpha", "zeta")]
        self.assertEqual(names, sorted(names), expected)

    def test_docs_names_one_outright_and_nothing_is_searched(self):
        self.write("docs/10-PROGRESS-TRACKER.md", "# 10\n")
        self.write("old-plan/10-PROGRESS-TRACKER.md", "# 10\n")
        self.write("old-plan/01-OVERVIEW.md", "# 01\n")
        for directory, count in (("docs", 1), ("old-plan", 2)):
            with self.subTest(docs=directory):
                proc = self.run_doctor("--docs", directory)
                self.assertEqual((proc.returncode, proc.stderr), (0, ""))
                self.assertIn("%d file(s) checked" % count, proc.stdout)

    def test_the_search_reads_the_root_not_the_working_directory(self):
        """`--root` names the repository, so its top-level directories are the
        candidates - and the plan set named is a path `--docs` would take."""
        self.write("docs/10-PROGRESS-TRACKER.md", "# 10\n")
        self.write("docs/01-OVERVIEW.md", "# 01\n")
        self.write("app/plan/10-PROGRESS-TRACKER.md", "# 10\n")
        proc = self.run_doctor("--root", "app")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertIn("1 file(s) checked", proc.stdout)
        self.write("app/docs/10-PROGRESS-TRACKER.md", "# 10\n")
        self.assertOneSentence(self.run_doctor("--root", "app"), 65,
                               "2 plan sets found under 'app', in '%s' and '%s'"
                               % (os.path.join("app", "docs"), os.path.join("app", "plan")))
        self.assertOneSentence(self.run_doctor("--root", "nowhere"), 66,
                               "no plan set found under 'nowhere'")

    def test_strict_changes_nothing_when_there_is_nothing_to_check(self):
        """With nothing read there is no warning for `--strict` to promote."""
        expected = self.run_doctor().stderr
        proc = self.run_doctor("--strict")
        self.assertOneSentence(proc, 66)
        self.assertEqual(proc.stderr, expected)

    def test_the_path_is_named_as_it_was_given(self):
        self.assertOneSentence(self.run_doctor("--docs", "plans/here"), 66,
                               "no plan set at 'plans/here'")

    def test_a_named_plan_directory_without_its_tracker_is_broken_and_fails(self):
        """Where `--docs` names it, the condition is the directory itself. A
        plan directory that has lost its tracker is a broken checkout, not a
        public one - and run on, an empty one passed as *0 file(s) checked,
        0 error(s)*."""
        os.makedirs(os.path.join(self.dir, "docs"))
        for argv in ([], ["--strict"]):
            with self.subTest(argv=argv):
                self.assertOneSentence(self.run_doctor("--docs", "docs", *argv), 1,
                                       "'docs'", "10-PROGRESS-TRACKER.md", "broken")
        self.write("docs/13-DEFERRALS.md", REGISTER)
        self.assertOneSentence(self.run_doctor("--docs", "docs"), 1, "10-PROGRESS-TRACKER.md")

    def test_a_plan_directory_with_its_tracker_is_checked_as_before(self):
        """Found in `docs/` by its tracker, the one file required. Everything
        else a set may lack is a finding, as it was."""
        self.write("docs/10-PROGRESS-TRACKER.md", "# 10\n")
        proc = self.run_doctor()
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertIn("1 file(s) checked · 0 error(s)", proc.stdout)


class TestPlanHint(unittest.TestCase):
    """The opening sentence of a project's CLAUDE.md names where the plan set
    lives - a hint every session reads, never the authority. doctor warns where
    it names a directory other than the plan set the run reads, and says
    nothing where neither `CLAUDE.md` nor `.claude/CLAUDE.md` carries it."""

    LINE = "# CLAUDE.md\n\n**This project is planned in [`%s`](%s).** The plan is the authority.\n"

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def write(self, rel, body):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def plan(self, directory):
        self.write(directory + "/10-PROGRESS-TRACKER.md", "# 10\n")
        return os.path.join(self.root, directory)

    def hint(self, docs):
        return doctor.check_plan_hint(docs, self.root)

    def test_a_line_naming_the_plan_set_is_silent(self):
        docs = self.plan("dev-docs")
        self.write("CLAUDE.md", self.LINE % ("dev-docs/", "dev-docs/"))
        self.assertEqual(self.hint(docs), [])

    def test_a_line_naming_another_directory_warns_naming_both(self):
        docs = self.plan("dev-docs")
        self.write("CLAUDE.md", self.LINE % ("docs/", "docs/"))
        found = self.hint(docs)
        self.assertEqual([(f.severity, f.check, f.where) for f in found],
                         [("warn", "plan-hint", "CLAUDE.md")])
        self.assertIn("'docs/'", found[0].message)
        self.assertIn("'%s'" % docs, found[0].message)

    def test_where_no_file_carries_the_sentence_nothing_is_said(self):
        docs = self.plan("dev-docs")
        self.assertEqual(self.hint(docs), [])
        self.write("CLAUDE.md", "# Rules\n\nSee [the docs](docs/).\n")
        self.write(".claude/CLAUDE.md",
                   "<!-- This project is planned in [`docs/`](docs/). -->\n\n"
                   "```\nThis project is planned in [`docs/`](docs/).\n```\n")
        self.assertEqual(self.hint(docs), [])

    def test_the_template_as_it_ships(self):
        """`templates/CLAUDE.md`, copied as it stands: silent beside a plan set
        in `docs/`, and a warning beside one put elsewhere with the line left
        naming `docs/`."""
        shutil.copy(os.path.join(ROOT, "templates", "CLAUDE.md"), self.root)
        self.assertEqual(self.hint(self.plan("docs")), [])
        self.assertEqual(checks(self.hint(self.plan("docs-kf"))), ["plan-hint"])

    def test_the_sentences_first_link_decides(self):
        """A later link in the same sentence, and the tracker link in the next
        one, are not what the sentence says the project is planned in."""
        docs = self.plan("plan")
        self.write("CLAUDE.md", "This project is planned in [here](plan/) and [there](docs/). "
                                "Read [the tracker](docs/10-PROGRESS-TRACKER.md).\n")
        self.assertEqual(self.hint(docs), [])
        self.write("CLAUDE.md", "This project is planned in the usual place. "
                                "Read [the tracker](docs/10-PROGRESS-TRACKER.md).\n")
        self.assertEqual(self.hint(docs), [])

    def test_a_link_to_a_file_inside_the_plan_set_names_it(self):
        docs = self.plan("plan")
        self.write("CLAUDE.md", "This project is planned in "
                                "[its tracker](plan/10-PROGRESS-TRACKER.md#phase-1).\n")
        self.assertEqual(self.hint(docs), [])

    def test_without_a_link_the_first_code_span_is_read(self):
        docs = self.plan("docs")
        self.write(".claude/CLAUDE.md",
                   "**This project is planned in `docs/`** — built with its own method.\n")
        self.assertEqual(self.hint(docs), [])
        self.write(".claude/CLAUDE.md",
                   "**This project is planned in `dev-docs/`** — built with its own method.\n")
        self.assertEqual([f.where for f in self.hint(docs)], [".claude/CLAUDE.md"])

    def test_a_link_is_read_both_ways_it_may_have_been_written(self):
        """In `.claude/CLAUDE.md`, from its own directory, as GitHub follows a
        click, and from the root, as a session reads the line - a warning only
        where neither lands in the plan set. A leading slash is the root."""
        docs = self.plan("docs")
        for target, warns in (("docs/", False), ("../docs/", False), ("/docs/", False),
                              ("../plan/", True), ("plan/", True)):
            with self.subTest(target=target):
                self.write(".claude/CLAUDE.md", self.LINE % (target, target))
                self.assertEqual(checks(self.hint(docs)), ["plan-hint"] if warns else [])

    def test_each_file_is_held_to_the_plan_set_on_its_own(self):
        docs = self.plan("docs")
        self.write("CLAUDE.md", self.LINE % ("docs/", "docs/"))
        self.write(".claude/CLAUDE.md", self.LINE % ("old-plan/", "../old-plan/"))
        self.assertEqual([f.where for f in self.hint(docs)], [".claude/CLAUDE.md"])

    def test_the_plan_set_the_run_reads_is_the_one_compared(self):
        """Named with `--docs`, another plan set is the one the line is held to."""
        self.plan("docs")
        other = self.plan("old-plan")
        self.write("CLAUDE.md", self.LINE % ("docs/", "docs/"))
        self.assertEqual(checks(self.hint(other)), ["plan-hint"])

    def test_a_warning_moves_no_exit_code(self):
        """Through the script: the stale line adds one warning and nothing else
        - 0 without `--strict` and 1 under it, as every warning."""
        self.plan("dev-docs")

        def run(*argv):
            return subprocess.run([sys.executable, SCRIPT] + list(argv), cwd=self.root,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  encoding="utf-8", errors="replace")

        def summary(proc):
            return re.search(r"(\d+) error\(s\), (\d+) warning\(s\)", proc.stdout).groups()
        self.write("CLAUDE.md", self.LINE % ("dev-docs/", "dev-docs/"))
        right = run()
        self.write("CLAUDE.md", self.LINE % ("docs/", "docs/"))
        stale = run()
        self.assertEqual((right.returncode, stale.returncode, stale.stderr), (0, 0, ""))
        self.assertNotIn("plan-hint", right.stdout)
        self.assertIn("plan-hint", stale.stdout)
        self.assertIn("'dev-docs'", stale.stdout)
        errors, warns = summary(right)
        self.assertEqual(summary(stale), (errors, str(int(warns) + 1)))
        self.assertEqual(run("--strict").returncode, 1)


class TestLayout(unittest.TestCase):
    """`00`'s declaration block names the layout the plan set is written in,
    and the check holds it to the newest one known. No line reads as the
    oldest. Older and newer warn, since either set is still valid; a value
    naming no layout is an error."""

    README = "# 00\n\n```yaml\nglyphs:\n  theme: ascii\n  scopes: [v1]\n%s```\n"

    def layout(self, line=""):
        return doctor.check_layout({"00-README.md": self.README % line})

    def only(self, found):
        self.assertEqual([(f.check, f.where) for f in found], [("layout", "00-README.md")])
        return found[0].severity, found[0].message

    def test_a_set_with_no_line_reads_as_the_oldest_and_is_named_the_restructure(self):
        for readme in (self.README % "", "# 00\n\nno block here\n", ""):
            with self.subTest(readme=readme):
                severity, said = self.only(doctor.check_layout({"00-README.md": readme}))
                self.assertEqual(severity, "warn")
                self.assertIn("reads as 1.0", said)
                self.assertIn("/kf:bootstrap --restructure", said)

    def test_an_older_layout_declared_is_warned_of_as_an_undeclared_one_is(self):
        severity, said = self.only(self.layout("layout: 1.0\n"))
        self.assertEqual(severity, "warn")
        self.assertIn("declares layout 1.0, older than 1.2", said)
        self.assertIn("/kf:bootstrap --restructure", said)

    def test_the_newest_layout_is_silent_however_it_is_written(self):
        for line in ("layout: 1.2\n", "layout: 1.2   # the shape\n", 'layout: "1.2"\n'):
            with self.subTest(line=line):
                self.assertEqual(self.layout(line), [])

    def test_a_newer_layout_says_a_newer_kraftflow_wrote_the_set(self):
        """Compared as numbers, so 1.10 is newer than 1.2 - and never sent to
        the restructure, which knows nothing newer to move it to."""
        for value in ("1.3", "1.10", "2.0"):
            with self.subTest(value=value):
                severity, said = self.only(self.layout("layout: %s\n" % value))
                self.assertEqual(severity, "warn")
                self.assertIn("newer kraftFlow wrote this plan set", said)
                self.assertNotIn("--restructure", said)

    def test_a_value_naming_no_layout_is_an_error(self):
        """1.1 among them: that release changed no layout, so none carries its
        number, and it is neither older nor newer than one that exists."""
        for value in ("1.1", "0.9", "1.2.0", "01.2", "v1.2", "latest", ""):
            with self.subTest(value=value):
                severity, said = self.only(self.layout("layout: %s\n" % value))
                self.assertEqual(severity, "error")
                self.assertIn("'%s'" % value, said)
                self.assertIn("1.0 and 1.2", said)

    def test_only_a_top_level_key_of_the_declaration_block_is_the_line(self):
        for readme in (self.README % "  layout: 1.2\n", self.README % "# layout: 1.2\n",
                       (self.README % "") + "\nlayout: 1.2\n\n```yaml\nlayout: 1.2\n```\n"):
            with self.subTest(readme=readme):
                self.assertIsNone(doctor.declared_layout(readme))

    def test_what_ships_declares_the_newest_layout(self):
        for rel in (("templates", "docs"), ("examples", "url-shortener", "docs")):
            with self.subTest(rel=rel):
                readme = doctor.read(os.path.join(ROOT, *(rel + ("00-README.md",))))
                self.assertEqual(doctor.declared_layout(readme), doctor.LAYOUTS[-1])

    def test_the_layouts_known_are_the_restructure_references_heading_for_heading(self):
        """A layout the reference gives a section and this script does not know
        would be reported as naming none; one known here with no section would
        be a warning naming a command with nothing to run."""
        text = doctor.read(os.path.join(ROOT, "references", "restructure.md"))
        self.assertEqual(tuple(re.findall(r"^### Layout `([^`]+)`$", text, re.M)),
                         doctor.LAYOUTS)

    def test_through_the_script_a_warning_passes_and_an_error_fails(self):
        self.assertIn("layout", doctor.CHECKS)
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "docs"))

        def write(name, body):
            with io.open(os.path.join(root, "docs", name), "w", encoding="utf-8") as fh:
                fh.write(body)
        write("10-PROGRESS-TRACKER.md", "# 10\n")
        for line, code, said in (("layout: 1.2\n", 0, []), ("", 0, ["warn"]),
                                 ("layout: 1.1\n", 1, ["error"])):
            write("00-README.md", self.README % line)
            proc = subprocess.run([sys.executable, SCRIPT], cwd=root,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  encoding="utf-8", errors="replace")
            with self.subTest(line=line):
                self.assertEqual((proc.returncode, proc.stderr), (code, ""))
                self.assertEqual(re.findall(r"^(\w+) +layout ", proc.stdout, re.M), said)


# A project's own spec at its repository root, as bootstrap found it: its links
# resolve from there, and its ids are its own numbering, not the plan's.
ORIGINAL_SPEC = """# Shortener spec

## Auth

Callers sign in as [the API describes](src/api.md); setup is in
[the README](README.md#install). See D-7 and DEF-3 for why, and A-9 for the change.
"""


class TestCopiesBesideTheSet(unittest.TestCase):
    """Bootstrap copies a project's own documents into `_prior/` and
    `_reference/`, each listed in an INDEX.md the plan writes. A copy keeps
    its original's links and ids, so it is never read as a plan file - only
    each index is - and a link into a copy is still held to its anchors."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.docs = os.path.join(self.root, "docs")
        self.write("README.md", "# Shortener\n\n## Install\n")
        self.write("src/api.md", "# API\n")
        self.write("SPEC.md", ORIGINAL_SPEC)
        self.write("docs/10-PROGRESS-TRACKER.md", "# 10\n")
        self.write("docs/_reference/SPEC.md", ORIGINAL_SPEC)
        self.write("docs/_reference/notes/design.md", "# Design\n\n## Scope\n\nSee [x](../x.md).\n")
        self.write("docs/_reference/INDEX.md",
                   "# Copies in force\n\n| Copy | Original | Copied |\n|---|---|---|\n"
                   "| [SPEC.md](SPEC.md) | `SPEC.md` | 2026-11-26 |\n")
        self.write("docs/_prior/OLD-PLAN.md",
                   "# Old plan\n\nPhase 1 is in [the old tracker](plans/tracker.md#phase-1); "
                   "Q-4 stays open.\n")
        self.write("docs/_prior/INDEX.md",
                   "# Superseded copies\n\n| Copy | Original | Copied |\n|---|---|---|\n"
                   "| [OLD-PLAN.md](OLD-PLAN.md) | `OLD-PLAN.md` | 2026-11-26 |\n")

    def write(self, rel, body):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def errors(self):
        _, found = doctor.run(self.docs, self.root)
        return [str(f) for f in found if f.severity == "error"]

    def test_a_copy_whose_links_resolve_only_from_its_originals_place_is_not_checked(self):
        """The copy's links resolve from the repository root, where its
        original lives, and not from `_reference/` - the fixture says so before
        the check does - and its ids are its own. Read as plan files, the two
        copies were three anchor errors and four undefined ids; read as copies,
        none."""
        for rel in ("src/api.md", "README.md"):
            self.assertTrue(os.path.exists(os.path.join(self.root, rel)))
            self.assertFalse(os.path.exists(os.path.join(self.docs, "_reference", rel)))
        self.assertEqual(self.errors(), [])

    def test_only_each_index_is_read_from_the_two_directories(self):
        self.write("docs/plans/PLAN-AUTH.md", "# Plan\n")
        self.write("docs/_payments/CONTRACT.md", "# Inbound\n")
        self.assertEqual(sorted(doctor.collect(self.docs)),
                         ["10-PROGRESS-TRACKER.md", "_payments/CONTRACT.md",
                          "_prior/INDEX.md", "_reference/INDEX.md", "plans/PLAN-AUTH.md"])

    def test_an_index_is_a_plan_file_and_held_to_its_links_and_ids(self):
        self.write("docs/_prior/INDEX.md",
                   "# Superseded copies\n\n[gone](GONE.md) is D-99's.\n")
        errors = self.errors()
        self.assertEqual(len(errors), 2, errors)
        self.assertTrue(all("_prior/INDEX.md" in e for e in errors), errors)
        self.assertEqual(sorted(e.split()[1] for e in errors), ["anchor", "register-dangling"])

    def test_a_read_into_prior_is_still_reported(self):
        self.write("docs/10-PROGRESS-TRACKER.md",
                   "# 10\n\n- [ ] **1.1** Port the auth.\n"
                   "  - **Deps:** — · **Read:** [old plan](_prior/OLD-PLAN.md) (phase 1)\n")
        self.assertIn("forbidden-read", " ".join(self.errors()))

    def test_a_link_into_a_copy_is_still_held_to_its_anchors(self):
        """Read for the anchors a plan file's link names - at any depth, where
        only a copy one level in was read before."""
        self.write("docs/10-PROGRESS-TRACKER.md",
                   "# 10\n\nSee [auth](_reference/SPEC.md#auth), [scope]"
                   "(_reference/notes/design.md#scope), [gone](_reference/SPEC.md#gone) "
                   "and [none](_reference/notes/design.md#none).\n")
        found = doctor.check_anchors(doctor.collect(self.docs), self.docs)
        self.assertEqual(sorted(f.message for f in found),
                         ["_reference/SPEC.md#gone does not exist",
                          "_reference/notes/design.md#none does not exist"])


# A lab's records as a run of the lab writes them: one machine's paths, a link
# that resolves only where the lab root sits, and entries a plan id never names
# though some look like one. The machine path is assembled from parts, so this
# file never carries one for the path check to report.
LAB_HOME = "/" + "home" + "/" + "someone" + "/labs"
LAB_README = ("# The lab's records\n\n**Lab root:** `%s`\n\n"
              "See [the replica's compose file](../../labs/prod/compose.lab.yml#ports) "
              "and [gone](GONE.md).\n\n"
              "## 2026-12-14 — kept apart from D-999, Q-42 and DEF-7\n" % LAB_HOME)


class TestTheLabsRecords(unittest.TestCase):
    """The plan never cites the lab, and nothing in `_lab/` is read as a plan
    file - so a broken link, a machine path or an id-shaped string there is
    the records' own business, and a plan file citing them is the error."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.docs = os.path.join(self.root, "docs")
        self.write("docs/10-PROGRESS-TRACKER.md", "# 10\n")
        self.write("docs/_lab/README.md", LAB_README)
        self.write("docs/_lab/STATE.md", "# State\n\n## Labs as they stand {#labs}\n")

    def write(self, rel, body):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def found(self):
        _, found = doctor.run(self.docs, self.root)
        return found

    def test_no_file_under_the_lab_is_read_as_a_plan_file(self):
        self.write("docs/plans/PLAN-AUTH.md", "# Plan\n")
        self.assertEqual(sorted(doctor.collect(self.docs)),
                         ["10-PROGRESS-TRACKER.md", "plans/PLAN-AUTH.md"])

    def test_a_broken_link_a_machine_path_and_an_id_there_report_nothing(self):
        self.assertTrue(doctor.scan_text(LAB_README))
        self.assertEqual([str(f) for f in self.found()
                          if "_lab" in (f.where or "") or "_lab" in f.message], [])
        self.assertEqual([str(f) for f in self.found() if f.severity == "error"], [])

    def test_a_link_into_the_records_from_a_plan_file_fails(self):
        self.write("docs/10-PROGRESS-TRACKER.md",
                   "# 10\n\nThe replica is [as it stands](_lab/STATE.md#labs).\n")
        self.assertIn(("error", "forbidden-source", "10-PROGRESS-TRACKER.md"),
                      [(f.severity, f.check, f.where) for f in self.found()])

    def test_a_read_naming_the_records_fails(self):
        self.write("docs/10-PROGRESS-TRACKER.md",
                   "# 10\n\n- [ ] **1.1** Fix the login.\n"
                   "  - **Deps:** — · **Read:** _lab/STATE.md (what the replica showed)\n")
        self.assertIn(("error", "forbidden-read", "10-PROGRESS-TRACKER.md"),
                      [(f.severity, f.check, f.where) for f in self.found()])


# -- seeded repositories ------------------------------------------------------
#
# The commit convention is proved on throwaway repositories and never on this
# one, whose own commits cite no task. Each is made in a temporary directory,
# configured in its own `.git/config` and nowhere else, and every commit carries
# a fixed date, so that which commit is newest is a fact of the fixture rather
# than of the clock.

def _remove_tree(path):
    """git writes its objects read-only, which a plain rmtree cannot remove on
    every platform."""
    for base, _dirs, names in os.walk(path):
        for name in names:
            try:
                os.chmod(os.path.join(base, name), stat.S_IREAD | stat.S_IWRITE)
            except OSError:
                pass
    shutil.rmtree(path, True)


class SeededRepository(object):
    """A mixin: a fresh repository whose first branch is `BRANCH`."""

    BRANCH = "main"

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(_remove_tree, self.root)
        self.git("init", "-q")
        self.git("symbolic-ref", "HEAD", "refs/heads/" + self.BRANCH)
        self.git("config", "user.name", "Seeded Fixture")
        self.git("config", "user.email", "seeded@example.invalid")
        self.git("config", "commit.gpgsign", "false")

    def git(self, *args, **kw):
        proc = subprocess.run(["git", "-C", self.root] + list(args),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=kw.get("env"), check=True)
        return proc.stdout.decode("utf-8").strip()

    def commit(self, when, subject, *paragraphs):
        """One empty commit dated `when`, its message the subject and then
        each paragraph; returns its sha."""
        stamp = when if "T" in when else when + "T12:00:00+00:00"
        env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
        args = ["commit", "-q", "--allow-empty", "-m", subject]
        for paragraph in paragraphs:
            args += ["-m", paragraph]
        self.git(*args, env=env)
        return self.git("rev-parse", "HEAD")


HISTORY_README = "# 00\n"
HISTORY_TRACKER = """# 10

- [x] **1.1** a. _(done; 1 test.)_
  - **Deps:** —
- [x] **1.2** b. _(done; 1 test.)_
  - **Deps:** 1.1
- [x] **1.3** c. _(done; 1 test.)_
  - **Deps:** 1.2
- [ ] **1.4** d.
  - **Deps:** 1.3

## Changelog

### 2026-01-10 — **1.3** done: the third

### 2026-01-05 — **1.2** done: the second

### 2026-01-01 — **1.1** done: the first
"""


def history_files(**extra):
    out = {"00-README.md": HISTORY_README, "10-PROGRESS-TRACKER.md": HISTORY_TRACKER}
    out.update(extra)
    return out


@unittest.skipUnless(HAS_GIT, "git is not on PATH")
class TestCommitCitations(SeededRepository, unittest.TestCase):
    """A commit cites tasks in a `Tasks:` trailer; `doctor` checks both ways
    from the first commit that does, and says where it started."""

    def history(self, files=None, root=None):
        return doctor.check_history(files or history_files(), root or self.root)

    def test_a_done_task_no_commit_cites_warns_from_the_boundary_on(self):
        """1.1 closed before the convention began and is never reported; 1.2
        closed on the boundary's own day and is; 1.3 is cited."""
        self.commit("2026-01-01", "the first")
        self.commit("2026-01-05", "the third", "Tasks: 1.3")
        findings, _ = self.history()
        self.assertEqual([(f.check, f.where, f.severity) for f in findings],
                         [("commit-uncited", "1.2", "warn")])

    def test_a_commit_citing_an_id_the_tracker_lacks_warns(self):
        sha = self.commit("2026-01-01", "all three", "Tasks: 1.1, 1.2, 1.3, 9.9")
        findings, _ = self.history()
        self.assertEqual([(f.check, f.where, f.severity) for f in findings],
                         [("commit-unknown-id", sha[:7], "warn")])
        self.assertIn("9.9", findings[0].message)
        self.assertNotIn("1.1", findings[0].message)

    def test_the_boundary_is_the_oldest_citing_commit_said_once(self):
        self.commit("2026-01-01", "before the convention")
        self.commit("2026-01-02", "still before it")
        first = self.commit("2026-01-03", "the convention starts", "Tasks: 1.1, 1.2")
        self.commit("2026-01-10", "and carries on", "Tasks: 1.3")
        findings, notes = self.history()
        self.assertEqual(findings, [])
        self.assertEqual(len(notes), 1)
        self.assertIn("starts at %s (2026-01-03)" % first[:7], notes[0])
        self.assertIn("2 commit(s) before it", notes[0])

    def test_history_before_the_boundary_is_never_reported_task_by_task(self):
        """Every task here closed before the first citing commit, and none of
        them is cited: the history is one line, not three warnings."""
        for day in ("2026-01-01", "2026-01-05", "2026-01-10"):
            self.commit(day, "uncited work")
        self.commit("2026-02-01", "the convention starts", "Tasks: 1.4")
        findings, notes = self.history()
        self.assertEqual([f.check for f in findings], [])
        self.assertIn("3 commit(s) before it", notes[0])

    def test_no_commit_citing_a_task_is_one_line_and_no_warning(self):
        self.commit("2026-01-01", "the first, citing 1.1 in prose")
        self.commit("2026-01-10", "the rest")
        findings, notes = self.history()
        self.assertEqual(findings, [])
        self.assertEqual(notes, ["history: no commit cites a task id yet — 2 commit(s) "
                                 "read, and the cross-check starts at the first that does"])

    def test_a_repository_with_no_commit_cites_nothing(self):
        findings, notes = self.history()
        self.assertEqual(findings, [])
        self.assertIn("no commit cites a task id yet — 0 commit(s)", notes[0])

    def test_only_the_trailer_is_a_citation(self):
        """An id in the subject, or a `Tasks:` line that is not in the last
        paragraph, is prose - git's trailer parsing reads neither."""
        self.commit("2026-01-02", "the boundary", "Tasks: 1.1")
        self.commit("2026-01-11", "implements 1.2 and 1.3", "Tasks: 1.2, 1.3",
                    "A closing paragraph, so the line above is not a trailer.")
        findings, _ = self.history()
        self.assertEqual([(f.check, f.where) for f in findings],
                         [("commit-uncited", "1.2"), ("commit-uncited", "1.3")])

    def test_a_root_that_is_not_its_own_repositorys_top_level_reads_no_history(self):
        """The worked example lives inside the repository that ships it, and
        its plan is never read against that repository's commits."""
        self.commit("2026-01-01", "a citation the plan below never made", "Tasks: 9.9")
        inner = os.path.join(self.root, "examples", "inner")
        os.makedirs(inner)
        elsewhere = tempfile.mkdtemp()
        self.addCleanup(_remove_tree, elsewhere)
        for root in (inner, elsewhere):
            with self.subTest(root=root):
                findings, notes = self.history(root=root)
                self.assertEqual(findings, [])
                self.assertEqual(len(notes), 1)
                self.assertIn("has no history of its own", notes[0])

    def test_the_commits_after_a_start_read_a_citation_as_the_cross_check_does(self):
        """`tracker.py unplanned` reads commits through `commits_after`, and a
        citation must mean one thing to both: two trailers, commas and all."""
        first = self.commit("2026-01-01", "the start")
        self.commit("2026-01-02", "two trailers", "Tasks: 1.1, 1.2\nTasks: 1.3")
        self.commit("2026-01-03", "no trailer, naming 1.4 in prose")
        after = doctor.commits_after(self.root, first)
        self.assertEqual([(c.subject, c.ids, c.files, c.merge) for c in after],
                         [("two trailers", ["1.1", "1.2", "1.3"], [], False),
                          ("no trailer, naming 1.4 in prose", [], [], False)])
        self.assertEqual([c.ids for c in after if c.ids],
                         [ids for _sha, _when, ids in doctor.citing_commits(self.root)])
        self.assertEqual(doctor.commit_named(self.root, first[:7])[0], first)
        self.assertEqual(doctor.commit_named(self.root, "0000000"), ())

    def test_git_unreadable_is_reported_rather_than_passed(self):
        """The precedent the published-file check set: a check that did not
        run says so, as a warning, and never reports clean."""
        self.commit("2026-01-01", "the first", "Tasks: 9.9")
        real = doctor._git_read
        doctor._git_read = lambda root, *args: None
        self.addCleanup(setattr, doctor, "_git_read", real)
        findings, notes = self.history()
        self.assertEqual([(f.check, f.severity) for f in findings],
                         [("commit-unread", "warn")])
        self.assertEqual(notes, [])

    def test_the_line_is_above_the_summary_and_counted_as_neither(self):
        """The summary stays the last line, which every gate reads, and the
        line beside it changes neither count."""
        self.commit("2026-01-01", "the first")
        first = self.commit("2026-01-05", "the third", "Tasks: 1.3")
        for name, body in history_files().items():
            path = os.path.join(self.root, "docs", name)
            if not os.path.isdir(os.path.dirname(path)):
                os.makedirs(os.path.dirname(path))
            with io.open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        proc = subprocess.run([sys.executable, SCRIPT], cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")
        lines = proc.stdout.splitlines()
        self.assertRegex(lines[-1], r"^\d+ file\(s\) checked · 0 error\(s\), \d+ warning\(s\)$")
        self.assertTrue(lines[-2].startswith("info  history: the cross-check starts at %s"
                                             % first[:7]), lines[-2])
        warns = [line for line in lines if line.startswith("warn ")]
        self.assertIn("%d warning(s)" % len(warns), lines[-1])
        self.assertEqual(len([w for w in warns if "commit-uncited" in w]), 1)


def deployment(observed=(), deployed=()):
    """A `15` holding a deploy record - (date, target, commit[, outcome]) rows,
    `shipped` unless an outcome is given - and what each environment runs -
    (environment, commit, observed) rows."""
    lines = ["# 15", "", "## 7. The deploy record {#deploy-record}", "",
             "| Date | Target | Commit | Consented by | gates · register · `doctor` | Outcome |",
             "|---|---|---|---|---|---|"]
    lines += ["| %s | `%s` | `%s` | a person | 3/3 · 0 open · 0 errors, 0 warnings | %s |"
              % (tuple(row[:3]) + ((row[3] if len(row) > 3 else "shipped"),))
              for row in deployed]
    lines += ["", "## 8. What each environment runs {#environments}", "",
              "| Environment | Commit | Schema | Config | Observed | Read by |",
              "|---|---|---|---|---|---|"]
    lines += ["| `%s` | `%s` | 0007 | a1b2c3 | %s | read from the host |" % row
              for row in observed]
    return "\n".join(lines) + "\n"


class DriftRepository(SeededRepository):
    """A seeded repository, and `doctor`'s drift findings and line for it."""

    def drift(self, deploy_text, root=None):
        files = history_files()
        if deploy_text is not None:
            files["15-DEPLOYMENT.md"] = deploy_text
        findings, notes = doctor.check_history(files, root or self.root)
        return ([(f.check, f.where) for f in findings if f.check.startswith("drift")],
                [n for n in notes if not n.startswith("history:")])

    def side_branch(self, name, start, when):
        """One commit on a new branch from `start`, then back: the commit is
        on no branch the default resolves to."""
        self.git("checkout", "-q", "-b", name, start)
        sha = self.commit(when, "a fix made outside the method")
        self.git("checkout", "-q", self.BRANCH)
        return sha


@unittest.skipUnless(HAS_GIT, "git is not on PATH")
class TestEnvironmentDrift(DriftRepository, unittest.TestCase):
    """What each environment runs, against the default branch: real drift
    warns, an environment merely behind is a fact on the informational line."""

    def setUp(self):
        DriftRepository.setUp(self)
        self.c1 = self.commit("2026-01-01", "one")
        self.c2 = self.commit("2026-01-02", "two")
        self.c3 = self.commit("2026-01-03", "three")

    def test_a_commit_not_on_the_default_branch_warns(self):
        fix = self.side_branch("hotfix", self.c1, "2026-01-04")
        found, notes = self.drift(deployment(deployed=[("2026-01-04", "production", fix[:7])]))
        self.assertEqual(found, [("drift-off-branch", "production")])
        self.assertEqual(notes, [])

    def test_an_observation_older_than_the_latest_deploy_is_stale(self):
        found, notes = self.drift(deployment(
            observed=[("production", self.c1[:7], "2026-01-01")],
            deployed=[("2026-01-05", "production", self.c3[:7])]))
        self.assertEqual(found, [("drift-stale", "production")])
        self.assertEqual(notes, ["environments against main: production 0 behind"])

    def test_an_environment_behind_prints_the_line_and_warns_nothing(self):
        found, notes = self.drift(deployment(
            observed=[("production", self.c2[:7], "2026-01-03")],
            deployed=[("2026-01-02", "staging", self.c1[:7])]))
        self.assertEqual(found, [])
        self.assertEqual(notes, ["environments against main: production 1 behind, "
                                 "staging 2 behind"])

    def test_the_newest_row_by_date_is_the_environments_commit_from_either_table(self):
        fix = self.side_branch("hotfix", self.c1, "2026-01-04")
        with self.subTest("an observation newer than the deploy"):
            found, _ = self.drift(deployment(
                observed=[("production", fix[:7], "2026-01-04")],
                deployed=[("2026-01-02", "production", self.c2[:7])]))
            self.assertEqual(found, [("drift-off-branch", "production")])
        with self.subTest("a deploy newer than the observation"):
            found, notes = self.drift(deployment(
                observed=[("production", fix[:7], "2026-01-01")],
                deployed=[("2026-01-04", "production", self.c2[:7])]))
            self.assertEqual(found, [("drift-stale", "production")])
            self.assertEqual(notes, ["environments against main: production 1 behind"])

    def test_the_default_branch_is_main_when_the_remote_names_none(self):
        _, notes = self.drift(deployment(deployed=[("2026-01-03", "production", self.c3[:7])]))
        self.assertEqual(notes, ["environments against main: production 0 behind"])

    def test_the_remotes_head_comes_before_main(self):
        """A commit on the branch the remote's HEAD names is on the default
        branch, whatever the local `main` holds."""
        trunk = self.side_branch("trunk", self.c1, "2026-01-04")
        self.git("update-ref", "refs/remotes/origin/trunk", trunk)
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        found, notes = self.drift(deployment(deployed=[("2026-01-04", "production", trunk[:7])]))
        self.assertEqual(found, [])
        self.assertEqual(notes, ["environments against origin/trunk: production 0 behind"])

    # The template's own shape for a failure.
    FAILED = "**failed at `smoke`** — the previous build is believed live"

    def test_a_failed_deploy_as_the_newest_row_leaves_what_runs_unknown(self):
        """Its Commit cell names a commit on the default branch, and a failed
        deploy still supplies none: read as a commit, it would warn nothing."""
        found, notes = self.drift(deployment(deployed=[
            ("2026-01-02", "production", self.c2[:7]),
            ("2026-01-03", "production", self.c3[:7], self.FAILED)]))
        self.assertEqual(found, [("drift-unknown", "production")])
        self.assertEqual(notes, [])

    def test_an_observation_after_a_failed_deploy_clears_it_and_is_compared(self):
        deployed = [("2026-01-02", "production", self.c1[:7]),
                    ("2026-01-03", "production", "—", self.FAILED)]
        self.assertEqual(self.drift(deployment(deployed=deployed))[0],
                         [("drift-unknown", "production")])
        fix = self.side_branch("hotfix", self.c1, "2026-01-04")
        with self.subTest("observed on the default branch"):
            self.assertEqual(self.drift(deployment(
                observed=[("production", self.c2[:7], "2026-01-04")], deployed=deployed)),
                ([], ["environments against main: production 1 behind"]))
        with self.subTest("observed off it"):
            self.assertEqual(self.drift(deployment(
                observed=[("production", fix[:7], "2026-01-04")], deployed=deployed))[0],
                [("drift-off-branch", "production")])

    def test_a_failed_deploy_older_than_a_good_one_changes_nothing(self):
        good = [("2026-01-03", "production", self.c2[:7])]
        text = deployment(deployed=[("2026-01-02", "production", "0000000", self.FAILED)] + good)
        self.assertEqual([row[3] for row in doctor.environment_rows(
            {"15-DEPLOYMENT.md": text})[1]], [True, False])
        self.assertEqual(self.drift(text), self.drift(deployment(deployed=good)))
        self.assertEqual(self.drift(text),
                         ([], ["environments against main: production 1 behind"]))

    def test_a_commit_this_repository_lacks_is_reported_rather_than_passed(self):
        found, _ = self.drift(deployment(deployed=[("2026-01-03", "production", "0000000")]))
        self.assertEqual(found, [("drift-unread", "production")])

    def test_an_undated_row_is_reported_and_not_compared(self):
        found, notes = self.drift(deployment(observed=[("production", self.c1[:7], "last week")]))
        self.assertEqual(found, [("drift-unread", "production")])
        self.assertEqual(notes, [])

    def test_no_rows_or_no_section_is_nothing_to_check(self):
        for text in (deployment(), "# 15\n\nNo tables at all.\n", None):
            with self.subTest(text=text):
                self.assertEqual(self.drift(text), ([], []))

    def test_a_root_that_is_not_its_own_top_level_compares_nothing(self):
        inner = os.path.join(self.root, "examples", "inner")
        os.makedirs(inner)
        fix = self.side_branch("hotfix", self.c1, "2026-01-04")
        files = dict(history_files(), **{"15-DEPLOYMENT.md": deployment(
            deployed=[("2026-01-04", "production", fix[:7])])})
        findings, notes = doctor.check_history(files, inner)
        self.assertEqual(findings, [])
        self.assertEqual(len(notes), 1)
        self.assertIn("has no history of its own", notes[0])

    def test_the_v1_bar_a_seeded_difference_from_the_default_branch_is_reported(self):
        """The bar, end to end: one environment runs a commit the default
        branch never had and warns; one is merely behind and is said on the
        line above the summary, which stays last."""
        fix = self.side_branch("hotfix", self.c1, "2026-01-04")
        files = dict(history_files(), **{"15-DEPLOYMENT.md": deployment(
            observed=[("production", fix[:7], "2026-01-04")],
            deployed=[("2026-01-02", "staging", self.c2[:7])])})
        for name, body in files.items():
            path = os.path.join(self.root, "docs", name)
            if not os.path.isdir(os.path.dirname(path)):
                os.makedirs(os.path.dirname(path))
            with io.open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        proc = subprocess.run([sys.executable, SCRIPT, "--strict"], cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")
        lines = proc.stdout.splitlines()
        self.assertEqual(proc.returncode, 1)
        self.assertTrue([line for line in lines
                         if line.startswith("warn  drift-off-branch     production")], lines)
        info = [line for line in lines if line.startswith("info  ")]
        self.assertEqual(len(info), 1)
        self.assertIn("environments against main: staging 1 behind", info[0])
        summary = [k for k, line in enumerate(lines) if "file(s) checked" in line]
        self.assertEqual(lines.index(info[0]), summary[0] - 1)


@unittest.skipUnless(HAS_GIT, "git is not on PATH")
class TestDefaultBranchIsMaster(DriftRepository, unittest.TestCase):
    BRANCH = "master"

    def test_master_when_there_is_no_main(self):
        sha = self.commit("2026-01-01", "one")
        _, notes = self.drift(deployment(deployed=[("2026-01-01", "production", sha[:7])]))
        self.assertEqual(notes, ["environments against master: production 0 behind"])


@unittest.skipUnless(HAS_GIT, "git is not on PATH")
class TestDefaultBranchUnresolved(DriftRepository, unittest.TestCase):
    BRANCH = "trunk"

    def test_no_default_branch_is_said_and_never_guessed(self):
        sha = self.commit("2026-01-01", "one")
        found, notes = self.drift(deployment(deployed=[("2026-01-01", "production", sha[:7])]))
        self.assertEqual(found, [("drift-unread", None)])
        self.assertEqual(notes, [])

    def test_with_no_rows_there_is_nothing_to_say(self):
        self.commit("2026-01-01", "one")
        self.assertEqual(self.drift(deployment()), ([], []))


class TestTheDriftSection(unittest.TestCase):
    """`15` gains its section at the end - its numbers are cited, so nothing
    is inserted. The worked example's says why it is empty; this plan's
    holds what its first release reached."""

    def sections(self, path):
        with io.open(path, encoding="utf-8") as fh:
            text = fh.read()
        return text, re.findall(r"^## (\d+)\. ", text, re.M)

    def test_the_template_appends_it_after_the_deploy_record(self):
        text, numbers = self.sections(os.path.join(ROOT, "templates", "docs", "15-DEPLOYMENT.md"))
        self.assertEqual(numbers, [str(n) for n in range(1, 9)])
        self.assertIn("## 8. What each environment runs {#environments}", text)
        self.assertEqual(doctor.environment_rows({"15-DEPLOYMENT.md": text}), ([], []))

    def test_the_worked_example_carries_it_with_no_row(self):
        text, numbers = self.sections(os.path.join(
            ROOT, "examples", "url-shortener", "docs", "15-DEPLOYMENT.md"))
        self.assertEqual(numbers[-1], "8")
        self.assertEqual(doctor.environment_rows({"15-DEPLOYMENT.md": text}), ([], []))

    def test_this_plan_carries_it_and_every_row_is_read(self):
        """This plan's deploy record and its environments hold rows from the
        first release on; each is read, and each names a commit."""
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        text, numbers = self.sections(os.path.join(PLAN_SET, "15-DEPLOYMENT.md"))
        self.assertEqual(numbers[-1], "8")
        observed, deployed = doctor.environment_rows({"15-DEPLOYMENT.md": text})
        self.assertTrue(observed and deployed)
        for env, date, commit, failed in observed + deployed:
            self.assertRegex(date, r"^\d{4}-\d{2}-\d{2}$")
            if not failed:
                self.assertRegex(commit, r"^[0-9a-f]{7,40}$")


WORKFLOW_GATES = """# 10

| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `lint` | `python scripts/tracker.py lint` | task | agent | yes |
| `unit` | `python -m unittest discover -s tests -q` | task | agent | yes |
| `doctor` | `python scripts/doctor.py` | phase | agent | yes |
| `page` | `python scripts/preflight_ui.py demo`, then the checklist | repo | user | yes |
"""


class TestWorkflowStale(unittest.TestCase):
    """The workflow `tracker.py pipeline` printed is a copy of the gate table's
    commands, and a copy that drifts is CI running a second definition of
    green - an error, since a difference is decidable. Its gate steps and its
    push filter are compared, present or absent, and never the setup block the
    project keeps between its markers."""

    def setUp(self):
        import tracker
        self.tracker = tracker
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.fs = {"10-PROGRESS-TRACKER.md": WORKFLOW_GATES}
        self.printed = tracker.pipeline_text(WORKFLOW_GATES, "")

    def write(self, name, body):
        folder = os.path.join(self.root, ".github", "workflows")
        os.makedirs(folder, exist_ok=True)
        with io.open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)

    def found(self, fs=None):
        return doctor.check_workflow(fs or self.fs, self.root)

    def test_no_workflow_is_nothing_to_check(self):
        self.assertEqual(self.found(), [])

    def test_the_workflow_as_printed_is_clean(self):
        self.write("gates.yml", self.printed)
        self.assertEqual(self.found(), [])

    def test_a_command_changed_in_the_table_is_an_error_naming_it(self):
        self.write("gates.yml", self.printed)
        fs = {"10-PROGRESS-TRACKER.md": WORKFLOW_GATES.replace("tests -q", "tests -v")}
        hit = self.found(fs)
        self.assertEqual([(f.severity, f.check, f.where) for f in hit],
                         [("error", "workflow-stale", ".github/workflows/gates.yml")])
        self.assertIn("`unit`", hit[0].message)
        self.assertIn("tracker.py pipeline", hit[0].message)

    def test_a_gate_step_edited_by_hand_is_an_error(self):
        self.write("gates.yml", self.printed.replace("python scripts/doctor.py\n",
                                                     "python scripts/doctor.py --strict\n"))
        self.assertEqual(checks(self.found(), severity="error"), ["workflow-stale"])

    def test_the_setup_block_is_never_compared(self):
        self.write("gates.yml", self.printed.replace(
            "      # Your own steps go here: the tools your gate commands need on this runner.\n",
            "      - run: sudo apt-get install -y something\n"))
        self.assertEqual(self.found(), [])

    def test_a_workflow_nothing_printed_is_not_read(self):
        self.write("release.yml", "name: release\non: push\n")
        self.assertEqual(self.found(), [])

    def test_a_table_it_cannot_copy_from_is_an_error(self):
        self.write("gates.yml", self.printed)
        fs = {"10-PROGRESS-TRACKER.md": WORKFLOW_GATES.replace(
            "`python scripts/tracker.py lint`", "the lint command")}
        hit = self.found(fs)
        self.assertEqual(checks(hit, severity="error"), ["workflow-stale"])
        self.assertIn("cannot be copied", hit[0].message)

    TARGETS = """# 15

| Target | Is | Trigger | Gates required | Creds | Runs | Consent |
|---|---|---|---|---|---|---|
| `preview` | a site per branch | each push but the default — `!main` | task | env | agent | config |
| `production` | real users | manual only | all | vault | agent | per deploy |
"""

    def test_a_push_filter_as_printed_is_clean(self):
        self.write("gates.yml", self.tracker.pipeline_text(WORKFLOW_GATES, self.TARGETS))
        self.assertEqual(self.found(dict(self.fs, **{"15-DEPLOYMENT.md": self.TARGETS})), [])

    def test_a_trigger_cell_changed_since_is_an_error_naming_the_filter(self):
        self.write("gates.yml", self.tracker.pipeline_text(WORKFLOW_GATES, self.TARGETS))
        moved = self.TARGETS.replace("`!main`", "`!trunk`")
        hit = self.found(dict(self.fs, **{"15-DEPLOYMENT.md": moved}))
        self.assertEqual(checks(hit, severity="error"), ["workflow-stale"])
        self.assertIn("push filter", hit[0].message)
        self.assertIn("`!trunk`", hit[0].message)

    def test_a_branch_named_since_with_no_push_trigger_is_an_error(self):
        self.write("gates.yml", self.printed)
        hit = self.found(dict(self.fs, **{"15-DEPLOYMENT.md": self.TARGETS}))
        self.assertEqual(checks(hit, severity="error"), ["workflow-stale"])
        self.assertIn("no push trigger", hit[0].message)

    def test_a_push_trigger_no_cell_names_any_more_is_an_error(self):
        self.write("gates.yml", self.tracker.pipeline_text(WORKFLOW_GATES, self.TARGETS))
        hit = self.found()
        self.assertEqual(checks(hit, severity="error"), ["workflow-stale"])
        self.assertIn("no deploy target's Trigger cell names a branch", hit[0].message)

    def test_two_targets_with_a_bang_cannot_be_copied(self):
        self.write("gates.yml", self.printed)
        two = self.TARGETS.replace("manual only", "`!dev`")
        hit = self.found(dict(self.fs, **{"15-DEPLOYMENT.md": two}))
        self.assertEqual(checks(hit, severity="error"), ["workflow-stale"])
        self.assertIn("cannot be copied", hit[0].message)

    def test_run_reports_it(self):
        docs = os.path.join(self.root, "docs")
        os.makedirs(docs)
        with io.open(os.path.join(docs, "10-PROGRESS-TRACKER.md"), "w", encoding="utf-8") as fh:
            fh.write(WORKFLOW_GATES.replace("tests -q", "tests -v"))
        self.write("gates.yml", self.printed)
        _, findings = doctor.run(docs, self.root)
        self.assertIn("workflow-stale", checks(findings, severity="error"))


if __name__ == "__main__":
    unittest.main()
