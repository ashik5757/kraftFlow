"""Tests for a goal's flows: `tracker.py flow` and doctor's flow checks.

The generator reads a flow file's authored half - the goal, its targets and
the table of what each flow takes - and prints the generated half; it never
writes. Every member is laid out as though nothing were done, so a box
flipping changes a done mark and never the structure, and doctor's stale check
compares structure with the one generator, imported at call time.
"""

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import doctor  # noqa: E402
import tracker  # noqa: E402

TRACKER_SCRIPT = os.path.join(ROOT, "scripts", "tracker.py")
DOCTOR_SCRIPT = os.path.join(ROOT, "scripts", "doctor.py")
TEMPLATE = os.path.join(ROOT, "templates", "docs", "flows", "FLOW-GOAL.md")
PLAN_SET = os.path.join(ROOT, "docs")
NO_PLAN_SET = ("this repository's own plan set is not in this checkout - docs/ "
               "is withheld from the published repository")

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
```
"""

DATE = "2026-11-26"


def task(tid, deps="—", read="`x.md` (x)", writes=None, glyph=" ", title="t"):
    """One task line and its annotations. `read=None` leaves `Read:` off."""
    ann = "**Deps:** %s" % deps
    if read is not None:
        ann += " · **Read:** %s" % read
    if writes is not None:
        ann += " · **Writes:** %s" % writes
    return ["- [%s] **%s** %s." % (glyph, tid, title), "  - " + ann]


def tracker_text(*parts):
    lines = ["# 10", ""]
    for part in parts:
        lines += part if isinstance(part, list) else [part]
    return "\n".join(lines) + "\n"


# Phase 1 is a chain with its first task done; phase 2 waits on its end.
BASE = (["## Phase 1 — First", ""] + task("1.1", glyph="x") + task("1.2", "1.1")
        + task("1.3", "1.2") + ["", "## Phase 2 — Second", ""] + task("2.1", "1.3")
        + task("2.2"))


def flow_file(rows, targets="2.1", goal="ship it", status="Active", event=None):
    """A flow file's authored half: `rows` is [(flow cell, takes cell)]."""
    head = ["# FLOW-SHIP", "", "> **Status: %s** · 2026-11-26" % status, ">"]
    if goal is not None:
        head.append("> **Goal.** %s" % goal)
    if targets is not None:
        head.append("> **Targets.** %s — reached when every one is done." % targets)
    head.append("> **From.** the person's own words")
    if event is not None:
        head.append("> **Event.** %s" % event)
    head += ["", "## The flows, as chosen", "", "| Flow | Takes |", "|---|---|"]
    head += ["| %s | %s |" % row for row in rows]
    return "\n".join(head) + "\n"


def tasks_of(text):
    return tracker.parse_tasks(text, tracker.parse_declaration(README))[0]


def plan_of(text, flow, files=None):
    """(plan, block) for one flow file over one tracker."""
    tasks = tasks_of(text)
    texts = dict(files or {})
    texts[tracker.TRACKER_FILE] = text
    plan = tracker.lay_out(tasks, tracker.parse_flow_file(flow), tracker.flow_context(texts))
    return plan, tracker.flows_block(plan, tasks, DATE)


def kinds(plan):
    return sorted(kind for kind, _ in plan["errors"])


def flow_named(plan, short):
    return [f for f in plan["flows"] if f["short"] == short][0]


def plan_set(test, text, flows=None, **extra):
    """A plan set on disk - `docs/` under a temporary root - for the command
    line. Returns the root."""
    root = tempfile.mkdtemp()
    test.addCleanup(shutil.rmtree, root, True)
    docs = os.path.join(root, "docs")
    os.makedirs(os.path.join(docs, "flows"))
    files = {"00-README.md": README, "10-PROGRESS-TRACKER.md": text}
    files.update(extra)
    for name, body in (flows or {}).items():
        files["flows/" + name] = body
    for name, body in files.items():
        with open(os.path.join(docs, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
    return root


def run(script, root, *argv, **env):
    environ = dict(os.environ, PYTHONIOENCODING="utf-8", **env)
    done = subprocess.run([sys.executable, script] + list(argv), cwd=root, env=environ,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace")
    return done.returncode, done.stdout, done.stderr


def snapshot(root):
    """Every file under `root`, with its bytes and modification time."""
    out = {}
    for folder, _, names in os.walk(root):
        for name in names:
            path = os.path.join(folder, name)
            with open(path, "rb") as fh:
                out[path] = (fh.read(), os.stat(path).st_mtime_ns)
    return out


# --------------------------------------------------------------------------
# tracker.py flow

class TestTheAuthoredHalf(unittest.TestCase):
    """The header and the table of what each flow takes, read and never written."""

    FILE = """# FLOW-SHIP

<!-- **Targets.** inside a comment is not the header -->

> **Status: Active** · 2026-11-26
>
> **Goal.** ship the
> thing, in two lines
> **Targets.** 2.1, 2.2 — reached when every one is done, for v1.0.0.
> **From.** PLAN-A
> **Event.** `V1  Release` — the day it ships.
>
> ---
>
> **Revision log** — newest appended.
> **Rev. 2026-11-26** — first written; it names 9.9 and is not a target.

## The flows, as chosen

<!-- | A — a row in a comment | 9.8 | -->

| Flow | Takes |
|---|---|
| A — first | phase 1 · 2.2 |
| B — second | 2.1 |

Prose after the table names 9.7, and is no row.
"""

    def test_the_header_the_targets_and_the_rows(self):
        got = tracker.parse_flow_file(self.FILE)
        self.assertEqual(got["status"], "Active")
        self.assertEqual(got["goal"], "ship the thing, in two lines")
        self.assertEqual(got["targets"], ["2.1", "2.2"])
        self.assertEqual(got["rows"], [("A — first", ["2.2"], ["1"]),
                                       ("B — second", ["2.1"], [])])
        self.assertIsNone(got["block"])

    def test_the_event_is_read_as_the_expiry_gate_reads_an_expiry(self):
        self.assertEqual(tracker.parse_flow_file(self.FILE)["event"], "v1 release")
        self.assertEqual(tracker.event_key("`v1 release` — the floor holds."), "v1 release")
        self.assertEqual(tracker.event_key("first real data. Because."), "first real data")

    def test_no_event_line_is_no_event(self):
        no_event = "\n".join(line for line in self.FILE.split("\n")
                             if not line.startswith("> **Event.**"))
        self.assertIsNone(tracker.parse_flow_file(no_event)["event"])
        self.assertIsNone(tracker.event_key("<optional: the event>"))

    def test_the_generated_block_is_found_between_its_markers(self):
        block = "<!-- kf:generated:flows · tracker.py · 2026-11-26 -->\nx\n" \
                "<!-- /kf:generated:flows -->"
        got = tracker.parse_flow_file(self.FILE + "\n" + block + "\n")
        self.assertEqual(got["block"], block)
        self.assertEqual(got["rows"][1], ("B — second", ["2.1"], []))


class TestTheLayout(unittest.TestCase):
    """Every member laid out as though nothing were done, done ones marked."""

    def test_a_whole_phase_takes_every_task_not_cancelled_and_marks_the_done_one(self):
        text = tracker_text(BASE, task("1.4", glyph="-"))
        plan, block = plan_of(text, flow_file([("A — first", "phase 1"),
                                               ("B — second", "2.1")]))
        self.assertEqual(flow_named(plan, "A")["members"], ["1.1", "1.2", "1.3"])
        self.assertIn("1.1 ✓ → 1.2 → 1.3", block)
        self.assertNotIn("1.4", block.split("## Resolve first")[0])
        self.assertEqual(plan["errors"], [])

    def test_waves_and_chunks_are_cut_over_the_whole_membership(self):
        """The done 1.1 is in the first chunk as though open, and a chain of
        four is cut at three from its startable end, the rest a wave later."""
        text = tracker_text(BASE, task("1.4", "1.3"))
        plan, block = plan_of(text, flow_file([("A — first", "phase 1"),
                                               ("B — second", "2.1")]))
        a = flow_named(plan, "A")
        self.assertEqual([[ch.members for ch in cut] for cut in a["rounds"]],
                         [[["1.1", "1.2", "1.3"]], [["1.4"]]])
        self.assertIn("| 1 | 1 | 1.1 ✓ → 1.2 → 1.3 | a chain: "
                      "1.1 → 1.2 → 1.3 |", block)
        self.assertIn("| 2 | 1.4 | alone — no Writes: on 1.4 |", block)

    def test_a_box_flipped_changes_a_mark_and_never_the_structure(self):
        flow = flow_file([("A — first", "phase 1"), ("B — second", "2.1")])
        _, before = plan_of(tracker_text(BASE), flow)
        flipped = tracker_text(BASE).replace("- [ ] **1.2**", "- [x] **1.2**")
        _, after = plan_of(flipped, flow)
        self.assertNotEqual(before, after)
        self.assertIn("1.2 ✓", after)
        self.assertEqual(tracker.flow_structure(before), tracker.flow_structure(after))

    def test_a_dependency_changed_moves_the_structure(self):
        flow = flow_file([("A — first", "phase 1"), ("B — second", "2.1")])
        _, before = plan_of(tracker_text(BASE), flow)
        rewired = tracker_text(BASE).replace("  - **Deps:** 1.3", "  - **Deps:** 1.2")
        _, after = plan_of(rewired, flow)
        self.assertNotEqual(tracker.flow_structure(before), tracker.flow_structure(after))

    def test_arrows_run_in_sequence_where_no_writes_are_declared(self):
        _, block = plan_of(tracker_text(BASE), flow_file([("A — first", "phase 1, 2.2"),
                                                          ("B — second", "2.1")]))
        self.assertIn("```\n1.1 ✓ → 1.2 → 1.3 → 2.2\n```", block)
        self.assertNotIn("∥", block)

    def test_arrows_run_together_only_where_writes_are_declared_and_disjoint(self):
        """3.3 needs three tasks, so no chunk of three holds it with them: the
        three run first, together where their scopes allow it, and 3.3 after."""
        text = tracker_text(["## Phase 3 — Third", ""],
                            task("3.1", read="`a.md` (a)", writes="`src/a`"),
                            task("3.2", read="`b.md` (b)", writes="`src/b`"),
                            task("3.3", "3.1, 3.2, 3.4", read="`d.md` (d)", writes="`src/d`"),
                            task("3.4", read="`c.md` (c)", writes="`src/c`"))
        flow = flow_file([("A — all", "phase 3")], targets="3.3")
        _, block = plan_of(text, flow)
        self.assertIn("```\n{ 3.1 ∥ 3.2 ∥ 3.4 } → 3.3\n```", block)
        self.assertIn("| 1 | 3.1 · 3.2 · 3.4 | together — Writes: declared and "
                      "disjoint |", block)
        self.assertIn("| 2 | 3.3 | alone — the wave's only chunk |", block)
        undeclared = text.replace(" · **Writes:** `src/b`", "").replace(
            " · **Writes:** `src/c`", "")
        _, block = plan_of(undeclared, flow)
        self.assertIn("```\n3.1 → 3.2 → 3.4 → 3.3\n```", block)
        self.assertNotIn("∥", block)
        self.assertIn("| 1 | 3.1 · 3.2 · 3.4 | chunk 1 together; chunk 2 in sequence "
                      "— no Writes: on 3.2; chunk 3 in sequence — no Writes: on 3.4 |",
                      block)

    def test_waits_on_names_the_earlier_flow_and_the_task_that_makes_it_wait(self):
        _, block = plan_of(tracker_text(BASE), flow_file([("A — first", "phase 1"),
                                                          ("B — second", "2.1")]))
        self.assertIn("waits on: A — 2.1 needs 1.3", block)
        self.assertIn("### Flow A — first\n", block)

    def test_the_verb_agrees_with_the_number_of_targets(self):
        rows = [("A — first", "phase 1"), ("B — second", "2.1")]
        for targets, verb in (("2.1", "it depends"), ("1.3, 2.1", "they depend")):
            _, block = plan_of(tracker_text(BASE), flow_file(rows, targets=targets))
            self.assertIn("every open task %s on, transitively" % verb, block)

    def test_beyond_the_targets_lists_what_no_target_needs(self):
        _, block = plan_of(tracker_text(BASE), flow_file([("A — first", "phase 1")],
                                                         targets="1.2"))
        self.assertIn("beyond the targets: 1.3", block)

    def test_chunks_cut_a_pool_whatever_its_state(self):
        """The one chunker, given a pool: every id in it cut as though open,
        everything outside it as though closed."""
        tasks = tasks_of(tracker_text(BASE))
        self.assertEqual([ch.members for ch in tracker.chunks(tasks, pool=["1.1", "1.2"])],
                         [["1.1", "1.2"]])
        self.assertEqual([ch.members for ch in tracker.chunks(tasks, pool=["1.3", "2.1"])],
                         [["1.3", "2.1"]])
        self.assertEqual([ch.members for ch in tracker.chunks(tasks)], [["1.2", "1.3", "2.1"],
                                                                         ["2.2"]])


class TestTheMembershipErrors(unittest.TestCase):
    """Each prints with its ⚠ line and the command exits 1."""

    def test_a_flow_waiting_on_an_open_task_in_a_later_flow(self):
        plan, block = plan_of(tracker_text(BASE), flow_file([("A — second", "2.1"),
                                                             ("B — first", "phase 1")]))
        self.assertEqual(kinds(plan), ["later"])
        self.assertIn("⚠ 2.1 waits on 1.3, open in a later flow (B) — an error",
                      block)

    def test_a_done_task_in_a_later_flow_is_no_wait(self):
        done = tracker_text(BASE).replace("- [ ] **1.3**", "- [x] **1.3**")
        plan, _ = plan_of(done, flow_file([("A — second", "2.1"),
                                           ("B — first", "phase 1")]))
        self.assertEqual(kinds(plan), [])

    def test_a_needed_task_no_flow_takes(self):
        plan, block = plan_of(tracker_text(BASE), flow_file([("A — second", "2.1"),
                                                             ("B — first", "1.1, 1.2")]))
        self.assertEqual(kinds(plan), ["uncovered"])
        self.assertIn("### Coverage\n\n⚠ 1.3 — needed by 2.1, taken by no flow "
                      "— an error", block)

    def test_a_task_or_phase_that_does_not_exist_or_is_cancelled(self):
        text = tracker_text(BASE, task("2.3", glyph="-"))
        plan, block = plan_of(text, flow_file([("A — first", "phase 1 · phase 7"),
                                               ("B — second", "2.1, 2.3, 9.9")]))
        self.assertEqual(kinds(plan), ["task", "task", "task"])
        self.assertIn("⚠ phase 7 — holds no task — an error", block)
        self.assertIn("⚠ 2.3 — cancelled — an error", block)
        self.assertIn("⚠ 9.9 — no such task — an error", block)

    def test_a_member_beyond_the_targets_waiting_on_untaken_work_warns(self):
        """1.4 comes with phase 1, no target needs it, and it waits on 2.2,
        which no flow takes: a warning, since the goal can still be reached.
        The command prints the ⚠ line and still exits 0."""
        text = tracker_text(BASE, task("1.4", "2.2"))
        flow = flow_file([("A — first", "phase 1"), ("B — second", "2.1")])
        plan, block = plan_of(text, flow)
        self.assertEqual(kinds(plan), [])
        self.assertEqual([kind for kind, _ in plan["warnings"]], ["stranded"])
        self.assertIn("⚠ 1.4 waits on 2.2, open and taken by no flow — a warning, "
                      "since no target needs 1.4", block)
        done = text.replace("- [ ] **2.2**", "- [x] **2.2**")
        self.assertEqual(plan_of(done, flow)[0]["warnings"], [])
        code, out, _ = run(TRACKER_SCRIPT, plan_set(self, text, {"FLOW-SHIP.md": flow}),
                           "flow", "ship")
        self.assertEqual(code, 0, out)
        self.assertIn("⚠ 1.4 waits on 2.2", out)

    def test_the_command_exits_1_on_each_and_0_on_none(self):
        good = flow_file([("A — first", "phase 1"), ("B — second", "2.1")])
        later = flow_file([("A — second", "2.1"), ("B — first", "phase 1")])
        gap = flow_file([("A — second", "2.1")])
        root = plan_set(self, tracker_text(BASE), {"FLOW-GOOD.md": good,
                                                   "FLOW-LATER.md": later,
                                                   "FLOW-GAP.md": gap})
        code, out, _ = run(TRACKER_SCRIPT, root, "flow", "good")
        self.assertEqual(code, 0, out)
        self.assertNotIn("⚠", out)
        for name, line in (("later", "⚠ 2.1 waits on 1.3"),
                           ("gap", "⚠ 1.2 — needed by 2.1")):
            code, out, _ = run(TRACKER_SCRIPT, root, "flow", name)
            self.assertEqual(code, 1, out)
            self.assertIn(line, out)


GATES = """
### Gate table {#gate-table}

| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `unit` | `u` | task | agent | yes |
| `look` | `l` | task | user | yes |
| `e2e` | `e` | phase | user | yes |
| `perf` | `p` | milestone | user | no |

## Open questions {#open-questions}

### Q2 — is it one or two? {#q2} ⭐

### Q3 — ~~was it settled?~~ {#q3} ✅
"""

DEFERRALS = """# 13

## Open

### DEF-1 — owed at release {#def-1}  ·  opened 2026-01-01 by task 1.1

**Expires.** `v1 release` — the day it ships.
**Carrier.** task **2.1**  ·  **Status.** scheduled

### DEF-2 — accepted at release {#def-2}  ·  opened 2026-01-01 by task 1.1

**Expires.** `v1 release` — the day it ships.
**Carrier.** unscheduled.  ·  **Status.** accepted (D-1)

### DEF-3 — owed later {#def-3}  ·  opened 2026-01-01 by task 1.1

**Expires.** `first real data` — later.
**Carrier.** unscheduled.  ·  **Status.** open

## Closed

### DEF-4 — closed at release {#def-4}  ·  opened 2026-01-01 by task 1.1

**Expires.** `v1 release` — done.
**Carrier.** task **1.1**  ·  **Status.** **closed 2026-01-02 by task 1.1.**
"""


def resolve_text():
    """BASE with a question named in two Deps:, a resolved one in a third, an
    open task with no Read: and a done one with none, and the gate table."""
    text = tracker_text(BASE, GATES)
    text = text.replace("  - **Deps:** 1.2 ·", "  - **Deps:** 1.2, [Q2](#q2), Q3 ·")
    text = text.replace("- [ ] **2.2** t.\n  - **Deps:** — · **Read:** `x.md` (x)",
                        "- [ ] **2.2** t.\n  - **Deps:** —")
    return text.replace("- [x] **1.1** t.\n  - **Deps:** — · **Read:** `x.md` (x)",
                        "- [x] **1.1** t.\n  - **Deps:** [Q2](#q2)")


class TestResolveFirst(unittest.TestCase):
    """Each blocker linked to the one place it is recorded."""

    ROWS = [("A — first", "phase 1"), ("B — second", "2.1, 2.2")]

    def resolve(self, rows=None, event=None, deferrals=DEFERRALS):
        plan, block = plan_of(resolve_text(), flow_file(rows or self.ROWS, targets="2.1, 2.2",
                                                         event=event),
                              {tracker.DEFERRALS_FILE: deferrals})
        return plan["resolve"], block

    def test_an_open_question_an_open_task_names_and_never_a_resolved_one(self):
        rows, _ = self.resolve()
        self.assertIn(("Q2 — is it one or two?", "1.3",
                       "[the tracker's open questions](../10-PROGRESS-TRACKER.md#q2)"), rows)
        self.assertEqual([r for r in rows if r[0].startswith("Q3")], [])

    def test_a_question_in_its_own_register(self):
        plan, _ = plan_of(resolve_text().replace("### Q2", "### Q9"),
                          flow_file(self.ROWS, targets="2.1, 2.2"),
                          {tracker.QUESTIONS_FILE: "# 09\n\n### Q2 — is it? {#q2} ⭐\n"})
        self.assertIn(("Q2 — is it?", "1.3",
                       "[the open-questions register](../09-OPEN-QUESTIONS.md#q2)"),
                      plan["resolve"])

    def test_an_open_deferral_expiring_at_the_event(self):
        rows, block = self.resolve(event="`v1 release`")
        found = [r for r in rows if r[0].startswith("DEF-")]
        self.assertEqual(found, [("DEF-1 — open, expiring at `v1 release`",
                                  "the goal's event", "[its entry in 13](../13-DEFERRALS.md#def-1)")])
        self.assertNotIn("**No event**", block)

    def test_no_event_line_lists_no_deferral(self):
        rows, block = self.resolve()
        self.assertEqual([r for r in rows if r[0].startswith("DEF-")], [])
        self.assertIn("- **No event** — the goal names none", block)

    def test_a_task_scoped_user_gate_and_a_phase_scoped_one_only_where_taken_whole(self):
        rows, _ = self.resolve()
        gates = [(b, k) for b, k, _ in rows if b.startswith("`")]
        self.assertEqual(gates, [
            ("`look` — a gate the person runs, on every task", "every open task — Flow A, B"),
            ("`e2e` — a gate the person runs, when a phase closes",
             "phase 1's close — Flow A")])
        self.assertIn("[the gate table](../10-PROGRESS-TRACKER.md#gate-table)",
                      [r for b, _, r in rows if b.startswith("`look`")])
        rows, _ = self.resolve(rows=[("A — first", "1.1, 1.2, 1.3"),
                                     ("B — second", "2.1, 2.2")])
        self.assertEqual([b for b, _, _ in rows if "`e2e`" in b or "`perf`" in b
                          or "`unit`" in b], [])

    def test_a_user_gate_a_task_opts_into_blocks_that_task(self):
        """1.3 opts into `perf` - a milestone's gate, never listed for the
        table's scope - so it blocks 1.3. An agent's gate is never listed, and
        a task-scoped user gate is already listed for every open task."""
        text = resolve_text().replace("Q3 · **Read:** `x.md` (x)",
                                      "Q3 · **Read:** `x.md` (x) · **Gates:** "
                                      "+perf +unit +look")
        plan, _ = plan_of(text, flow_file(self.ROWS, targets="2.1, 2.2"))
        gates = [(b, k) for b, k, _ in plan["resolve"] if b.startswith("`")]
        self.assertEqual(gates, [
            ("`look` — a gate the person runs, on every task", "every open task — Flow A, B"),
            ("`e2e` — a gate the person runs, when a phase closes",
             "phase 1's close — Flow A"),
            ("`perf` — a gate the person runs, opted into by the task", "1.3")])

    def test_an_open_task_with_no_read_and_never_a_done_one(self):
        rows, block = self.resolve()
        self.assertIn(("a task with no `Read:`", "2.2",
                       "its task line, in [10-PROGRESS-TRACKER.md](../10-PROGRESS-TRACKER.md)"),
                      rows)
        self.assertIn("| Blocker | Blocks | Recorded in |", block)

    def test_nothing_to_resolve_first(self):
        _, block = plan_of(tracker_text(BASE), flow_file([("A — first", "phase 1"),
                                                          ("B — second", "2.1")]))
        self.assertIn("## Resolve first\n\nNothing to resolve first.", block)


PROPOSAL = tracker_text(
    ["## Phase 4 — Four", ""],
    task("4.1", "5.3", read="[PLAN-X §1](plans/PLAN-X.md#one) (x)"),
    task("4.2", "4.1", read="[PLAN-X §2](plans/PLAN-X.md#two) (x)"),
    task("4.3", read="`q.md` (q)", title="([A-5](#a-5)) c"),
    task("4.4", read="[PLAN-X §3](plans/PLAN-X.md#three) (x)", title="([A-5](#a-5)) d"),
    task("4.5", read="`r.md` (r)", title="([A-5](#a-5)) e"),
    task("4.7", title="not needed"),
    ["", "## Phase 5 — Five _(a note)_", ""],
    task("5.1", glyph="x"), task("5.2", "5.1"), task("5.3", "5.2"),
    ["", "## Phase 6 — Six", ""],
    task("6.1", "4.2, 4.3, 4.4, 4.5", title="The release, at last. Then more"),
    task("6.2", title="not needed either"),
    ["", "### A-5 — five things arrive {#a-5} · 2026-01-01", ""])


class TestTheProposal(unittest.TestCase):
    """From the tracker alone: whole phases, then design docs, then amendments;
    listed so each flow's open dependencies sit in an earlier one."""

    def propose(self, text=PROPOSAL, targets=("6.1",)):
        return tracker.propose_flows(tasks_of(text), list(targets),
                                     tracker.flow_context({tracker.TRACKER_FILE: text}))

    def test_whole_phase_design_doc_amendment_and_order(self):
        """4.4 fits PLAN-X and A-5 and goes to its design doc; phase 5 is
        needed whole and taken whole; PLAN-X's flow waits on 5.3, so it is
        listed after phase 5 though its ids run lower."""
        self.assertEqual(self.propose(), [
            ("A — five things arrive (A-5)", ["4.3", "4.5"], []),
            ("B — Five", [], ["5"]),
            ("C — PLAN-X", ["4.1", "4.2", "4.4"], []),
            ("D — The release, at last", ["6.1"], [])])

    def test_two_design_docs_tie_to_the_lower_ids(self):
        text = tracker_text(["## Phase 7 — Seven", ""],
                            task("7.1", read="[P](plans/PLAN-P.md#a) (p)"),
                            task("7.2", read="[Q](plans/PLAN-Q.md#a) (q)"),
                            task("7.3", read="[P](plans/PLAN-P.md#b) (p), [Q](plans/PLAN-Q.md#b) (q)"),
                            task("7.9", "7.1, 7.2, 7.3"), task("7.10"))
        self.assertEqual(self.propose(text, ["7.9"]), [
            ("A — PLAN-P", ["7.1", "7.3"], []),
            ("B — PLAN-Q", ["7.2"], []),
            ("C — t", ["7.9"], [])])

    def test_the_proposal_passes_its_own_check(self):
        rows = self.propose()
        tasks = tasks_of(PROPOSAL)
        plan = tracker.lay_out(tasks, {"goal": None, "targets": ["6.1"], "event": None,
                                       "rows": rows, "proposed": True},
                               tracker.flow_context({tracker.TRACKER_FILE: PROPOSAL}))
        self.assertEqual(plan["errors"], [])
        self.assertIn("**Proposed from the tracker alone**",
                      tracker.flows_block(plan, tasks, DATE))

    def test_the_same_tracker_always_proposes_the_same_grouping(self):
        """The task lines in reverse order, and two hash seeds, all agree."""
        lines = PROPOSAL.split("\n")
        starts = [n for n, line in enumerate(lines) if line.startswith("- [")]
        pairs = [lines[n:n + 2] for n in reversed(starts)]
        rest = [line for n, line in enumerate(lines)
                if n not in starts and n - 1 not in starts]
        shuffled = "\n".join([line for pair in pairs for line in pair] + rest)
        self.assertEqual(self.propose(shuffled), self.propose())
        root = plan_set(self, PROPOSAL)
        outs = [run(TRACKER_SCRIPT, root, "flow", "--targets", "6.1", "--date", DATE,
                    PYTHONHASHSEED=seed) for seed in ("1", "2")]
        self.assertEqual(outs[0], outs[1])
        self.assertEqual(outs[0][0], 0)

    def test_the_command_prints_the_table_then_the_block(self):
        root = plan_set(self, PROPOSAL)
        code, out, _ = run(TRACKER_SCRIPT, root, "flow", "--targets", "6.1", "--date", DATE)
        self.assertEqual(code, 0, out)
        self.assertTrue(out.startswith("## The flows, as chosen\n\n| Flow | Takes |\n|---|---|\n"
                                       "| A — five things arrive (A-5) | 4.3, 4.5 |\n"
                                       "| B — Five | phase 5 |\n"), out)
        self.assertIn("<!-- kf:generated:flows · tracker.py · 2026-11-26 -->", out)
        self.assertEqual(run(TRACKER_SCRIPT, root, "flow", "--targets", "9.9")[0], 1)


class TestTheFlowCommand(unittest.TestCase):

    def setUp(self):
        self.flow = flow_file([("A — first", "phase 1"), ("B — second", "2.1")])
        self.root = plan_set(self, tracker_text(BASE), {"FLOW-SHIP.md": self.flow})

    def test_a_bare_goal_name_resolves_to_its_flow_file(self):
        by_path = run(TRACKER_SCRIPT, self.root, "flow",
                      os.path.join("docs", "flows", "FLOW-SHIP.md"), "--date", DATE)
        self.assertEqual(by_path[0], 0, by_path[1])
        for name in ("ship", "SHIP", "FLOW-SHIP"):
            self.assertEqual(run(TRACKER_SCRIPT, self.root, "flow", name, "--date", DATE),
                             by_path, name)
        code, out, _ = run(TRACKER_SCRIPT, self.root, "flow", "nowhere")
        self.assertEqual(code, 1)
        self.assertIn("no flow file for 'nowhere'", out)

    def test_nothing_is_written(self):
        before = snapshot(self.root)
        for argv in (["flow", "ship"], ["flow", "--targets", "2.1"]):
            self.assertEqual(run(TRACKER_SCRIPT, self.root, *argv)[0], 0)
        self.assertEqual(snapshot(self.root), before)

    def test_a_flow_file_on_another_drive_is_a_usage_error(self):
        docs = os.path.join(self.root, "docs")
        path = os.path.join(docs, "flows", "FLOW-SHIP.md")
        for argv in (["flow", path], ["wave", "--flow", path]):
            with self.subTest(command=argv[0]), patch.object(os.path, "relpath", side_effect=ValueError):
                with patch("sys.stderr", new_callable=io.StringIO) as err:
                    self.assertEqual(tracker.main(["--docs", docs] + argv), 2)
                self.assertIn("same drive", err.getvalue())
                self.assertEqual(len(err.getvalue().splitlines()), 1)

    def test_neither_a_goal_nor_targets_is_a_usage_error(self):
        """Both together were once a usage error; now they update
        the goal's file - TestUpdatingAGoalsFile holds what that prints."""
        self.assertEqual(run(TRACKER_SCRIPT, self.root, "flow")[0], 2)
        self.assertEqual(run(TRACKER_SCRIPT, self.root, "flow", "ship", "--targets", "2.1")[0], 0)

    def test_the_block_is_stamped_with_the_date(self):
        _, out, _ = run(TRACKER_SCRIPT, self.root, "flow", "ship", "--date", DATE)
        self.assertTrue(out.startswith("<!-- kf:generated:flows · tracker.py · "
                                       "2026-11-26 -->\n"))
        self.assertTrue(out.rstrip().endswith("<!-- /kf:generated:flows -->"))
        self.assertEqual(tracker.parse_flow_file(self.flow + "\n" + out)["block"], out.rstrip())


def listed_deferrals(out):
    """The deferral entries a printed block's *Resolve first* links to."""
    section = out.split("## Resolve first")[1].split("## How the flows were computed")[0]
    return re.findall(r"\(\.\./13-DEFERRALS\.md#(def-\d+)\)", section)


class TestTheProposalsEvent(unittest.TestCase):
    """`flow --targets` takes the goal's event, read as a file's Event line is."""

    def setUp(self):
        self.root = plan_set(self, tracker_text(BASE), **{tracker.DEFERRALS_FILE: DEFERRALS})

    def test_the_open_deferrals_at_the_event_and_never_an_accepted_one(self):
        """At `v1 release` the register holds one scheduled entry, one
        accepted, one closed; a fourth expires at another event. Only the
        scheduled one is listed."""
        code, out, err = run(TRACKER_SCRIPT, self.root, "flow", "--targets", "2.1",
                             "--event", "v1 release", "--date", DATE)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(listed_deferrals(out), ["def-1"])
        self.assertIn("open, expiring at `v1 release` | the goal's event |", out)
        self.assertNotIn("**No event**", out)
        code, out, _ = run(TRACKER_SCRIPT, self.root, "flow", "--targets", "2.1")
        self.assertEqual(code, 0, out)
        self.assertEqual(listed_deferrals(out), [])
        self.assertIn("- **No event** — the goal names none", out)

    def test_the_event_is_matched_as_the_written_files_event_line_is(self):
        """The proposal, written with its event cased and spaced otherwise,
        lists the same deferrals the proposal did."""
        _, proposed, _ = run(TRACKER_SCRIPT, self.root, "flow", "--targets", "2.1",
                             "--event", "v1 release")
        rows = re.findall(r"^\| ([A-Z] — [^|]*?) \| ([^|]*?) \|$", proposed.split("<!--")[0],
                          re.M)
        self.assertEqual(rows, [("A — First", "phase 1"), ("B — t", "2.1")])
        flow = flow_file(rows, event="`V1  Release` — the day it ships.")
        with open(os.path.join(self.root, "docs", "flows", "FLOW-SHIP.md"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(flow)
        code, written, _ = run(TRACKER_SCRIPT, self.root, "flow", "ship")
        self.assertEqual(code, 0, written)
        section = lambda out: out.split("## Resolve first")[1].split("## How")[0]  # noqa: E731
        self.assertEqual(section(written), section(proposed))
        self.assertEqual(listed_deferrals(written), ["def-1"])

    def test_an_event_given_with_a_flow_file_is_a_usage_error(self):
        flow = flow_file([("A — first", "phase 1"), ("B — second", "2.1")])
        root = plan_set(self, tracker_text(BASE), {"FLOW-SHIP.md": flow})
        code, out, err = run(TRACKER_SCRIPT, root, "flow", "ship", "--event", "v1 release")
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("a flow file's Event line is its event", err)
        self.assertEqual(err.count("\n"), 1)
        self.assertEqual(run(TRACKER_SCRIPT, root, "flow", "--event", "v1 release")[0], 2)
        code, out, err = run(TRACKER_SCRIPT, root, "flow", "ship", "--targets", "2.1",
                             "--event", "v1 release")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("a flow file's Event line is its event", err)


# Phase 3 arrived after the file was written: 2.1 now waits on 3.1.
JOINED = tracker_text(
    BASE[:BASE.index("- [ ] **2.1** t.")],
    task("2.1", "1.3, 3.1"), task("2.2"),
    ["", "## Phase 3 — Third", ""],
    task("3.1", read="[Z](plans/PLAN-Z.md#a) (z)"),
    task("3.2", "2.1", read="[Z](plans/PLAN-Z.md#b) (z)"),
    task("3.3", read="[Z](plans/PLAN-Z.md#c) (z)"))
KEPT = [("A — first", "phase 1"), ("B — second", "2.1")]


class TestUpdatingAGoalsFile(unittest.TestCase):
    """`flow <file> --targets <ids>`: the person's rows kept, what left
    struck, and each task that joined placed before the first flow that waits
    on it - never appended after a flow that needs it."""

    def update(self, text, rows, targets, file_targets="2.1"):
        tasks = tasks_of(text)
        goal = tracker.parse_flow_file(flow_file(rows, targets=file_targets))
        ctx = tracker.flow_context({tracker.TRACKER_FILE: text})
        got = tracker.update_flows(tasks, goal, list(targets), ctx)
        if got["stop"] is None:
            plan = tracker.lay_out(tasks, dict(goal, targets=list(targets), rows=got["rows"]),
                                   ctx)
            self.assertEqual(plan["errors"], [], got["rows"])
        return got

    def test_a_joined_task_a_kept_flow_waits_on_goes_before_it(self):
        """Appended last, 3.1 would sit after Flow B, which waits on it - the
        defect. It goes above B, with the next free letter, and the note
        offers re-lettering with its warning."""
        got = self.update(JOINED, KEPT, ["2.1"])
        self.assertEqual(got["rows"], [("A — first", [], ["1"]), ("C — PLAN-Z", ["3.1"], []),
                                       ("B — second", ["2.1"], [])])
        self.assertIn("Flow C is placed above Flow B, the first flow that waits on it.",
                      got["notes"])
        self.assertIn("Re-lettered in row order instead: C → B, B → C — which renames kept "
                      "flows, so a prompt naming a flow by its letter would mean another.",
                      got["notes"][-1])
        self.assertIn("the table now reads out of letter order", got["notes"][-1])

    def test_a_joined_task_nothing_waits_on_goes_last(self):
        """Nothing waits on 2.2, so it is last, and no note offers
        re-lettering."""
        got = self.update(tracker_text(BASE), KEPT, ["2.1", "2.2"])
        self.assertEqual(got["rows"][-1], ("C — t", ["2.2"], []))
        self.assertEqual(got["rows"][:2], [("A — first", [], ["1"]), ("B — second", ["2.1"], [])])
        self.assertEqual(got["notes"], [])

    def test_a_group_one_place_holds_stays_whole(self):
        """3.1 and 3.3 read PLAN-Z, and both fit above B: one row."""
        got = self.update(JOINED, KEPT, ["2.1", "3.3"])
        self.assertEqual(got["rows"][1], ("C — PLAN-Z", ["3.1", "3.3"], []))

    def test_a_group_whose_members_need_different_places_splits(self):
        """3.1 must sit above B, and 3.2 waits on B, so it must sit below:
        one PLAN-Z row could not hold both, so each goes where it fits."""
        got = self.update(JOINED, KEPT, ["2.1", "3.2"])
        self.assertEqual(got["rows"], [("A — first", [], ["1"]), ("C — PLAN-Z", ["3.1"], []),
                                       ("B — second", ["2.1"], []), ("D — PLAN-Z", ["3.2"], [])])

    def test_a_task_that_left_is_struck_and_a_row_it_empties_dropped(self):
        """2.2 leaves: struck from B, and C, which took only 2.3, is dropped -
        its letter never reused, so the row that joins is D."""
        text = tracker_text(BASE, task("2.3"), task("2.4"))
        rows = [("A — first", "phase 1"), ("B — second", "2.1, 2.2"), ("C — third", "2.3")]
        got = self.update(text, rows, ["2.1", "2.4"], file_targets="2.1, 2.2, 2.3")
        self.assertEqual(got["rows"], [("A — first", [], ["1"]), ("B — second", ["2.1"], []),
                                       ("D — t", ["2.4"], [])])
        self.assertEqual(got["notes"], [
            "Struck from Flow B: 2.2 — no target needs it now.",
            "Dropped: Flow C — every task it took left the targets."])

    def test_no_place_holds_stops_and_names_the_move_that_would(self):
        """B waits on 3.1, and 3.1 waits on 2.2 in C, below B. No place for
        3.1 holds while B stays above C, so nothing is placed; moving C above
        B holds, and is the ⭐ - moving B below C is the same order, said once."""
        text = JOINED.replace("- [ ] **3.1** t.\n  - **Deps:** —",
                              "- [ ] **3.1** t.\n  - **Deps:** 2.2")
        rows = KEPT + [("C — third", "2.2")]
        got = self.update(text, rows, ["2.1", "2.2"], file_targets="2.1, 2.2")
        self.assertEqual(got["stop"], [
            "⚠ Flow B waits on 3.1, which joins the goal — 2.1 needs it — and 3.1 waits on "
            "2.2, open in Flow C, a later flow: no place holds without changing a row the "
            "person made. Nothing is written.",
            "  ⭐ move Flow C above Flow B — every row then holds"])
        self.assertEqual(got["rows"], [("A — first", [], ["1"]), ("B — second", ["2.1"], []),
                                       ("C — third", ["2.2"], [])])

    def test_a_joined_task_its_own_waiting_flow_holds_is_taken_into_it(self):
        """B waits on 3.1, and 3.1 waits on 2.2, in B itself: no move helps,
        and taking 3.1 into B does."""
        text = JOINED.replace("- [ ] **3.1** t.\n  - **Deps:** —",
                              "- [ ] **3.1** t.\n  - **Deps:** 2.2")
        rows = [("A — first", "phase 1"), ("B — second", "2.1, 2.2")]
        got = self.update(text, rows, ["2.1", "2.2"], file_targets="2.1, 2.2")
        self.assertIn("open in that flow itself", got["stop"][0])
        self.assertEqual(got["stop"][1:], ["  ⭐ take 3.1 into Flow B — every row then holds"])

    def test_the_command_prints_the_table_its_notes_then_the_block_a_write_regenerates(self):
        """What the pass shows is what the file regenerates once written."""
        root = plan_set(self, JOINED, {"FLOW-SHIP.md": flow_file(KEPT)})
        before = snapshot(root)
        code, out, _ = run(TRACKER_SCRIPT, root, "flow", "ship", "--targets", "2.1",
                           "--date", DATE)
        self.assertEqual(code, 0, out)
        self.assertEqual(snapshot(root), before)
        self.assertTrue(out.startswith(
            "## The flows, as chosen\n\n| Flow | Takes |\n|---|---|\n| A — first | phase 1 |\n"
            "| C — PLAN-Z | 3.1 |\n| B — second | 2.1 |\n\n"
            "Flow C is placed above Flow B, the first flow that waits on it.\n"), out)
        block = out[out.index("<!-- kf:generated:flows"):]
        written = flow_file([("A — first", "phase 1"), ("C — PLAN-Z", "3.1"),
                             ("B — second", "2.1")])
        with open(os.path.join(root, "docs", "flows", "FLOW-SHIP.md"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(written)
        code, regenerated, _ = run(TRACKER_SCRIPT, root, "flow", "ship", "--date", DATE)
        self.assertEqual((code, regenerated), (0, block))

    def test_the_command_exits_1_on_a_stop_and_writes_nothing(self):
        text = JOINED.replace("- [ ] **3.1** t.\n  - **Deps:** —",
                              "- [ ] **3.1** t.\n  - **Deps:** 2.2")
        root = plan_set(self, text, {"FLOW-SHIP.md": flow_file(KEPT + [("C — third", "2.2")],
                                                                targets="2.1, 2.2")})
        before = snapshot(root)
        code, out, _ = run(TRACKER_SCRIPT, root, "flow", "ship", "--targets", "2.1, 2.2")
        self.assertEqual(code, 1, out)
        self.assertTrue(out.startswith("⚠ Flow B waits on 3.1"), out)
        self.assertNotIn("kf:generated:flows", out)
        self.assertEqual(snapshot(root), before)


class TestTheTemplateHasThePrintedShape(unittest.TestCase):
    """The template's generated half is the printed block with placeholders, so
    every fixed line the generator prints stands in it, in order."""

    FIXED = ("## Flows", "| Wave | Tasks | Together or in sequence, and why |",
             "| Wave | Chunk | Tasks | Why they share context |", "waits on: ",
             "beyond the targets: ", "### Coverage", "## Resolve first",
             "| Blocker | Blocks | Recorded in |", "## How the flows were computed",
             "- **The target set** — ", "- **Members** — ", "- **Waves** — ",
             "- **Writes:** declared on ")

    def test_every_fixed_line_in_order(self):
        with open(TEMPLATE, encoding="utf-8") as fh:
            template = fh.read()
        got = tracker.parse_flow_file(template)
        self.assertIsNotNone(got["block"])
        text = tracker_text(BASE, GATES)
        _, printed = plan_of(text, flow_file([("A — first", "phase 1"),
                                              ("B — second", "2.1, 2.2")],
                                             targets="2.1, 2.2"))
        for block in (got["block"], printed):
            lines = block.split("\n")
            at = [next((n for n, line in enumerate(lines) if line.startswith(fixed)), None)
                  for fixed in self.FIXED]
            self.assertNotIn(None, at, block)
            self.assertEqual(at, sorted(at))
        self.assertIn("✓", got["block"])


class TestThisRepositorysProposal(unittest.TestCase):
    """A generator never run against a real file is a proposal."""

    def test_the_release_target_proposes_a_grouping_that_passes_its_check(self):
        if not os.path.isdir(PLAN_SET):
            self.skipTest(NO_PLAN_SET)
        code, out, _ = run(TRACKER_SCRIPT, ROOT, "flow", "--targets", "7.6")
        self.assertEqual(code, 0, out)
        self.assertIn("Every open task the targets need is taken by a flow.", out)
        self.assertNotIn("⚠", out)


# --------------------------------------------------------------------------
# doctor's flow checks

def written(flow, text, **extra):
    """A plan set as doctor collects it, the flow file carrying a block
    generated from `text` - fresh at the moment of writing."""
    files = {"00-README.md": README, "10-PROGRESS-TRACKER.md": text}
    files.update(extra)
    _, block = plan_of(text, flow, files)
    files["flows/FLOW-SHIP.md"] = flow + "\n" + block + "\n"
    return files


def found(files, severity=None):
    return sorted((f.check, f.severity) for f in doctor.check_flows(files)
                  if severity is None or f.severity == severity)


class TestDoctorFlowChecks(unittest.TestCase):

    ROWS = [("A — first", "phase 1"), ("B — second", "2.1")]

    def test_a_fresh_block_reports_nothing(self):
        self.assertEqual(found(written(flow_file(self.ROWS), tracker_text(BASE))), [])

    def test_a_box_flipped_since_the_block_was_generated_reports_nothing(self):
        files = written(flow_file(self.ROWS), tracker_text(BASE))
        files["10-PROGRESS-TRACKER.md"] = files["10-PROGRESS-TRACKER.md"].replace(
            "- [ ] **1.2**", "- [x] **1.2**")
        self.assertEqual(found(files), [])

    def test_a_regrouped_flow_is_stale(self):
        files = written(flow_file(self.ROWS), tracker_text(BASE))
        files["flows/FLOW-SHIP.md"] = files["flows/FLOW-SHIP.md"].replace(
            "| A — first | phase 1 |\n| B — second | 2.1 |",
            "| A — first | 1.1, 1.2 |\n| B — second | 1.3, 2.1 |")
        self.assertEqual(found(files), [("flow-stale", "error")])

    def test_a_dependency_changed_is_stale(self):
        files = written(flow_file(self.ROWS), tracker_text(BASE))
        files["10-PROGRESS-TRACKER.md"] = files["10-PROGRESS-TRACKER.md"].replace(
            "  - **Deps:** 1.3", "  - **Deps:** 1.2")
        got = doctor.check_flows(files)
        self.assertEqual([(f.check, f.severity) for f in got], [("flow-stale", "error")])
        self.assertIn("regenerate it with tracker.py flow", got[0].message)

    def test_a_task_added_to_a_whole_phase_is_stale(self):
        files = written(flow_file(self.ROWS), tracker_text(BASE))
        files["10-PROGRESS-TRACKER.md"] = tracker_text(BASE, task("1.4", "1.3"))
        self.assertEqual(found(files), [("flow-stale", "error")])

    def test_a_file_never_generated_is_stale(self):
        files = written(flow_file(self.ROWS), tracker_text(BASE))
        files["flows/FLOW-SHIP.md"] = flow_file(self.ROWS)
        self.assertEqual(found(files), [("flow-stale", "error")])

    def test_a_task_that_does_not_exist_or_is_cancelled(self):
        text = tracker_text(BASE, task("2.3", glyph="-"))
        files = written(flow_file([("A — first", "phase 1"), ("B — second", "2.1, 2.3")],
                                  targets="2.1, 9.9"), text)
        self.assertEqual(found(files), [("flow-task", "error"), ("flow-task", "error")])

    def test_a_flow_waiting_on_an_open_task_in_a_later_flow(self):
        files = written(flow_file([("A — second", "2.1"), ("B — first", "phase 1")]),
                        tracker_text(BASE))
        self.assertEqual(found(files), [("flow-later", "error")])

    def test_a_needed_task_no_flow_takes(self):
        files = written(flow_file([("A — first", "1.1, 1.2"), ("B — second", "2.1")]),
                        tracker_text(BASE))
        self.assertEqual(found(files), [("flow-uncovered", "error")])

    def test_a_flow_file_with_no_goal(self):
        for flow in (flow_file(self.ROWS, goal=None), flow_file(self.ROWS, targets=None)):
            self.assertEqual(found(written(flow, tracker_text(BASE))), [("flow-no-goal", "error")])

    def test_a_member_beyond_the_targets_waiting_on_untaken_work_warns(self):
        files = written(flow_file(self.ROWS), tracker_text(BASE, task("1.4", "2.2")))
        got = doctor.check_flows(files)
        self.assertEqual([(f.check, f.severity) for f in got], [("flow-stranded", "warn")])
        self.assertIn("1.4 waits on 2.2", got[0].message)

    def test_every_target_done_while_the_status_reads_active_warns(self):
        done = tracker_text(BASE).replace("- [ ] **", "- [x] **")
        self.assertEqual(found(written(flow_file(self.ROWS), done)), [("flow-reached", "warn")])
        reached = flow_file(self.ROWS, status="Reached 2026-11-26")
        self.assertEqual(found(written(reached, done)), [])

    def test_no_flows_directory_reports_nothing(self):
        self.assertEqual(doctor.check_flows({"00-README.md": README,
                                             "10-PROGRESS-TRACKER.md": tracker_text(BASE)}), [])
        self.assertIn("flows", doctor.CHECKS)

    def test_the_script_imports_the_generator_at_call_time(self):
        """Run as a script, doctor is `__main__` and imports tracker inside the
        check - which then imports doctor again, by its own name."""
        files = written(flow_file(self.ROWS), tracker_text(BASE))
        stale = files["flows/FLOW-SHIP.md"].replace("| B — second | 2.1 |",
                                                    "| B — second | 2.1, 2.2 |")
        root = plan_set(self, tracker_text(BASE), {"FLOW-SHIP.md": stale})
        code, out, _ = run(DOCTOR_SCRIPT, root, "--root", root)
        self.assertEqual(code, 1, out)
        self.assertIn("flow-stale", out)
        self.assertIn("flows/FLOW-SHIP.md", out)


# --------------------------------------------------------------------------
# wave --flow - what a flow run dispatches

TABLE = GATES[:GATES.index("## Open questions")]
QUESTIONS = GATES[GATES.index("## Open questions"):]
LOOK = "| `look` | `l` | task | user | yes |\n"


def flipped(text, *ids):
    for tid in ids:
        text = text.replace("- [ ] **%s**" % tid, "- [x] **%s**" % tid)
    return text


class TestWaveFlow(unittest.TestCase):
    """The one chunker over a flow's open tasks, computed fresh at each call:
    the block is the plan, never the schedule."""

    ROWS = [("A — first", "phase 1"), ("B — second", "2.1")]

    def root(self, text, flow=None, now=None, **extra):
        """A plan set whose flow file carries a block generated from `text`;
        the tracker on disk is `now` where given - boxes flipped, or the
        structure moved, since the block was written."""
        files = written(flow or flow_file(self.ROWS), text, **extra)
        return plan_set(self, now or text, {"FLOW-SHIP.md": files["flows/FLOW-SHIP.md"]},
                        **extra)

    def wave(self, root, *argv):
        return run(TRACKER_SCRIPT, root, "wave", "--flow", "ship", *argv)

    def test_a_clean_cut_of_the_first_flow_with_an_open_task(self):
        code, out, err = self.wave(self.root(tracker_text(BASE)))
        self.assertEqual(code, 0, out + err)
        self.assertIn("flow: A — first (the first flow in row order with an open task)\n"
                      "startable chunks in Flow A (1):\n  1. 1.2, 1.3\n"
                      "     cut:  a chain: 1.2 → 1.3\n", out)
        self.assertIn("together (0): nothing", out)
        self.assertNotIn("2.1", out.split("startable chunks")[1])
        self.assertNotIn("⚠", out)

    def test_each_call_is_cut_fresh_and_the_flows_run_in_row_order(self):
        """Boxes flipped since the block was written move no structure: the
        next call cuts what is open now, and moves to the next flow only when
        the one before it is done."""
        text = tracker_text(BASE)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2")))
        self.assertEqual(code, 0, out)
        self.assertIn("startable chunks in Flow A (1):\n  1. 1.3\n", out)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2", "1.3")))
        self.assertEqual(code, 0, out)
        self.assertIn("flow: B — second (the first flow in row order with an open task)\n"
                      "startable chunks in Flow B (1):\n  1. 2.1\n", out)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2", "1.3", "2.1")))
        self.assertEqual(code, 0, out)
        self.assertIn("every flow's members are done - nothing left to cut.", out)

    def test_a_flow_is_named_by_the_letter_its_row_starts_with(self):
        root = self.root(tracker_text(BASE))
        for name in ("A", "a"):
            code, out, _ = self.wave(root, name)
            self.assertEqual(code, 0, out)
            self.assertIn("flow: A — first (named)\nstartable chunks in Flow A (1):", out)
        code, out, _ = self.wave(root, "Z")
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ no flow 'Z' in the file — its flows are A, B", out)
        self.assertNotIn("startable chunks", out)

    def test_a_named_flow_waiting_on_an_earlier_flow_stops_before_cutting(self):
        text = tracker_text(BASE)
        code, out, _ = self.wave(self.root(text), "B")
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ 2.1 waits on 1.3, still open in Flow A, an earlier flow", out)
        self.assertIn("name no flow to run the first one with an open task", out)
        self.assertNotIn("startable chunks", out)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2", "1.3")), "B")
        self.assertEqual(code, 0, out)
        self.assertIn("flow: B — second (named)\nstartable chunks in Flow B (1):\n  1. 2.1\n",
                      out)

    def test_a_stale_block_refuses_naming_what_moved_as_doctor_does(self):
        """2.1 rewired to wait on 1.2 leaves 1.3 beyond the targets - the
        first line of the structure that moved, for both."""
        text = tracker_text(BASE)
        rewired = text.replace("  - **Deps:** 1.3", "  - **Deps:** 1.2")
        code, out, _ = self.wave(self.root(text, now=rewired))
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ the generated block is stale — it no longer matches the tracker, "
                      "first at: beyond the targets: 1.3\n", out)
        self.assertIn("bring the flow file up to date with /kf:plan --goal ship", out)
        self.assertNotIn("startable chunks", out)
        files = written(flow_file(self.ROWS), text)
        files["10-PROGRESS-TRACKER.md"] = rewired
        stale = [f.message for f in doctor.check_flows(files) if f.check == "flow-stale"]
        self.assertEqual(len(stale), 1)
        self.assertIn("first at: beyond the targets: 1.3 —", stale[0])

    def test_a_file_never_generated_refuses(self):
        root = plan_set(self, tracker_text(BASE), {"FLOW-SHIP.md": flow_file(self.ROWS)})
        code, out, _ = self.wave(root)
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ the flow file has no generated block", out)

    def test_a_grouping_that_cannot_run_refuses(self):
        flow = flow_file([("A — second", "2.1"), ("B — first", "phase 1")])
        code, out, _ = self.wave(self.root(tracker_text(BASE), flow=flow))
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ Flow A: 2.1 waits on 1.3, open in Flow B, a later flow — the "
                      "grouping cannot run as written", out)
        self.assertNotIn("startable chunks", out)

    def test_an_open_question_on_a_task_this_wave_dispatches_stops_it(self):
        text = tracker_text(BASE, QUESTIONS).replace("  - **Deps:** 1.2 ·",
                                                     "  - **Deps:** 1.2, [Q2](#q2), Q3 ·")
        code, out, _ = self.wave(self.root(text))
        self.assertEqual(code, 1, out)
        self.assertIn("  1. 1.2, 1.3\n", out)
        self.assertIn("⚠ stop before dispatching - a blocker on a task this wave would "
                      "dispatch:\n⚠ Q2 — is it one or two? — blocks 1.3 — recorded in the "
                      "tracker's open questions\n", out)
        self.assertNotIn("Q3", out)

    def test_a_blocker_stops_only_the_wave_that_would_dispatch_it(self):
        """A question on 2.1 holds Flow B, never Flow A; one on 1.5 holds the
        wave that dispatches 1.5, never the wave before it."""
        text = tracker_text(BASE, task("1.4", "1.3"), task("1.5", "1.4, [Q2](#q2)"),
                            QUESTIONS).replace("**2.1** t.\n  - **Deps:** 1.3 ·",
                                               "**2.1** t.\n  - **Deps:** 1.3, [Q2](#q2) ·")
        root = self.root(text)
        code, out, _ = self.wave(root)
        self.assertEqual(code, 0, out)
        self.assertIn("startable chunks in Flow A (1):\n  1. 1.2, 1.3, 1.4\n", out)
        self.assertNotIn("⚠", out)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2", "1.3", "1.4")))
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ Q2 — is it one or two? — blocks 1.5 —", out)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2", "1.3", "1.4", "1.5")))
        self.assertEqual(code, 1, out)
        self.assertIn("startable chunks in Flow B (1):\n  1. 2.1\n", out)
        self.assertIn("⚠ Q2 — is it one or two? — blocks 2.1 —", out)

    def test_a_user_gate_a_task_carries_never_stops_the_wave(self):
        """Read as *Resolve first* reads them - a task-scoped one for every
        task, a phase-scoped one only where the flow takes that phase whole, a
        task's own opt-in for that task, a milestone's never - and printed for
        the handoff only: the task lands unverified, and the person runs it."""
        handed = ("\nfor the handoff, never a stop - gates the person runs; a task carrying "
                  "one lands unverified until they run it:\n")
        code, out, _ = self.wave(self.root(tracker_text(BASE, TABLE)))
        self.assertEqual(code, 0, out)
        self.assertIn(handed + "  `look` — a gate the person runs, on every task — for every "
                      "open task — Flow A — recorded in the gate table\n  `e2e` — a gate the "
                      "person runs, when a phase closes — for phase 1's close — Flow A — "
                      "recorded in the gate table\n", out)
        self.assertNotIn("⚠", out)
        self.assertNotIn("`perf`", out)
        self.assertNotIn("`unit`", out)
        single = flow_file([("A — first", "1.1, 1.2, 1.3"), ("B — second", "2.1")])
        text = tracker_text(BASE, TABLE.replace(LOOK, ""))
        code, out, _ = self.wave(self.root(text, flow=single))
        self.assertEqual(code, 0, out)
        self.assertNotIn("for the handoff", out)
        opted = text.replace("  - **Deps:** 1.2 · **Read:** `x.md` (x)",
                             "  - **Deps:** 1.2 · **Read:** `x.md` (x) · **Gates:** +perf")
        code, out, _ = self.wave(self.root(opted, flow=single))
        self.assertEqual(code, 0, out)
        self.assertIn(handed + "  `perf` — a gate the person runs, opted into by the task — "
                      "for 1.3 — recorded in the gate table\n", out)
        self.assertNotIn("⚠", out)

    def test_a_question_still_stops_the_wave_beside_a_user_gate(self):
        text = tracker_text(BASE, TABLE, QUESTIONS).replace("  - **Deps:** 1.2 ·",
                                                            "  - **Deps:** 1.2, [Q2](#q2) ·")
        code, out, _ = self.wave(self.root(text))
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ Q2 — is it one or two? — blocks 1.3 —", out)
        self.assertNotIn("⚠ `", out)
        self.assertIn("  `look` — a gate the person runs, on every task — for every open task", out)

    def test_a_task_with_no_read_stops_the_wave(self):
        text = tracker_text(BASE).replace("  - **Deps:** 1.1 · **Read:** `x.md` (x)",
                                          "  - **Deps:** 1.1")
        code, out, _ = self.wave(self.root(text))
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ a task with no `Read:` — blocks 1.2 — recorded in its task line, "
                      "in 10-PROGRESS-TRACKER.md\n", out)

    def test_a_deferral_at_the_goals_event_never_stops_a_run(self):
        """Printed for the handoff and never with a ⚠: it blocks the event,
        which the expiry gate holds. The accepted and the closed entries at
        the same event are not printed at all."""
        flow = flow_file(self.ROWS, event="`v1 release`")
        code, out, _ = self.wave(self.root(tracker_text(BASE), flow=flow,
                                           **{tracker.DEFERRALS_FILE: DEFERRALS}))
        self.assertEqual(code, 0, out)
        self.assertIn("for the handoff, never a stop - open deferrals expiring at the goal's "
                      "event:\n", out)
        self.assertEqual(out.count("open, expiring at `v1 release` — recorded in its entry "
                                   "in 13"), 1)
        self.assertNotIn("⚠", out)

    def test_a_flow_whose_open_tasks_can_none_start_stops(self):
        """1.4 comes with phase 1 and waits on 2.2, which no flow takes: the
        flow's other tasks run, and then the flow can go no further."""
        text = tracker_text(BASE, task("1.4", "2.2"))
        code, out, _ = self.wave(self.root(text))
        self.assertEqual(code, 0, out)
        self.assertIn("  1. 1.2, 1.3\n", out)
        code, out, _ = self.wave(self.root(text, now=flipped(text, "1.2", "1.3")))
        self.assertEqual(code, 1, out)
        self.assertIn("⚠ nothing in Flow A can start: 1.4 waits on 2.2, open and taken by no "
                      "flow", out)

    def test_the_command_line_it_cannot_use_and_nothing_written(self):
        root = self.root(tracker_text(BASE))
        self.assertEqual(self.wave(root, "A", "B")[0], 2)
        self.assertEqual(self.wave(root, "--phase", "1")[0], 2)
        code, out, _ = run(TRACKER_SCRIPT, root, "wave", "--flow", "nowhere")
        self.assertEqual(code, 1, out)
        self.assertIn("no flow file for 'nowhere'", out)
        before = snapshot(root)
        for argv in ((), ("A",), ("B",)):
            self.wave(root, *argv)
        self.assertEqual(snapshot(root), before)

    def test_the_chunker_holds_back_a_task_whose_open_dependency_lies_outside(self):
        """`among` cuts only the open tasks it names, and an open dependency
        outside it still holds a task back - where `pool` would count it
        closed."""
        tasks = tasks_of(tracker_text(BASE))
        self.assertEqual(tracker.wave(tasks, among={"2.1"}), [])
        self.assertEqual([ch.members for ch in tracker.chunks(tasks, pool=["2.1"])], [["2.1"]])
        self.assertEqual(tracker.wave(tasks, among={"1.3"}), [])
        self.assertEqual([ch.members for ch in tracker.wave(tasks, among={"1.2", "1.3"})],
                         [["1.2", "1.3"]])


if __name__ == "__main__":
    unittest.main()
