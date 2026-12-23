"""Tests for scripts/tracker.py.

Hermetic unit tests against inline fixtures, plus integration tests against
real plan sets - a tool that has never been run against a real file is a
proposal. Two real sets are read: the worked example under `examples/`, which
ships, and this repository's own, which does not. The tests that read this
repository's own set skip by name on a clone without it; the theme-invariance
contract runs against both, so a clone still re-runs it against a real file.
"""

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import doctor  # noqa: E402
import tracker  # noqa: E402

SCRIPT = os.path.join(ROOT, "scripts", "tracker.py")

# The condition is the directory, not a file inside it: a `docs/` that exists
# with its tracker missing is a defect, and it errors rather than skips.
PLAN_SET = os.path.join(ROOT, "docs")
NO_PLAN_SET = ("this repository's own plan set is not in this checkout - docs/ "
               "is withheld from the published repository")
EXAMPLE_PLAN_SET = os.path.join(ROOT, "examples", "url-shortener", "docs")


ASCII_README = """# 00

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

EMOJI_README = ASCII_README.replace("theme: ascii", "theme: emoji").replace(
    """  states:
    todo:       "[ ]"
    active:     "[~]"
    unverified: "[?]"
    done:       "[x]"
    cancelled:  "[-]"
""", "")


def tracker_text(*lines):
    return "# 10\n\n" + "\n".join(lines) + "\n"


def rules(findings, severity=None):
    return sorted(f.rule for f in findings
                  if severity is None or f.severity == severity)


class TestDeclaration(unittest.TestCase):
    def test_ascii_is_the_default_with_no_block(self):
        d = tracker.parse_declaration("# 00\n\nno yaml here\n")
        self.assertEqual(d["theme"], "ascii")
        self.assertEqual(d["states"]["done"], "[x]")

    def test_theme_picks_the_base_set(self):
        d = tracker.parse_declaration(EMOJI_README)
        self.assertEqual(d["theme"], "emoji")
        self.assertEqual(d["states"]["done"], "[✅]")

    def test_one_override_leaves_the_rest_of_the_theme_standing(self):
        text = EMOJI_README.replace("  questions:",
                                    '  states:\n    done:       "[x]"\n  questions:')
        d = tracker.parse_declaration(text)
        self.assertEqual(d["states"]["done"], "[x]")
        self.assertEqual(d["states"]["todo"], "[⬜]")

    def test_questions_and_scopes_are_declared_too(self):
        d = tracker.parse_declaration(ASCII_README)
        self.assertEqual(d["questions"]["default"], "*")
        self.assertEqual(d["scopes"], ["v1", "v2"])

    def test_the_layout_line_changes_nothing_else_the_block_says(self):
        """`layout:` is the plan set's shape and no mark, so every key this
        reader returns is the one it returned without the line - wherever at
        the top level it stands, and whatever the theme and its overrides."""
        overridden = EMOJI_README.replace("  questions:",
                                          '  states:\n    done:       "[x]"\n  questions:')
        for readme in (ASCII_README, EMOJI_README, overridden):
            alone = tracker.parse_declaration(readme)
            for with_line in (readme.replace("glyphs:\n", "layout: 1.2\nglyphs:\n"),
                              readme.replace("v2]\n", "v2]\nlayout: 1.2   # the shape\n")):
                with self.subTest(readme=with_line):
                    self.assertIn("layout: 1.2", with_line)
                    self.assertEqual(tracker.parse_declaration(with_line), alone)

    def test_a_change_of_theme_leaves_the_layout_line_as_it_was(self):
        line = "layout: 1.2   # the shape\n"
        readme = ASCII_README.replace("v2]\n", "v2]\n" + line)
        new, _, _ = tracker.retheme("# 10\n", readme, "emoji")
        self.assertIn("theme: emoji", new)
        self.assertIn("v2]\n" + line, new)
        self.assertEqual(new.replace(line, ""),
                         tracker.retheme("# 10\n", ASCII_README, "emoji")[0])


class TestParsing(unittest.TestCase):
    def test_annotations_are_a_list_not_fixed_fields(self):
        text = tracker_text(
            "- [ ] **3.4** billing: move the consumer.",
            "  - **Deps:** 3.3 · **Read:** [05](05.md#billing) (envelope) · "
            "**Blast:** every client · **Rollback:** revert the consumer",
        )
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(len(tasks), 1)
        self.assertEqual(sorted(tasks[0].annotations),
                         ["Blast", "Deps", "Read", "Rollback"])

    def test_a_note_holding_only_amendment_marks_is_not_an_as_built_note(self):
        text = tracker_text(
            "- [ ] **2.1** grammar. _(**Amended [A-4](#a-4):** + Gates.)_",
            "  - **Deps:** —",
        )
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tasks[0].amendments, ["A-4"])
        self.assertEqual(tasks[0].residue, "")

    def test_an_amendment_mark_may_name_a_task_id(self):
        """The defect SENTENCE-END corrects. `[^.]*\\.` ended the mark inside a
        task id like `6.1` and left `1.` glued to the front of the as-built
        note - so a todo box acquired a note it never had and failed
        `premature-note`."""
        text = tracker_text(
            "- [ ] **7.6** release. _(**Amended [A-11](#a-11):** + a dep on 9.9.)_",
            "  - **Deps:** —",
        )
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tasks[0].amendments, ["A-11"])
        self.assertEqual(tasks[0].residue, "")

    def test_a_mark_naming_an_id_still_leaves_the_as_built_note_intact(self):
        text = tracker_text(
            "- [x] **7.6** release. _(**Amended [A-11](#a-11):** + a dep on 9.9. "
            "Shipped `tag.sh`, 3 tests.)_",
            "  - **Deps:** —",
        )
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tasks[0].residue, "Shipped `tag.sh`, 3 tests.")

    def test_a_mark_with_no_terminating_period_runs_to_the_end_of_the_block(self):
        text = tracker_text(
            "- [ ] **2.2** publish. _(**Amended [A-1](#a-1):** one map file)_",
            "  - **Deps:** —",
        )
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tasks[0].amendments, ["A-1"])
        self.assertEqual(tasks[0].residue, "")

    def test_an_undeclared_glyph_is_parsed_rather_than_skipped(self):
        text = tracker_text("- [@] **1.1** something.", "  - **Deps:** —")
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(len(tasks), 1)
        self.assertIsNone(tasks[0].state)


class TestLint(unittest.TestCase):
    def test_a_clean_tracker_has_no_errors(self):
        text = tracker_text(
            "- [x] **1.1** first. _(shipped `a.py`; 3 tests. **Nothing left out.**)_",
            "  - **Deps:** — · **Read:** [01](01.md#x) (x)",
            "- [ ] **1.2** second.",
            "  - **Deps:** 1.1 · **Read:** [01](01.md#x) (x)",
        )
        self.assertEqual(rules(tracker.lint(text, ASCII_README), "error"), [])

    def test_dangling_dep_and_cycle(self):
        text = tracker_text(
            "- [ ] **1.1** a.", "  - **Deps:** 9.9",
            "- [ ] **1.2** b.", "  - **Deps:** 1.3",
            "- [ ] **1.3** c.", "  - **Deps:** 1.2",
        )
        found = rules(tracker.lint(text, ASCII_README), "error")
        self.assertIn("dangling-dep", found)
        self.assertIn("cycle", found)

    def test_duplicate_id(self):
        text = tracker_text("- [ ] **1.1** a.", "  - **Deps:** —",
                            "- [ ] **1.1** b.", "  - **Deps:** —")
        self.assertIn("duplicate-id", rules(tracker.lint(text, ASCII_README), "error"))

    def test_flipped_box_with_no_as_built_note(self):
        text = tracker_text("- [x] **1.1** a.", "  - **Deps:** —")
        self.assertIn("no-as-built", rules(tracker.lint(text, ASCII_README), "error"))

    def test_todo_box_carrying_a_note(self):
        text = tracker_text("- [ ] **1.1** a. _(shipped it already)_", "  - **Deps:** —")
        self.assertIn("premature-note", rules(tracker.lint(text, ASCII_README), "error"))

    def test_done_task_with_an_open_dependency(self):
        text = tracker_text(
            "- [ ] **1.1** a.", "  - **Deps:** —",
            "- [x] **1.2** b. _(done; 1 test.)_", "  - **Deps:** 1.1",
        )
        self.assertIn("out-of-order", rules(tracker.lint(text, ASCII_README), "error"))

    def test_out_of_order_is_allowed_when_justified_on_the_line(self):
        text = tracker_text(
            "- [ ] **1.1** a.", "  - **Deps:** —",
            "- [x] **1.2** b. _(done; 1 test. ⚠ **out-of-order:** 1.1 is docs-only.)_",
            "  - **Deps:** 1.1",
        )
        self.assertNotIn("out-of-order", rules(tracker.lint(text, ASCII_README), "error"))

    def test_mixed_theme_is_named_as_such_not_merely_unknown(self):
        text = tracker_text("- [✅] **1.1** a. _(done; 1 test.)_", "  - **Deps:** —")
        found = [f for f in tracker.lint(text, ASCII_README) if f.rule == "mixed-theme"]
        self.assertEqual(len(found), 1)
        self.assertIn("emoji", found[0].message)

    def test_unknown_glyph_that_belongs_to_no_theme(self):
        text = tracker_text("- [@] **1.1** a.", "  - **Deps:** —")
        self.assertIn("unknown-glyph", rules(tracker.lint(text, ASCII_README), "error"))

    def test_a_glyph_meaning_two_states(self):
        readme = ASCII_README.replace('active:     "[~]"', 'active:     "[x]"')
        self.assertIn("duplicate-glyph", rules(tracker.lint("# 10\n", readme), "error"))

    def test_blast_with_no_rollback(self):
        text = tracker_text("- [ ] **1.1** a.", "  - **Deps:** — · **Blast:** everything")
        self.assertIn("blast-no-rollback", rules(tracker.lint(text, ASCII_README), "error"))

    def test_box_versus_gate_record_both_directions(self):
        done_but_skipped = tracker_text(
            "- [x] **1.1** a. _(shipped. **Gates skipped:** e2e — no hardware.)_",
            "  - **Deps:** —")
        unverified_but_silent = tracker_text(
            "- [?] **1.1** a. _(shipped; 2 tests.)_", "  - **Deps:** —")
        self.assertIn("box-vs-gate-record",
                      rules(tracker.lint(done_but_skipped, ASCII_README), "error"))
        self.assertIn("box-vs-gate-record",
                      rules(tracker.lint(unverified_but_silent, ASCII_README), "error"))

    def test_a_note_that_merely_discusses_skipping_is_not_a_gate_record(self):
        """The regression that forced the marked form: a record, never prose."""
        text = tracker_text(
            "- [x] **3.7** `--no-verify` requires a reason. _(documents how "
            "--no-verify skips gates; 0 tests.)_",
            "  - **Deps:** —")
        self.assertEqual(
            [f for f in tracker.lint(text, ASCII_README) if f.rule == "box-vs-gate-record"],
            [])

    def test_a_quotation_of_the_marked_form_is_not_an_instance_of_it(self):
        """The second regression: the note that documents the clause."""
        text = tracker_text(
            "- [x] **6.1** parser. _(the gate record is a marked clause, "
            "`**Gates skipped:** <names> — <reason>`; 24 tests.)_",
            "  - **Deps:** —")
        self.assertEqual(
            [f for f in tracker.lint(text, ASCII_README) if f.rule == "box-vs-gate-record"],
            [])

    def test_missing_read_list_is_a_warning_not_an_error(self):
        text = tracker_text("- [ ] **1.1** a.", "  - **Deps:** —")
        findings = tracker.lint(text, ASCII_README)
        self.assertIn("no-read-list", rules(findings, "warn"))
        self.assertEqual(rules(findings, "error"), [])

    def test_a_missing_read_list_is_reported_on_open_lines_only(self):
        """A closed line is never edited, so a warning there names a fix
        nobody may make - and eighty of them buried the one that mattered."""
        text = tracker_text(
            "- [ ] **1.1** todo.", "  - **Deps:** —",
            "- [~] **1.2** active.", "  - **Deps:** —",
            "- [x] **1.3** done. _(shipped; 1 test.)_", "  - **Deps:** —",
            "- [?] **1.4** unverified. _(shipped. **Gates skipped:** e2e — no rig.)_",
            "  - **Deps:** —",
            "- [-] **1.5** cancelled.", "  - **Deps:** —",
        )
        warned = sorted(f.where for f in tracker.lint(text, ASCII_README)
                        if f.rule == "no-read-list")
        self.assertEqual(warned, ["1.1", "1.2"])

    def test_a_dead_read_anchor(self):
        text = tracker_text("- [ ] **1.1** a.",
                            "  - **Deps:** — · **Read:** [04](04.md#gone) (x)")
        findings = tracker.lint(text, ASCII_README, anchors=set())
        self.assertIn("dead-read-anchor", rules(findings, "error"))


GRAPH = tracker_text(
    "- [x] **1.1** a. _(done; 1 test.)_", "  - **Deps:** —",
    "- [ ] **1.2** b.", "  - **Deps:** 1.1",
    "- [ ] **1.3** c.", "  - **Deps:** 1.1",
    "- [ ] **1.4** d.", "  - **Deps:** 1.2, 1.3",
    "- [ ] **2.1** e.", "  - **Deps:** —",
)


def graph_tasks():
    return tracker.parse_tasks(GRAPH, tracker.parse_declaration(ASCII_README))[0]


class TestDerivedViews(unittest.TestCase):
    def test_layers(self):
        depth = tracker.layers(graph_tasks())
        self.assertEqual(depth["1.1"], 1)
        self.assertEqual(depth["1.2"], 2)
        self.assertEqual(depth["1.4"], 3)

    def test_longest_chains_are_plural(self):
        length, chains = tracker.longest_chains(graph_tasks())
        self.assertEqual(length, 3)
        self.assertEqual(len(chains), 2)
        self.assertEqual(sorted(c[1] for c in chains), ["1.2", "1.3"])

    def test_startable_excludes_anything_with_an_open_dependency(self):
        self.assertEqual(tracker.startable(graph_tasks()), ["1.2", "1.3", "2.1"])

    def test_blocked_names_its_blockers(self):
        self.assertEqual(tracker.blocked(graph_tasks())["1.4"], ["1.2", "1.3"])

    def test_impact_is_transitive(self):
        self.assertEqual(tracker.impact(graph_tasks(), "1.1"),
                         ["1.2", "1.3", "1.4"])

    def test_next_id_never_reuses_and_never_guesses(self):
        tasks = graph_tasks()
        self.assertEqual(tracker.next_id(tasks, "1"), "1.5")
        self.assertEqual(tracker.next_id(tasks, "9"), "9.1")

    def test_awaiting_verification_reads_the_gate_record(self):
        text = tracker_text(
            "- [?] **1.1** a. _(shipped. **Gates skipped:** e2e, perf — no hardware.)_",
            "  - **Deps:** —")
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tracker.awaiting_verification(tasks),
                         [("1.1", "e2e, perf — no hardware")])

    def test_the_gate_record_keeps_names_written_in_backticks(self):
        """Why `_blank_code` exists. Deleting code spans located the record and
        read it with one tool, so a record in house style came back as
        `",  - the reason"` - a field called *gates outstanding* with no gate."""
        text = tracker_text(
            "- [?] **2.7** check. _(shipped. **Gates skipped:** `contract` — the "
            "validator needs the network.)_",
            "  - **Deps:** —")
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tracker.awaiting_verification(tasks),
                         [("2.7", "`contract` — the validator needs the network")])

    def test_a_gate_record_reason_may_contain_a_version_number(self):
        text = tracker_text(
            "- [?] **2.7** check. _(shipped. **Gates skipped:** e2e — blocked on "
            "v1.2 of the runner.)_",
            "  - **Deps:** —")
        tasks, _ = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))
        self.assertEqual(tracker.awaiting_verification(tasks),
                         [("2.7", "e2e — blocked on v1.2 of the runner")])

    def test_a_quoted_gate_record_is_not_an_instance_of_one(self):
        """The marked form held: a note that documents the form is not a skip."""
        self.assertIsNone(tracker.gate_record(
            "the record is `**Gates skipped:** <names> — <reason>`; 24 tests."))

    def test_a_generated_block_carries_its_generator_and_date(self):
        block = tracker.generated_block("critical-path", "body", "2026-11-16")
        self.assertIn("kf:generated:critical-path", block)
        self.assertIn("tracker.py", block)
        self.assertIn("2026-11-16", block)
        self.assertTrue(block.endswith("<!-- /kf:generated:critical-path -->"))

    def test_the_block_reports_the_count_of_co_equal_chains(self):
        body = tracker.critical_path_body(graph_tasks())
        self.assertIn("3 deep", body)
        self.assertIn("2 co-equal chains", body)


CHANGELOG = tracker_text(
    "- [x] **1.1** a. _(done; 1 test.)_", "  - **Deps:** —",
    "- [x] **1.2** b. _(done; 1 test.)_", "  - **Deps:** 1.1",
    "- [x] **1.3** c. _(done; 1 test.)_", "  - **Deps:** 1.2",
    "",
    "## Changelog",
    "",
    "### 2026-02-02 — **1.3** done: the third",
    "",
    "### 2026-01-01 — **1.1 + 1.2** done: the first two",
    "",
)

# The older entry quotes the changelog's own heading, as an entry describing the
# reader would, so the newer entry sits above the quotation.
QUOTED = CHANGELOG.replace(
    "### 2026-01-01 — **1.1 + 1.2** done: the first two\n",
    "### 2026-01-01 — **1.1 + 1.2** done: the first two\n\n"
    "- The log is read from the `## Changelog` heading down.\n")


A1_TABLE =("| Added | Amended | Cancelled | Superseded |\n|---|---|---|---|\n"
            "| 1.4 | — | — | — |\n")

AMENDED = tracker_text(
    "- [x] **1.1** a. _(done; 1 test.)_", "  - **Deps:** —",
    "- [x] **1.2** b. _(done; 1 test.)_", "  - **Deps:** 1.1",
    "- [x] **1.3** c. _(done; 1 test.)_", "  - **Deps:** 1.2",
    "- [ ] **1.4** d.", "  - **Deps:** 1.3",
    "- [-] **1.5** e.", "  - **Deps:** —",
    "",
    "## Amendments",
    "",
    "### A-1 — one more task {#a-1} · 2026-01-10",
    "",
    A1_TABLE,
    "### A-2 — a dependency and no task {#a-2} · 2026-01-20",
    "",
    "| Added | Amended | Cancelled | Superseded |",
    "|---|---|---|---|",
    "| — | 1.4 (deps) | — | — |",
    "",
    "### A-3 — one task withdrawn {#a-3} · 2026-01-25",
    "",
    "| Added | Amended | Cancelled | Superseded |",
    "|---|---|---|---|",
    "| — | — | 1.5 — nothing needs it now | — |",
    "",
    "## Changelog",
    "",
    "### 2026-02-02 — **1.3** done: the third",
    "",
    "### 2026-01-25 — **A-3 applied**: one task withdrawn",
    "",
    "### 2026-01-20 — **A-2 applied**: a dependency and no task",
    "",
    "### 2026-01-10 — **A-1 applied**: one more task",
    "",
    "### 2026-01-01 — **1.1 + 1.2** done: the first two",
    "",
)


def amended_rows(text=AMENDED, records=""):
    tasks = tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))[0]
    return tracker.series(tasks, text, records)


# Phase 2 is added by `plan`, with no amendment, so its entry is the only
# record of when 2.1 and 2.2 arrived; 2.3 joins it later through A-1.
PLAN_ENTRY = "### 2026-01-10 — **Phase 2 planned**: the second phase\n"
PLANNED = tracker_text(
    "- [x] **1.1** a. _(done; 1 test.)_", "  - **Deps:** —",
    "- [x] **1.2** b. _(done; 1 test.)_", "  - **Deps:** 1.1",
    "- [ ] **2.1** c.", "  - **Deps:** 1.2",
    "- [ ] **2.2** d.", "  - **Deps:** 2.1",
    "- [ ] **2.3** e.", "  - **Deps:** 2.2",
    "",
    "## Amendments",
    "",
    "### A-1 — one more task in phase 2 {#a-1} · 2026-01-20",
    "",
    "| Added | Amended | Cancelled | Superseded |",
    "|---|---|---|---|",
    "| 2.3 | — | — | — |",
    "",
    "## Changelog",
    "",
    "### 2026-01-20 — **A-1 applied**: one more task in phase 2",
    "",
    PLAN_ENTRY,
    "- **Two tasks, and no existing one changes.**",
    "",
    "### 2026-01-02 — **1.2** done: the second",
    "",
    "### 2026-01-01 — **1.1** done: the first",
    "",
)


class TestChangelogAndChart(unittest.TestCase):
    def setUp(self):
        self.tasks = tracker.parse_tasks(
            CHANGELOG, tracker.parse_declaration(ASCII_README))[0]

    def test_entries_come_back_oldest_first(self):
        entries = tracker.parse_changelog(CHANGELOG)
        self.assertEqual([e[0] for e in entries], ["2026-01-01", "2026-02-02"])

    def test_a_range_heading_expands_against_the_real_id_set(self):
        known = ["2.2", "2.4", "2.8"]
        self.assertEqual(tracker.expand(["2.2", "2.8", "…"], known), known)

    def test_a_relative_date_fails(self):
        bad = CHANGELOG.replace("### 2026-02-02", "### last Tuesday")
        found = tracker.lint_changelog(bad, {"1.1", "1.2", "1.3"})
        self.assertEqual([f.rule for f in found], ["changelog-date"])

    def test_an_unresolvable_id_fails(self):
        found = tracker.lint_changelog(CHANGELOG, {"1.1", "1.2"})
        self.assertEqual([f.rule for f in found], ["changelog-ids"])

    def test_a_heading_naming_no_id_fails(self):
        bad = CHANGELOG.replace("**1.3** done:", "**everything** done:")
        found = tracker.lint_changelog(bad, {"1.1", "1.2", "1.3"})
        self.assertEqual([f.rule for f in found], ["changelog-ids"])

    def test_an_empty_date_fails(self):
        """`### — …` has a dash and nothing before it. It was never read as an
        entry at all, so `lint` passed it and `chart` dropped its point."""
        bad = CHANGELOG.replace("### 2026-02-02 — ", "### — ")
        found = tracker.lint_changelog(bad, {"1.1", "1.2", "1.3"})
        self.assertEqual([f.rule for f in found], ["changelog-date"])

    def test_a_missing_date_is_read_within_its_own_line(self):
        """No date and no dash: the heading is reported where it stands, once,
        and never by the date of the entry below it."""
        bad = CHANGELOG.replace("### 2026-02-02 — **1.3** done", "### **1.3** done")
        found = tracker.lint_changelog(bad, {"1.1", "1.2", "1.3"})
        self.assertEqual([(f.rule, f.where) for f in found],
                         [("changelog-date", "**1.3** done: the third")])

    def test_every_entry_opens_with_its_date_not_only_a_closing_one(self):
        """An amendment's application, a phase planned and every other entry
        are read by their heading too, so each date is checked as a closing
        heading's is - once per heading, whatever the entry records."""
        for heading in ("### — **A-1 applied**: the blend",
                        "### last week — **A-1 applied**: the blend",
                        "### — **Phase 2 planned**: a phase",
                        "### yesterday — **Phase 2 planned**: a phase",
                        "### — **Refreshed** through `abc1234`: caught up"):
            with self.subTest(heading=heading):
                text = CHANGELOG.replace("## Changelog\n", "## Changelog\n\n%s\n" % heading)
                found = tracker.lint_changelog(text, {"1.1", "1.2", "1.3"})
                self.assertEqual([f.rule for f in found], ["changelog-date"])

    def test_without_a_changelog_no_heading_is_read_as_an_entry(self):
        """A tracker with no `## Changelog` has no entry to date - its other
        level-three headings are sections, never undated entries."""
        text = tracker_text("- [ ] **1.1** a.", "  - **Deps:** —", "", "### Gate table", "")
        self.assertEqual(tracker.lint_changelog(text, {"1.1"}), [])

    def test_an_entry_quoting_the_heading_hides_no_entry_above_it(self):
        """The log was read from the *last* `## Changelog` anywhere, so an entry
        quoting the heading hid every entry above it - from `chart` too. It is
        read from the heading's own line, with its anchor or without."""
        for heading in ("## Changelog\n", "## Changelog {#changelog}\n"):
            with self.subTest(heading=heading):
                text = QUOTED.replace("## Changelog\n", heading, 1)
                self.assertEqual([e[0] for e in tracker.parse_changelog(text)],
                                 ["2026-01-01", "2026-02-02"])
                self.assertEqual([p["date"] for p in tracker.changelog_points(text)],
                                 ["2026-01-01", "2026-02-02"])

    def test_lint_reads_the_entries_above_a_quotation_of_the_heading(self):
        bad = QUOTED.replace("### 2026-02-02", "### last Tuesday")
        found = tracker.lint_changelog(bad, {"1.1", "1.2", "1.3"})
        self.assertEqual([f.rule for f in found], ["changelog-date"])

    def test_a_refresh_above_a_quotation_of_the_heading_is_the_newest(self):
        text = QUOTED.replace("## Changelog\n", "## Changelog\n\n"
                              "### 2026-03-03 — **Refreshed** through `abc1234`: caught up\n")
        self.assertEqual(tracker.last_refreshed(text), "abc1234")

    def test_a_quotation_at_the_start_of_a_line_moves_nothing(self):
        """In a code block an entry may quote the heading at a line's start; the
        log still begins at the first such line, the heading itself."""
        fenced = CHANGELOG.replace(
            "### 2026-01-01 — **1.1 + 1.2** done: the first two\n",
            "### 2026-01-01 — **1.1 + 1.2** done: the first two\n\n"
            "```markdown\n## Changelog\n```\n")
        self.assertEqual([e[0] for e in tracker.parse_changelog(fenced)],
                         ["2026-01-01", "2026-02-02"])

    def test_the_three_series_are_cumulative(self):
        rows = tracker.series(self.tasks, CHANGELOG)
        self.assertEqual([r["done"] for r in rows], [2, 3])
        self.assertEqual([r["scope"] for r in rows], [3, 3])

    def test_scope_is_the_task_total_as_it_stood_so_it_steps_at_each_amendment(self):
        """Scope was the total *today*, drawn at every point, so the line never
        stepped. Each point now carries the total as it stood: 1.4 counts from
        A-1, and the cancelled 1.5 until A-3."""
        rows = amended_rows()
        self.assertEqual([r["applied"] for r in rows], [[], ["A-1"], ["A-2"], ["A-3"], []])
        self.assertEqual([r["scope"] for r in rows], [4, 5, 5, 4, 4])

    def test_an_amendment_point_moves_no_work(self):
        rows = amended_rows()
        self.assertEqual([r["done"] for r in rows], [2, 2, 2, 2, 3])
        self.assertEqual([r["implemented"] for r in rows], [2, 2, 2, 2, 3])

    def test_a_net_zero_amendment_keeps_its_point_and_says_so(self):
        """A flat step must read as *measured, nothing moved*, never as a
        missing entry - so A-2 keeps its point, and the block names it."""
        body = tracker.chart_mermaid(amended_rows())
        self.assertIn('"A-2"', body)
        self.assertIn("A-2: 5 → 5 (net 0)", body)
        self.assertIn("A-1: 4 → 5 (+1)", body)
        self.assertIn("A-3: 5 → 4 (−1)", body)

    def test_an_unreadable_record_draws_no_step_and_says_so(self):
        no_table = AMENDED.replace(A1_TABLE, "")
        rows = amended_rows(no_table)
        self.assertEqual([r["scope"] for r in rows], [5, 5, 5, 4, 4])
        self.assertIn("A-1's record has no blend table", rows[1]["gap"])

    def test_a_blank_cell_is_unfinished_not_empty(self):
        rows = amended_rows(AMENDED.replace("| 1.4 | — |", "|  | — |"))
        self.assertEqual(rows[1]["scope"], rows[0]["scope"])
        self.assertIn("Added cell is blank", rows[1]["gap"])

    def test_an_amendment_applied_with_no_record_is_annotated(self):
        rows = amended_rows(AMENDED.replace("**A-2 applied**", "**A-7 applied**"))
        self.assertEqual(rows[2]["applied"], ["A-7"])
        self.assertIn("A-7 is applied here with no record to read", rows[2]["gap"])

    def test_a_recorded_amendment_no_entry_applies_is_annotated(self):
        unapplied = AMENDED.replace(
            "### 2026-01-10 — **A-1 applied**: one more task\n\n", "")
        rows = amended_rows(unapplied)
        self.assertEqual(rows[0]["scope"], 5)
        self.assertIn("A-1 is recorded on 2026-01-10 and no entry applies it", rows[0]["gap"])

    def test_a_separate_amendments_file_reads_the_same(self):
        """By choice, the register may live in its own `12`, under `##` headings."""
        head, rest = AMENDED.split("## Amendments")
        records, changelog = rest.split("## Changelog")
        records = records.replace("### A-", "## A-")
        rows = amended_rows(head + "## Changelog" + changelog, records)
        self.assertEqual([r["scope"] for r in rows], [4, 5, 5, 4, 4])

    def test_every_point_has_its_own_label(self):
        """Mermaid places a point by its label, so two points sharing one are
        drawn at one x and a step between them cannot be seen."""
        same_day = CHANGELOG.replace("2026-02-02", "2026-01-01")
        rows = tracker.series(self.tasks, same_day)
        self.assertEqual(tracker.axis_labels(rows), ["01-01", "01-01·2"])
        self.assertEqual(tracker.axis_labels(amended_rows()),
                         ["01-01", "A-1", "A-2", "A-3", "02-02"])

    def test_a_planned_phase_steps_the_scope_at_its_entry_and_not_before(self):
        """`plan` adds a phase with no amendment, so no blend record dates it.
        Read as present from before the changelog began, 2.1 and 2.2 would sit
        on the scope line at every point - the line reads 4 where it was 2,
        and nothing raises."""
        rows = amended_rows(PLANNED)
        self.assertEqual([r["planned"] for r in rows], [[], [], ["2"], []])
        self.assertEqual([r["scope"] for r in rows], [2, 2, 4, 5])
        self.assertEqual([r["gap"] for r in rows], [None] * 4)

    def test_a_task_an_amendment_adds_to_a_planned_phase_is_born_at_the_amendment(self):
        """2.3 is in phase 2, and A-1 added it after the plan: it counts from
        A-1, never backdated to the entry that planned its phase."""
        rows = amended_rows(PLANNED)
        self.assertEqual((rows[2]["scope_before"], rows[2]["scope"]), (2, 4))
        self.assertEqual((rows[3]["scope_before"], rows[3]["scope"]), (4, 5))

    def test_a_planned_phase_with_no_task_line_is_annotated_and_draws_no_step(self):
        """Phase 7 has no task, so the heading has nothing to date: the point
        stands, holds its scope and says why. Phase 2, now planned by no entry,
        is counted from before the changelog began."""
        rows = amended_rows(PLANNED.replace("**Phase 2 planned**", "**Phase 7 planned**"))
        self.assertEqual(rows[2]["planned"], ["7"])
        self.assertEqual([r["scope"] for r in rows], [4, 4, 4, 5])
        self.assertIn("Phase 7 is planned here and has no task line, so no step is drawn",
                      rows[2]["gap"])

    def test_a_phase_planned_twice_keeps_its_step_where_it_was_first_drawn(self):
        again = PLANNED.replace(PLAN_ENTRY, "### 2026-01-15 — **Phase 2 planned**: "
                                "again\n\n" + PLAN_ENTRY)
        rows = amended_rows(again)
        self.assertEqual([r["scope"] for r in rows], [2, 2, 4, 4, 5])
        self.assertIn("Phase 2 is planned again here; its step is drawn where it was "
                      "first planned", rows[3]["gap"])

    def test_a_planned_step_is_labelled_and_listed_with_the_amendment_steps(self):
        """The label is the step the point carries, as an amendment's is, and
        the steps line lists both kinds in the order they landed."""
        rows = amended_rows(PLANNED)
        self.assertEqual(tracker.axis_labels(rows), ["01-01", "01-02", "Phase 2", "A-1"])
        body = tracker.chart_mermaid(rows)
        self.assertIn('"Phase 2"', body)
        self.assertIn("**Scope at each step:** Phase 2 planned: 2 → 4 (+2) · "
                      "A-1: 4 → 5 (+1)", body)
        marked = [line for line in tracker.chart_ascii(rows).split("\n")
                  if line.rstrip().endswith("Phase 2 planned")]
        self.assertEqual(len(marked), 1)
        self.assertEqual(marked[0].split()[:4], ["2026-01-10", "2", "2", "4"])

    def test_a_restructured_target_beside_its_planned_phase_steps_the_scope_once(self):
        """A target's open work becomes a phase with a *Phase N planned* entry,
        and the run's own entry, its last write, sits above it. `lint` passes
        both, and the scope steps at the planned one alone - whatever the
        target's path holds, a task id or a version among it."""
        for target in ("notes/roadmap.md", "docs/2.1-plan.md", "docs/09-OPEN-QUESTIONS.md"):
            with self.subTest(target=target):
                text = PLANNED.replace(PLAN_ENTRY, "### 2026-01-10 — **Restructured** `%s`: its "
                                       "open work is phase 2\n\n%s" % (target, PLAN_ENTRY))
                self.assertIn("**Restructured** `%s`" % target, text)
                self.assertEqual([str(f) for f in tracker.lint(text, ASCII_README)
                                  if f.severity == "error"], [])
                rows = amended_rows(text)
                self.assertEqual([r["planned"] for r in rows], [[], [], ["2"], []])
                self.assertEqual([r["scope"] for r in rows], [2, 2, 4, 5])
                self.assertEqual(rows, amended_rows(PLANNED))

    def test_an_entry_that_plans_a_phase_and_applies_or_closes_is_one_point(self):
        """One entry, one point, one step: the phase and the amendment applied
        inside the plan's entry land together; so do the phase and a task
        closed in a heading that names both."""
        both = PLANNED.replace(
            "### 2026-01-20 — **A-1 applied**: one more task in phase 2\n\n", "").replace(
            "- **Two tasks, and no existing one changes.**",
            "- **A-1 applied:** one more task in phase 2")
        rows = amended_rows(both)
        self.assertEqual([(r["applied"], r["planned"]) for r in rows],
                         [([], []), ([], []), (["A-1"], ["2"])])
        self.assertEqual([r["scope"] for r in rows], [2, 2, 5])
        self.assertIn("A-1 + Phase 2 planned: 2 → 5 (+3)", tracker.chart_mermaid(rows))
        closing = PLANNED.replace(
            "### 2026-01-02 — **1.2** done: the second\n\n", "").replace(
            "**Phase 2 planned**: the second phase",
            "**Phase 2 planned**, and **1.2** done: the second phase")
        rows = amended_rows(closing)
        self.assertEqual([r["done"] for r in rows], [1, 2, 2])
        self.assertEqual([r["scope"] for r in rows], [2, 4, 5])
        self.assertEqual(tracker.axis_labels(rows), ["01-01", "01-10", "A-1"])
        self.assertIn("Phase 2 planned at 01-10: 2 → 4 (+2)", tracker.chart_mermaid(rows))

    def test_the_worked_example_steps_where_its_amendment_landed(self):
        """The example applies A-1 in a bullet inside 2.6's entry, adding 2.6
        and 2.7 and cancelling 2.1 - so its scope is 11, then 12. It ships, so
        this runs on a clone without this repository's own plan set."""
        text = tracker.read(os.path.join(EXAMPLE_PLAN_SET, "10-PROGRESS-TRACKER.md"))
        readme = tracker.read(os.path.join(EXAMPLE_PLAN_SET, "00-README.md"))
        tasks = tracker.parse_tasks(text, tracker.parse_declaration(readme))[0]
        rows = tracker.series(tasks, text)
        self.assertEqual([r["applied"] for r in rows], [[], ["A-1"], []])
        self.assertEqual([r["scope"] for r in rows], [11, 12, 12])
        self.assertEqual([r["gap"] for r in rows], [None, None, None])

    def test_a_gap_is_annotated_never_interpolated(self):
        bad = CHANGELOG.replace("**1.3** done:", "**9.9** done:")
        tasks = tracker.parse_tasks(bad, tracker.parse_declaration(ASCII_README))[0]
        rows = tracker.series(tasks, bad)
        self.assertIsNotNone(rows[-1]["gap"])
        self.assertEqual(rows[-1]["done"], rows[-2]["done"])

    def test_the_mermaid_block_names_its_gaps(self):
        bad = CHANGELOG.replace("**1.3** done:", "**9.9** done:")
        tasks = tracker.parse_tasks(bad, tracker.parse_declaration(ASCII_README))[0]
        body = tracker.chart_mermaid(tracker.series(tasks, bad))
        self.assertIn("xychart-beta", body)
        self.assertIn("Gaps, annotated rather than interpolated", body)

    def test_the_worked_examples_application_names_a_record_with_a_blend_table(self):
        """The example applies its one amendment in a bullet, the shape its
        chunk wrote; lint reads it with chart's reader and finds the record. It
        ships, so this runs on a clone too."""
        text = tracker.read(os.path.join(EXAMPLE_PLAN_SET, "10-PROGRESS-TRACKER.md"))
        readme = tracker.read(os.path.join(EXAMPLE_PLAN_SET, "00-README.md"))
        known = set(t.id for t in tracker.parse_tasks(
            text, tracker.parse_declaration(readme))[0])
        self.assertEqual([p["refs"] for p in tracker.changelog_points(text) if p["refs"]],
                         [["A-1"]])
        self.assertEqual([str(f) for f in tracker.lint_applications(text, known)], [])

    def test_by_phase_is_a_different_view_from_over_time(self):
        out = tracker.chart_by_phase(self.tasks)
        self.assertIn("phase", out)
        self.assertIn("3/3", out)


def applied(findings):
    """(rule, where, the amendment named) for each application finding."""
    return sorted((f.rule, f.where, f.message.split()[0]) for f in findings
                  if f.rule.startswith("applied-"))


class TestApplications(unittest.TestCase):
    """An amendment reaches the changelog as its own `A-<n> applied` heading or
    as a bullet inside the entry that applied it. Either way `chart` draws its
    step from the record's blend table, so an application naming no record, a
    record with no table holding a row, or a second application is a step drawn
    wrong - and a machine can be sure of each, so each is an error."""

    def test_an_application_naming_no_record_fails(self):
        self.assertEqual(applied(tracker.lint(AMENDED, ASCII_README)), [])
        renamed = AMENDED.replace("**A-2 applied**", "**A-7 applied**")
        self.assertEqual(applied(tracker.lint(renamed, ASCII_README)),
                         [("applied-no-record", "2026-01-20", "A-7")])

    def test_an_application_whose_record_has_no_blend_table_fails(self):
        no_table = AMENDED.replace(A1_TABLE, "")
        found = [f for f in tracker.lint(no_table, ASCII_README)
                 if f.rule.startswith("applied-")]
        self.assertEqual([(f.severity, f.rule, f.where) for f in found],
                         [("error", "applied-no-blend", "2026-01-10")])
        self.assertIn("A-1", found[0].message)

    def test_a_header_with_no_row_is_no_blend_table(self):
        """A header alone can step nothing - the same consequence as no table -
        so it fails the same way. The chart reads it as it always has."""
        header_only = AMENDED.replace(
            A1_TABLE, "| Added | Amended | Cancelled | Superseded |\n|---|---|---|---|\n")
        found = [f for f in tracker.lint(header_only, ASCII_README)
                 if f.rule.startswith("applied-")]
        self.assertEqual([(f.severity, f.rule, f.where) for f in found],
                         [("error", "applied-no-blend", "2026-01-10")])
        self.assertIn("A-1", found[0].message)
        self.assertIn("A-1's blend table has no row", amended_rows(header_only)[1]["gap"])

    def test_a_row_of_dashes_is_a_blend_table(self):
        """An amendment that moved nothing says so in a row of dashes, and that
        row is a table with a row."""
        dashes = AMENDED.replace("| 1.4 | — | — | — |", "| — | — | — | — |")
        self.assertNotEqual(dashes, AMENDED)
        self.assertEqual(applied(tracker.lint(dashes, ASCII_README)), [])

    def test_an_amendment_applied_twice_fails_where_it_is_applied_again(self):
        again = AMENDED.replace(
            "### 2026-02-02 — **1.3** done: the third",
            "### 2026-02-02 — **1.3** done: the third\n\n- **A-1 applied:** once more")
        found = [f for f in tracker.lint(again, ASCII_README) if f.rule == "applied-twice"]
        self.assertEqual([(f.severity, f.where) for f in found], [("error", "2026-02-02")])
        self.assertIn("A-1 is applied again here, first applied on 2026-01-10",
                      found[0].message)

    def test_a_bullet_application_is_checked_as_a_heading_is(self):
        """The worked example's shape: `**A-<n> applied:**` inside the entry of
        the chunk that applied it."""
        both = PLANNED.replace(
            "### 2026-01-20 — **A-1 applied**: one more task in phase 2\n\n", "").replace(
            "- **Two tasks, and no existing one changes.**",
            "- **A-1 applied:** one more task in phase 2")
        self.assertEqual(applied(tracker.lint(both, ASCII_README)), [])
        orphaned = both.replace("### A-1 — one more task", "### A-9 — one more task")
        self.assertEqual(applied(tracker.lint(orphaned, ASCII_README)),
                         [("applied-no-record", "2026-01-10", "A-1")])

    def test_records_filed_in_their_own_file_are_read(self):
        """Where the register is not folded, its records are in `12`, under
        `##` headings - and an application finds them there, as chart does."""
        head, rest = AMENDED.split("## Amendments")
        records, changelog = rest.split("## Changelog")
        records = records.replace("### A-", "## A-")
        text = head + "## Changelog" + changelog
        self.assertEqual(applied(tracker.lint(text, ASCII_README, records_text=records)), [])
        self.assertEqual([r for r, _, _ in applied(tracker.lint(text, ASCII_README))],
                         ["applied-no-record"] * 3)


LEGEND_README = ASCII_README + """
| State | Glyph | Means |
|---|:---:|---|
| `todo` | `[ ]` | not started |
| `done` | `[x]` | verified complete |
"""

ASCII_TRACKER = tracker_text(
    "- [ ] **1.1** a todo task.",
    "  - **Deps:** —",
    "- [x] **1.2** a done task. _(as built.)_",
    "  - **Deps:** 1.1",
)


def wave_tasks(*lines):
    text = tracker_text(*lines)
    return tracker.parse_tasks(text, tracker.parse_declaration(ASCII_README))[0]


class TestWriteScopes(unittest.TestCase):
    """When the disjointness test is unsure it must report a conflict, never a
    clearance: a false conflict costs one serialised task, a false clearance
    costs a lost write."""

    def test_a_glob_truncates_to_its_literal_prefix(self):
        self.assertEqual(tracker.scope_tokens("`src/billing/**`"), ("src", "billing"))
        self.assertEqual(tracker.scope_tokens("src/*.py"), ("src",))

    def test_a_doc_section_is_a_path_into_a_doc(self):
        self.assertEqual(tracker.scope_tokens("05 \u00a74"), ("05", "\u00a74"))
        self.assertEqual(tracker.scope_tokens("05"), ("05",))

    def test_a_directory_contains_a_file_under_it(self):
        self.assertTrue(tracker.conflicts([("src", "billing")],
                                          [("src", "billing", "refund.py")]))

    def test_a_whole_doc_contains_one_of_its_sections(self):
        self.assertTrue(tracker.conflicts([("05",)], [("05", "\u00a74")]))

    def test_siblings_are_disjoint(self):
        self.assertFalse(tracker.conflicts([("src", "a")], [("src", "b")]))

    def test_a_dash_is_the_absence_of_a_scope_not_a_narrow_one(self):
        tasks = wave_tasks("- [ ] **1.1** x.", "  - **Deps:** \u2014 \u00b7 **Writes:** \u2014")
        self.assertIsNone(tracker.write_scope(tasks[0]))


def task(tid, deps="\u2014", read=None, writes=None, glyph=" "):
    """One task line and its annotations, for the chunk fixtures."""
    ann = "**Deps:** %s" % deps
    if read is not None:
        ann += " \u00b7 **Read:** %s" % read
    if writes is not None:
        ann += " \u00b7 **Writes:** %s" % writes
    return ["- [%s] **%s** t." % (glyph, tid), "  - " + ann]


def cut(*specs, **kw):
    """The member lists of the startable chunks, in order."""
    lines = [line for spec in specs for line in spec]
    return [ch.members for ch in tracker.chunks(wave_tasks(*lines), **kw)]


class TestChunks(unittest.TestCase):
    """A chunk is one to three open tasks that share context, startable only
    when every open dependency of its members lies inside it. What joins tasks,
    strongest first: a dependency, intersecting `Writes:`, a shared `Read:`
    entry; a tie goes to the lower id."""

    def test_a_chain_longer_than_three_is_cut_from_its_startable_end(self):
        chain = cut(task("1.1"), task("1.2", "1.1"), task("1.3", "1.2"), task("1.4", "1.3"))
        self.assertEqual(chain, [["1.1", "1.2", "1.3"]])

    def test_the_chain_is_cut_from_its_startable_end_whatever_the_ids(self):
        """Ids say nothing about order: 1.5 is the end that can start."""
        chain = cut(task("1.1", "1.3"), task("1.2", "1.5"), task("1.3", "1.2"), task("1.5"))
        self.assertEqual(chain, [["1.5", "1.2", "1.3"]])

    def test_a_fan_out(self):
        """2.28 and 2.30 each depend only on 2.27, so one worker reads 2.27's
        context once for all three."""
        fan = tracker.chunks(wave_tasks(*(task("2.27") + task("2.28", "2.27")
                                          + task("2.30", "2.27"))))
        self.assertEqual([ch.members for ch in fan], [["2.27", "2.28", "2.30"]])
        self.assertEqual(fan[0].reason, "a fan-out: 2.27 \u2192 2.28, 2.30")

    def test_a_fan_in_brings_the_dependency_it_still_lacks(self):
        """1.1 and 1.2 can both start; 1.3 needs both, so it comes with the
        one its seed's chunk lacks."""
        fan = tracker.chunks(wave_tasks(*(task("1.1") + task("1.2")
                                          + task("1.3", "1.1, 1.2"))))
        self.assertEqual([ch.members for ch in fan], [["1.1", "1.2", "1.3"]])
        self.assertEqual(fan[0].reason, "a fan-in: 1.1, 1.2 \u2192 1.3")

    def test_a_task_is_not_cut_while_an_open_dependency_lies_outside_its_chunk(self):
        """1.2 needs 1.1 and 1.5, and 1.5 needs a chain of two more: no chunk
        of three holds them all, so 1.2 waits rather than reaching a worker
        that would wait on another."""
        got = cut(task("1.1"), task("1.2", "1.1, 1.5"), task("1.3"),
                  task("1.4", "1.3"), task("1.5", "1.4"))
        self.assertEqual(got, [["1.1"], ["1.3", "1.4", "1.5"]])
        self.assertNotIn("1.2", [m for ch in got for m in ch])

    def test_an_open_dependency_in_another_phase_keeps_a_task_out(self):
        got = cut(task("1.1"), task("2.1", "1.1"), task("2.2"), phase=2)
        self.assertEqual(got, [["2.2"]])

    def test_a_dependency_beats_a_shared_read_for_a_contested_task(self):
        """1.4 shares a `Read:` with 1.1 and depends on 1.3. Taken by its
        reading it would drag 1.3 into 1.1's chunk and strand 1.2; taken by
        its dependency, both chains stay whole."""
        read = "[05 \u00a74](05-PUBLIC-SURFACE.md#billing) (x)"
        got = cut(task("1.1", read=read), task("1.2", "1.1"), task("1.3"),
                  task("1.4", "1.3", read=read))
        self.assertEqual(got, [["1.1", "1.2"], ["1.3", "1.4"]])

    def test_a_shared_read_entry_joins(self):
        got = tracker.chunks(wave_tasks(*(
            task("1.1", read="[orchestration.md \u00a74](../references/orchestration.md) (x)")
            + task("1.2", read="[orchestration.md \u00a74](../references/orchestration.md) (y)")
            + task("1.3", read="[orchestration.md \u00a71](../references/orchestration.md) (x)"))))
        self.assertEqual([ch.members for ch in got], [["1.1", "1.2"], ["1.3"]])
        self.assertEqual(got[0].reason, "one Read: section: orchestration.md \u00a74")
        self.assertEqual(got[1].reason,
                         "on its own \u2014 shares context with no other open task here")

    def test_a_backticked_path_joins_and_one_inside_a_parenthesis_does_not(self):
        self.assertEqual(cut(task("1.1", read="`references/preflight.md` (x)"),
                             task("1.2", read="`references/preflight.md` (y)")),
                         [["1.1", "1.2"]])
        self.assertEqual(cut(task("1.1", read="[a](a.md) (the `docs/_prior/` rule)"),
                             task("1.2", read="[b](b.md) (the `docs/_prior/` rule)")),
                         [["1.1"], ["1.2"]])

    def test_a_register_as_a_whole_never_joins_and_one_record_does(self):
        """Two tasks citing the decision register cite different decisions;
        two citing one record share its context."""
        for whole in ("[10 \u00a7Decisions](10-PROGRESS-TRACKER.md#decision-register) (x)",
                      "[10 \u00a7Questions](10-PROGRESS-TRACKER.md#open-questions) (x)",
                      "[08](08-TRACEABILITY.md) (x)", "[09](09-OPEN-QUESTIONS.md) (x)",
                      "[13](13-DEFERRALS.md) (x)"):
            self.assertEqual(cut(task("1.1", read=whole), task("1.2", read=whole)),
                             [["1.1"], ["1.2"]], whole)
        for record in ("[10 \u00a7D-39](10-PROGRESS-TRACKER.md#d-39) (x)",
                       "[10 \u00a7Q10](10-PROGRESS-TRACKER.md#q10) (x)",
                       "[13 \u00a7DEF-5](13-DEFERRALS.md#def-5) (x)",
                       "[10 \u00a7A-21](10-PROGRESS-TRACKER.md#a-21) (x)"):
            self.assertEqual(cut(task("1.1", read=record), task("1.2", read=record)),
                             [["1.1", "1.2"]], record)

    def test_intersecting_writes_join(self):
        """They would run in sequence anyway, so one worker runs them."""
        got = tracker.chunks(wave_tasks(*(task("1.1", writes="`src/a/**`")
                                          + task("1.2", writes="`src/a/thing.py`")
                                          + task("1.3", writes="05 \u00a74"))))
        self.assertEqual([ch.members for ch in got], [["1.1", "1.2"], ["1.3"]])
        self.assertEqual(got[0].reason, "one write scope: `src/a/thing.py`")

    def test_an_undeclared_scope_is_never_a_join(self):
        self.assertEqual(cut(task("1.1", writes="`src/a/**`"), task("1.2")),
                         [["1.1"], ["1.2"]])

    def test_a_tie_goes_to_the_lower_id(self):
        """1.3 reads what 1.1 and 1.2 each read, and room is left for it in
        only one of their chunks: it joins the chunk whose first id is lower."""
        got = cut(task("1.1", read="`x.md` (x)"), task("1.2", read="`y.md` (y)"),
                  task("1.3", read="`x.md` (x), `y.md` (y)"),
                  task("1.4", "1.1"), task("1.5", "1.2"))
        self.assertEqual(got, [["1.1", "1.3", "1.4"], ["1.2", "1.5"]])

    def test_done_and_cancelled_tasks_are_never_cut(self):
        self.assertEqual(cut(task("1.1", glyph="x"), task("1.2", "1.1"), task("1.3", glyph="-")),
                         [["1.2"]])

    def test_the_same_tracker_always_cuts_the_same_chunks(self):
        """Determinism is the property the flow generator rests on: two runs,
        the task lines in either order, and two hash seeds all agree."""
        specs = [task("1.1", read="`x.md` (x)"), task("1.2", "1.1"), task("1.3", read="`x.md` (x)"),
                 task("1.4", "1.3, 1.5"), task("1.5", writes="`src/a`"),
                 task("1.6", writes="`src/a/b`"), task("1.7", read="`x.md` (x)")]
        once = cut(*specs)
        self.assertEqual(once, [["1.1", "1.2", "1.7"], ["1.3", "1.5", "1.4"], ["1.6"]])
        self.assertEqual(cut(*specs), once)
        self.assertEqual(cut(*reversed(specs)), once)
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        os.makedirs(os.path.join(folder, "docs"))
        for name, body in (("00-README.md", ASCII_README), ("10-PROGRESS-TRACKER.md",
                           tracker_text(*[line for spec in specs for line in spec]))):
            with open(os.path.join(folder, "docs", name), "w", encoding="utf-8") as fh:
                fh.write(body)
        outputs = []
        for seed in ("1", "2"):
            env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONIOENCODING="utf-8")
            outputs.append(subprocess.run([sys.executable, SCRIPT, "wave"], cwd=folder, env=env,
                                          stdout=subprocess.PIPE, encoding="utf-8").stdout)
        self.assertEqual(outputs[0], outputs[1])
        self.assertIn("1. 1.1, 1.2, 1.7", outputs[0])


class TestWave(unittest.TestCase):
    """Every startable chunk, each marked together - every member's `Writes:`
    declared and disjoint from the together chunks before it - or alone."""

    def test_disjoint_chunks_run_together(self):
        got = tracker.wave(wave_tasks(*(task("1.1", writes="`src/a/**`")
                                        + task("1.2", writes="`src/b/**`"))))
        self.assertEqual([(ch.members, ch.together) for ch in got],
                         [(["1.1"], True), (["1.2"], True)])

    def test_an_undeclared_scope_keeps_its_chunk_alone(self):
        """The safe default. Reading an absent annotation as `writes nothing`
        would make switching concurrency on silently reinterpret every task
        line already in the tracker."""
        got = tracker.wave(wave_tasks(*(task("1.1", writes="`src/a/**`") + task("1.2"))))
        self.assertTrue(got[0].together)
        self.assertFalse(got[1].together)
        self.assertEqual(got[1].why, "no Writes: on 1.2")

    def test_one_undeclared_member_keeps_the_whole_chunk_alone(self):
        got = tracker.wave(wave_tasks(*(task("1.1", writes="`src/a/**`")
                                        + task("1.2", "1.1"))))
        self.assertEqual([ch.members for ch in got], [["1.1", "1.2"]])
        self.assertEqual(got[0].why, "no Writes: on 1.2")

    def test_a_scope_intersecting_a_full_chunk_runs_alone_and_names_it(self):
        """1.4 would join 1.1's chunk by its scope, but that chunk is full of
        its own chain - so it runs alone, and says which chunk it collides with.
        A doc section collides with its doc as a directory does with a file."""
        got = tracker.wave(wave_tasks(*(
            task("1.1", writes="05") + task("1.2", "1.1", writes="`src/b`")
            + task("1.3", "1.2", writes="`src/c`") + task("1.4", writes="05 \u00a74"))))
        self.assertEqual([ch.members for ch in got], [["1.1", "1.2", "1.3"], ["1.4"]])
        self.assertTrue(got[0].together)
        self.assertFalse(got[1].together)
        self.assertEqual(got[1].why, "its Writes: intersect chunk 1 (1.1)")

    def test_the_phase_filter(self):
        got = tracker.wave(wave_tasks(*(task("1.1", writes="`src/a/**`")
                                        + task("2.1", writes="`src/b/**`"))), phase=2)
        self.assertEqual([ch.members for ch in got], [["2.1"]])

    def test_the_command_marks_together_and_alone(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        os.makedirs(os.path.join(folder, "docs"))
        lines = (task("1.1", writes="`src/a`") + task("1.2", "1.1", writes="`src/b`")
                 + task("1.3") + task("2.1", writes="`src/a/x.py`") + task("2.2", writes="`src/z`")
                 + task("2.3", "2.2", writes="`src/y`") + task("2.4", "2.3", writes="`src/w`"))
        for name, body in (("00-README.md", ASCII_README),
                           ("10-PROGRESS-TRACKER.md", tracker_text(*lines))):
            with open(os.path.join(folder, "docs", name), "w", encoding="utf-8") as fh:
                fh.write(body)

        def run(*argv):
            return subprocess.run([sys.executable, SCRIPT, "wave"] + list(argv), cwd=folder,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  encoding="utf-8", errors="replace").stdout

        out = run()
        self.assertIn("startable chunks (3):", out)
        self.assertIn("  1. 1.1, 1.2, 2.1\n     cut:  a chain: 1.1 \u2192 1.2; "
                      "one write scope: `src/a/x.py`\n     runs: together \u2014 writes "
                      "src/a, src/b, src/a/x.py", out)
        self.assertIn("  2. 1.3\n", out)
        self.assertIn("     runs: alone \u2014 no Writes: on 1.3", out)
        self.assertIn("  3. 2.2, 2.3, 2.4\n     cut:  a chain: 2.2 \u2192 2.3 \u2192 2.4\n"
                      "     runs: together", out)
        self.assertIn("together (2): chunk 1, chunk 3", out)
        self.assertNotIn("tracker state", out)
        out = run("--phase", "1")
        self.assertIn("startable chunks in phase 1 (2):", out)
        self.assertIn("together (1): chunk 1", out)

    def test_this_repository_lists_every_chunk_alone_and_says_why(self):
        """No task here carries a Writes: annotation, so every chunk is listed
        and each runs alone - the honest answer, not an empty wave."""
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        docs = PLAN_SET
        text = tracker.read(os.path.join(docs, "10-PROGRESS-TRACKER.md"))
        decl = tracker.parse_declaration(tracker.read(os.path.join(docs, "00-README.md")))
        tasks, _ = tracker.parse_tasks(text, decl)
        got = tracker.wave(tasks)
        self.assertTrue(got)
        self.assertTrue(all(1 <= len(ch.members) <= 3 for ch in got))
        self.assertEqual([ch for ch in got if ch.together], [])
        self.assertTrue(all(ch.why.startswith("no Writes:") for ch in got))
        listed = [m for ch in got for m in ch.members]
        self.assertEqual(len(listed), len(set(listed)))
        self.assertTrue(set(tracker.startable(tasks)) <= set(listed))


class TestChunkPrompt(unittest.TestCase):
    """The prompt hands a worker the task's own lines, under a heading that says
    *as written*. A line rebuilt from what was parsed lost the note block, so an
    amended task read as it stood before its amendment - and nothing raised."""

    MARK = ("**Amended [A-1](#a-1):** + the refund's reason is stored, and shown on the "
            "receipt; \u2212 the e-mail.")

    def plan(self, *lines):
        """A plan directory holding these task lines."""
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        for name, body in (("00-README.md", ASCII_README),
                           ("10-PROGRESS-TRACKER.md", tracker_text(*lines))):
            with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
                fh.write(body)
        return folder

    def prompt(self, docs, *ids):
        proc = subprocess.run([sys.executable, SCRIPT, "--docs", docs, "chunk"] + list(ids),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8")
        self.assertEqual(proc.stderr, "")
        return proc.stdout

    def as_written(self, prompt):
        """The lines the prompt prints as the tasks'."""
        return prompt.split("## The tasks, as written\n\n", 1)[1].split(
            "\n\n**Deps check.**", 1)[0].split("\n")

    def assertPrintedAsWritten(self, *lines):
        ids = [line.split("**")[1] for line in lines if line.startswith("- [")]
        self.assertEqual(self.as_written(self.prompt(self.plan(*lines), *ids)), list(lines))

    def test_an_amended_tasks_mark_is_in_its_prompt_word_for_word(self):
        lines = ["- [ ] **1.1** the refund endpoint. _(%s)_" % self.MARK,
                 "  - **Deps:** \u2014 \u00b7 **Read:** [05](05.md#refunds) (the envelope)"]
        self.assertIn(self.MARK, self.prompt(self.plan(*lines), "1.1"))
        self.assertPrintedAsWritten(*lines)

    def test_a_line_holding_two_note_blocks_is_printed_whole(self):
        """The parser reads the second block's mark as the tail of the first's,
        so a prompt built from the marks it found would still lose one."""
        self.assertPrintedAsWritten(
            "- [ ] **1.1** the refund endpoint. _(%s)_ _(**Amended [A-2](#a-2):** + deps on "
            "1.2.)_" % self.MARK,
            "  - **Deps:** \u2014 \u00b7 **Read:** [05](05.md#refunds) (the envelope)")

    def test_an_annotation_line_keeps_the_order_it_was_written_in(self):
        self.assertPrintedAsWritten(
            "- [ ] **1.1** the refund endpoint.",
            "  - **Deps:** \u2014 \u00b7 **Read:** [05](05.md#refunds) (the envelope) \u00b7 "
            "**Gates:** +unit \u00b7 **Blast:** refunds \u00b7 **Rollback:** the flag")

    def test_a_task_with_no_annotation_line_prints_its_own_line_alone(self):
        """`lint` fails such a line; the prompt neither invents an empty
        annotation for it nor takes the line that follows for one."""
        self.assertPrintedAsWritten(
            "- [ ] **1.1** the refund endpoint.",
            "- [ ] **1.2** the receipt.", "  - **Deps:** 1.1")

    def assertEveryTaskAsItsFileHasIt(self, docs):
        text = tracker.read(os.path.join(docs, "10-PROGRESS-TRACKER.md"))
        decl = tracker.parse_declaration(tracker.read(os.path.join(docs, "00-README.md")))
        tasks, problems = tracker.parse_tasks(text, decl)
        self.assertEqual(problems, [])
        self.assertTrue([t for t in tasks if t.amendments])
        lines, expected = text.split("\n"), []
        for t in tasks:
            expected += lines[t.line_no - 1:t.line_no + 1]
        printed = self.as_written(self.prompt(docs, *[t.id for t in tasks]))
        self.assertEqual(len(printed), len(expected))
        self.assertEqual([want[:60] for got, want in zip(printed, expected) if got != want], [])

    def test_every_task_of_the_worked_example_is_printed_as_its_file_has_it(self):
        self.assertEveryTaskAsItsFileHasIt(EXAMPLE_PLAN_SET)

    def test_every_task_of_this_repository_is_printed_as_its_file_has_it(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        self.assertEveryTaskAsItsFileHasIt(PLAN_SET)


class TestThemeConversion(unittest.TestCase):
    """The one writing path in the toolchain: it re-renders, and invents nothing."""

    def test_retheme_is_pure(self):
        readme, trk, _ = tracker.retheme(ASCII_TRACKER, ASCII_README, "emoji")
        self.assertNotEqual(trk, ASCII_TRACKER)
        self.assertNotEqual(readme, ASCII_README)
        self.assertIn("- [ ] **1.1**", ASCII_TRACKER)      # the input is untouched

    def test_a_longhand_declaration_is_not_an_override(self):
        """ASCII_README spells out all five ascii values under `theme: ascii`.
        Treating those as overrides would make `--set` a no-op on the
        commonest shape of declaration there is."""
        readme, trk, rep = tracker.retheme(ASCII_TRACKER, ASCII_README, "emoji")
        self.assertEqual(rep["kept"], {})
        self.assertIn("- [⬜] **1.1**", trk)
        self.assertIn("- [✅] **1.2**", trk)
        self.assertIn('todo:       "[⬜]"', readme)

    def test_a_genuine_override_survives_and_is_reported(self):
        text = ASCII_README.replace('done:       "[x]"', 'done:       "[+]"')
        readme, trk, rep = tracker.retheme(ASCII_TRACKER, text, "emoji")
        self.assertEqual(sorted(rep["kept"]), ["done"])
        self.assertIn("- [⬜] **1.1**", trk)
        self.assertIn("- [+] **1.2**", trk)
        self.assertIn('done:       "[+]"', readme)

    def test_the_declaration_moves_with_the_tracker(self):
        """A tracker converted against a declaration that still names the old
        theme is the half-converted state lint exists to catch, manufactured
        by the tool asked to prevent it."""
        readme, _, rep = tracker.retheme(ASCII_TRACKER, ASCII_README, "emoji")
        self.assertIn("theme: emoji", readme)
        self.assertTrue(rep["readme_changed"] and rep["tracker_changed"])

    def test_the_legend_table_is_rewritten_too(self):
        readme, _, _ = tracker.retheme(ASCII_TRACKER, LEGEND_README, "emoji")
        self.assertIn("| `todo` | `[⬜]` | not started |", readme)
        self.assertIn("| `done` | `[✅]` | verified complete |", readme)

    def test_a_mixed_tracker_is_repaired_in_one_pass(self):
        """The file that most needs converting is the half-converted one, so
        the source map knows both shipped themes and not only the declared."""
        mixed = ASCII_TRACKER.replace("- [x] **1.2**", "- [✅] **1.2**")
        self.assertIn("mixed-theme", rules(tracker.lint(mixed, ASCII_README)))
        readme, trk, _ = tracker.retheme(mixed, ASCII_README, "emoji")
        after = rules(tracker.lint(trk, readme))
        self.assertNotIn("mixed-theme", after)
        self.assertNotIn("unknown-glyph", after)

    def test_an_unknown_glyph_is_left_alone_and_reported(self):
        """A converter that guesses is a converter that corrupts."""
        odd = ASCII_TRACKER.replace("- [ ] **1.1**", "- [@] **1.1**")
        _, trk, rep = tracker.retheme(odd, ASCII_README, "emoji")
        self.assertEqual(rep["unknown"], [("1.1", "[@]")])
        self.assertIn("- [@] **1.1**", trk)

    def test_converting_to_the_declared_theme_changes_nothing(self):
        _, trk, rep = tracker.retheme(ASCII_TRACKER, ASCII_README, "ascii")
        self.assertEqual(trk, ASCII_TRACKER)
        self.assertEqual(rep["converted"], {})


class ThemeInvarianceContract(object):
    """A tracker renders and parses identically under any declared
    theme. Asserted against a real plan set, not a fixture. Not a TestCase on
    its own: each subclass names the set and a floor on its task count, so a
    parse that found nothing cannot pass as a round trip."""

    plan_set = None
    at_least = None

    def setUp(self):
        self.tracker_text = tracker.read(
            os.path.join(self.plan_set, "10-PROGRESS-TRACKER.md"))
        self.readme = tracker.read(os.path.join(self.plan_set, "00-README.md"))
        self.records = tracker.separate_records(self.plan_set)

    def states(self, trk, readme):
        tasks, problems = tracker.parse_tasks(trk, tracker.parse_declaration(readme))
        return [(t.id, t.state) for t in tasks], problems

    def test_both_themes_parse_to_the_same_states(self):
        before, p1 = self.states(self.tracker_text, self.readme)
        readme, trk, _ = tracker.retheme(self.tracker_text, self.readme, "emoji")
        after, p2 = self.states(trk, readme)
        self.assertEqual(before, after)
        self.assertEqual(p1, p2)
        self.assertGreaterEqual(len(after), self.at_least)

    def test_the_converted_set_lints_clean(self):
        readme, trk, _ = tracker.retheme(self.tracker_text, self.readme, "emoji")
        errors = [str(f) for f in tracker.lint(trk, readme, records_text=self.records)
                  if f.severity == "error"]
        self.assertEqual(errors, [])

    def test_the_round_trip_is_byte_identical(self):
        readme, trk, _ = tracker.retheme(self.tracker_text, self.readme, "emoji")
        back_readme, back_trk, _ = tracker.retheme(trk, readme, "ascii")
        self.assertEqual(back_trk, self.tracker_text)
        self.assertEqual(back_readme, self.readme)


class TestThemeInvariance(ThemeInvarianceContract, unittest.TestCase):
    """This repository's own plan set, the one the floor of 90 was set
    against. Skips on a clone without it."""

    plan_set = PLAN_SET
    at_least = 90

    def setUp(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        ThemeInvarianceContract.setUp(self)


class TestThemeInvarianceOnTheWorkedExample(ThemeInvarianceContract, unittest.TestCase):
    """The worked example ships, so this is the theme-invariance evidence a
    clone can re-run. **Its floor is 13 because the example holds 13 tasks**,
    not because 13 was judged enough: a smaller set is a weaker round trip, and
    the test below is what keeps it from being a trivial one."""

    plan_set = EXAMPLE_PLAN_SET
    at_least = 13

    def test_the_round_trip_crosses_four_states(self):
        """A round trip through one glyph says nothing about the other four.
        The example carries todo, unverified, done and cancelled; only
        `active` is absent, because a finished example has nothing in flight."""
        before, _ = self.states(self.tracker_text, self.readme)
        self.assertGreaterEqual(len(set(s for _, s in before)), 4)


class TestThisRepository(unittest.TestCase):
    """The tracker is its own first customer. Skips on a clone without this
    repository's own plan set."""

    def setUp(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        docs = PLAN_SET
        self.tracker_text = tracker.read(os.path.join(docs, "10-PROGRESS-TRACKER.md"))
        self.readme = tracker.read(os.path.join(docs, "00-README.md"))
        # The amendment records, wherever this plan keeps them: a `12` of their
        # own, or nothing where they are folded into the tracker.
        self.records = tracker.separate_records(docs)

    def test_the_real_tracker_parses(self):
        tasks, problems = tracker.parse_tasks(
            self.tracker_text, tracker.parse_declaration(self.readme))
        self.assertGreaterEqual(len(tasks), 90)
        self.assertEqual(problems, [])
        self.assertTrue(all(t.state is not None for t in tasks))

    def test_the_generated_critical_path_matches_the_longest_chain_block(self):
        """The hand-written block either matches the derived one or it does
        not, and the mismatch is the expected finding while the block is
        written by hand. Every longest chain ends at the release task, and
        only there."""
        tasks, _ = tracker.parse_tasks(
            self.tracker_text, tracker.parse_declaration(self.readme))
        length, chains = tracker.longest_chains(tasks)
        self.assertEqual(length, 17)
        self.assertGreater(len(chains), 1)
        release = [t.id for t in tasks if t.title.startswith("Release")]
        self.assertEqual(sorted(set(c[-1] for c in chains)), release)

    def test_the_real_changelog_is_plottable(self):
        tasks, _ = tracker.parse_tasks(
            self.tracker_text, tracker.parse_declaration(self.readme))
        rows = tracker.series(tasks, self.tracker_text, self.records)
        self.assertGreaterEqual(len(rows), 20)
        self.assertEqual([r for r in rows if r["gap"]], [])
        self.assertEqual([r["done"] for r in rows],
                         sorted(r["done"] for r in rows))

    def test_the_real_scope_line_steps_at_each_amendment(self):
        """Against this plan's real history: the first plan wrote 90 tasks,
        and every step after it is read from the changelog - seven amendments'
        blend records, then the one phase `plan` added, dated by its planning
        entry rather than drawn from before the changelog began, then an
        eighth amendment. The changelog is append-only, so these nine steps
        stay true as later ones land."""
        tasks, _ = tracker.parse_tasks(
            self.tracker_text, tracker.parse_declaration(self.readme))
        rows = tracker.series(tasks, self.tracker_text, self.records)
        stepped = [r for r in rows if r["applied"] or r["planned"]]
        self.assertEqual(rows[0]["scope"], 90)
        self.assertEqual([(r["scope_before"], r["scope"]) for r in stepped[:9]],
                         [(90, 90), (90, 92), (92, 94), (94, 95), (95, 99),
                          (99, 105), (105, 104), (104, 113), (113, 127)])
        self.assertEqual([bool(r["planned"]) for r in stepped[:9]],
                         [False] * 7 + [True, False])
        self.assertEqual((stepped[7]["applied"], len(stepped[7]["planned"])), ([], 1))
        self.assertEqual([r for r in rows if not r["applied"] and not r["planned"]
                          and r["scope"] != r["scope_before"]], [])
        self.assertEqual(rows[-1]["scope"],
                         sum(1 for t in tasks if t.state != "cancelled"))

    def test_the_real_tracker_lints_clean_of_errors(self):
        errors = [f for f in tracker.lint(self.tracker_text, self.readme,
                                          records_text=self.records)
                  if f.severity == "error"]
        self.assertEqual([str(f) for f in errors], [])

    def test_every_real_application_names_a_record_with_a_blend_table(self):
        """This plan writes its applications as headings of their own, each
        once, each naming a record - folded or in a `12` of its own - that
        carries a blend table with at least one row."""
        tasks, _ = tracker.parse_tasks(
            self.tracker_text, tracker.parse_declaration(self.readme))
        refs = [r for p in tracker.changelog_points(self.tracker_text) for r in p["refs"]]
        self.assertGreaterEqual(len(refs), 8)
        self.assertEqual([str(f) for f in tracker.lint_applications(
            self.tracker_text, set(t.id for t in tasks), self.records)], [])

    def test_no_closed_line_is_warned_for_its_reading_list(self):
        """Lines closed without a reading list keep none, and are not reported:
        the warning is for work that can still be given one."""
        tasks, _ = tracker.parse_tasks(
            self.tracker_text, tracker.parse_declaration(self.readme))
        state = dict((t.id, t.state) for t in tasks)
        self.assertTrue([t for t in tasks if t.state not in tracker.OPEN_STATES
                         and "Read" not in t.annotations])
        warned = [f.where for f in tracker.lint(self.tracker_text, self.readme)
                  if f.rule == "no-read-list"]
        self.assertEqual([w for w in warned if state[w] not in tracker.OPEN_STATES], [])


# Every subcommand that reads the plan set, with the arguments it needs.
READERS = (["lint"], ["graph"], ["next"], ["impact", "1.1"], ["id", "1"],
           ["stats"], ["chunk", "1.1"], ["wave"], ["theme", "--set", "emoji"],
           ["chart"], ["unplanned"], ["pipeline"])


class TestWhereThereIsNoPlanSet(unittest.TestCase):
    """A public clone has no plan set when the repository withholds it, and
    neither has an adopter's repository before `bootstrap`. That is *nothing to
    check*, which a pipeline has to tell from a failed check, so it exits 66.
    Two plan sets is a question only the person can answer, so it exits 65. A
    directory `--docs` names that is there without a file every plan set has
    is a broken one, and it exits 1. **None may be a traceback** - that is red
    for the wrong reason, and it reads exactly like a check that failed.

    The script runs as a subprocess in a fresh temporary directory, so the
    search reads that directory and nothing here depends on this checkout."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def run_tracker(self, *argv):
        return subprocess.run([sys.executable, SCRIPT] + list(argv), cwd=self.dir,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")

    def write(self, rel, body):
        path = os.path.join(self.dir, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def assertOneSentence(self, proc, code, *words):
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(proc.returncode, code, proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(len(proc.stderr.splitlines()), 1, proc.stderr)
        self.assertNotIn(self.dir, proc.stderr)          # the path as given, never absolute
        for word in words:
            self.assertIn(word, proc.stderr)

    def plan_set(self, directory):
        self.write(directory + "/00-README.md", ASCII_README)
        self.write(directory + "/10-PROGRESS-TRACKER.md",
                   tracker_text("- [ ] **1.1** a.", "  - **Deps:** —"))

    def test_no_plan_set_found_is_nothing_to_check_with_a_code_of_its_own(self):
        self.assertOneSentence(self.run_tracker("lint"), 66,
                               "no plan set found here", "10-PROGRESS-TRACKER.md",
                               "nothing to check", "/kf:bootstrap", "--docs")

    def test_a_docs_directory_without_a_tracker_is_a_projects_own_docs(self):
        """Found by search, a `docs/` with no tracker in it is the project's own
        documentation - a site, an older plan - and not a broken plan set."""
        self.write("docs/index.md", "# Our documentation\n")
        self.write("docs/00-README.md", ASCII_README)
        for argv in READERS:
            with self.subTest(command=argv[0]):
                self.assertOneSentence(self.run_tracker(*argv), 66, "no plan set found")

    def test_only_a_top_level_directory_is_a_candidate(self):
        """The plan set is a top-level directory, so a tracker further down - a
        worked example, a template - is never the one read."""
        self.plan_set("examples/shop/docs")
        self.write("templates/docs/10-PROGRESS-TRACKER.md", "# 10\n")
        self.assertOneSentence(self.run_tracker("lint"), 66, "no plan set found")

    def test_a_plan_set_in_another_top_level_directory_is_found(self):
        """Beside a `docs/` that is the project's own, the plan set is read from
        the directory holding the tracker."""
        self.write("docs/index.md", "# Our documentation\n")
        self.plan_set("plan")
        proc = self.run_tracker("lint")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertIn("0 error(s)", proc.stdout)
        proc = self.run_tracker("chunk", "1.1")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertIn("`plan/10-PROGRESS-TRACKER.md`", proc.stdout)

    def test_two_plan_sets_are_named_and_neither_is_read(self):
        """A tracker in `docs/` does not end the search: every top-level
        directory is checked, `docs/` is named first and the rest in order, and
        the code is its own - neither a pass nor nothing to check."""
        for directory in ("zeta", "docs", "alpha"):
            self.plan_set(directory)
        expected = self.run_tracker("lint").stderr
        for argv in READERS:
            with self.subTest(command=argv[0]):
                proc = self.run_tracker(*argv)
                self.assertOneSentence(proc, 65, "3 plan sets found here", "--docs")
                self.assertEqual(proc.stderr, expected)
        names = [expected.index("'%s'" % d) for d in ("docs", "alpha", "zeta")]
        self.assertEqual(names, sorted(names), expected)

    def test_two_plan_sets_neither_in_docs_are_named_in_order(self):
        self.plan_set("plan-b")
        self.plan_set("plan-a")
        self.assertOneSentence(self.run_tracker("lint"), 65,
                               "2 plan sets found here, in 'plan-a' and 'plan-b'")

    def test_docs_names_one_outright_and_nothing_is_searched(self):
        self.plan_set("docs")
        self.plan_set("old-plan")
        for directory in ("docs", "old-plan"):
            with self.subTest(docs=directory):
                proc = self.run_tracker("--docs", directory, "lint")
                self.assertEqual((proc.returncode, proc.stderr), (0, ""))

    def test_every_command_that_reads_the_plan_set_says_the_same(self):
        """Fixed once, in the loader they share - so `graph` is not the one
        command still printing a traceback."""
        expected = self.run_tracker("lint").stderr
        for argv in READERS:
            with self.subTest(command=argv[0]):
                proc = self.run_tracker(*argv)
                self.assertOneSentence(proc, 66)
                self.assertEqual(proc.stderr, expected)

    def test_the_path_is_named_as_it_was_given(self):
        self.assertOneSentence(self.run_tracker("--docs", "plans/here", "graph"), 66,
                               "no plan set at 'plans/here'")

    def test_a_named_plan_directory_without_its_tracker_is_broken_and_fails(self):
        """Where `--docs` names it, the condition is the directory itself. A
        plan directory that has lost its tracker is a broken checkout, not a
        public one: read as *nothing to check*, it would pass a pipeline on
        nothing."""
        self.write("docs/00-README.md", ASCII_README)
        for argv in READERS:
            with self.subTest(command=argv[0]):
                self.assertOneSentence(self.run_tracker("--docs", "docs", *argv), 1,
                                       "'docs'", "10-PROGRESS-TRACKER.md", "broken")

    def test_a_plan_directory_without_its_readme_is_broken_and_fails(self):
        """Every command reads the glyph declaration in `00-README.md`, so a
        directory the search finds by its tracker is broken without one."""
        self.write("docs/10-PROGRESS-TRACKER.md", ASCII_TRACKER)
        self.assertOneSentence(self.run_tracker("lint"), 1, "00-README.md", "broken")
        self.assertOneSentence(self.run_tracker("graph"), 1, "00-README.md", "broken")

    def test_a_command_line_it_cannot_use_is_still_a_usage_error(self):
        """A usage error is decided before anything is read, so it stays 2."""
        proc = self.run_tracker("theme", "--set", "nope")
        self.assertEqual(proc.returncode, 2)
        self.assertNotIn("Traceback", proc.stderr)

    def test_a_complete_plan_set_in_docs_is_found_and_read_as_before(self):
        self.plan_set("docs")
        proc = self.run_tracker("lint")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertIn("0 error(s)", proc.stdout)


class TestLintFromTheCommandLine(unittest.TestCase):
    """What `lint` reads when it runs as the gate does: from the command line,
    against a plan directory, in a fresh temporary directory."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def write(self, rel, body):
        path = os.path.join(self.dir, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)

    def run_lint(self):
        return subprocess.run([sys.executable, SCRIPT, "lint"], cwd=self.dir,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")

    def test_an_application_finds_its_record_in_a_separate_amendments_file(self):
        """The file `chart` reads records from is the file `lint` reads them
        from: a plan set that files its amendments in `12` lints clean, and
        the same tracker without that file names an application with no
        record."""
        head, rest = AMENDED.split("## Amendments")
        records, changelog = rest.split("## Changelog")
        self.write("docs/00-README.md", ASCII_README)
        self.write("docs/10-PROGRESS-TRACKER.md", head + "## Changelog" + changelog)
        self.write("docs/12-AMENDMENTS.md", records.replace("### A-", "## A-"))
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("applied-", proc.stdout)
        os.remove(os.path.join(self.dir, "docs", "12-AMENDMENTS.md"))
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout.count("applied-no-record"), 3)

    def plan_set(self, read):
        """A one-task plan set whose `Read:` is `read`, beside a file in the
        set with an explicit id and a reference outside it with one too."""
        self.write("docs/00-README.md", ASCII_README)
        self.write("docs/01-OVERVIEW.md", "# 01\n\n## The ladder {#ladder}\n")
        self.write("references/ops.md", "# Ops\n\n## 6. CI/CD\n\n## Where it ends {#end}\n")
        self.write("docs/10-PROGRESS-TRACKER.md", tracker_text(
            "- [ ] **1.1** a.", "  - **Deps:** — · **Read:** %s (x)" % read))

    def dead(self, read):
        self.plan_set(read)
        proc = self.run_lint()
        self.assertNotIn("Traceback", proc.stderr)
        return proc.returncode, proc.stdout.count("dead-read-anchor")

    def test_a_dead_read_anchor_fails_from_the_command_line(self):
        """`lint` claimed this check and, run as the gate runs it, never made
        it: the anchor set was built only where a test built one."""
        self.assertEqual(self.dead("[01](01-OVERVIEW.md#gone)"), (1, 1))
        self.assertEqual(self.dead("[01](01-OVERVIEW.md#ladder)"), (0, 0))
        self.assertEqual(self.dead("[01](01-OVERVIEW.md#the-ladder)"), (0, 0))
        self.assertEqual(self.dead("[01](01-OVERVIEW.md)"), (0, 0))

    def test_a_read_anchor_leaving_the_plan_set_is_githubs_slug(self):
        """A `Read:` entry naming a shipped file may carry a fragment, and it
        is checked where a reader's click lands: GitHub's slug, never `{#id}`."""
        self.assertEqual(self.dead("[ops §6](../references/ops.md#6-cicd)"), (0, 0))
        self.assertEqual(self.dead("[ops](../references/ops.md#where-it-ends-end)"), (0, 0))
        self.assertEqual(self.dead("[ops](../references/ops.md#end)"), (1, 1))
        self.assertEqual(self.dead("[ops](../references/gone.md#6-cicd)"), (1, 1))


class TestOneSearchRule(unittest.TestCase):
    def test_the_search_is_doctors(self):
        """`lint` and `doctor` must read the same plan set, so one search finds
        it, and it lives in doctor.py - with the exception it raises and the
        codes it exits with. The behaviour of each entry point is held by its
        own command-line tests."""
        self.assertIs(tracker.doctor, doctor)
        for name in ("find_plan_set", "EX_DATAERR", "DEFAULT_PLAN_DIR"):
            with self.subTest(name=name):
                self.assertNotIn(name, vars(tracker))
        self.assertIs(tracker.PlanSetUnreadable, doctor.PlanSetUnreadable)
        self.assertIs(tracker.EX_NOINPUT, doctor.EX_NOINPUT)

        asked = []
        real = doctor.find_plan_set

        def found(where):
            asked.append(where)
            return "plan"
        doctor.find_plan_set = found
        self.addCleanup(setattr, doctor, "find_plan_set", real)
        args = tracker.build_parser().parse_args(["lint"])
        self.assertEqual(tracker.plan_dir(args), "plan")
        self.assertEqual(asked, [os.curdir])
        named = tracker.build_parser().parse_args(["--docs", "mine", "lint"])
        self.assertEqual(tracker.plan_dir(named), "mine")
        self.assertEqual(asked, [os.curdir])         # named outright, nothing searched


class TestOneAnchorRule(unittest.TestCase):
    def test_the_anchor_rules_are_doctors(self):
        """`lint` and `doctor` answer one question - what a link may name - so
        one implementation answers it, and it lives in doctor.py."""
        import doctor
        self.assertIs(tracker.doctor, doctor)
        for name in ("slug", "github_slug", "github_anchors", "anchors_of",
                     "link_anchors", "leaves_plan_set", "EXPLICIT_ANCHOR"):
            with self.subTest(name=name):
                self.assertNotIn(name, vars(tracker))


# -- the chart, dated by commits ---------------------------------------------
#
# Proved on throwaway repositories, never on this one, whose own commits cite
# no task. Each is configured in its own `.git/config` and nowhere else, and
# every commit carries a fixed date, so which commit is last is a fact of the
# fixture rather than of the clock.

HAS_GIT = shutil.which("git") is not None

# Four entries, 01-01 · 01-04 · 01-08 · 01-12; by headings alone the done line
# is 1 2 3 4, and 1.3 closes last.
DATED = tracker_text(
    "- [x] **1.1** a. _(done; 1 test.)_", "  - **Deps:** —",
    "- [x] **1.2** b. _(done; 1 test.)_", "  - **Deps:** 1.1",
    "- [x] **1.3** c. _(done; 1 test.)_", "  - **Deps:** 1.2",
    "- [x] **1.4** d. _(done; 1 test.)_", "  - **Deps:** —",
    "- [ ] **1.5** e.", "  - **Deps:** 1.4",
    "",
    "## Changelog",
    "",
    "### 2026-01-12 — **1.3** done: the third",
    "",
    "### 2026-01-08 — **1.4** done: the fourth",
    "",
    "### 2026-01-04 — **1.2** done: the second",
    "",
    "### 2026-01-01 — **1.1** done: the first",
    "",
)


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


@unittest.skipUnless(HAS_GIT, "git is not on PATH")
class TestChartDatedByCommits(unittest.TestCase):
    """When git is readable, a `done` task a commit cites is dated by the last
    commit citing it; a task no commit cites keeps its heading's date."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(_remove_tree, self.root)
        for args in (("init", "-q"), ("symbolic-ref", "HEAD", "refs/heads/main"),
                     ("config", "user.name", "Seeded Fixture"),
                     ("config", "user.email", "seeded@example.invalid"),
                     ("config", "commit.gpgsign", "false")):
            self.git(*args)
        self.tasks = tracker.parse_tasks(DATED, tracker.parse_declaration(ASCII_README))[0]

    def git(self, *args, **kw):
        subprocess.run(["git", "-C", self.root] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=kw.get("env"), check=True)

    def commit(self, day, subject, *paragraphs):
        stamp = day + "T12:00:00+00:00"
        args = ["commit", "-q", "--allow-empty", "-m", subject]
        for paragraph in paragraphs:
            args += ["-m", paragraph]
        self.git(*args, env=dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp))

    def rows(self, root=None):
        return tracker.series(self.tasks, DATED, "", tracker.commit_dates(root or self.root))

    def test_a_cited_task_is_dated_by_its_last_citing_commit(self):
        """Cited on 01-02 and again on 01-06: the last citation lands it on
        the first entry on or after 01-06, which is 01-08 - not 01-04, where
        the first would, and not 01-12, where its heading does."""
        self.commit("2026-01-02", "begin the third", "Tasks: 1.3")
        self.commit("2026-01-06", "finish the third", "Tasks: 1.3")
        self.assertEqual(tracker.commit_dates(self.root), {"1.3": "2026-01-06"})
        rows = self.rows()
        self.assertEqual([r["date"] for r in rows],
                         ["2026-01-01", "2026-01-04", "2026-01-08", "2026-01-12"])
        self.assertEqual([r["done"] for r in rows], [1, 2, 4, 4])
        self.assertEqual([r["implemented"] for r in rows], [1, 2, 4, 4])
        self.assertEqual([r["scope"] for r in rows], [5, 5, 5, 5])

    def test_a_task_no_commit_cites_keeps_its_headings_date(self):
        """No citation, a citation of a task that is not done, and a plan
        that is not its repository's top level all leave the headings'
        chart exactly as it was."""
        plain = tracker.series(self.tasks, DATED)
        self.commit("2026-01-02", "uncited work, naming 1.3 only in prose")
        with self.subTest("no commit cites a task"):
            self.assertEqual(tracker.commit_dates(self.root), {})
            self.assertEqual(self.rows(), plain)
        self.commit("2026-01-03", "started the fifth", "Tasks: 1.5")
        with self.subTest("the cited task is not done"):
            self.assertEqual(self.rows(), plain)
        self.commit("2026-01-03", "the third", "Tasks: 1.3")
        inner = os.path.join(self.root, "examples", "inner")
        os.makedirs(inner)
        with self.subTest("a plan inside a repository that is not its own"):
            self.assertEqual(tracker.commit_dates(inner), {})
            self.assertEqual(self.rows(inner), plain)

    def test_a_commit_newer_than_every_entry_adds_one_point_at_the_end(self):
        """1.2 and 1.3 are committed after the last entry: both leave their
        headings' points, and one point at the end, dated by the newer
        commit, carries them - never dropped, never two points."""
        self.commit("2026-01-20", "the second, late", "Tasks: 1.2")
        self.commit("2026-01-25", "the third, later", "Tasks: 1.3")
        rows = self.rows()
        self.assertEqual([r["date"] for r in rows],
                         ["2026-01-01", "2026-01-04", "2026-01-08", "2026-01-12",
                          "2026-01-25"])
        self.assertEqual([r["done"] for r in rows], [1, 1, 2, 2, 4])
        self.assertEqual((rows[-1]["scope"], rows[-1]["scope_before"]), (5, 5))
        self.assertEqual(tracker.axis_labels(rows)[-1], "01-25")
        docs = os.path.join(self.root, "docs")
        os.makedirs(docs)
        for name, body in (("00-README.md", ASCII_README), ("10-PROGRESS-TRACKER.md", DATED)):
            with open(os.path.join(docs, name), "w", encoding="utf-8") as fh:
                fh.write(body)
        proc = subprocess.run([sys.executable, SCRIPT, "chart", "--ascii"], cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.splitlines()[-1].lstrip().startswith(
            "2026-01-25     4     4      5"), proc.stdout)


class TestThisRepositorysChartIsUnchanged(unittest.TestCase):
    """No commit here cites a task, so `chart` reads every date from a
    heading, exactly as before; the worked example has no history of its own."""

    def test_this_repositorys_chart(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        self.assertEqual(tracker.commit_dates(tracker.plan_root(PLAN_SET)), {})
        text, _, tasks = tracker.load(PLAN_SET)
        records = tracker.separate_records(PLAN_SET)
        plain = tracker.series(tasks, text, records)
        dated = tracker.series(tasks, text, records,
                               tracker.commit_dates(tracker.plan_root(PLAN_SET)))
        self.assertEqual(tracker.chart_mermaid(dated), tracker.chart_mermaid(plain))
        self.assertEqual(tracker.chart_ascii(dated), tracker.chart_ascii(plain))

    def test_the_worked_examples_chart(self):
        self.assertEqual(tracker.commit_dates(tracker.plan_root(EXAMPLE_PLAN_SET)), {})


# -- unplanned: the work a refresh reads --------------------------------------
#
# Proved on throwaway repositories, as the chart's dating is. Every commit
# changes real files, since what a commit touched is half of what is listed,
# and carries its own day, so the order is a fact of the fixture.

UNPLANNED_TRACKER = tracker_text("- [ ] **1.1** a.", "  - **Deps:** —",
                                 "", "## Changelog", "")


def refreshed(*shas):
    """Refresh entries, newest at top, each naming one commit."""
    return "".join("### 2026-02-%02d — **Refreshed** through `%s`: the plan caught up\n\n"
                   % (28 - n, sha) for n, sha in enumerate(shas))


class TestRefreshEntries(unittest.TestCase):
    """The start point's first rule reads one heading shape, and the newest
    entry is the topmost, as the changelog is newest at top."""

    def test_the_newest_refresh_entry_is_the_topmost(self):
        text = UNPLANNED_TRACKER + refreshed("bbbbbbb", "aaaaaaa")
        self.assertEqual(tracker.last_refreshed(text), "bbbbbbb")

    def test_only_the_heading_shape_names_a_refresh(self):
        for heading in ("### 2026-02-01 — Refreshed through `abcdef1`: no bold",
                        "### 2026-02-01 — **Refreshed** through abcdef1: no backticks",
                        "- **Refreshed** through `abcdef1`, a bullet in another entry",
                        "### 2026-02-01 — **Refreshed** through `HEAD`: not a sha"):
            with self.subTest(heading=heading):
                self.assertIsNone(tracker.last_refreshed(UNPLANNED_TRACKER + heading + "\n"))
        self.assertIsNone(tracker.last_refreshed(
            refreshed("abcdef1") + "\n" + UNPLANNED_TRACKER),
            "a heading above the changelog is not in it")


@unittest.skipUnless(HAS_GIT, "git is not on PATH")
class TestUnplanned(unittest.TestCase):
    """`unplanned` lists every commit since its start point that cites no
    task, with the files it touched. The start point is derived on every run:
    after the commit the newest refresh entry names; else from the first
    commit citing a task; else after the commit that first added the tracker.
    A merge, a commit citing a task and a commit inside the plan set are not
    listed. Where git cannot be read, one sentence and exit 1 - never an
    empty list that reads as nothing unplanned."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(_remove_tree, self.root)
        for args in (("init", "-q"), ("symbolic-ref", "HEAD", "refs/heads/main"),
                     ("config", "user.name", "Seeded Fixture"),
                     ("config", "user.email", "seeded@example.invalid"),
                     ("config", "commit.gpgsign", "false")):
            self.git(*args)
        self.docs = os.path.join(self.root, "docs")
        self.day = 0

    def git(self, *args, **kw):
        proc = subprocess.run(["git", "-C", self.root] + list(args), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=kw.get("env"), check=True)
        return proc.stdout.decode("utf-8").strip()

    def write(self, rel, body):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(body)

    def dated(self):
        """The next day's timestamp, for author and committer alike."""
        self.day += 1
        stamp = "2026-01-%02dT12:00:00+00:00" % self.day
        return dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)

    def commit(self, subject, paths, trailer=None):
        """Change each path, commit them on the next day, and return the
        commit's short sha."""
        for rel in paths:
            self.write(rel, "%s\n" % subject)
        if paths:
            self.git("add", "--", *paths)
        args = ["commit", "-q", "-m", subject]
        if trailer:
            args += ["-m", trailer]
        self.git(*args, env=self.dated())
        return self.git("rev-parse", "--short", "HEAD")

    def plan(self, commit=True):
        """The plan set, and - as bootstrap writes it - a CLAUDE.md beside it,
        committed together unless `commit` is false; returns the short sha."""
        self.write("docs/00-README.md", ASCII_README)
        self.write("docs/10-PROGRESS-TRACKER.md", UNPLANNED_TRACKER)
        self.write("CLAUDE.md", "# rules\n")
        if commit:
            self.git("add", "--", "docs", "CLAUDE.md")
            return self.commit("Add the plan set", [])
        return None

    def found(self):
        return tracker.unplanned_commits(self.docs, tracker.read(
            os.path.join(self.docs, "10-PROGRESS-TRACKER.md")))

    def run_unplanned(self, cwd=None):
        return subprocess.run([sys.executable, SCRIPT, "unplanned"], cwd=cwd or self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace")

    def subjects(self, found):
        return [c.subject for c in found["listed"]]

    def test_with_no_refresh_and_no_citation_it_starts_after_the_tracker_was_added(self):
        """Work before the plan existed is not the plan's to absorb; the
        commit adding it - CLAUDE.md beside it - is where the reading starts."""
        self.commit("Work before the plan", ["src/early.py"])
        added = self.plan()
        self.commit("Add an export", ["src/export.py"])
        found = self.found()
        self.assertEqual(self.subjects(found), ["Add an export"])
        self.assertEqual(found["start"], added)
        self.assertIn("after %s, the commit that first added docs/10-PROGRESS-TRACKER.md"
                      % added, found["why"])

    def test_with_no_refresh_it_starts_at_the_first_commit_citing_a_task(self):
        """The cross-check's boundary wins over the tracker's first commit: work
        between the two is before the convention, never listed."""
        self.plan()
        self.commit("Before the convention", ["src/a.py"])
        boundary = self.commit("The convention starts", ["src/b.py"], "Tasks: 1.1")
        self.commit("Work outside the plan", ["src/c.py"])
        found = self.found()
        self.assertEqual(self.subjects(found), ["Work outside the plan"])
        self.assertEqual(found["start"], boundary)
        self.assertIn("the first commit to cite a task in a `Tasks:` trailer", found["why"])
        self.assertEqual(found["citing"], 0, "the boundary is the start, not after it")

    def test_a_refresh_entry_starts_it_after_the_commit_the_newest_one_names(self):
        """Two refreshes: the newer named B, so only C is listed - and the
        refresh outranks the citation boundary below it."""
        self.plan()
        self.commit("The convention starts", ["src/x.py"], "Tasks: 1.1")
        a = self.commit("A", ["src/a.py"])
        b = self.commit("B", ["src/b.py"])
        self.commit("C", ["src/c.py"])
        self.write("docs/10-PROGRESS-TRACKER.md", refreshed(b, a))
        found = self.found()
        self.assertEqual(self.subjects(found), ["C"])
        self.assertEqual(found["start"], b)
        self.assertIn("the newest refresh entry names", found["why"])

    def test_what_is_not_counted(self):
        """A citing commit is planned work; a merge's content is in its
        parents, which are listed; a commit inside the plan set is the plan
        changing itself. A commit touching the plan set and more is listed,
        every file named."""
        self.plan()
        self.commit("Planned work", ["src/planned.py"], "Tasks: 1.1")
        self.git("checkout", "-q", "-b", "side")
        self.commit("Side work", ["src/side.py"])
        self.git("checkout", "-q", "main")
        self.commit("Main work", ["src/main.py"])
        self.git("merge", "-q", "--no-ff", "side", "-m", "Merge the side branch",
                 env=self.dated())
        self.commit("The plan changes itself", ["docs/02-ARCHITECTURE.md"])
        self.commit("Mixed", ["docs/02-ARCHITECTURE.md", "src/mixed.py"])
        self.commit("Cited, again", ["src/more.py"], "Tasks: 1.1")
        self.git("commit", "-q", "--allow-empty", "-m", "Empty", env=self.dated())
        found = self.found()
        self.assertEqual(sorted(self.subjects(found)),
                         ["Empty", "Main work", "Mixed", "Side work"])
        self.assertEqual(self.subjects(found)[-2:], ["Mixed", "Empty"])
        self.assertEqual(found["listed"][-2].files, ["docs/02-ARCHITECTURE.md", "src/mixed.py"])
        self.assertEqual(found["listed"][-1].files, [],
                         "a commit changing nothing is not one inside the plan set")
        self.assertEqual((found["citing"], found["merges"], found["inside"]), (1, 1, 1))

    def test_the_command_lists_each_commit_with_its_files_and_ends_in_the_counts(self):
        added = self.plan()
        export = self.commit("Add an export", ["src/export.py", "tests/test_export.py"])
        self.commit("Tidy the plan", ["docs/notes.md"])
        head = self.git("rev-parse", "--short", "HEAD")
        proc = self.run_unplanned()
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        lines = proc.stdout.splitlines()
        self.assertEqual(lines[0], "start: after %s, the commit that first added "
                                   "docs/10-PROGRESS-TRACKER.md" % added)
        self.assertEqual(lines[1], "read through: %s, HEAD" % head)
        at = lines.index("%s  2026-01-%02d  Add an export" % (export, self.day - 1))
        self.assertEqual(lines[at + 1:at + 3], ["    src/export.py", "    tests/test_export.py"])
        self.assertEqual(lines[-1], "1 unplanned commit(s) since %s · not counted: "
                                    "0 citing a task, 0 merge(s), 1 inside docs/" % added)

    def test_nothing_unplanned_is_said_as_none_since_the_start_and_exits_0(self):
        self.plan()
        boundary = self.commit("Planned work", ["src/a.py"], "Tasks: 1.1")
        self.commit("More planned work", ["src/b.py"], "Tasks: 1.1")
        self.commit("The plan changes itself", ["docs/notes.md"])
        proc = self.run_unplanned()
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertEqual(proc.stdout.splitlines()[-1],
                         "none since %s · not counted: 1 citing a task, 0 merge(s), "
                         "1 inside docs/" % boundary)

    def assertOneSentence(self, proc, *words):
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(len(proc.stderr.splitlines()), 1, proc.stderr)
        for word in words:
            self.assertIn(word, proc.stderr)

    def test_a_refresh_entry_naming_no_commit_here_fails_with_one_sentence(self):
        self.plan()
        self.write("docs/10-PROGRESS-TRACKER.md", refreshed("deadbee"))
        self.assertOneSentence(self.run_unplanned(), "`deadbee`", "no start point")

    def test_a_tracker_no_commit_added_gives_no_start_point_and_fails(self):
        """A plan set kept out of git, with no refresh and no citation: nothing
        says when the plan began, and that is said rather than guessed."""
        self.commit("Work", ["src/a.py"])
        self.plan(commit=False)
        self.assertOneSentence(self.run_unplanned(), "no start point",
                               "docs/10-PROGRESS-TRACKER.md")

    def test_a_repository_with_no_commit_has_nothing_unplanned(self):
        self.plan(commit=False)
        proc = self.run_unplanned()
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        self.assertTrue(proc.stdout.startswith("none — the repository has no commit yet"),
                        proc.stdout)

    def test_git_unreadable_fails_and_never_lists_none(self):
        self.plan()
        real = doctor._git_read
        doctor._git_read = lambda root, *args: None
        self.addCleanup(setattr, doctor, "_git_read", real)
        with self.assertRaises(tracker.HistoryUnreadable) as caught:
            self.found()
        self.assertEqual(caught.exception.code, 1)
        self.assertIn("not a list of none", str(caught.exception))

    def test_a_plan_set_with_no_history_of_its_own_fails_with_one_sentence(self):
        """A plan inside another repository, or inside none, is never read
        against a parent's commits."""
        elsewhere = tempfile.mkdtemp()
        self.addCleanup(_remove_tree, elsewhere)
        for name, body in (("00-README.md", ASCII_README),
                           ("10-PROGRESS-TRACKER.md", UNPLANNED_TRACKER)):
            os.makedirs(os.path.join(elsewhere, "docs"), exist_ok=True)
            with open(os.path.join(elsewhere, "docs", name), "w", encoding="utf-8") as fh:
                fh.write(body)
        self.assertOneSentence(self.run_unplanned(cwd=elsewhere), "'docs'",
                               "no history of its own")


if __name__ == "__main__":
    unittest.main()
