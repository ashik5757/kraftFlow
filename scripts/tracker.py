#!/usr/bin/env python3
"""kraftFlow tracker tool - parse and lint a progress tracker.

Python 3 standard library only, no install step, no sidecar state. The markdown
is the source of truth, and there is exactly one command that writes it:
`theme --set <t> --write`, which re-renders the glyphs and invents nothing.
Everything else reads - `unplanned` reads git as well, for the commits since
its start point that cite no task; `pipeline` prints a CI workflow and writes
none, reading git only for the release it pins; and `gate` and `gate-open`,
which that workflow's steps call, read no plan set - `gate` runs the one
command its step hands it.

The grammar it implements is specified in references/tracker.md. Where the two
disagree, the reference wins and this file is the defect.

Usage:
    python scripts/tracker.py [--docs DIR] <command> ...

Without --docs the plan set is found by search: the one top-level directory
here that holds 10-PROGRESS-TRACKER.md. Every top-level directory is checked,
and docs/ is named first.

Exit codes:
    0   clean
    1   a check failed, a task named does not exist, or the plan directory is
        there without a file every plan set has - without its tracker, only
        where --docs names it, since the search finds no such directory; for
        `unplanned`, git could not be read, or gave no start point; for
        `flow`, a membership error, or a goal named with no flow file; for
        `pipeline`, a row or target it cannot copy without guessing, two
        targets' `!` patterns, a broken setup block, or a release it cannot
        pin; for `gate`, a required gate that is red - an advisory one's red,
        and nothing to check, exit 0
    2   a command line this script cannot use
    65  more than one plan set found, each one named; name one with --docs
    66  no plan set found, or none at the directory --docs names, so there was
        nothing to check
"""

import argparse
import bisect
import datetime
import io
import os
import re
import shlex
import shutil
import subprocess
import sys

# The anchor rules - what a link inside a plan set may name, and what a link
# into a file that ships may name - and the search that finds the plan set live
# in doctor.py beside this file, and are imported rather than copied: two
# implementations of one rule agree only where their tests happen to reach. The
# cost is that this script needs doctor.py next to it, and both ship together
# in `scripts/`.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import doctor  # noqa: E402

# --------------------------------------------------------------------------
# output

def _utf8_stdout():
    """Windows consoles default to a codepage that cannot print the glyphs."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:                                   # pragma: no cover
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


# --------------------------------------------------------------------------
# the glyph declaration

STATE_NAMES = ("todo", "active", "unverified", "done", "cancelled")

THEMES = {
    "ascii": {"todo": "[ ]", "active": "[~]", "unverified": "[?]",
              "done": "[x]", "cancelled": "[-]"},
    "emoji": {"todo": "[⬜]", "active": "[\U0001f504]",
              "unverified": "[\U0001f9ea]", "done": "[✅]",
              "cancelled": "[\U0001f6ab]"},
}

_YAML_FENCE = re.compile(r"```yaml\n(.*?)```", re.S)


def parse_declaration(readme_text):
    """Resolve the glyph declaration in 00-README.

    No block at all resolves to the ascii theme, so a tracker that never
    declares anything still parses. `theme:` picks the base set; any key under
    `states:` overrides that one state and the rest of the theme stands.
    """
    block = _YAML_FENCE.search(readme_text or "")
    theme, overrides, questions, scopes = "ascii", {}, {}, []
    if block:
        section = None
        for raw in block.group(1).split("\n"):
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            indent = len(raw) - len(raw.lstrip())
            line = raw.strip()
            if indent <= 2 and line.endswith(":"):
                section = line[:-1]
                continue
            m = re.match(r'^(\w+):\s*(.*)$', line)
            if not m:
                continue
            key, value = m.group(1), m.group(2).split("#")[0].strip()
            if indent <= 2:
                section = None
                if key == "theme":
                    theme = value or "ascii"
                elif key == "scopes":
                    scopes = [v.strip() for v in value.strip("[]").split(",") if v.strip()]
                continue
            value = value.strip('"').strip("'")
            if section == "states":
                overrides[key] = value
            elif section == "questions":
                questions[key] = value

    states = dict(THEMES.get(theme, THEMES["ascii"]))
    states.update({k: v for k, v in overrides.items() if k in STATE_NAMES})
    return {"theme": theme, "states": states, "questions": questions,
            "scopes": scopes, "overrides": overrides,
            "unknown_states": sorted(set(overrides) - set(STATE_NAMES))}


def glyph_to_state(states):
    """Invert the declaration. A glyph meaning two states is a lint failure,
    so the caller checks for collisions rather than this silently picking one."""
    out = {}
    for name in STATE_NAMES:
        inner = states[name][1:-1] if len(states[name]) >= 2 else states[name]
        out.setdefault(inner, []).append(name)
    return out


# --------------------------------------------------------------------------
# the task line
#
# Parsed permissively and validated strictly. A parser whose glyph class is
# built from the declaration silently SKIPS an undeclared glyph - it reports
# fewer tasks rather than failing, which is the worst outcome for a tool whose
# job is counting. So the scan accepts any bracketed glyph and lint decides.

TASK = re.compile(
    r"^(?P<indent>[ \t]*)- \[(?P<glyph>[^\]]{0,4})\] "
    r"\*\*(?P<id>\d+\.\d+)\*\* "
    r"(?P<title>.*?)"
    r"(?:\s*_\((?P<note>.*)\)_)?$"
)
ANNOTATION_LINE = re.compile(r"^[ \t]+- (?P<body>\*\*\w+:\*\*.*)$")
ANNOTATION = re.compile(r"\*\*(?P<key>\w+):\*\* (?P<value>[^·]*)")

# Where a bounded value ends, per references/tracker.md SENTENCE-END:
# the first period followed by whitespace or the end of the block. A period with
# a digit or letter after it is INSIDE the value.
#
# The rule exists because the grammar used to state none, and the two readers of
# it guessed differently. `[^.]*\.` ended an amendment mark inside a task id like `6.1` and
# prepended the leftover `1.` to the as-built note - so a todo task acquired a
# note it never had and failed `premature-note`. One rule, written once, read by
# both: a second terminator invented here is the same bug again.
VALUE_BODY = r"(?:[^.]|\.(?!\s|$))*"      # the value itself
VALUE_STOP = r"(?:\.(?=\s|$)|$)"          # SENTENCE-END
VALUE_END = VALUE_BODY + VALUE_STOP        # the value and its terminator

AMEND_MARK = re.compile(
    r"\*\*Amended (?:\[)?([A-Z]-\d+)(?:\]\([^)]*\))?:\*\*" + VALUE_END)
OUT_OF_ORDER = re.compile(r"⚠\s*\*\*out-of-order:")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


class Task(object):
    __slots__ = ("id", "glyph", "state", "title", "note", "line_no",
                 "annotations", "deps", "amendments", "residue")

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))

    def __repr__(self):                                      # pragma: no cover
        return "<Task %s %s>" % (self.id, self.state)


def parse_tasks(tracker_text, declaration):
    """Return (tasks, parse_problems). A line that looks like a task but
    carries an undeclared glyph is returned as a task with state None."""
    by_glyph = {}
    for inner, names in glyph_to_state(declaration["states"]).items():
        by_glyph[inner] = names[0] if len(names) == 1 else None

    lines = tracker_text.split("\n")
    tasks, problems = [], []
    for i, line in enumerate(lines):
        m = TASK.match(line)
        if not m:
            continue
        note = m.group("note") or ""
        marks = AMEND_MARK.findall(note)
        residue = AMEND_MARK.sub("", note).strip()
        task = Task(
            id=m.group("id"), glyph=m.group("glyph"),
            state=by_glyph.get(m.group("glyph")), title=m.group("title"),
            note=note, line_no=i + 1, annotations={}, deps=[],
            amendments=marks, residue=residue,
        )
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        am = ANNOTATION_LINE.match(nxt)
        if am:
            for a in ANNOTATION.finditer(am.group("body")):
                task.annotations[a.group("key")] = a.group("value").strip()
        else:
            problems.append((task, "no-annotation-line"))
        raw_deps = task.annotations.get("Deps", "")
        task.deps = [d.strip() for d in raw_deps.split(",")
                     if d.strip() and d.strip() != "—"]
        tasks.append(task)
    return tasks, problems


# --------------------------------------------------------------------------
# lint

class Finding(object):
    __slots__ = ("severity", "rule", "where", "message")

    def __init__(self, severity, rule, where, message):
        self.severity, self.rule = severity, rule
        self.where, self.message = where, message

    def __str__(self):
        return "%-5s %-22s %-6s %s" % (self.severity, self.rule,
                                       self.where or "-", self.message)


def _cycles(tasks):
    graph = dict((t.id, [d for d in t.deps if re.match(r"^\d+\.\d+$", d)])
                 for t in tasks)
    colour, found = {}, []

    def walk(node, stack):
        if colour.get(node) == 2:
            return
        if colour.get(node) == 1:
            found.append(" -> ".join(stack[stack.index(node):] + [node]))
            return
        colour[node] = 1
        for dep in graph.get(node, []):
            walk(dep, stack + [node])
        colour[node] = 2

    for tid in graph:
        walk(tid, [])
    return found


def lint(tracker_text, readme_text, anchors=None, records_text=""):
    """Return a list of Findings. Errors fail; warnings report.

    A warning is a finding whose acceptance belongs in the deferral register,
    not in this script - there is deliberately no suppression mechanism here,
    because a suppression list is a second register with none of the
    obligations of the real one.

    `records_text` is a separate `12-AMENDMENTS`, where the amendment
    register is not folded into the tracker.
    """
    decl = parse_declaration(readme_text)
    out = []

    for name in decl["unknown_states"]:
        out.append(Finding("error", "unknown-state", None,
                           "declaration names a state that does not exist: %r" % name))
    for inner, names in glyph_to_state(decl["states"]).items():
        if len(names) > 1:
            out.append(Finding("error", "duplicate-glyph", None,
                               "glyph %r means %s" % (inner, " and ".join(names))))

    tasks, problems = parse_tasks(tracker_text, decl)
    by_id = {}
    for t in tasks:
        by_id.setdefault(t.id, []).append(t)

    for tid, group in sorted(by_id.items()):
        if len(group) > 1:
            out.append(Finding("error", "duplicate-id", tid,
                               "%d task lines share this id" % len(group)))

    other = "emoji" if decl["theme"] != "emoji" else "ascii"
    stray = dict((v[1:-1], k) for k, v in THEMES[other].items())
    for t in tasks:
        if t.state is None:
            if t.glyph in stray:
                out.append(Finding("error", "mixed-theme", t.id,
                                   "glyph %r is the %s theme's %r - a half-converted "
                                   "tracker parses, which is why this is an error"
                                   % (t.glyph, other, stray[t.glyph])))
            else:
                out.append(Finding("error", "unknown-glyph", t.id,
                                   "glyph %r is not in the declared set" % t.glyph))

    for t, kind in problems:
        out.append(Finding("error", "no-annotation-line", t.id,
                           "task line has no annotation line beneath it"))

    known = set(by_id)
    for t in tasks:
        if "Deps" not in t.annotations:
            out.append(Finding("error", "no-deps", t.id, "no Deps: annotation"))
        for d in t.deps:
            if re.match(r"^\d+\.\d+$", d) and d not in known:
                out.append(Finding("error", "dangling-dep", t.id,
                                   "Deps: names %s, which does not exist" % d))

    for chain in _cycles(tasks):
        out.append(Finding("error", "cycle", None, "dependency cycle: %s" % chain))

    for t in tasks:
        if t.state in ("done", "unverified") and not t.residue:
            out.append(Finding("error", "no-as-built", t.id,
                               "box is %s with no as-built note" % t.state))
        if t.state == "todo" and t.residue:
            out.append(Finding("error", "premature-note", t.id,
                               "todo box carries a note that is not an amendment mark"))
        if t.state in ("done", "unverified"):
            for d in t.deps:
                dep = by_id.get(d, [None])[0]
                if dep is not None and dep.state in ("todo", "active"):
                    if not OUT_OF_ORDER.search(t.note or ""):
                        out.append(Finding("error", "out-of-order", t.id,
                                           "is %s while dependency %s is %s"
                                           % (t.state, d, dep.state)))
        if "Blast" in t.annotations and "Rollback" not in t.annotations:
            out.append(Finding("error", "blast-no-rollback", t.id,
                               "declares a blast radius and no way back"))
        if t.state == "done" and _skipped_required(t.residue):
            out.append(Finding("error", "box-vs-gate-record", t.id,
                               "note records a skipped required gate but the box is done"))
        if t.state == "unverified" and not _skipped_required(t.residue):
            out.append(Finding("error", "box-vs-gate-record", t.id,
                               "box is unverified but the note names no skipped gate"))
        # Open work only. A closed line is never edited, so a reading list
        # added to it would claim a reading the work never had - and a warning
        # there names a fix nobody may make, burying the one that matters.
        if t.state in OPEN_STATES and "Read" not in t.annotations:
            out.append(Finding("warn", "no-read-list", t.id, "no Read: annotation"))

    if anchors is not None:
        for t in tasks:
            body = t.annotations.get("Read", "")
            for href in LINK.findall(body):
                if href.startswith(("http://", "https://")):
                    continue
                path, _, frag = href.partition("#")
                if frag and (path, frag) not in anchors:
                    out.append(Finding("error", "dead-read-anchor", t.id,
                                       "Read: points at %s, which does not exist" % href))

    out += lint_changelog(tracker_text, known)
    out += lint_applications(tracker_text, known, records_text)

    order = {"error": 0, "warn": 1}
    out.sort(key=lambda f: (order[f.severity], f.rule, f.where or ""))
    return out


GATES_SKIPPED = re.compile(r"\*\*Gates skipped:\*\*")
# The group is the value WITHOUT its terminator: this one is displayed, where
# the amendment mark's is consumed. The single optional space is deliberate -
# `\s*` would swallow a blanked-out code span and drop the first gate name,
# which is the bug this is fixing wearing a different hat.
GATE_RECORD = re.compile(
    r"\*\*Gates skipped:\*\* ?(" + VALUE_BODY + r")" + VALUE_STOP)
CODE_SPAN = re.compile(r"`[^`]*`")


def _blank_code(text):
    """Hide inline code spans while keeping every offset.

    The record has to be LOCATED with code spans hidden, because a document
    quoting the marked form is not an instance of it - and READ from the
    original, because the gate names are the value. Deleting the spans did
    both jobs with one tool and produced a field called *gates outstanding*
    containing no gate.
    """
    return CODE_SPAN.sub(lambda m: " " * len(m.group(0)), text or "")


def gate_record(note):
    """The `**Gates skipped:**` clause of an as-built note, or None."""
    note = note or ""
    m = GATE_RECORD.search(_blank_code(note))
    return note[m.start(1):m.end(1)].strip() if m else None


def _skipped_required(note):
    """The gate record is a MARKED CLAUSE in the as-built note, never a file.

    It cannot be prose. An earlier draft of this check matched phrases like
    "--no-verify" and flagged two tasks whose notes merely *described* the
    flag - which is the whole argument for a marked form: a record a parser
    has to interpret is a record that reports work as skipped because somebody
    wrote about skipping.

    Inline code spans are stripped first: a note that *documents* the marked
    form quotes it in backticks, and a quotation of the form is not an
    instance of it. The link checker makes the same exclusion for the same
    reason.
    """
    return bool(GATES_SKIPPED.search(CODE_SPAN.sub("", note or "")))


# --------------------------------------------------------------------------
# theme conversion
#
# The one writing path in this toolchain. It re-renders glyphs and
# invents nothing: the source it reads is the same declaration block it
# rewrites, so no second source of truth comes into existence.

THEME_LINE = re.compile(r"^(?P<lead>\s*theme:\s*)(?P<value>\S+)(?P<rest>.*)$", re.M)
STATE_DECL = re.compile(
    r'^(?P<lead>\s{4,}(?P<name>\w+):\s*)(?P<quote>["\']?)(?P<glyph>\[[^\]]{0,4}\])(?P=quote)',
    re.M)
LEGEND_ROW = re.compile(
    r"^(?P<lead>\|\s*`(?P<name>\w+)`\s*\|\s*)`(?P<glyph>\[[^\]]{0,4}\])`", re.M)


def source_map(resolved):
    """glyph -> state name, for every glyph this converter can recognise.

    Both shipped themes are included, not only the declared one. A tracker
    carrying two themes at once is precisely what `--set` exists to repair, so
    a converter that only knew the declared set would refuse the one file that
    needs it. The resolved set is applied last and therefore wins.
    """
    out = {}
    for theme in THEMES.values():
        for name, glyph in theme.items():
            out[glyph] = name
    for name, glyph in resolved.items():
        out[glyph] = name
    return out


def target_states(decl, theme):
    """The glyph set `--set <theme>` resolves to, and the overrides it keeps.

    A `states:` key whose value equals the CURRENT theme's value for that
    state is not an override - it is the theme written out longhand, which is
    the commonest shape of a declaration block. Rewriting those is what makes
    `--set` do the obvious thing. A key whose value differs is a deliberate
    choice; it survives, and it is reported by name.
    """
    base_old = THEMES.get(decl["theme"], THEMES["ascii"])
    kept = dict((k, v) for k, v in decl["overrides"].items()
                if k in STATE_NAMES and v != base_old.get(k))
    states = dict(THEMES[theme])
    states.update(kept)
    return states, kept


def retheme(tracker_text, readme_text, theme):
    """Return (new_readme, new_tracker, report). Pure; writes nothing."""
    decl = parse_declaration(readme_text)
    states, kept = target_states(decl, theme)
    by_glyph = source_map(decl["states"])
    mapping = dict((g, states[n]) for g, n in by_glyph.items() if states[n] != g)

    converted, unknown = {}, []

    def rewrite_task(m):
        glyph = "[" + m.group("glyph") + "]"
        name = by_glyph.get(glyph)
        if name is None:
            unknown.append((m.group("id"), glyph))
            return m.group(0)
        if mapping.get(glyph):
            converted[name] = converted.get(name, 0) + 1
            return m.group(0).replace(glyph, states[name], 1)
        return m.group(0)

    new_tracker = "\n".join(
        TASK.sub(rewrite_task, line) if TASK.match(line) else line
        for line in tracker_text.split("\n"))

    new_readme = THEME_LINE.sub(
        lambda m: m.group("lead") + theme + m.group("rest"), readme_text, count=1)
    new_readme = STATE_DECL.sub(
        lambda m: (m.group("lead") + m.group("quote") + states[m.group("name")]
                   + m.group("quote"))
        if m.group("name") in STATE_NAMES else m.group(0), new_readme)
    # The block is the source and the legend table beside it is its rendering.
    # A rewrite that left the table showing the old glyphs would manufacture
    # the exact drift notation.md warns about, in the same pass that claims to
    # have converted the file.
    new_readme = LEGEND_ROW.sub(
        lambda m: m.group("lead") + "`" + states[m.group("name")] + "`"
        if m.group("name") in STATE_NAMES else m.group(0), new_readme)

    return new_readme, new_tracker, {
        "from": decl["theme"], "to": theme, "states": states,
        "kept": kept, "converted": converted, "unknown": unknown,
        "readme_changed": new_readme != readme_text,
        "tracker_changed": new_tracker != tracker_text,
    }


# --------------------------------------------------------------------------
# derived views
#
# Everything here is computed from Deps: and nothing else. Derive, don't
# duplicate: a view that is recomputed can be stale-and-obviously-so, where a
# hand-maintained one is stale-and-silently-so.

OPEN_STATES = ("todo", "active")


def index(tasks):
    return dict((t.id, t) for t in tasks)


def layers(tasks):
    """A task with no dependencies is layer 1; any other is one deeper than
    its deepest dependency. The layer is how many steps must precede it."""
    by_id, depth = index(tasks), {}

    def walk(tid, seen):
        if tid in depth:
            return depth[tid]
        if tid in seen or tid not in by_id:
            return 0
        deps = [d for d in by_id[tid].deps if d in by_id]
        depth[tid] = 1 + max([walk(d, seen | {tid}) for d in deps] or [0])
        return depth[tid]

    for t in tasks:
        walk(t.id, set())
    return depth


def longest_chains(tasks):
    """Returns (length, [chain, ...]) - plural, deliberately.

    A graph routinely carries several paths of equal maximum depth. Reporting
    one invites the belief that shortening it helps, when shortening one of
    four changes nothing until the others move too.
    """
    by_id, best = index(tasks), {}

    def walk(tid, seen):
        if tid in best:
            return best[tid]
        if tid in seen:
            return []
        deps = [d for d in by_id[tid].deps if d in by_id]
        if not deps:
            best[tid] = [[tid]]
            return best[tid]
        sub = []
        for d in deps:
            sub.extend(walk(d, seen | {tid}))
        longest = max(len(c) for c in sub)
        best[tid] = [c + [tid] for c in sub if len(c) == longest]
        return best[tid]

    chains = []
    for t in tasks:
        chains.extend(walk(t.id, set()))
    if not chains:
        return 0, []
    length = max(len(c) for c in chains)
    unique, seen = [], set()
    for c in chains:
        if len(c) == length and tuple(c) not in seen:
            seen.add(tuple(c))
            unique.append(c)
    return length, unique


def startable(tasks):
    by_id = index(tasks)
    return sorted((t.id for t in tasks
                   if t.state in OPEN_STATES
                   and all(by_id[d].state not in OPEN_STATES
                           for d in t.deps if d in by_id)),
                  key=sort_key)


def blocked(tasks):
    by_id = index(tasks)
    out = {}
    for t in tasks:
        if t.state not in OPEN_STATES:
            continue
        open_deps = [d for d in t.deps if d in by_id and by_id[d].state in OPEN_STATES]
        open_deps += [d for d in t.deps if d not in by_id]
        if open_deps:
            out[t.id] = sorted(open_deps, key=sort_key)
    return out


def awaiting_verification(tasks):
    """Standing, not derived from Deps: - read from the box and the gate
    record. An unverified task is the one state that looks like progress from
    a distance and is not."""
    out = []
    for t in tasks:
        if t.state == "unverified":
            out.append((t.id, gate_record(t.note) or "unrecorded"))
    return out


# --------------------------------------------------------------------------
# chunks, and the wave
#
# A chunk is one to three open tasks that share context, run by one worker in
# dependency order. It is cut from the tracker, never authored, and it is
# startable only when every open dependency of its members lies inside it - so
# no worker waits on another mid-chunk. The wave is every startable chunk,
# each marked whether it may run beside the ones before it: `Deps:` proves
# ordering safety and says nothing about two chunks editing one file, which is
# what `Writes:` is for.

def scope_tokens(raw):
    """One `Writes:` entry as a token path, for prefix comparison.

        `src/billing/**`  -> ("src", "billing")
        05 §4            -> ("05", "§4")

    A glob truncates the path at the first wildcard token, which makes the
    scope BROADER than written. That direction is deliberate: see conflicts().
    """
    text = raw.strip().strip("`'\"").strip()
    text = re.sub(r"\s*§\s*", "/§", text)       # "05 §4" is a path into a doc
    text = text.replace("\\", "/").strip("/")
    out = []
    for token in text.split("/"):
        if not token:
            continue
        if "*" in token or "?" in token:
            break
        out.append(token)
    return tuple(out)


def write_scope(task):
    """The declared scopes, or None for undeclared. An empty value is
    undeclared: a dash is not a narrower scope, it is the absence of one."""
    raw = (task.annotations.get("Writes") or "").strip()
    if not raw or raw in ("\u2014", "-"):
        return None
    scopes = [scope_tokens(part) for part in raw.split(",") if part.strip()]
    return [sc for sc in scopes if sc] or None


def conflicts(a, b):
    """True when two scope lists may touch the same thing.

    One token path being a prefix of the other is a conflict, equality
    included: `src/billing` contains `src/billing/refund.py`, and `10` contains
    `10 §Decisions`. **When the test is unsure it reports a conflict, never a
    clearance** - a false conflict costs one serialised task, a false clearance
    costs a lost write, and only one of those is discovered afterwards.
    """
    for x in a:
        for y in b:
            if x[:len(y)] == y or y[:len(x)] == x:
                return True
    return False


def show_scope(scope):
    """A token path as it is written: `src/billing`, `05 §4`."""
    return "/".join(scope).replace("/§", " §")


# A `Read:` entry is a link - its label and its target - or a backticked path.
# The parenthesis after an entry says why it is read and is not part of it.
READ_LINK = re.compile(r"\[(?P<label>[^\]]*)\]\((?P<target>[^)\s]+)\)")

# A link to a register as a whole is a look-up of different ids, not shared
# context: two tasks citing the decision register cite different decisions. A
# link to one record in it - `#d-22`, `#q4`, `#def-7` - is one record's
# context, and joins like any other entry.
REGISTER_ANCHORS = ("decision-register", "open-questions")
REGISTER_FILES = ("08-TRACEABILITY.md", "09-OPEN-QUESTIONS.md", "13-DEFERRALS.md")


def is_register(target):
    """True for a link to a decision, question or deferral register as a whole."""
    path, _, fragment = target.partition("#")
    if fragment:
        return fragment in REGISTER_ANCHORS
    return path.replace("\\", "/").rsplit("/", 1)[-1] in REGISTER_FILES


def read_entries(task):
    """The task's `Read:` entries that can join it to another, in order, as
    (shown, key) pairs. A register as a whole is left out, and so is anything
    inside an entry's parenthesis - a path named while saying why is not one
    the task reads."""
    raw = task.annotations.get("Read") or ""
    out, i = [], 0
    while i < len(raw):
        ch = raw[i]
        if ch == "[":
            m = READ_LINK.match(raw, i)
            if m:
                label, target = m.group("label").strip(), m.group("target").strip()
                if not is_register(target):
                    out.append((label, ("link", label, target)))
                i = m.end()
                continue
        elif ch == "`":
            end = raw.find("`", i + 1)
            if end > i + 1:
                path = raw[i + 1:end].strip()
                out.append(("`%s`" % path, ("path", path)))
                i = end + 1
                continue
        elif ch == "(":
            depth, i = 1, i + 1
            while i < len(raw) and depth:
                depth += {"(": 1, ")": -1}.get(raw[i], 0)
                i += 1
            continue
        i += 1
    return out


# What joins two tasks, in the order a contested task is settled: a dependency
# first, because it is the only relation that saves a wait; intersecting
# `Writes:` next, since those run in sequence anyway; a shared `Read:` entry
# last, since it saves only reading.
DEPENDENCY, SHARED_WRITES, SHARED_READ = 0, 1, 2


def _join(a, b, scopes, reads):
    """(rank, detail) for the strongest reason two open tasks share context,
    or None. An undeclared scope is never a reason."""
    if a.id in b.deps or b.id in a.deps:
        return DEPENDENCY, None
    sa, sb = scopes[a.id], scopes[b.id]
    if sa and sb:
        for x in sa:
            for y in sb:
                if x[:len(y)] == y or y[:len(x)] == x:
                    return SHARED_WRITES, max(x, y, key=len)
    theirs = set(key for _, key in reads[b.id])
    shared = [shown for shown, key in reads[a.id] if key in theirs]
    if shared:
        return SHARED_READ, shared
    return None


def _run_order(members, needs):
    """The members in dependency order, ties to the lower id; None when the
    members' dependencies reach outside them or close a cycle."""
    if any(d not in members for m in members for d in needs[m]):
        return None
    left, order = set(members), []
    while left:
        ready = [m for m in left if not any(d in left for d in needs[m])]
        if not ready:
            return None
        first = min(ready, key=sort_key)
        order.append(first)
        left.discard(first)
    return order


def _shape(order, needs):
    """The dependency edges inside a chunk, in words, or None for none."""
    inside = set(order)
    edges = set((d, m) for m in order for d in needs[m] if d in inside)
    edges = set((x, z) for x, z in edges        # x -> z is implied by x -> y -> z
                if not any((x, y) in edges and (y, z) in edges for y in inside))
    if not edges:
        return None
    outs, ins = {}, {}
    for x, z in edges:
        outs.setdefault(x, []).append(z)
        ins.setdefault(z, []).append(x)
    if all(len(v) == 1 for v in outs.values()) and all(len(v) == 1 for v in ins.values()):
        path = [x for x in order if x in outs and x not in ins][:1]
        while path[-1] in outs:
            path.append(outs[path[-1]][0])
        return "a chain: " + " → ".join(path)
    if len(outs) == 1:
        (x, zs), = outs.items()
        return "a fan-out: %s → %s" % (x, ", ".join(sorted(zs, key=sort_key)))
    (z, xs), = ins.items()
    return "a fan-in: %s → %s" % (", ".join(sorted(xs, key=sort_key)), z)


def _reason(order, joins, links, needs):
    if len(order) == 1:
        others = sorted(links[order[0]], key=sort_key)
        if not others:
            return "on its own — shares context with no other open task here"
        return ("on its own — shares context with %s, but no join keeps a chunk "
                "at three tasks or fewer and startable" % ", ".join(others))
    parts = [_shape(order, needs)]
    for rank, detail in joins:
        if rank == SHARED_WRITES:
            parts.append("one write scope: `%s`" % show_scope(detail))
        elif rank == SHARED_READ:
            parts.append(("one Read: section: %s" if len(detail) == 1 else
                          "Read: sections in common: %s") % ", ".join(detail))
    seen = []
    for part in parts:
        if part and part not in seen:
            seen.append(part)
    return "; ".join(seen)


class Chunk(object):
    """One to three open tasks one worker runs, `members` in run order.
    `wave` fills in whether it may run beside the chunks before it."""
    __slots__ = ("members", "reason", "together", "why", "scopes")

    def __init__(self, members, reason):
        self.members, self.reason = members, reason
        self.together, self.why, self.scopes = False, None, None

    def __repr__(self):                                      # pragma: no cover
        return "<Chunk %s>" % ", ".join(self.members)


def chunks(tasks, phase=None, pool=None, among=None):
    """Cut the open tasks into chunks and return the startable ones, in order.

    Every startable task seeds a chunk. A chunk grows by a task that shares
    context with a member - a dependency in either direction, intersecting
    `Writes:`, or a shared `Read:` entry - bringing with it the open
    dependencies it still lacks, and only while the result stays at three tasks
    or fewer and startable. A chain longer than three is therefore cut from its
    startable end, and the rest waits for a later wave. Each step takes the
    best join anywhere: the strongest reason first, then the chunk with the
    lower first id, then the lower candidate - so a contested task goes where
    its strongest reason points, and **the same tracker always cuts the same
    chunks**. With `phase`, only that phase's open tasks are cut.

    With `pool`, the ids it names are cut whatever their state, as though each
    were open and every task outside it closed - the view a flow's layout is
    computed from, so a box flipping never moves it.

    With `among`, only the open tasks it names are cut, and an open
    dependency outside it still holds a task back - the view a flow run
    dispatches from, as `phase` is a phase run's.
    """
    by_id = index(tasks)
    if pool is None:
        pool = sorted(set(t.id for t in tasks if t.state in OPEN_STATES
                          and (phase is None or t.id.split(".")[0] == str(phase))
                          and (among is None or t.id in among)),
                      key=sort_key)
        inside = set(pool)
        needs = dict((tid, [d for d in by_id[tid].deps
                            if d in by_id and by_id[d].state in OPEN_STATES]) for tid in pool)
    else:
        pool = sorted(set(pool) & set(by_id), key=sort_key)
        inside = set(pool)
        needs = dict((tid, [d for d in by_id[tid].deps if d in inside]) for tid in pool)
    scopes = dict((tid, write_scope(by_id[tid])) for tid in pool)
    reads = dict((tid, read_entries(by_id[tid])) for tid in pool)
    links = dict((tid, {}) for tid in pool)
    for n, a in enumerate(pool):
        for b in pool[n + 1:]:
            why = _join(by_id[a], by_id[b], scopes, reads)
            if why:
                links[a][b] = links[b][a] = why

    home = dict((tid, frozenset([tid])) for tid in pool)
    joins = dict((home[tid], []) for tid in pool)

    def first(group):
        return min(sort_key(m) for m in group)

    def grow(group, task):
        """`group` with `task`'s chunk and every chunk holding an open
        dependency they still lack - or None past three, outside the pool, or
        round a cycle."""
        members, todo = set(group), [task]
        while todo:
            x = todo.pop()
            if x in members:
                continue
            if x not in inside:
                return None
            for m in home[x]:
                members.add(m)
                todo.extend(needs[m])
            if len(members) > 3:
                return None
        return members if _run_order(members, needs) else None

    while True:
        best = None
        for group in set(home.values()):
            if _run_order(group, needs) is None:
                continue
            for s in group:
                for c, why in links[s].items():
                    if c in group:
                        continue
                    key = (why[0], first(group), sort_key(c), sort_key(s))
                    if best is not None and key >= best[0]:
                        continue
                    merged = grow(group, c)
                    if merged is not None:
                        best = (key, frozenset(merged), why)
        if best is None:
            break
        _, merged, why = best
        absorbed = sorted(set(home[m] for m in merged), key=first)
        joins[merged] = [j for old in absorbed for j in joins.pop(old)] + [why]
        for m in merged:
            home[m] = merged

    out = []
    for group in sorted(set(home.values()), key=first):
        order = _run_order(group, needs)
        if order is not None:
            out.append(Chunk(order, _reason(order, joins[group], links, needs)))
    return out


def wave(tasks, phase=None, pool=None, among=None):
    """Every startable chunk, in order, each marked `together` - it may run
    beside the together chunks listed before it - or alone, with `why`.

    A chunk runs together only when every member declares `Writes:` and the
    union is disjoint from every earlier together chunk's. A member with no
    `Writes:` keeps its chunk alone, because an undeclared scope is never read
    as an empty one. `pool` and `among` are chunks()'s.
    """
    by_id = index(tasks)
    cut, cleared = chunks(tasks, phase, pool, among), []
    for n, ch in enumerate(cut, 1):
        undeclared = [m for m in ch.members if write_scope(by_id[m]) is None]
        if undeclared:
            ch.why = "no Writes: on %s" % ", ".join(undeclared)
            continue
        ch.scopes = []
        for m in ch.members:
            ch.scopes += [sc for sc in write_scope(by_id[m]) if sc not in ch.scopes]
        clash = []
        for k, other in cleared:
            hit = [m for m in other.members if conflicts(ch.scopes, write_scope(by_id[m]))]
            if hit:
                clash.append("chunk %d (%s)" % (k, ", ".join(hit)))
        if clash:
            ch.why = "its Writes: intersect %s" % "; ".join(clash)
            continue
        ch.together = True
        cleared.append((n, ch))
    return cut


def rounds(tasks, pool):
    """`pool` laid out wave by wave, as `wave` would cut it if each wave's
    chunks were done before the next: so a task sits in the wave after the
    latest one holding a task it depends on, unless a chunk carries it into
    that wave beside the dependency. Returns (waves, stuck) - `stuck` is what
    never became startable, which only a dependency cycle leaves."""
    left, out = set(pool), []
    while left:
        cut = wave(tasks, pool=left)
        if not cut:
            break
        out.append(cut)
        for ch in cut:
            left.difference_update(ch.members)
    return out, sorted(left, key=sort_key)


def impact(tasks, tid):
    """Everything that cannot start until this task closes, transitively."""
    rev = {}
    for t in tasks:
        for d in t.deps:
            rev.setdefault(d, []).append(t.id)
    seen, stack = set(), list(rev.get(tid, []))
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(rev.get(cur, []))
    return sorted(seen, key=sort_key)


def next_id(tasks, phase):
    """Never guess an id, never reuse one - including over cancelled tasks."""
    used = [int(t.id.split(".")[1]) for t in tasks if t.id.split(".")[0] == str(phase)]
    return "%s.%d" % (phase, (max(used) + 1) if used else 1)


def stats(tasks):
    by_state, by_phase = {}, {}
    for t in tasks:
        by_state[t.state] = by_state.get(t.state, 0) + 1
        phase = t.id.split(".")[0]
        row = by_phase.setdefault(phase, {})
        row[t.state] = row.get(t.state, 0) + 1
    return by_state, by_phase


def sort_key(tid):
    try:
        a, b = tid.split(".")
        return (int(a), int(b))
    except ValueError:                                       # pragma: no cover
        return (10 ** 6, 0)


# --------------------------------------------------------------------------
# generated blocks

GENERATED = "<!-- kf:generated:%s · tracker.py · %s -->"


def generated_block(name, body, date):
    """A derived block carries its generator and an absolute date, so a stale
    one is visibly stale rather than quietly wrong."""
    return "\n".join([GENERATED % (name, date), body,
                      "<!-- /kf:generated:%s -->" % name])


def critical_path_body(tasks):
    length, chains = longest_chains(tasks)
    lines = [" → ".join(c) for c in chains]
    head = ["```", lines[0] if lines else "(no tasks)", "```", ""]
    head.append("**%d deep.** %s" % (
        length,
        ("**There are %d co-equal chains of this depth, not one** — shortening any single "
         "one changes nothing until the others move too." % len(chains))
        if len(chains) > 1 else "A single longest chain."))
    head.append("")
    head.append("**Startable now:** %s" % (", ".join(startable(tasks)) or "nothing"))
    return "\n".join(head)


# --------------------------------------------------------------------------
# flows - a route toward a goal
#
# A goal's flow file has two halves. The authored half - the goal, its
# targets, and the table of what each flow takes, its rows in run order - is
# read here and never written. The generated half is computed from the tracker
# and printed: every member laid out as though nothing were done, so a box
# flipping changes a mark and never the layout, then the membership errors,
# what must be resolved first, and how it was computed. Nothing here writes a
# file - `flow` prints, as `graph --emit` does.

FLOW_OPEN =re.compile(r"^<!-- kf:generated:flows · tracker\.py · (?P<date>[^\n]*?) ?-->$", re.M)
FLOW_CLOSE = "<!-- /kf:generated:flows -->"
DONE_MARK = " ✓"
ERROR_MARK = "⚠"
HEADER_STATUS = re.compile(r"^\*\*Status:\s*(?P<value>[^*]*)\*\*")
HEADER_FIELD = re.compile(r"^\*\*(?P<label>Goal|Targets|From|Event)\.\*\*\s*")
# A task id standing on its own: never a piece of a dotted version number.
TASK_ID = re.compile(r"(?<![\w.])(\d+\.\d+)(?!\w|\.\d)")
PHASE_TAKEN = re.compile(r"\bphase\s+(\d+)\b", re.I)
PHASE_HEADING = re.compile(r"^## Phase (?P<phase>\d+) — (?P<title>.*)$", re.M)
# The amendment that added a task, written after its id: `([A-<n>](#a-<n>))`.
ADDED_BY = re.compile(r"^\(\[?(A-\d+)\]?(?:\([^)]*\))?\)\s*")
DESIGN_DOC = re.compile(r"^PLAN-.+\.md$")
QUESTION_ID = re.compile(r"\b(QS?)-?(\d+)\b")
QUESTIONS_FILE = "09-OPEN-QUESTIONS.md"
DEFERRALS_FILE = "13-DEFERRALS.md"


def _placeholder(value):
    """A value still in a template's angle brackets says nothing."""
    value = value.strip()
    return not value or (value.startswith("<") and value.endswith(">"))


def event_key(value):
    """An event as the expiry gate reads it - the backticked name where there
    is one, else the text up to its dash or its sentence's end - folded, so
    `v1 release` names one event however it is cased or spaced."""
    value = (value or "").strip()
    if _placeholder(value):
        return None
    span = re.match(r"`([^`]+)`", value)
    if span:
        value = span.group(1)
    else:
        value = re.split(r"\s+—\s+|\.(?=\s|$)", value)[0]
    value = re.sub(r"\s+", " ", value.strip(" \"'")).lower()
    return value or None


def parse_flow_file(text):
    """The authored half of a goal's flow file, and its generated block as it
    stands: {status, goal, targets, event, rows, block}. `rows` is one
    (cell, ids, phases) per row of *The flows, as chosen*, in order; `block`
    is None where nothing was ever generated."""
    fields, status, current = {}, None, None
    lines = text.split("\n")
    for line in lines:
        if line.startswith("## "):
            break
        body = line[1:].strip() if line.startswith(">") else ""
        if not body or body == "---":
            current = None
            continue
        st, field = HEADER_STATUS.match(body), HEADER_FIELD.match(body)
        if st:
            words = st.group("value").split()
            status, current = (words[0] if words else None), None
        elif field:
            current = field.group("label")
            fields[current] = [body[field.end():]]
        elif body.startswith("**"):
            current = None
        elif current:
            fields[current].append(body)
    value = dict((k, " ".join(v).strip()) for k, v in fields.items())
    goal = value.get("Goal", "")
    targets = [] if _placeholder(value.get("Targets", "")) else \
        TASK_ID.findall(value.get("Targets", ""))

    rows, section = [], None
    for n, line in enumerate(lines):
        if re.match(r"^## The flows, as chosen\b", line):
            section = n + 1
            break
    if section is not None:
        rest = []
        for line in lines[section:]:
            if line.startswith("## ") or FLOW_OPEN.match(line):
                break
            rest.append(line)
        body, inside = re.sub(r"<!--.*?-->", "", "\n".join(rest), flags=re.S), False
        for line in body.split("\n"):
            if not line.lstrip().startswith("|"):
                if inside:
                    break                       # the first table is the authored one
                continue
            inside, cells = True, _cells(line)
            if all(TABLE_RULE.match(c) for c in cells if c) or cells[0].strip("* ").lower() == "flow":
                continue
            takes = cells[1] if len(cells) > 1 else ""
            rows.append((cells[0], TASK_ID.findall(PHASE_TAKEN.sub(" ", takes)),
                         PHASE_TAKEN.findall(takes)))

    opened = FLOW_OPEN.search(text)
    block = None
    if opened:
        close = text.find(FLOW_CLOSE, opened.end())
        if close >= 0:
            block = text[opened.start():close + len(FLOW_CLOSE)]
    return {"status": status, "goal": "" if _placeholder(goal) else goal,
            "targets": targets, "event": event_key(value.get("Event")),
            "rows": rows, "block": block}


class FlowContext(object):
    """What a flow's block reads beside the task lines: the tracker's text, the
    question, deferral and amendment registers where each is a file of its
    own, and `rel` - the plan directory as a link from the flow file sees it."""

    def __init__(self, tracker_text, questions="", deferrals="", records="", rel=".."):
        self.tracker, self.questions = tracker_text or "", questions or ""
        self.deferrals, self.records, self.rel = deferrals or "", records or "", rel


def flow_context(texts, rel=".."):
    """A FlowContext from {file name: text} - doctor's collected plan set, or
    the files `flow` reads."""
    return FlowContext(texts.get(TRACKER_FILE, ""), texts.get(QUESTIONS_FILE, ""),
                       texts.get(DEFERRALS_FILE, ""), texts.get(AMENDMENTS_FILE, ""), rel)


def _closure(by_id, ids):
    """`ids` and everything they depend on, transitively, whatever its state."""
    seen, stack = set(), list(ids)
    while stack:
        tid = stack.pop()
        if tid in seen or tid not in by_id:
            continue
        seen.add(tid)
        stack.extend(by_id[tid].deps)
    return seen


def _short_name(cell):
    """`A` from `A — <its name>`, the handle `waits on:` names a flow by."""
    return cell.split(" — ", 1)[0].strip("* ") if " — " in cell else cell.strip("* ")


def lay_out(tasks, goal, ctx=None):
    """Every flow laid out over its whole membership, as though nothing were
    done, with the errors that stop it running.

    Returns {flows, errors, warnings, targets, needed, full, twice, resolve}.
    Each flow is a dict: `members` in id order, `rounds` (its waves of
    chunks), `waits` ({earlier flow: {member: [deps]}}), `beyond` (members no
    target needs) and `notes` (its own ⚠ lines). `errors` is (kind, message) -
    `task`, `later`, `uncovered`, `no-goal` or `cycle` - and `warnings` holds
    `stranded`, so `doctor` reports what this prints.
    """
    by_id = index(tasks)
    phases = {}
    for t in tasks:
        if t.state != "cancelled":
            phases.setdefault(t.id.split(".")[0], []).append(t.id)
    errors, warnings, flows, owner, twice = [], [], [], {}, []

    for k, (cell, ids, whole) in enumerate(goal["rows"]):
        f = {"cell": cell, "short": _short_name(cell), "members": [], "notes": [],
             "phases": [p for p in whole if p in phases]}
        flows.append(f)

        def take(tid):
            if tid in owner:
                if owner[tid] != k:
                    twice.append((tid, owner[tid], k))
                return
            owner[tid] = k
            f["members"].append(tid)

        for p in whole:
            if p not in phases:
                errors.append(("task", "Flow %s takes phase %s, which holds no task"
                               % (f["short"], p)))
                f["notes"].append("%s phase %s — holds no task — an error" % (ERROR_MARK, p))
                continue
            for tid in phases[p]:
                take(tid)
        for tid in ids:
            t = by_id.get(tid)
            if t is None or t.state == "cancelled":
                what = "does not exist" if t is None else "is cancelled"
                errors.append(("task", "Flow %s takes %s, which %s" % (f["short"], tid, what)))
                f["notes"].append("%s %s — %s — an error" % (
                    ERROR_MARK, tid, "no such task" if t is None else "cancelled"))
                continue
            take(tid)
        f["members"].sort(key=sort_key)

    targets, goal_notes = [], []
    for tid in goal["targets"]:
        t = by_id.get(tid)
        if t is None or t.state == "cancelled":
            what = "does not exist" if t is None else "is cancelled"
            errors.append(("task", "the goal's targets name %s, which %s" % (tid, what)))
            goal_notes.append("%s %s — a target, and %s — an error" % (
                ERROR_MARK, tid, "no such task" if t is None else "cancelled"))
        elif tid not in targets:
            targets.append(tid)
    if goal.get("goal") is not None and (not goal["goal"] or not goal["targets"]):
        missing = " and ".join(w for w, gone in (("no Goal. line", not goal["goal"]),
                                                  ("no target id", not goal["targets"])) if gone)
        errors.append(("no-goal", "the file names no goal — %s" % missing))
        goal_notes.append("%s the file names no goal — %s — an error" % (ERROR_MARK, missing))

    full = _closure(by_id, targets)
    needed = sorted((tid for tid in full if by_id[tid].state in OPEN_STATES), key=sort_key)
    reach = dict((t, _closure(by_id, [t])) for t in targets)
    for tid in needed:
        if tid in owner:
            continue
        if tid in targets:
            why = "a target, taken by no flow"
        else:
            why = "needed by %s, taken by no flow" % ", ".join(
                t for t in targets if tid in reach[t])
        errors.append(("uncovered", "%s is %s" % (tid, why)))
        goal_notes.append("%s %s — %s — an error" % (ERROR_MARK, tid, why))

    for k, f in enumerate(flows):
        mine = set(f["members"])
        f["rounds"], stuck = rounds(tasks, f["members"])
        if stuck:
            errors.append(("cycle", "Flow %s: %s close a dependency cycle"
                           % (f["short"], ", ".join(stuck))))
            f["notes"].append("%s %s — a dependency cycle, never startable — an error"
                              % (ERROR_MARK, ", ".join(stuck)))
        f["waits"] = {}
        for m in f["members"]:
            for d in by_id[m].deps:
                if d in mine or d not in owner:
                    continue
                if owner[d] < k:
                    f["waits"].setdefault(owner[d], {}).setdefault(m, []).append(d)
                elif by_id[d].state in OPEN_STATES:
                    later = flows[owner[d]]["short"]
                    errors.append(("later", "Flow %s: %s waits on %s, open in Flow %s, "
                                   "a later flow" % (f["short"], m, d, later)))
                    f["notes"].append("%s %s waits on %s, open in a later flow (%s) — an error"
                                      % (ERROR_MARK, m, d, later))
        f["beyond"] = [m for m in f["members"] if m not in full]
        # A member no target needs, waiting on open work no flow takes: the
        # goal can still be reached, so a warning - but the flow will not
        # finish what it took.
        for m in f["beyond"]:
            if by_id[m].state not in OPEN_STATES:
                continue
            for d in by_id[m].deps:
                if d in by_id and d not in owner and by_id[d].state in OPEN_STATES:
                    warnings.append(("stranded", "Flow %s: %s waits on %s, open and taken by "
                                     "no flow" % (f["short"], m, d)))
                    f["notes"].append("%s %s waits on %s, open and taken by no flow — a "
                                      "warning, since no target needs %s" % (ERROR_MARK, m, d, m))

    plan = {"flows": flows, "errors": errors, "warnings": warnings,
            "targets": targets, "needed": needed,
            "full": full, "twice": twice, "notes": goal_notes, "owner": owner,
            "event": goal.get("event"), "proposed": goal.get("proposed", False)}
    plan["resolve"] = resolve_first(plan, by_id, ctx or FlowContext(""))
    return plan


def _anchor_of(heading):
    """A heading's anchor as the plan set reads it: its explicit `{#id}`, else
    its slug - doctor's rule."""
    explicit = doctor.EXPLICIT_ANCHOR.search(heading)
    return explicit.group(1) if explicit else doctor.slug(heading)


def _headings(text):
    """(offset, level, heading text) for every heading outside a code fence."""
    out, offset, fence = [], 0, False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence:
            m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
            if m:
                out.append((offset, len(m.group(1)), m.group(2)))
        offset += len(line) + 1
    return out


def _question(ctx, kind, number):
    """(open, title, file, anchor) for one question: its heading, or its row
    in a register table, in `09` and then in the tracker. One never found is
    open - nothing says it was answered - and is linked to where it was looked
    for."""
    wanted = (kind, number)
    for name, text in ((QUESTIONS_FILE, ctx.questions), (TRACKER_FILE, ctx.tracker)):
        if not text:
            continue
        heads = _headings(text)
        for _, _, head in heads:
            m = re.match(r"^(?:~~)?\**(QS?)-?(\d+)\**\s*(?:—\s*)?(.*)$", head)
            if m and (m.group(1), m.group(2)) == wanted:
                title = re.sub(r"\{#[^}]*\}", "", m.group(3)).replace("~~", "")
                title = title.strip(" ✅⭐⏳⏸🔶⚠💤")
                done = "✅" in head or m.group(3).lstrip().startswith("~~")
                return not done, title, name, _anchor_of(head)
        offset = 0
        for line in text.split("\n"):
            cells = _cells(line) if line.lstrip().startswith("|") else []
            m = re.match(r"^(QS?)-?(\d+)$", cells[0].strip("*~ ")) if cells else None
            if m and (m.group(1), m.group(2)) == wanted:
                above = [h for h in heads if h[0] <= offset]
                section = above[-1][2] if above else ""
                title = cells[1].replace("~~", "").strip() if len(cells) > 1 else ""
                return ("resolved" not in section.lower(), title, name,
                        _anchor_of(section) if section else "")
            offset += len(line) + 1
    return True, "", QUESTIONS_FILE if ctx.questions else TRACKER_FILE, ""


class GateRow(object):
    """One row of the gate table. `gate`, `scope` and `runs` are read as
    names; `command` and `required` are the cells as written, or '' where the
    table has no such column."""
    __slots__ = ("gate", "command", "scope", "runs", "required")

    def __init__(self, gate, command, scope, runs, required):
        self.gate, self.command, self.scope = gate, command, scope
        self.runs, self.required = runs, required


def gate_rows(tracker_text):
    """([GateRow], the heading the table sits under) - the table whose header
    names Gate, Scope and Runs - or ([], None)."""
    heading, fence, lines = None, False, tracker_text.split("\n")
    for k, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if re.match(r"^#{1,6}\s", line):
            heading = line.lstrip("#").strip()
            continue
        if not line.lstrip().startswith("|"):
            continue
        head = [c.strip("*` ").lower() for c in _cells(line)]
        if not all(w in head for w in ("gate", "scope", "runs")):
            continue
        col = dict((w, head.index(w)) for w in
                   ("gate", "command", "scope", "runs", "required") if w in head)
        rows = []
        for row in lines[k + 1:]:
            if not row.lstrip().startswith("|"):
                break
            cells = _cells(row)
            if all(TABLE_RULE.match(c) for c in cells if c):
                continue
            get = dict((w, cells[i] if i < len(cells) else "") for w, i in col.items())
            rows.append(GateRow(get["gate"].strip("*` "), get.get("command", ""),
                                get["scope"].strip("*` ").lower(),
                                get["runs"].strip("*` ").lower(), get.get("required", "")))
        return rows, heading
    return [], None


def _gate_table(tracker_text):
    """([(gate, scope, runs)], the heading the table sits under) - the table
    whose header names Gate, Scope and Runs - or ([], None)."""
    rows, heading = gate_rows(tracker_text)
    return [(r.gate, r.scope, r.runs) for r in rows], heading


RESOLVE_KINDS = ("question", "deferral", "gate", "read")


def resolve_first(plan, by_id, ctx, kinds=RESOLVE_KINDS):
    """[(blocker, blocks, recorded in)] - what stops a flow's open tasks before
    they can be done well, each linked to the one place it is recorded.
    `kinds` picks among an open `question`, a `deferral` at the event, a
    `gate` the person runs and a task with no `Read:` - a flow run stops at
    some and hands the rest on, and reads all of them the one way."""
    rel = ctx.rel.rstrip("/") + "/" if ctx.rel else ""
    flows, rows = plan["flows"], []
    open_members = [(f, m) for f in flows for m in f["members"]
                    if by_id[m].state in OPEN_STATES]

    asked = {}
    for _, m in (open_members if "question" in kinds else []):
        for d in by_id[m].deps:
            q = QUESTION_ID.search(d) if d not in by_id else None
            if q:
                asked.setdefault((q.group(1), q.group(2)), []).append(m)
    for kind, number in sorted(asked, key=lambda q: (q[0], int(q[1]))):
        still, title, name, anchor = _question(ctx, kind, number)
        if not still:
            continue
        qid = "%s%s%s" % (kind, "-" if kind == "QS" else "", number)
        where = "the open-questions register" if name == QUESTIONS_FILE else \
            "the tracker's open questions"
        rows.append(("%s%s" % (qid, " — " + title if title else ""),
                     ", ".join(sorted(set(asked[(kind, number)]), key=sort_key)),
                     "[%s](%s%s%s)" % (where, rel, name, "#" + anchor if anchor else "")))

    if plan["event"] and ctx.deferrals and "deferral" in kinds:
        entries = doctor.parse_deferrals(ctx.deferrals)
        heads = dict((m.group(1), _anchor_of(m.group(0).lstrip("#").strip()))
                     for m in re.finditer(r"^### (DEF-\d+)\b.*$", ctx.deferrals, re.M))
        for rid in sorted(entries, key=lambda r: int(r.split("-")[1])):
            e = entries[rid]
            if not e["open"] or e["status"] in ("accepted", "closed"):
                continue
            if event_key(e["expires"]) != plan["event"]:
                continue
            rows.append(("%s — open, expiring at `%s`" % (rid, plan["event"]),
                         "the goal's event", "[its entry in 13](%s%s#%s)"
                         % (rel, DEFERRALS_FILE, heads.get(rid, rid.lower()))))

    gates, heading = _gate_table(ctx.tracker) if "gate" in kinds else ([], None)
    table = "[the gate table](%s%s%s)" % (rel, TRACKER_FILE,
                                          "#" + _anchor_of(heading) if heading else "")
    for gate, scope, runs in gates:
        if runs != "user":
            continue
        if scope == "task":
            holding = [f["short"] for f in flows
                       if any(by_id[m].state in OPEN_STATES for m in f["members"])]
            if holding:
                rows.append(("`%s` — a gate the person runs, on every task" % gate,
                             "every open task — Flow %s" % ", ".join(holding), table))
        elif scope == "phase":
            owed = []
            for f in flows:
                for p in f["phases"]:
                    if any(by_id[m].state in OPEN_STATES for m in f["members"]
                           if m.split(".")[0] == p):
                        owed.append("phase %s's close — Flow %s" % (p, f["short"]))
            if owed:
                rows.append(("`%s` — a gate the person runs, when a phase closes" % gate,
                             "; ".join(owed), table))

    # A task's own `Gates: +name` runs that gate at the task, whatever the
    # table scopes it to - so a user gate opted into blocks the task that
    # opted. A task-scoped one is listed above for every open task already.
    scoped = dict((gate, (scope, runs)) for gate, scope, runs in gates)
    opted = {}
    for _, m in open_members:
        for gate in re.findall(r"\+([\w.-]+)", by_id[m].annotations.get("Gates") or ""):
            scope, runs = scoped.get(gate, (None, None))
            if runs == "user" and scope != "task":
                opted.setdefault(gate, set()).add(m)
    for gate, _, _ in gates:
        if gate in opted:
            rows.append(("`%s` — a gate the person runs, opted into by the task" % gate,
                         ", ".join(sorted(opted.pop(gate), key=sort_key)), table))

    unread = [m for _, m in (open_members if "read" in kinds else [])
              if _placeholder(re.sub(r"^\s*—\s*$", "", by_id[m].annotations.get("Read") or ""))]
    if unread:
        rows.append(("a task with no `Read:`", ", ".join(sorted(unread, key=sort_key)),
                     "its task line, in [%s](%s%s)" % (TRACKER_FILE, rel, TRACKER_FILE)))
    return rows


def _mark(by_id):
    def show(tid):
        return tid + DONE_MARK if tid in by_id and by_id[tid].state == "done" else tid
    return show


def _cell(text):
    return text.replace("|", "/")


def _wave_runs(cut):
    """A wave's chunks: together, or in sequence, and why - `wave`'s marks."""
    if len(cut) == 1:
        return "alone — %s" % (cut[0].why if not cut[0].together else "the wave's only chunk")
    if all(ch.together for ch in cut):
        return "together — Writes: declared and disjoint"
    if not any(ch.together for ch in cut) and all(ch.why.startswith("no Writes: on ")
                                                  for ch in cut):
        return "in sequence — no Writes: on %s" % ", ".join(
            m for ch in cut for m in ch.why[len("no Writes: on "):].split(", "))
    return "; ".join("chunk %d together" % n if ch.together else
                     "chunk %d in sequence — %s" % (n, ch.why) for n, ch in enumerate(cut, 1))


def _arrows(waves, show):
    """`a → b → { c ∥ d }`: → in sequence, ∥ together, drawn only where
    `wave` lets two chunks run beside each other."""
    steps = []
    for cut in waves:
        group = [ch for ch in cut if ch.together] if sum(ch.together for ch in cut) > 1 else []
        placed = False
        for ch in cut:
            if ch not in group:
                steps.append(" → ".join(show(m) for m in ch.members))
            elif not placed:
                steps.append("{ %s }" % " ∥ ".join(
                    ("(%s)" if len(c.members) > 1 else "%s") % " → ".join(show(m) for m in c.members)
                    for c in group))
                placed = True
    return " → ".join(steps)


def flows_body(plan, tasks):
    """The generated half's body, between its markers."""
    by_id = index(tasks)
    show = _mark(by_id)
    flows = plan["flows"]
    out = ["", "## Flows", ""]
    for f in flows:
        out += ["### Flow %s" % f["cell"], ""]
        if not f["members"]:
            out += ["takes nothing — its row names no task and no phase that holds one", ""]
        else:
            out += ["```", _arrows(f["rounds"], show), "```", "",
                    "| Wave | Tasks | Together or in sequence, and why |", "|---|---|---|"]
            for w, cut in enumerate(f["rounds"], 1):
                out.append("| %d | %s | %s |" % (w, " · ".join(
                    " → ".join(show(m) for m in ch.members) for ch in cut),
                    _cell(_wave_runs(cut))))
            out += ["", "| Wave | Chunk | Tasks | Why they share context |", "|---|---|---|---|"]
            for w, cut in enumerate(f["rounds"], 1):
                for n, ch in enumerate(cut, 1):
                    out.append("| %d | %d | %s | %s |" % (w, n, " → ".join(
                        show(m) for m in ch.members), _cell(ch.reason)))
            out.append("")
        waits = []
        for k in sorted(f["waits"]):
            pairs = f["waits"][k]
            waits.append("%s — %s" % (flows[k]["short"], "; ".join(
                "%s needs %s" % (show(m), ", ".join(show(d) for d in sorted(pairs[m], key=sort_key)))
                for m in sorted(pairs, key=sort_key))))
        out += ["waits on: %s" % (" · ".join(waits) or "—"), "",
                "beyond the targets: %s" % (", ".join(show(m) for m in f["beyond"]) or "—"), ""]
        for note in f["notes"]:
            out += [note, ""]

    out += ["### Coverage", ""]
    for note in plan["notes"]:
        out += [note, ""]
    if not plan["notes"]:
        out += ["Every open task the targets need is taken by a flow.", ""]

    out += ["## Resolve first", ""]
    if plan["resolve"]:
        out += ["| Blocker | Blocks | Recorded in |", "|---|---|---|"]
        out += ["| %s | %s | %s |" % (_cell(b), _cell(k), r) for b, k, r in plan["resolve"]]
        out.append("")
    else:
        out += ["Nothing to resolve first.", ""]

    members = [m for f in flows for m in f["members"]]
    done = [m for m in members if by_id[m].state == "done"]
    depth = layers([by_id[m] for m in members])
    declared = [m for m in members if write_scope(by_id[m]) is not None]
    targets = plan["targets"]
    out += ["## How the flows were computed", "",
            "- **The target set** — %s, and every open task %s on, transitively: "
            "%d in all." % (", ".join(targets) or "no target",
                            "it depends" if len(targets) == 1 else "they depend",
                            len(set(targets) | set(plan["needed"]))),
            "- **Members** — %d over %d flow(s), %d done and marked%s. The waves, chunks and "
            "arrows are computed over every member as though none were done, so a box "
            "flipping changes a mark and never the layout; what a run dispatches is "
            "`tracker.py wave`'s, over open tasks." % (len(members), len(flows), len(done),
                                                       DONE_MARK),
            "- **Waves** — %d layer(s) deep by `Deps:` among the members; each wave is what "
            "can start once the waves before it are done, cut into chunks by the one "
            "function `wave` uses." % (max(depth.values()) if depth else 0),
            "- **Writes:** declared on %d of %d member(s); two chunks run together only where "
            "every member's is declared and disjoint." % (len(declared), len(members))]
    for tid, first, again in plan["twice"]:
        out.append("- **Taken twice** — %s, by Flow %s and Flow %s; it runs in Flow %s, the "
                   "first." % (tid, flows[first]["short"], flows[again]["short"],
                               flows[first]["short"]))
    if not plan["event"]:
        out.append("- **No event** — the goal names none, so no deferral is listed to "
                   "resolve first.")
    if plan["proposed"]:
        out.append("- **Proposed from the tracker alone** — a phase the targets need whole is "
                   "taken whole; then tasks citing one design doc in `Read:`, a design doc "
                   "winning over an amendment and a tie going to the lower id; then tasks one "
                   "amendment added; each task left on its own. The flows are listed so each "
                   "one's open dependencies sit in an earlier flow or are done.")
    out.append("")
    return "\n".join(out)


def flows_block(plan, tasks, date):
    """The generated half, markers and all."""
    return generated_block("flows", flows_body(plan, tasks), date)


def flow_structure(block):
    """What a block lays out - each flow, its arrows, waves and chunks, what it
    waits on and what lies beyond the targets - as lines, ignoring the date and
    the done marks. The ⚠ lines and everything from *Coverage* on report the
    tracker's state, which moves with every box a run flips; the structure
    moves only when a task is added, cancelled or regrouped, or a dependency
    or a scope changes - which is when a block is stale."""
    opened = FLOW_OPEN.search(block)
    body = block[opened.end():] if opened else block
    end = body.find(FLOW_CLOSE)
    out = []
    for line in (body[:end] if end >= 0 else body).split("\n"):
        line = line.replace(DONE_MARK, "").rstrip()
        if line.startswith("### Coverage"):
            break
        if line and not line.lstrip().startswith(ERROR_MARK):
            out.append(line)
    return out


def block_moved(block, plan, tasks):
    """None where a flow file's generated block lays out what a fresh
    generation does, else the first line that moved - compared by
    `flow_structure`, as `doctor` compares one, so the date and the done marks
    never count."""
    held, fresh = flow_structure(block), flow_structure(flows_block(plan, tasks, ""))
    if held == fresh:
        return None
    at = next((k for k, (a, b) in enumerate(zip(held, fresh)) if a != b),
              min(len(held), len(fresh)))
    return (fresh[at] if at < len(fresh) else held[at]).strip()


def flow_wave(tasks, goal, ctx, name=None):
    """What a flow run dispatches next: `wave`'s chunks, cut fresh over one
    flow's open members - the block is the plan, never the schedule.

    Returns {refused, stop, flow, cut, blockers, gates, handoff}. `stop` holds the ⚠
    lines that refuse before anything is cut, and `refused` says which: a
    `stale` block, a `grouping` with a membership error, a flow `name` the
    file lacks, a named flow whose `earlier` flows still hold an open task it
    waits on, or a flow `stuck` with open members none of which can start.
    With no name, the first flow in row order with an open member is cut -
    every flow runs in row order, each finished before the next - and `flow`
    is None once every member is done. For the members of the chunks cut,
    read as *Resolve first* reads them: `blockers` - an open question in
    `Deps:`, no `Read:` - stop the wave; `gates` the person runs never do,
    since a task carrying one lands `unverified` and the handoff names the
    gate. `handoff` is the open deferrals expiring at the goal's event, which
    never stop a run either."""
    by_id = index(tasks)
    plan = lay_out(tasks, goal, ctx)
    out = {"refused": None, "stop": [], "flow": None, "cut": [], "blockers": [],
           "gates": [], "handoff": []}

    def refuse(kind, lines):
        out["refused"], out["stop"] = kind, lines
        return out

    if goal["block"] is None:
        return refuse("stale", ["%s the flow file has no generated block" % ERROR_MARK])
    moved = block_moved(goal["block"], plan, tasks)
    if moved is not None:
        return refuse("stale", ["%s the generated block is stale — it no longer matches the "
                                "tracker, first at: %s" % (ERROR_MARK, moved)])
    if plan["errors"]:
        return refuse("grouping", ["%s %s — the grouping cannot run as written" % (ERROR_MARK, m)
                                   for _, m in plan["errors"]])

    flows = plan["flows"]
    is_open = lambda tid: by_id[tid].state in OPEN_STATES        # noqa: E731
    out["handoff"] = resolve_first({"flows": [], "event": plan["event"]}, by_id, ctx,
                                   kinds=("deferral",))
    if name is None:
        f = next((f for f in flows if any(is_open(m) for m in f["members"])), None)
        if f is None:
            return out
    else:
        f = next((f for f in flows if f["short"] == name), None) or \
            next((f for f in flows if f["short"].lower() == name.lower()), None)
        if f is None:
            return refuse("name", ["%s no flow '%s' in the file — its flows are %s"
                                   % (ERROR_MARK, name,
                                      ", ".join(g["short"] for g in flows) or "none")])
        held = ["%s %s waits on %s, still open in Flow %s, an earlier flow"
                % (ERROR_MARK, m, d, flows[k]["short"])
                for k in sorted(f["waits"]) for m in sorted(f["waits"][k], key=sort_key)
                if is_open(m) for d in sorted(f["waits"][k][m], key=sort_key) if is_open(d)]
        if held:
            return refuse("earlier", held)
    out["flow"] = f
    mine = [m for m in f["members"] if is_open(m)]
    if not mine:
        return out
    out["cut"] = wave(tasks, among=set(mine))
    if not out["cut"]:
        waits = ["%s waits on %s, open %s" % (m, d, "in Flow %s" % flows[plan["owner"][d]]["short"]
                                             if d in plan["owner"] else "and taken by no flow")
                 for m in mine for d in by_id[m].deps
                 if d in by_id and is_open(d) and d not in mine]
        return refuse("stuck", ["%s nothing in Flow %s can start%s" % (
            ERROR_MARK, f["short"], ": " + "; ".join(waits) if waits else "")])
    cut = {"flows": [{"short": f["short"], "phases": f["phases"],
                      "members": [m for ch in out["cut"] for m in ch.members]}], "event": None}
    out["blockers"] = resolve_first(cut, by_id, ctx, kinds=("question", "read"))
    out["gates"] = resolve_first(cut, by_id, ctx, kinds=("gate",))
    return out


def flow_path(name, docs):
    """A flow file: the path given, or a bare goal name resolved to the plan
    set's `flows/FLOW-<NAME>.md` - None where neither is there."""
    if os.path.isfile(name):
        return name
    if name.endswith(".md") or "/" in name or os.sep in name:
        return None
    stem = name[len("FLOW-"):] if name.upper().startswith("FLOW-") else name
    for candidate in (stem, stem.upper()):
        path = os.path.join(docs, "flows", "FLOW-%s.md" % candidate)
        if os.path.isfile(path):
            return path
    return None


# A proposed grouping, from the tracker alone: the unit somebody would review
# together. A phase the targets need whole - every task it holds that is not
# cancelled, a target or a dependency of one - is taken whole; the rest are
# grouped by a design doc cited in `Read:`, then by the amendment that added
# them, a design doc winning and a tie going to the group whose ids run lower;
# a task sharing neither is its own flow.

def _design_docs(task):
    out = []
    for _, key in read_entries(task):
        path = key[2] if key[0] == "link" else key[1]
        name = path.partition("#")[0].replace("\\", "/").rsplit("/", 1)[-1]
        if DESIGN_DOC.match(name) and name not in out:
            out.append(name)
    return out


def _added_by(task, records):
    """The amendment that added a task: the tag after its id, else the first
    record whose blend table adds it."""
    tag = ADDED_BY.match(task.title or "")
    if tag:
        return tag.group(1)
    for ref in sorted(records, key=lambda r: int(r.split("-")[1])):
        if task.id in records[ref]["added"]:
            return ref
    return None


def _plain(text, width=60):
    """A name for a flow: no markup, no pipe, cut at a word inside `width`."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\s+", " ", text.replace("**", "").replace("`", "").replace("~~", ""))
    text = text.replace("|", "/").strip(" .")
    if len(text) > width:
        text = text[:width].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return text


def _task_name(task):
    title = ADDED_BY.sub("", task.title or "")
    return _plain(re.split(r"\.\s|\s—\s", title, 1)[0])


def propose_flows(tasks, targets, ctx):
    """The rows of *The flows, as chosen* a person would correct, as
    (cell, ids, phases), listed so each flow's open dependencies sit in an
    earlier flow or are done - which `lay_out` then checks rather than trusts.
    The same tracker always proposes the same grouping."""
    return [("%s — %s" % (_letters(k), _cell(name)), ids, whole)
            for k, (name, ids, whole, _) in enumerate(
                _grouped(tasks, _closure(index(tasks), targets), ctx))]


def _grouped(tasks, pool, ctx):
    """The proposal's rule over `pool`, the ids it may take: a phase whose
    every task is in the pool, one of them open, taken whole; then the open
    rest by the design doc they read, then by the amendment that added them,
    then alone. Returned as (name, ids, phases, members), listed so each
    group's open dependencies sit in an earlier group where the graph allows.
    A new goal's pool is everything its targets need; an updated goal's is
    what joined it."""
    by_id = index(tasks)
    full = set(pool)
    is_open = lambda tid: by_id[tid].state in OPEN_STATES        # noqa: E731
    phases = {}
    for t in tasks:
        if t.state != "cancelled":
            phases.setdefault(t.id.split(".")[0], []).append(t.id)
    titles = dict((m.group("phase"), _plain(re.sub(r"\s*_\(.*\)_\s*$", "", m.group("title"))))
                  for m in PHASE_HEADING.finditer(ctx.tracker))
    records = all_records(ctx.tracker, ctx.records, set(by_id))
    names = {}
    for m in RECORD_HEADING.finditer(ctx.tracker + "\n" + ctx.records):
        names.setdefault(m.group("ref"), _plain(RECORD_DATE.sub("", re.sub(
            r"\{#[^}]*\}", "", m.group("title")))))

    groups = []                                   # (name, ids, phases, members)
    for p in sorted(phases, key=int):
        if all(tid in full for tid in phases[p]) and any(is_open(t) for t in phases[p]):
            groups.append((titles.get(p) or "phase %s" % p, [], [p], list(phases[p])))
    taken = set(m for g in groups for m in g[3])
    left = sorted((tid for tid in full if is_open(tid) and tid not in taken), key=sort_key)
    docs = dict((tid, _design_docs(by_id[tid])) for tid in left)
    added = dict((tid, [a for a in [_added_by(by_id[tid], records)] if a]) for tid in left)

    unplaced = set(left)
    while True:
        best = None
        for rank, concern in ((0, docs), (1, added)):
            for key in set(k for tid in unplaced for k in concern[tid]):
                these = sorted((t for t in unplaced if key in concern[t]), key=sort_key)
                if len(these) < 2:
                    continue
                score = (rank, [sort_key(t) for t in these], key)
                if best is None or score < best[0]:
                    best = (score, key, these)
        if best is None:
            break
        (rank, _, key), _, these = best
        name = key[:-len(".md")] if rank == 0 else \
            ("%s (%s)" % (names[key], key) if names.get(key) else "added by %s" % key)
        groups.append((name, these, [], these))
        unplaced.difference_update(these)
    for tid in sorted(unplaced, key=sort_key):
        t = by_id[tid]
        if docs[tid]:
            name = docs[tid][0][:-len(".md")]
        elif added[tid]:
            ref = added[tid][0]
            name = "%s (%s)" % (names[ref], ref) if names.get(ref) else "added by %s" % ref
        else:
            name = _task_name(t) or tid
        groups.append((name, [tid], [], [tid]))

    home = dict((m, n) for n, g in enumerate(groups) for m in g[3])
    after = dict((n, set()) for n in range(len(groups)))
    for n, g in enumerate(groups):
        for m in g[3]:
            for d in by_id[m].deps:
                if d in home and home[d] != n and is_open(d):
                    after[n].add(home[d])
    first = dict((n, min(sort_key(m) for m in g[3])) for n, g in enumerate(groups))
    order, left_groups = [], set(range(len(groups)))
    while left_groups:
        ready = [n for n in left_groups if not after[n] & left_groups]
        pick = min(ready or left_groups, key=lambda n: first[n])
        order.append(pick)
        left_groups.discard(pick)
    return [groups[n] for n in order]


def _letters(k):
    """A, B, … Z, AA, AB, … - a flow's handle by its row."""
    out = ""
    k += 1
    while k:
        k, r = divmod(k - 1, 26)
        out = chr(ord("A") + r) + out
    return out


def update_flows(tasks, goal, targets, ctx, proposals=True):
    """A goal's file brought to new targets: the person's rows kept,
    a task that left struck and a row it empties dropped, and the tasks that
    joined grouped by the proposal's rule and placed - each new row before the
    first flow that waits on a member, after every flow a member waits on, and
    last only where nothing waits. A group whose members need different places
    splits. A new row takes the next letter no row of the file has used.

    Returns {rows, notes, stop}. `stop` is None, or the lines that say why no
    place holds without moving a row the person made, with the moves that
    would hold - ⭐ first - and `rows` is then the kept rows alone.
    Writes nothing."""
    by_id = index(tasks)
    full = _closure(by_id, targets)
    phases = {}
    for t in tasks:
        if t.state != "cancelled":
            phases.setdefault(t.id.split(".")[0], []).append(t.id)
    is_open = lambda tid: tid in by_id and by_id[tid].state in OPEN_STATES  # noqa: E731
    unknown = lambda tid: tid not in by_id or by_id[tid].state == "cancelled"  # noqa: E731

    # The person's rows, what left struck. An id or phase that names nothing
    # stays, for lay_out to report as the error it is.
    kept, notes = [], []
    for cell, ids, whole in goal["rows"]:
        keep_ids = [t for t in ids if t in full or unknown(t)]
        keep_whole = [p for p in whole if p not in phases or any(t in full for t in phases[p])]
        gone = [t for t in ids if t not in keep_ids] + \
            ["phase %s" % p for p in whole if p not in keep_whole]
        if keep_ids or keep_whole:
            kept.append((cell, keep_ids, keep_whole))
            if gone:
                notes.append("Struck from Flow %s: %s — no target needs it now."
                             % (_short_name(cell), ", ".join(gone)))
        else:
            notes.append("Dropped: Flow %s — every task it took left the targets."
                         % _short_name(cell))
    owner = {}
    for k, (_, ids, whole) in enumerate(kept):
        for tid in [t for p in whole for t in phases.get(p, [])] + list(ids):
            owner.setdefault(tid, k)
    groups = _grouped(tasks, [t for t in full if t not in owner and not unknown(t)], ctx)
    joined = sorted(set(m for g in groups for m in g[3]), key=sort_key)

    # Each joined task's window among the kept rows, as a position - a new row
    # at position k sits just above kept row k, and at len(kept) last. Its
    # floor is the last kept flow holding an open task it waits on; its
    # ceiling the first kept flow that waits on it, directly or through
    # another joined task.
    floor, ceiling, waiting, needs = {}, {}, {}, {}
    for m in joined:
        held = [(owner[d], d) for d in by_id[m].deps if d in owner and is_open(d)]
        floor[m] = max(held) if held else (-1, None)
    for tid, k in owner.items():
        for d in (by_id[tid].deps if tid in by_id else []):
            if d in joined and is_open(d):
                waiting.setdefault(d, []).append((k, tid))
    for x in joined:
        for d in by_id[x].deps:
            if d in joined and is_open(d):
                needs.setdefault(d, []).append(x)

    def reach(m, path=()):
        if m in ceiling:
            return ceiling[m]
        best = min(waiting.get(m, []) or [(len(kept), None)])
        for x in needs.get(m, []):
            if x not in path:
                best = min(best, reach(x, path + (m,)))
        if not path:
            ceiling[m] = best
        return best

    for m in joined:
        reach(m)
    stuck = [m for m in joined if floor[m][0] >= ceiling[m][0]]
    if stuck:
        m = stuck[0]
        (k, x), (lo, d) = ceiling[m], floor[m]
        early, late = _short_name(kept[k][0]), _short_name(kept[lo][0])
        where = "that flow itself" if lo == k else "Flow %s, a later flow" % late
        lines = ["%s Flow %s waits on %s, which joins the goal — %s needs it — and %s waits "
                 "on %s, open in %s: no place holds without changing a row the person made. "
                 "Nothing is written." % (ERROR_MARK, early, m, x, m, d, where)]
        if lo == k:
            cell, ids, whole = kept[k]
            changes = [("take %s into Flow %s" % (m, early),
                        kept[:k] + [(cell, list(ids) + [m], whole)] + kept[k + 1:])]
        else:
            changes = [("move Flow %s above Flow %s" % (late, early),
                        kept[:k] + [kept[lo]] + kept[k:lo] + kept[lo + 1:]),
                       ("move Flow %s below Flow %s" % (early, late),
                        kept[:k] + kept[k + 1:lo + 1] + [kept[k]] + kept[lo + 1:])]
        if proposals:
            moves, tried = [], []
            for words, order in changes:
                if order in tried:
                    continue
                tried.append(order)
                trial = update_flows(tasks, dict(goal, rows=order), targets, ctx, False)
                if trial["stop"] is None and not lay_out(
                        tasks, dict(goal, targets=targets, rows=trial["rows"]), ctx)["errors"]:
                    moves.append(words)
            if moves:
                lines.append("  ⭐ %s — every row then holds" % moves[0])
                lines += ["  or %s — every row then holds" % w for w in moves[1:]]
            else:
                lines.append("  no single change holds — reorder the rows by hand, or narrow "
                             "the targets")
        return {"rows": kept, "notes": notes, "stop": lines}

    # Place each group, in the proposal's order: whole where one place holds
    # every member, else split by the place each member needs.
    place, new = {}, []
    for name, ids, whole, members in groups:
        low = dict((m, max([floor[m][0] + 1] + [place[d] for d in by_id[m].deps
                                                 if d in place and is_open(d)]))
                   for m in members)
        high = dict((m, ceiling[m][0]) for m in members)
        if max(low.values()) <= min(high.values()):
            parts = [(min(high.values()), ids, whole, members)]
        else:
            parts = []
            for at in sorted(set(high.values())):
                these = sorted((m for m in members if high[m] == at), key=sort_key)
                parts.append((at, these, [], these))
        for at, part_ids, part_whole, part_members in parts:
            for m in part_members:
                place[m] = at
            new.append((at, len(new), name, part_ids, part_whole))

    used = set(_short_name(cell) for cell, _, _ in goal["rows"])
    rows, above = [], []
    for k in range(len(kept) + 1):
        for _, _, name, part_ids, part_whole in sorted(n for n in new if n[0] == k):
            n = 0
            while _letters(n) in used:
                n += 1
            used.add(_letters(n))
            rows.append(("%s — %s" % (_letters(n), _cell(name)), part_ids, part_whole))
            if k < len(kept):
                above.append((_letters(n), _short_name(kept[k][0])))
        if k < len(kept):
            rows.append(kept[k])
    for letter, below in above:
        notes.append("Flow %s is placed above Flow %s, the first flow that waits on it."
                     % (letter, below))
    if above:
        renamed = ["%s → %s" % (_short_name(cell), _letters(n))
                   for n, (cell, _, _) in enumerate(rows) if _short_name(cell) != _letters(n)]
        notes.append("Flows run in row order, so the table now reads out of letter order. "
                     "Re-lettered in row order instead: %s — which renames kept flows, so a "
                     "prompt naming a flow by its letter would mean another."
                     % ", ".join(renamed))
    return {"rows": rows, "notes": notes, "stop": None}


def takes_cell(ids, phases):
    return " · ".join(["phase %s" % p for p in phases] + ([", ".join(ids)] if ids else []))


# --------------------------------------------------------------------------
# the changelog, and the chart drawn from it
#
# `graph` draws dependencies; `chart` draws time. Two views, two words, and no
# command does both.

# Parsed permissively, validated strictly - the third place this project has
# needed that rule. An earlier version required a single non-space token for
# the date, so `### last Tuesday — ...` did not match AT ALL and was silently
# skipped: the lint whose whole job is "a heading chart cannot read is a
# heading chart would skip" was doing the skipping itself.
# The date is read within its own line. Read across a line break, a heading
# with no dash ran on to the next entry's, and the finding named that date.
CHANGELOG_HEADING = re.compile(
    r"^### (?P<date>[^—\n]+?) — (?P<ids>.*?) done:", re.M)
ABSOLUTE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID_IN_HEADING = re.compile(r"\b(\d+\.\d+)\b")
RANGE_IN_HEADING = re.compile(r"(\d+\.\d+)\s*→\s*(\d+\.\d+)")

# An amendment reaches the changelog in one of two shapes, and both are read: an
# entry of its own headed `**A-<n> applied**` (references/amend.md §4, step 5),
# or a bullet opening `**A-<n> applied:**` inside the entry of the chunk that
# applied it, as the worked example does. Either way its step lands on that
# entry. A mention in prose is not an application, so neither pattern reads one.
ENTRY_HEADING = re.compile(r"^### (?P<date>[^—\n]*?)\s*(?:—|$)", re.M)
APPLIED_HEADING = re.compile(
    r"^### [^—\n]+? — \*\*(?P<refs>A-\d+[^*\n]*?)(?:\*\*)? applied\b", re.M)
APPLIED_BULLET = re.compile(
    r"^[ \t]*- \*\*(?P<refs>A-\d+[^*\n]*?)(?:\*\*)? applied\b", re.M)
AMENDMENT_ID = re.compile(r"\bA-\d+\b")

# A phase `plan` adds reaches the changelog as an entry of its own headed
# `**Phase <N> planned**` (references/tracker.md §8). `plan` writes no
# amendment, so no blend record dates the phase: this heading is the only place
# its date is written down, and the phase's tasks step the scope at its entry.
# One phase per heading, as `plan` lands one phase per change.
PLANNED_HEADING = re.compile(
    r"^### [^—\n]+? — \*\*[Pp]hase (?P<phase>\d+) planned\b", re.M)

# The record an application points at: `### A-<n> — …` where the register is
# folded into the tracker, `## A-<n> — …` in its own `12-AMENDMENTS` - where
# it lives is the project's choice.
# Its blend record is the table whose header carries `Added` and `Cancelled`,
# and those two cells are the only ones that move the scope line.
RECORD_HEADING = re.compile(r"^(?P<hashes>#{2,3}) (?P<ref>A-\d+) — (?P<title>.*)$", re.M)
RECORD_DATE = re.compile(r"·\s*(\d{4}-\d{2}-\d{2})\s*$")
TABLE_RULE = re.compile(r"^:?-+:?$")
RANGE_IN_CELL = re.compile(r"(\d+\.\d+)\s*[–→]\s*(\d+\.\d+)")
NONE_CELL = ("—", "–", "-")


# The log begins after the first line that opens with its heading, anchored or
# not. An entry may quote the heading - in a sentence, or at a line's start in a
# code block - and every such quotation sits below the heading, so none moves
# where the log begins.
CHANGELOG_SECTION = re.compile(r"^## Changelog\b[^\n]*$", re.M)


def _changelog(tracker_text):
    """The changelog section, or the whole tracker where it has none."""
    m = CHANGELOG_SECTION.search(tracker_text)
    return tracker_text[m.end():] if m else tracker_text


def _done_headings(section):
    """(offset, date, raw, ids) for each heading that closes tasks, newest first."""
    for m in CHANGELOG_HEADING.finditer(section):
        raw = m.group("ids")
        ids = []
        for lo, hi in RANGE_IN_HEADING.findall(raw):
            ids.append(lo)
            ids.append(hi)
            ids.append("…")                  # a range is expanded against the real set
        ids += ID_IN_HEADING.findall(RANGE_IN_HEADING.sub("", raw))
        yield m.start(), m.group("date").strip(), raw, ids


def parse_changelog(tracker_text):
    """Return [(date, raw, ids), …] oldest first, from the changelog headings."""
    out = [h[1:] for h in _done_headings(_changelog(tracker_text))]
    out.reverse()
    return out


def lint_changelog(tracker_text, known_ids):
    """A heading `chart` cannot read is a heading `chart` would silently skip.

    Every entry opens with its date, whatever it records - tasks closed, an
    amendment applied, a phase planned, or anything else a reader finds by its
    heading - so the date is checked on every heading, once, within its own
    line. An empty date was never read as an entry at all, and so passed."""
    out = []
    if re.search(r"^## Changelog", tracker_text, re.M):
        section = _changelog(tracker_text)
        for m in ENTRY_HEADING.finditer(section):
            date = m.group("date").strip()
            if not date:
                line = section[m.start():].split("\n", 1)[0]
                out.append(Finding("error", "changelog-date", line[4:44].strip(),
                                   "no date before the dash — an entry is dated by its "
                                   "heading, and one with none is unplottable"))
            elif not ABSOLUTE_DATE.match(date):
                out.append(Finding("error", "changelog-date", date,
                                   "not an absolute YYYY-MM-DD date — a relative date is "
                                   "unreadable within the month and unplottable forever"))
    for date, raw, ids in parse_changelog(tracker_text):
        concrete = [i for i in ids if i != "…"]
        if not concrete:
            out.append(Finding("error", "changelog-ids", date,
                               "heading names no task id: %r" % raw[:50]))
        for tid in concrete:
            if tid not in known_ids:
                out.append(Finding("error", "changelog-ids", date,
                                   "%s is named and does not exist" % tid))
    return out


def expand(ids, known_ids):
    """`2.2 → 2.8` means every id in that span that actually exists."""
    if "…" not in ids:
        return [i for i in ids if i in known_ids]
    lo, hi = ids[0], ids[1]
    span = [i for i in known_ids
            if sort_key(lo) <= sort_key(i) <= sort_key(hi)]
    rest = [i for i in ids[3:] if i in known_ids]
    return sorted(set(span + rest), key=sort_key)


def changelog_points(tracker_text):
    """The changelog as `chart` plots it, oldest first: one point per entry that
    closes tasks, applies an amendment, plans a phase, or any of these at once,
    as dicts carrying `date`, `ids` (None where the entry closes nothing),
    `refs` (the amendments it applies) and `planned` (the phases it plans).

    Closing headings come from `_done_headings`, the reader `lint` checks, so a
    heading lint vouches for is a point the chart draws."""
    section = _changelog(tracker_text)
    entries = [(m.start(), m.group("date").strip())
               for m in ENTRY_HEADING.finditer(section)]
    starts = [offset for offset, _ in entries]
    points = {}

    def entry(offset):
        k = bisect.bisect_right(starts, offset) - 1
        if k < 0:
            return None                      # above the first entry: nothing to land on
        return points.setdefault(starts[k], {"date": entries[k][1], "ids": None,
                                             "refs": [], "planned": []})

    for offset, date, _, ids in _done_headings(section):
        point = entry(offset)
        point["date"], point["ids"] = date, ids
    for m in (list(APPLIED_HEADING.finditer(section))
              + list(APPLIED_BULLET.finditer(section))):
        point = entry(m.start())
        if point is not None:
            point["refs"] += AMENDMENT_ID.findall(m.group("refs"))
    for m in PLANNED_HEADING.finditer(section):
        entry(m.start())["planned"].append(str(int(m.group("phase"))))
    return [points[offset] for offset in sorted(points, reverse=True)]


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _blend_table(body):
    """The blend record in one amendment record, as {column: [cell per row]},
    or None where the record carries no table headed `Added … Cancelled`."""
    lines = body.split("\n")
    for k, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        head = [c.strip("*") for c in _cells(line)]
        if "Added" not in head or "Cancelled" not in head:
            continue
        rows = []
        for row in lines[k + 1:]:
            if not row.lstrip().startswith("|"):
                break
            cells = _cells(row)
            if not all(TABLE_RULE.match(c) for c in cells):
                rows.append(cells)
        return dict((name, [r[col] if col < len(r) else "" for r in rows])
                    for col, name in enumerate(head))
    return None


def _cell_ids(cells, known):
    """The ids a blend cell names, and what in it could not be counted. A dash
    is the cell saying *none* (references/amend.md §6); a blank is the cell left
    unfinished, and prose naming no id is a count nobody can take."""
    ids, unread = [], []
    for cell in cells:
        if cell in NONE_CELL:
            continue
        if not cell:
            unread.append("is blank")
            continue
        for lo, hi in RANGE_IN_CELL.findall(cell):
            missing = [t for t in (lo, hi) if t not in known]
            if missing:
                unread.append("names %s, which does not exist" % missing[0])
                continue
            ids += [t for t in known if sort_key(lo) <= sort_key(t) <= sort_key(hi)]
        singles = ID_IN_HEADING.findall(RANGE_IN_CELL.sub(" ", cell))
        if not singles and not RANGE_IN_CELL.search(cell):
            unread.append('names no task id: "%s"' % cell[:40])
        for tid in singles:
            if tid in known:
                ids.append(tid)
            else:
                unread.append("names %s, which does not exist" % tid)
    return sorted(set(ids), key=sort_key), unread


def amendment_records(text, known):
    """Every amendment record in `text`, by id: its date, the ids its blend
    record adds and cancels, and what stopped any of it being read - `unread`
    where nothing could be, `partial` per cell where some could not. The first
    record of an id wins."""
    out = {}
    for m in RECORD_HEADING.finditer(text):
        ref = m.group("ref")
        if ref in out:
            continue
        end = re.compile(r"^#{1,%d} " % len(m.group("hashes")), re.M).search(text, m.end())
        dated = RECORD_DATE.search(m.group("title"))
        blend = _blend_table(text[m.end():end.start() if end else len(text)])
        # A header alone steps nothing, so it is no table: an amendment that
        # moved nothing says so in a row of dashes.
        rec = {"date": dated.group(1) if dated else None, "added": [],
               "cancelled": [], "unread": None, "partial": [],
               "table": bool(blend and blend["Added"])}
        if blend is None:
            rec["unread"] = "record has no blend table"
        elif not blend["Added"]:
            rec["unread"] = "blend table has no row"
        else:
            for column in ("Added", "Cancelled"):
                ids, unread = _cell_ids(blend[column], known)
                rec[column.lower()] = ids
                rec["partial"] += ["%s cell %s" % (column, u) for u in unread]
        out[ref] = rec
    return out


def all_records(tracker_text, records_text, known):
    """The amendment records `chart` and `lint` both read: those folded into
    the tracker, then those in a separate `12-AMENDMENTS`, the first of an id
    winning."""
    records = amendment_records(tracker_text, known)
    for ref, rec in amendment_records(records_text or "", known).items():
        records.setdefault(ref, rec)
    return records


def lint_applications(tracker_text, known_ids, records_text=""):
    """An application `chart` cannot draw is a step `chart` would silently skip.

    Each `A-<n> applied` - its own heading, or a bullet inside the entry that
    applied it - must name a record that exists and carries a blend table with
    at least one row, and an amendment is applied once. Read by the reader
    `chart` uses, so an application `lint` vouches for is a step the chart
    draws.
    """
    records = all_records(tracker_text, records_text, known_ids)
    first, out = {}, []
    for point in changelog_points(tracker_text):               # oldest first
        for ref in point["refs"]:
            if ref in first:
                out.append(Finding("error", "applied-twice", point["date"],
                                   "%s is applied again here, first applied on %s — "
                                   "an amendment is applied once" % (ref, first[ref])))
                continue
            first[ref] = point["date"]
            rec = records.get(ref)
            if rec is None:
                out.append(Finding("error", "applied-no-record", point["date"],
                                   "%s is applied here and no record of it exists, "
                                   "so the chart cannot draw its step" % ref))
            elif not rec["table"]:
                out.append(Finding("error", "applied-no-blend", point["date"],
                                   "%s is applied here and its record carries no blend "
                                   "table with at least one row, so nothing says what "
                                   "it added or cancelled" % ref))
    return out


NOT_DRAWN = "so its step is not drawn — every point counts it as already applied"


def commit_dates(root):
    """{task id: the day of the last commit citing it} - read through doctor's
    git reader, only where `root` is the top level of its own repository. A
    commit date is a fact where a heading is a convention, and the last citing
    commit is where the work ended. Where `root` has no history of its own, or
    git cannot say, the map is empty and every task keeps its heading's date.
    """
    if doctor.own_history(root) != doctor.OWN:
        return {}
    last = {}
    for _sha, when, ids in doctor.citing_commits(root) or ():
        try:
            instant = datetime.datetime.fromisoformat(when)
        except ValueError:
            continue                 # not a timestamp git writes; it dates nothing
        for tid in ids:
            if tid not in last or instant > last[tid][0]:
                last[tid] = (instant, when[:10])
    return dict((tid, day) for tid, (_instant, day) in last.items())


def plan_root(docs):
    """The directory a plan set sits in - the repository whose commits may
    date its tasks. A plan kept anywhere else is never read against them."""
    return os.path.dirname(os.path.abspath(docs))


def series(tasks, tracker_text, records_text="", dates=None):
    """Three series over time: done · implemented · scope.

    `done` and `implemented` are cumulative counts read from the changelog.
    `scope` is the task total *as it stood at each point*: the tasks not
    cancelled, each counted from the entry that added it and until the one
    cancelling it. A task is added by the entry applying the amendment whose
    blend record adds it, or else by the entry headed `**Phase N planned**`
    for its phase - the route `plan` takes, which writes no amendment. The
    changelog says *when*, and the blend record or the task's phase says
    *what*, so the total is derived at every point and written down nowhere.
    Only a task that neither an applied amendment nor a planned phase added was
    in the plan before the changelog began. `records_text` is a separate
    `12-AMENDMENTS`, where the register is not folded into the tracker.

    A gap in the record is annotated, never interpolated - a straight line drawn
    through a hole is a claim nobody made. An entry closing no resolvable id
    holds `done`; an amendment whose record cannot be read draws no step, or
    steps by only what could be; a phase planned with no task line draws none;
    and the note under the chart says which.

    `dates` is {task id: YYYY-MM-DD}, the day of the last commit citing each
    task (`commit_dates`). A `done` task in it is counted from the first entry
    dated on or after that day rather than from the heading closing it, and
    where that day is newer than every entry the chart ends in one more point,
    dated by the newest such commit - work finished after the last entry is
    drawn, never dropped. Every other task keeps its heading's point exactly,
    and the scope line steps where it always did.
    """
    known = set(t.id for t in tasks)
    states = dict((t.id, t.state) for t in tasks)
    points = changelog_points(tracker_text)
    records = all_records(tracker_text, records_text, known)

    dated = dict((tid, day) for tid, day in (dates or {}).items()
                 if states.get(tid) == "done" and ABSOLUTE_DATE.match(day))
    lands, tail = {}, []
    for tid, day in sorted(dated.items()):
        at = next((i for i, p in enumerate(points)
                   if ABSOLUTE_DATE.match(p["date"]) and p["date"] >= day), None)
        if at is None:
            tail.append((day, tid))
        else:
            lands.setdefault(at, []).append(tid)

    notes = [[] for _ in points]
    born, gone, applied = {}, {}, set()
    for i, point in enumerate(points):
        for ref in point["refs"]:
            rec = records.get(ref)
            if ref in applied:
                notes[i].append("%s is applied again here; its step is drawn where it "
                                "was first applied" % ref)
                continue
            applied.add(ref)
            if rec is None:
                notes[i].append("%s is applied here with no record to read, %s"
                                % (ref, NOT_DRAWN))
                continue
            if rec["unread"]:
                notes[i].append("%s's %s, %s" % (ref, rec["unread"], NOT_DRAWN))
            if rec["partial"]:
                notes[i].append("%s's %s, so its step counts only what could be read"
                                % (ref, " and ".join(rec["partial"])))
            for tid in rec["added"]:
                born.setdefault(tid, i)
            for tid in rec["cancelled"]:
                gone.setdefault(tid, i)

    # A planned phase dates its tasks from its entry - after every amendment is
    # read, so a task an amendment added to the phase, even a later one, stays
    # born at that amendment and is never backdated to the plan.
    planned = set()
    for i, point in enumerate(points):
        for phase in point["planned"]:
            if phase in planned:
                notes[i].append("Phase %s is planned again here; its step is drawn "
                                "where it was first planned" % phase)
                continue
            planned.add(phase)
            members = [t for t in known if t.split(".")[0] == phase]
            if not members:
                notes[i].append("Phase %s is planned here and has no task line, so "
                                "no step is drawn" % phase)
            for tid in members:
                born.setdefault(tid, i)

    # A record that moves the count, dated after the changelog began, which no
    # entry applies: its step belongs somewhere on this chart and has no place.
    first = points[0]["date"] if points else ""
    for ref in sorted(records, key=lambda r: int(r[2:])):
        rec = records[ref]
        if (ref not in applied and (rec["added"] or rec["cancelled"])
                and rec["date"] and ABSOLUTE_DATE.match(first) and rec["date"] > first):
            notes[0].append("%s is recorded on %s and no entry applies it, %s"
                            % (ref, rec["date"], NOT_DRAWN))

    def scope_at(i):
        return sum(1 for t in known
                   if born.get(t, -1) <= i
                   and not (states.get(t) == "cancelled" and gone.get(t, -1) <= i))

    def counts():
        return {"done": sum(1 for t in closed if states.get(t) == "done"),
                "implemented": sum(1 for t in closed
                                   if states.get(t) in ("done", "unverified"))}

    rows, closed, before = [], set(), scope_at(-1)
    for i, point in enumerate(points):
        if point["ids"] is not None:
            got = expand(point["ids"], known)
            if not got:
                notes[i].insert(0, "heading names no resolvable id")
            closed |= set(t for t in got if t not in dated)
        closed |= set(lands.get(i, ()))
        scope = scope_at(i)
        row = {"date": point["date"], "scope": scope, "scope_before": before,
               "applied": point["refs"], "planned": point["planned"],
               "closes": point["ids"] is not None,
               "gap": "; ".join(notes[i]) or None}
        row.update(counts())
        rows.append(row)
        before = scope
    if tail:
        closed |= set(tid for _day, tid in tail)
        row = {"date": max(day for day, _tid in tail), "scope": before,
               "scope_before": before, "applied": [], "planned": [],
               "closes": True, "gap": None}
        row.update(counts())
        rows.append(row)
    return rows


def _step_name(r, planned=" planned"):
    """What a point steps by: the amendments it applies and the phases it plans,
    `A-<n> + Phase <N> planned`; empty where it only closes tasks."""
    return " + ".join(r["applied"] + ["Phase %s%s" % (p, planned) for p in r["planned"]])


def chart_ascii(rows, width=48):
    """`█` is done and `·` the rest of the scope at that point, both against the
    largest scope drawn, so the bar's end steps where an amendment lands or a
    phase is planned, and that step is named at the bar's end."""
    if not rows:
        return "(no changelog entries)"
    top = max(r["scope"] for r in rows) or 1
    out = ["  date         done  impl  scope"]
    for r in rows:
        filled = int(width * r["done"] / float(top))
        scoped = max(filled, int(width * r["scope"] / float(top)))
        bar = "█" * filled + "·" * (scoped - filled)
        if _step_name(r):
            bar = "%s  %s" % (bar.ljust(width), _step_name(r))
        out.append("  %s  %4d  %4d  %5d  %s"
                   % (r["date"], r["done"], r["implemented"], r["scope"], bar))
        if r["gap"]:
            out.append("  %s  ⚠ gap: %s" % (" " * 10, r["gap"]))
    return "\n".join(out)


def axis_labels(rows):
    """One distinct label per point. Mermaid's `xychart-beta` places a point by
    its category's *name*, so every point sharing a label is drawn at one x: a
    chart of forty entries over five days draws five columns, and three
    amendments applied on one day step as one. A point that closes tasks is
    labelled by its day, numbered from the second on that day; one that only
    applies an amendment or plans a phase is labelled by the step it carries,
    the amendment or `Phase N`."""
    seen, out = {}, []
    for r in rows:
        tag = _step_name(r, planned="")
        base = tag if tag and not r["closes"] else r["date"][5:]
        seen[base] = seen.get(base, 0) + 1
        out.append(base if seen[base] == 1 else "%s·%d" % (base, seen[base]))
    return out


def _signed(n):
    return "net 0" if n == 0 else ("+%d" % n if n > 0 else "−%d" % -n)


def chart_mermaid(rows):
    if not rows:
        return "(no changelog entries)"
    labels = axis_labels(rows)
    top = max(r["scope"] for r in rows)
    body = ["```mermaid", "xychart-beta",
            '    title "Burn-up — done · implemented · scope"',
            "    x-axis [%s]" % ", ".join('"%s"' % label for label in labels),
            '    y-axis "tasks" 0 --> %d' % top,
            "    line [%s]" % ", ".join(str(r["done"]) for r in rows),
            "    line [%s]" % ", ".join(str(r["implemented"]) for r in rows),
            "    line [%s]" % ", ".join(str(r["scope"]) for r in rows),
            "```"]
    steps = []
    for r, label in zip(rows, labels):
        name = _step_name(r)
        if name:
            at = "" if label == _step_name(r, planned="") else " at %s" % label
            steps.append("%s%s: %d → %d (%s)" % (
                name, at, r["scope_before"], r["scope"],
                _signed(r["scope"] - r["scope_before"])))
    if steps:
        body.append("")
        body.append("**Scope at each step:** " + " · ".join(steps))
    gaps = [r for r in rows if r["gap"]]
    if gaps:
        body.append("")
        body.append("**Gaps, annotated rather than interpolated:** "
                    + "; ".join("%s — %s" % (g["date"], g["gap"]) for g in gaps))
    return "\n".join(body)


def chart_by_phase(tasks):
    _, by_phase = stats(tasks)
    out = ["  phase  done/total"]
    for phase in sorted(by_phase, key=int):
        row = by_phase[phase]
        total = sum(row.values())
        done = row.get("done", 0)
        filled = int(24 * done / float(total)) if total else 0
        out.append("  %-5s  %2d/%-3d %s" % (phase, done, total,
                                            "█" * filled + "·" * (24 - filled)))
    return "\n".join(out)


# --------------------------------------------------------------------------
# unplanned: the work done outside the plan, which a refresh reads
#
# A commit citing no task is work the plan did not dispatch. `unplanned` lists
# every such commit since a start point that is derived on every run and stored
# nowhere: after the commit the newest refresh entry names; else from the first
# commit to cite a task, where `doctor`'s cross-check begins; else after the
# commit that first added the tracker. It reads git and never writes, and where
# it cannot read, it says so and fails - an empty list would read as *nothing
# unplanned*, which nobody checked.

# A refresh reaches the changelog as an entry of its own headed with the last
# commit it read (references/tracker.md §8). The changelog is newest at top, so
# the first such heading is the newest.
REFRESHED_HEADING = re.compile(
    r"^### [^—\n]+? — \*\*[Rr]efreshed\*\* through `(?P<sha>[0-9a-fA-F]{7,40})`", re.M)


class HistoryUnreadable(Exception):
    """Why `unplanned` cannot list: one sentence, and the exit code."""

    def __init__(self, sentence, code=1):
        Exception.__init__(self, sentence)
        self.code = code


def last_refreshed(tracker_text):
    """The commit the newest refresh entry names, as written, or None."""
    m = REFRESHED_HEADING.search(_changelog(tracker_text))
    return m.group("sha") if m else None


def _unreadable(docs):
    return HistoryUnreadable(
        "git could not be read for the plan set at '%s', so no commit is listed - "
        "and that is not a list of none: a reading that did not run is not one "
        "that found nothing" % docs)


def _named(root, docs, revision):
    got = doctor.commit_named(root, revision)
    if got is None:
        raise _unreadable(docs)
    return got


def start_point(docs, tracker_text):
    """(sha, short sha, why) - the commit `unplanned` reads after. Raises
    HistoryUnreadable where there is none to find, or git cannot say."""
    root = plan_root(docs)
    named = last_refreshed(tracker_text)
    if named:
        got = _named(root, docs, named)
        if not got:
            raise HistoryUnreadable(
                "the newest refresh entry names `%s`, and git finds no one commit by "
                "that name here - mistyped, or its history rewritten - so there is "
                "no start point, and nothing is listed" % named)
        return got + ("after %s, the last commit the newest refresh entry names"
                      % got[1],)
    citing = doctor.citing_commits(root)
    if citing is None:
        raise _unreadable(docs)
    if citing:
        got = _named(root, docs, citing[-1][0])
        if got:
            return got + ("from %s, the first commit to cite a task in a `%s:` trailer"
                          % (got[1], doctor.TRAILER),)
    path = "%s/%s" % (os.path.basename(os.path.abspath(docs)), TRACKER_FILE)
    added = doctor.first_added(root, path)
    if added is None:
        raise _unreadable(docs)
    got = _named(root, docs, added) if added else ()
    if not got:
        raise HistoryUnreadable(
            "no start point: the changelog names no refresh, no commit cites a task "
            "in a `%s:` trailer, and no commit adds %s - the plan set is not in this "
            "history, so nothing in git says when the plan began" % (doctor.TRAILER, path))
    return got + ("after %s, the commit that first added %s" % (got[1], path),)


def unplanned_commits(docs, tracker_text):
    """The commits a refresh reads, as a dict: `start` and `why` (where it
    began, and by which rule), `head` (the last commit read), `listed` (the
    commits citing no task, oldest first, as doctor.Commit) and the counts
    not listed - `citing`, `merges`, and `inside`, the commits whose changes
    all lie in the plan directory. `head` is None where there is no commit yet.

    **Not counted:** a merge, whose content is in its parents; a commit citing
    a task, which is planned work; and a commit changing only the plan set -
    the plan changing itself, already in its own changelog. Raises
    HistoryUnreadable where the plan set has no history of its own, git
    cannot be read, or no start point can be found."""
    root = plan_root(docs)
    where = doctor.own_history(root)
    if where == doctor.FOREIGN:
        raise HistoryUnreadable(
            "the plan set at '%s' sits in a directory that is not the top level of "
            "its own git repository, so it has no history of its own to read, and "
            "nothing is listed" % docs)
    if where == doctor.UNREADABLE:
        raise _unreadable(docs)
    plan = os.path.basename(os.path.abspath(docs))
    found = {"head": None, "start": None, "why": None, "listed": [],
             "citing": 0, "merges": 0, "inside": 0, "plan": plan}
    head = _named(root, docs, "HEAD")
    if not head:
        return found
    sha, found["start"], found["why"] = start_point(docs, tracker_text)
    found["head"] = head[1]
    commits = doctor.commits_after(root, sha)
    if commits is None:
        raise _unreadable(docs)
    for c in commits:
        if c.merge:
            found["merges"] += 1
        elif c.ids:
            found["citing"] += 1
        elif c.files and all(f.startswith(plan + "/") for f in c.files):
            found["inside"] += 1
        else:
            found["listed"].append(c)
    return found


# --------------------------------------------------------------------------
# CI - the pipeline generator, and the gate runner its workflow calls
#
# **The workflow carries the gate table's commands, written in by `pipeline`**,
# because a checkout without the plan set - a public clone that withholds it -
# has no table to read when the workflow runs. What it carries is every
# agent-run, task-scope row and the `doctor` row, in table order. `doctor`
# reports the workflow stale where those commands and the table's differ, or
# its push filter and the one the deploy targets give, so the plan stays the
# one definition of green and the workflow its copy.
#
# Each gate runs through `gate`, which reads its command from the step, as the
# table wrote it, and tells three things apart: a pass, a failure - a command
# that is not found among them - and *nothing to check*, the code `lint` and
# `doctor` exit with where there is no plan set, which is neither. A push to a
# branch a deploy target's Trigger names ends in `gate-open`, which says in the
# run's summary that the target's deploy gate is open and names the skill that
# deploys. **The workflow holds no credential and deploys nothing.**
#
# Everything it fetches is pinned to what cannot move: each action by its full
# commit, its version beside it; the runner by a versioned image; Python by an
# exact minor version; and kraftFlow, where a project's rows name the installed
# plugin, by the commit its release tag names, looked up when it is printed.
# Each bump is a reviewed change.

DEPLOYMENT_FILE = "15-DEPLOYMENT.md"
WORKFLOW_FILE = ".github/workflows/gates.yml"
WORKFLOW_MARK = "# kf:generated:pipeline"
SETUP_BEGIN = "# kf:setup:begin"
SETUP_END = "# kf:setup:end"
GATE_END = "KF_GATE"
TARGETS_END = "KF_TARGETS"
RUNNER_IMAGE = "ubuntu-24.04"
PYTHON_VERSION = "3.11"
# (repository, the commit its tag names, the tag) - read with
# `git ls-remote https://github.com/<repository> refs/tags/<tag>`; both tags are
# lightweight, so the line names the commit itself.
CHECKOUT = ("actions/checkout", "3d3c42e5aac5ba805825da76410c181273ba90b1", "v7.0.1")
SETUP_PYTHON = ("actions/setup-python", "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", "v7.1.0")
FETCHED = ".kraftflow"
PLUGIN_ROOT_VAR = "${CLAUDE_PLUGIN_ROOT}"

CODE_SPANS = re.compile(r"`([^`]+)`")
CI_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
TEMPLATE_PLACEHOLDER = re.compile(r"^<[^<>]*>$")
GATE_STEP = re.compile(r"^\s*python\s+(?:\"[^\"\n]*\"|\S+)\s+gate\s+(\S+)(\s+--advisory)?\s+"
                       r"<<'" + GATE_END + r"'\s*$")
# The scripts whose exit 66 means *no plan set here, nothing to check*. Any
# other command exiting 66 has failed, like any other non-zero code.
PLAN_CHECK = re.compile(r"(?:^|[\s\"'/\\])(?:tracker|doctor)\.py\b")
NOT_FOUND = (127, 9009)       # a POSIX shell's *command not found*, and cmd.exe's


def _one_command(cell):
    """The command a Command cell holds - its one code span, where the cell is
    that span and nothing else - or None."""
    spans = CODE_SPANS.findall(cell)
    if len(spans) != 1 or cell.strip() != "`%s`" % spans[0]:
        return None
    return spans[0].strip()


def ci_gates(tracker_text):
    """([(gate, command, advisory)], [why]) - what a generated workflow
    carries: every agent-run, task-scope row and the `doctor` row, in table
    order. A row it would carry and cannot copy without guessing - a Command
    cell that is not one command in backticks, or still a template's
    placeholder - is a reason, and nothing is generated past one."""
    rows, _ = gate_rows(tracker_text)
    if not rows:
        return [], ["the plan set has no gate table - none whose header names Gate, "
                    "Scope and Runs - so there is nothing to carry"]
    out, why = [], []
    for r in rows:
        if r.command.strip().startswith(("—", "–")):
            continue                              # `— n/a: ...` runs nothing
        if not ((r.runs == "agent" and r.scope == "task") or r.gate == "doctor"):
            continue
        command = _one_command(r.command)
        if command is None:
            why.append("the `%s` row's Command cell is not one command in backticks, "
                       "so it cannot be copied without guessing" % r.gate)
        elif TEMPLATE_PLACEHOLDER.match(command):
            why.append("the `%s` row's command is still the template's placeholder, %s"
                       % (r.gate, command))
        elif not CI_NAME.match(r.gate):
            why.append("the gate name `%s` is not one a workflow step can carry - letters, "
                       "digits, `.`, `_` and `-`" % r.gate)
        else:
            out.append((r.gate, command,
                        r.required.strip("*` ").lower().startswith("no")))
    return out, why


def trigger_branches(deploy_text):
    """[(target, [pattern, ...])] - each deploy target whose Trigger cell names
    branches, as backticked patterns in the form GitHub's branch filter takes,
    in table order. A cell naming none is left out."""
    fence, lines = False, deploy_text.split("\n")
    for k, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence or not line.lstrip().startswith("|"):
            continue
        head = [c.strip("*` ").lower() for c in _cells(line)]
        if "target" not in head or "trigger" not in head:
            continue
        t, g = head.index("target"), head.index("trigger")
        out = []
        for row in lines[k + 1:]:
            if not row.lstrip().startswith("|"):
                break
            cells = _cells(row)
            if all(TABLE_RULE.match(c) for c in cells if c) or g >= len(cells):
                continue
            patterns = [p.strip() for p in CODE_SPANS.findall(cells[g])]
            if patterns:
                out.append((cells[t].strip("*` "), patterns))
        return out
    return []


def _opens(patterns):
    """A Trigger's patterns as a filter reads them: a list opening with `!`
    gains `**` before it, since GitHub takes no filter of `!` patterns alone."""
    return (["**"] if patterns and patterns[0].startswith("!") else []) + list(patterns)


def push_filter(branches):
    """(the one `push` branch filter, [why]) matching exactly the branches the
    targets name: the one list holding a `!` pattern first - with `**` before
    it where it opens with one - then the lists of plain patterns. GitHub
    reads the patterns in order, a `!` after a match excluding the branch and
    a later plain match taking it back, so a second list with a `!` would drop
    a branch the first names: two refuse, naming both targets."""
    why = []
    for target, patterns in branches:
        if not CI_NAME.match(target):
            why.append("the deploy target `%s` is not a name a workflow step can carry" % target)
        for p in patterns:
            if TEMPLATE_PLACEHOLDER.match(p.lstrip("!")):
                why.append("the `%s` target's Trigger still holds the template's "
                           "placeholder, %s" % (target, p))
    negated = [b for b in branches if any(p.startswith("!") for p in b[1])]
    if len(negated) > 1:
        why.append("the Trigger cells of `%s` and `%s` both hold a `!` pattern, and one "
                   "branch filter cannot hold both exactly - a later list's `!` would "
                   "drop a branch an earlier one names" % (negated[0][0], negated[1][0]))
    if why:
        return [], why
    out = []
    for target, patterns in negated:
        out += _opens(patterns)
    for target, patterns in branches:
        if (target, patterns) not in negated:
            out += patterns
    return out, []


def setup_block(existing):
    """([the lines between the setup markers], why or None) in a workflow
    printed before - the project's own steps, kept as they stand - or the
    empty block's comment where there is none."""
    lines = existing.split("\n") if existing else []
    begin = [k for k, l in enumerate(lines) if l.strip().startswith(SETUP_BEGIN)]
    end = [k for k, l in enumerate(lines) if l.strip().startswith(SETUP_END)]
    if not begin and not end:
        return (["      # Your own steps go here: the tools your gate commands need on "
                 "this runner."], None)
    if len(begin) != 1 or len(end) != 1 or end[0] < begin[0]:
        return [], ("its setup block is broken - one `%s` line, then one `%s` line, is "
                    "what is kept" % (SETUP_BEGIN, SETUP_END))
    return lines[begin[0] + 1:end[0]], None


def _yaml(value):
    return "'" + value.replace("'", "''") + "'"


def _uses(action):
    return "uses: %s@%s # %s" % action


def pipeline_refusals(tracker_text, deploy_text, existing=""):
    """Every reason the workflow cannot be printed from these tables - each a
    sentence - or []."""
    _, why = ci_gates(tracker_text)
    why += push_filter(trigger_branches(deploy_text))[1]
    block_why = setup_block(existing)[1]
    return why + ([block_why] if block_why else [])


def pipeline_text(tracker_text, deploy_text, existing="", source=None):
    """The workflow, as `pipeline` prints it. `source` is None where the
    repository holds this script - its rows name `scripts/` in its own
    checkout, so nothing is fetched - else (repository, tag, commit): kraftFlow
    fetched at the release installed, and `CLAUDE_PLUGIN_ROOT` set to it.
    Call `pipeline_refusals` first; this assumes it said nothing."""
    gates, _ = ci_gates(tracker_text)
    branches = trigger_branches(deploy_text)
    push, _ = push_filter(branches)
    block, _ = setup_block(existing)
    runner = ("python scripts/tracker.py" if source is None
              else 'python "%s/scripts/tracker.py"' % PLUGIN_ROOT_VAR)
    out = [
        WORKFLOW_MARK + " - printed by `tracker.py pipeline` from the gate table and the",
        "# deploy targets. Regenerate it with that command rather than editing it: `doctor`",
        "# reports this file stale where its gate steps differ from the gate table's, or its",
        "# push filter from the one the targets' Trigger cells give. The lines between the",
        "# two setup markers are yours, printed back as they stand and never compared.",
        "name: gates",
        "",
        "on:",
        "  pull_request:",
    ]
    if push:
        out += ["  push:", "    branches:"] + ["      - " + _yaml(p) for p in push]
    out += ["", "permissions:", "  contents: read", "", "jobs:", "  gates:",
            "    runs-on: " + RUNNER_IMAGE]
    if source is not None:
        out += ["    env:",
                "      CLAUDE_PLUGIN_ROOT: ${{ github.workspace }}/" + FETCHED]
    out += ["    steps:",
            "      - " + _uses(CHECKOUT),
            "        with:",
            "          persist-credentials: false",
            "      - " + _uses(SETUP_PYTHON),
            "        with:",
            "          python-version: " + _yaml(PYTHON_VERSION)]
    if source is not None:
        repository, tag, commit = source
        out += ["      - name: kraftFlow %s" % tag,
                "        " + _uses(CHECKOUT),
                "        with:",
                "          repository: " + repository,
                "          ref: %s # %s" % (commit, tag),
                "          path: " + FETCHED,
                "          persist-credentials: false"]
    out += ["      " + SETUP_BEGIN] + block + ["      " + SETUP_END]
    for name, command, advisory in gates:
        out += ["      - name: " + name,
                "        if: ${{ !cancelled() }}",
                "        run: |",
                "          %s gate %s%s <<'%s'" % (runner, name,
                                                  " --advisory" if advisory else "", GATE_END),
                "          " + command,
                "          " + GATE_END]
    if push:
        out += ["      - name: deploy gates",
                "        if: ${{ github.event_name == 'push' && success() }}",
                "        run: |",
                "          %s gate-open <<'%s'" % (runner, TARGETS_END)]
        out += ["          " + " ".join([target] + [shlex.quote(p) for p in _opens(patterns)])
                for target, patterns in branches]
        out += ["          " + TARGETS_END]
    return "\n".join(out) + "\n"


def is_generated_workflow(text):
    return any(line.startswith(WORKFLOW_MARK) for line in text.split("\n"))


PUSH_PATTERN = re.compile(r"^      - '((?:[^']|'')*)'\s*$")


def workflow_push(text):
    """The `push` branch filter a printed workflow carries, as a list of
    patterns, or None where it has no `push` trigger."""
    lines = text.split("\n")
    for k, line in enumerate(lines):
        if line.rstrip() != "  push:":
            continue
        out = []
        if k + 1 < len(lines) and lines[k + 1].rstrip() == "    branches:":
            for row in lines[k + 2:]:
                m = PUSH_PATTERN.match(row)
                if not m:
                    break
                out.append(m.group(1).replace("''", "'"))
        return out
    return None


def push_difference(held, wanted):
    """The first way a workflow's `push` filter differs from the one the
    targets' Trigger cells give, as a clause, or None. `held` is None where
    the workflow has no push trigger; `wanted` is empty where no cell names
    a branch."""
    if held is None and not wanted:
        return None
    if held is None:
        return ("it has no push trigger, and the deploy targets' Trigger cells name "
                "branches: %s" % ", ".join("`%s`" % p for p in wanted))
    if not wanted:
        return ("its push trigger names %s, and no deploy target's Trigger cell names a "
                "branch" % ", ".join("`%s`" % p for p in held))
    if held != wanted:
        return ("its push filter reads %s where the deploy targets' Trigger cells give %s"
                % (", ".join("`%s`" % p for p in held), ", ".join("`%s`" % p for p in wanted)))
    return None


def workflow_gates(text):
    """[(gate, command, advisory)] - the gate steps a printed workflow carries,
    in order: the command is the line after the step's `gate` call."""
    lines, out = text.split("\n"), []
    for k, line in enumerate(lines):
        m = GATE_STEP.match(line)
        if m and k + 2 < len(lines) and lines[k + 2].strip() == GATE_END:
            out.append((m.group(1), lines[k + 1].strip(), bool(m.group(2))))
    return out


def workflow_difference(held, wanted):
    """The first way a workflow's gates differ from the table's, as a clause,
    or None where they are the same."""
    held_by, wanted_by = dict((g[0], g) for g in held), dict((g[0], g) for g in wanted)
    for name, command, advisory in wanted:
        if name not in held_by:
            return "the gate table's `%s` is not in it" % name
        if held_by[name][1] != command:
            return "its `%s` runs `%s` where the gate table's row reads `%s`" % (
                name, held_by[name][1], command)
        if held_by[name][2] != advisory:
            return "its `%s` is %s where the gate table's row is %s" % (
                name, "advisory" if held_by[name][2] else "required",
                "advisory" if advisory else "required")
    for name, _command, _advisory in held:
        if name not in wanted_by:
            return ("its `%s` is not an agent-run, task-scope row or the `doctor` row "
                    "of the gate table" % name)
    if [g[0] for g in held] != [g[0] for g in wanted]:
        return "its gates run in another order than the gate table's"
    return None


def kraftflow_release(plugin_root, ls_remote=None):
    """((repository, tag, commit), None), or (None, why): the GitHub
    repository this plugin's manifest names, the tag of the release it
    carries - `v` and its version - and the commit that tag names, read with
    `git ls-remote`, the peeled line first where the tag is annotated."""
    import json
    try:
        with io.open(os.path.join(plugin_root, ".claude-plugin", "plugin.json"),
                     encoding="utf-8") as fh:
            manifest = json.load(fh)
    except (OSError, ValueError):
        return None, "the plugin's own manifest cannot be read, so there is no release to pin"
    url = str(manifest.get("repository", ""))
    m = re.match(r"^https://github\.com/([^/\s]+/[^/\s]+?)(?:\.git)?/?$", url)
    version = str(manifest.get("version", ""))
    if not m or not version:
        return None, ("the plugin's manifest names no GitHub repository and version, so "
                      "there is no release to pin kraftFlow to")
    tag = "v" + version
    lines = (ls_remote or _ls_remote)(url, tag)
    if lines is None:
        return None, "git could not read %s's tags, so kraftFlow cannot be pinned" % url
    found = dict((ref, sha) for sha, ref in (l.split("\t", 1) for l in lines if "\t" in l))
    commit = found.get("refs/tags/%s^{}" % tag) or found.get("refs/tags/" + tag)
    if not commit:
        return None, ("%s carries no tag %s, so kraftFlow cannot be pinned to the release "
                      "installed - never to a branch, which moves" % (url, tag))
    return (m.group(1), tag, commit), None


def _ls_remote(url, tag):
    try:
        proc = subprocess.run(["git", "ls-remote", url, "refs/tags/" + tag,
                               "refs/tags/%s^{}" % tag],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, timeout=doctor.GIT_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout.split("\n") if proc.returncode == 0 else None


def gate_outcome(code, command):
    """`passed`, `nothing to check`, `unrunnable` or `failed`, from a gate's
    exit code - 66 is *nothing to check* only from a plan check."""
    if code == 0:
        return "passed"
    if code == EX_NOINPUT and PLAN_CHECK.search(command):
        return "nothing to check"
    return "unrunnable" if code in NOT_FOUND else "failed"


def fill_plugin_root(command, environ):
    """(the command with `${CLAUDE_PLUGIN_ROOT}` filled in, None), or
    (None, why) where it names the variable and the variable is not set."""
    if PLUGIN_ROOT_VAR not in command:
        return command, None
    root = environ.get("CLAUDE_PLUGIN_ROOT", "")
    if not root:
        return None, "it names %s, and the variable is not set" % PLUGIN_ROOT_VAR
    return command.replace(PLUGIN_ROOT_VAR, root), None


def _say(environ, kind, title, text):
    """A line in the run's summary, and an annotation, where GitHub runs this."""
    summary = environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with io.open(summary, "a", encoding="utf-8") as fh:
                fh.write("- %s\n" % text)
        except OSError:
            pass
    if kind and environ.get("GITHUB_ACTIONS") == "true":
        print("::%s title=%s::%s" % (kind, title, text.replace("\n", " ")))


def run_gate(name, command, advisory=False, environ=None):
    """Run one gate's command in a shell - bash where the system is POSIX and
    has it, as a workflow's own steps run - and report it. Returns the step's
    exit code: 0 for a pass, for *nothing to check* and for an advisory gate's
    red; 1 for a required gate's red."""
    environ = os.environ if environ is None else environ
    filled, why = fill_plugin_root(command, environ)
    code = None
    if filled is not None:
        shell = shutil.which("bash") if os.name == "posix" else None
        sys.stdout.flush()
        try:
            code = subprocess.run(filled, shell=True, executable=shell,
                                  env=dict(environ)).returncode
        except OSError as err:
            why = "it could not be started: %s" % err
    outcome = gate_outcome(code, command) if code is not None else "unrunnable"
    if outcome == "passed":
        line, kind = "`%s` passed" % name, None
    elif outcome == "nothing to check":
        line, kind = ("`%s` has nothing to check - there is no plan set on this checkout, "
                      "which is neither a pass nor a failure of the change" % name), "notice"
    else:
        reason = why or ("its command was not found (exit %d)" % code if outcome == "unrunnable"
                         else "it exited %d" % code)
        line = "`%s` is red%s: %s" % (name, " - advisory, so it does not block" if advisory
                                      else "", reason)
        kind = "warning" if advisory else "error"
    print("\ngate %s" % line.replace("`", ""))
    _say(environ, kind, name, line)
    return 1 if outcome in ("failed", "unrunnable") and not advisory else 0


def filter_regex(pattern):
    """A branch-filter pattern as a regular expression: `*` any run of
    characters but `/`, `**` any run at all, `?` and `+` the preceding
    character zero-or-one and one-or-more times, `[...]` one listed character
    or range, and `\\` escaping the next character."""
    out, k = [], 0
    while k < len(pattern):
        c = pattern[k]
        if c == "\\" and k + 1 < len(pattern):
            out.append(re.escape(pattern[k + 1]))
            k += 2
        elif pattern.startswith("**", k):
            out.append(".*")
            k += 2
        elif c == "*":
            out.append("[^/]*")
            k += 1
        elif c in "?+":
            out.append(c)
            k += 1
        elif c == "[" and "]" in pattern[k + 1:]:
            close = pattern.index("]", k + 1)
            out.append("[" + re.sub(r"[^A-Za-z0-9-]", "", pattern[k + 1:close]) + "]")
            k = close + 1
        else:
            out.append(re.escape(c))
            k += 1
    return re.compile("".join(out) + r"\Z")


def branch_taken(branch, patterns):
    """True where a branch filter, read in order, takes the branch: the last
    pattern that matches decides, a `!` one excluding it."""
    taken = False
    for p in patterns:
        negated = p.startswith("!")
        if filter_regex(p[1:] if negated else p).match(branch):
            taken = not negated
    return taken


def open_gates(lines, branch, commit="", environ=None):
    """For each `<target> <pattern> ...` line, say whether this push opens the
    target's deploy gate - in the output and in the run's summary. Returns
    the targets opened."""
    environ = os.environ if environ is None else environ
    opened = []
    for line in lines:
        words = shlex.split(line)
        if not words:
            continue
        target, patterns = words[0], words[1:]
        if branch_taken(branch, patterns):
            opened.append(target)
            text = ("the deploy gate of `%s` is open at %s on `%s`: every gate this run "
                    "carries passed. Run `/kf:deploy %s`, which evaluates the register and "
                    "`doctor` and asks as the target's Consent cell says - this run deploys "
                    "nothing" % (target, ("`%s`" % commit[:7]) if commit else "this commit",
                                 branch, target))
            print(text.replace("`", ""))
            _say(environ, "notice", "deploy gate", text)
    if not opened:
        print("no deploy target's Trigger names %s, so no deploy gate is open" % branch)
    return opened


# --------------------------------------------------------------------------
# cli

TRACKER_FILE = "10-PROGRESS-TRACKER.md"
README_FILE = "00-README.md"
AMENDMENTS_FILE = "12-AMENDMENTS.md"

# Why a plan set cannot be read, and the code it exits with, are doctor's, as
# the search that finds the plan set is - so a code cannot mean one thing to
# `lint` and another to `doctor`. Named here because this script raises them too.
PlanSetUnreadable = doctor.PlanSetUnreadable
EX_NOINPUT = doctor.EX_NOINPUT


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def plan_dir(args):
    """The plan directory: the one `--docs` names, else the one doctor's
    search finds from here. Looked for when a command first reads it, so a
    command line the command cannot use is still a usage error, decided before
    anything is read."""
    if args.docs is None:
        args.docs = doctor.find_plan_set(os.curdir)
    return args.docs


def read_plan_set(docs):
    """(tracker text, README text) - the two files every command here reads.

    `docs` is the plan directory, found by search or named by `--docs`.
    **Named and absent, there is nothing to check**, and it exits EX_NOINPUT
    as finding none does. **Present without either file, it is a broken plan
    set** rather than an absent one, and it fails as a failed check does - the
    tracker missing only where `--docs` named the directory, since the search
    finds none without one. Both used to reach `open` and print a traceback
    where a sentence belonged.
    """
    if not os.path.exists(docs):
        raise PlanSetUnreadable(
            "no plan set at '%s', so there is nothing to check; run "
            "/kf:bootstrap to write one" % docs, EX_NOINPUT)
    for name in (TRACKER_FILE, README_FILE):
        if not os.path.isfile(os.path.join(docs, name)):
            raise PlanSetUnreadable(
                "'%s' is there and has no %s, so the plan set is broken rather "
                "than absent" % (docs, name), 1)
    return (read(os.path.join(docs, TRACKER_FILE)),
            read(os.path.join(docs, README_FILE)))


def separate_records(docs):
    """The plan set's own `12-AMENDMENTS`, or nothing where the register is
    folded into the tracker - where it lives is the project's choice."""
    path = os.path.join(docs, AMENDMENTS_FILE)
    return read(path) if os.path.isfile(path) else ""


def read_anchors(tracker_text, readme_text, docs):
    """Every (path, fragment) a `Read:` link may name, as `lint` takes them.

    Only the paths come from here. Which anchors a file holds is doctor's rule:
    inside the plan set an explicit `{#id}` or the set's slug, and leaving it
    the slug GitHub renders, since that is where a reader's click lands. A link
    with no path names the tracker itself."""
    tasks, _ = parse_tasks(tracker_text, parse_declaration(readme_text))
    paths = set()
    for t in tasks:
        for href in LINK.findall(t.annotations.get("Read", "")):
            if "#" in href and not href.startswith(("http://", "https://")):
                paths.add(href.partition("#")[0])
    pairs = set()
    for path in paths:
        target = os.path.normpath(path) if path else TRACKER_FILE
        for anchor in doctor.link_anchors(docs, target) or ():
            pairs.add((path, anchor))
    return pairs


def cmd_lint(args):
    docs = plan_dir(args)
    tracker_text, readme_text = read_plan_set(docs)
    findings = lint(tracker_text, readme_text,
                    anchors=read_anchors(tracker_text, readme_text, docs),
                    records_text=separate_records(docs))
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warn"]
    for f in findings:
        print(f)
    print("\n%d error(s), %d warning(s)" % (len(errors), len(warns)))
    if warns and not errors:
        print("Warnings do not fail. Accepting one belongs in the deferral "
              "register, not in this script.")
    return 1 if errors else 0


def load(docs):
    text, readme = read_plan_set(docs)
    decl = parse_declaration(readme)
    tasks, _ = parse_tasks(text, decl)
    return text, decl, tasks


def cmd_graph(args):
    _, _, tasks = load(plan_dir(args))
    length, chains = longest_chains(tasks)
    depth = layers(tasks)
    print("tasks: %d · layers: %d" % (len(tasks), max(depth.values()) if depth else 0))
    print("longest chain: %d deep, in %d co-equal path(s)" % (length, len(chains)))
    for c in chains:
        print("  " + " → ".join(c))
    print("\nstartable now: %s" % (", ".join(startable(tasks)) or "nothing"))
    blk = blocked(tasks)
    print("blocked: %d" % len(blk))
    for tid in sorted(blk, key=sort_key):
        print("  %-6s waiting on %s" % (tid, ", ".join(blk[tid])))
    if args.emit:
        print("\n" + generated_block("critical-path",
                                     critical_path_body(tasks), args.date))
    return 0


def cmd_next(args):
    _, _, tasks = load(plan_dir(args))
    ready = startable(tasks)
    print("startable now (%d): %s" % (len(ready), ", ".join(ready) or "nothing"))
    waiting = awaiting_verification(tasks)
    print("\nawaiting verification (%d):" % len(waiting))
    for tid, gates in waiting:
        print("  %-6s gates outstanding: %s" % (tid, gates))
    if not waiting:
        print("  nothing")
    return 0


def cmd_impact(args):
    _, _, tasks = load(plan_dir(args))
    if args.id not in index(tasks):
        print("no such task: %s" % args.id)
        return 1
    downstream = impact(tasks, args.id)
    print("%s blocks %d task(s):" % (args.id, len(downstream)))
    print("  " + (", ".join(downstream) or "nothing"))
    return 0


def cmd_id(args):
    _, _, tasks = load(plan_dir(args))
    print(next_id(tasks, args.phase))
    return 0


def cmd_stats(args):
    _, _, tasks = load(plan_dir(args))
    by_state, by_phase = stats(tasks)
    total = len(tasks)
    done = by_state.get("done", 0)
    print("total %d · done %d (%.0f%%)" % (total, done, 100.0 * done / total if total else 0))
    for name in STATE_NAMES:
        if by_state.get(name):
            print("  %-11s %d" % (name, by_state[name]))
    print("\nby phase:")
    for phase in sorted(by_phase, key=int):
        row = by_phase[phase]
        print("  phase %-3s %d/%d done" % (phase, row.get("done", 0), sum(row.values())))
    return 0


def written_lines(task, lines):
    """A task's own lines, exactly as the tracker has them: the task line, and
    its annotation line where it has one. Never rebuilt from what was parsed:
    that lost the note block, so an amended task read as it stood before."""
    own = lines[task.line_no - 1:task.line_no + 1]
    return own if len(own) == 2 and ANNOTATION_LINE.match(own[1]) else own[:1]


def cmd_chunk(args):
    """Generate a chunk prompt: the tasks' own lines, and their Read: lists
    already resolved."""
    text, _, tasks = load(plan_dir(args))
    by_id = index(tasks)
    missing = [i for i in args.ids if i not in by_id]
    if missing:
        print("no such task(s): %s" % ", ".join(missing))
        return 1
    chosen = [by_id[i] for i in args.ids]
    if len(chosen) > 3:
        print("WARNING: %d ids. A chunk is one to three - more than that and the "
              "handoff stops being reviewable." % len(chosen))

    out = ["# Chunk — %s" % ", ".join(args.ids), ""]
    out.append("Implement tasks **%s** from `%s/10-PROGRESS-TRACKER.md`."
               % (", ".join(args.ids), plan_dir(args)))
    out += ["", "## The tasks, as written", ""]
    lines = text.split("\n")
    for t in chosen:
        out += written_lines(t, lines)
    out.append("")

    blockers = []
    for t in chosen:
        for d in t.deps:
            dep = by_id.get(d)
            if dep is not None and dep.state in OPEN_STATES and d not in args.ids:
                blockers.append("%s (needed by %s, currently %s)" % (d, t.id, dep.state))
    out.append("**Deps check.** " + ("All dependencies are closed."
               if not blockers else "**STOP** — still open: " + "; ".join(blockers)))

    out += ["", "## Read these, in this order", ""]
    reads, seen = [], set()
    for t in chosen:
        body = t.annotations.get("Read", "")
        for m in re.finditer(r"(\[[^\]]*\]\([^)]+\))(\s*\(([^)]*)\))?", body):
            entry = m.group(1)
            if entry not in seen:
                seen.add(entry)
                reads.append("%s — %s" % (entry, (m.group(3) or "").strip() or "?"))
    if reads:
        for i, r in enumerate(reads, 1):
            out.append("%d. %s" % (i, r))
    else:
        out.append("*(No `Read:` annotations on these tasks — the reading list could not be "
                   "resolved. That is a tracker defect, not an empty chunk.)*")

    gates = args.gates or []
    for t in chosen:
        for g in t.annotations.get("Gates", "").split():
            if g.startswith("+") and g[1:] not in gates:
                gates.append(g[1:])
    out += ["", "## Gates that apply", "",
            ("Defaults for this scope, plus: " + ", ".join("`%s`" % g for g in gates))
            if gates else "Defaults for this scope. No task here names an extra gate."]

    live = [t for t in chosen if t.annotations.get("Blast")]
    if live:
        out += ["", "## Live-system tasks", ""]
        for t in live:
            out.append("- **%s** — blast: %s · rollback: %s"
                       % (t.id, t.annotations.get("Blast"),
                          t.annotations.get("Rollback", "**UNDECLARED**")))

    out += ["", "## Definition of done", "",
            "Follow the definition-of-done block at the bottom of the tracker. "
            "Implement only what these tasks name; anything outside → **stop and ask.**", ""]
    print("\n".join(out))
    return 0 if not blockers else 1


def cmd_chart(args):
    docs = plan_dir(args)
    text, _, tasks = load(docs)
    if args.by_phase:
        print(chart_by_phase(tasks))
        return 0
    rows = series(tasks, text, separate_records(docs),
                  commit_dates(plan_root(docs)))
    if args.ascii:
        print(chart_ascii(rows))
        return 0
    print(generated_block("chart", chart_mermaid(rows), args.date))
    return 0


def cmd_unplanned(args):
    """Reads git at any rung and never writes. Where it cannot read, one
    sentence and a non-zero exit - never an empty list."""
    docs = plan_dir(args)
    tracker_text, _ = read_plan_set(docs)
    found = unplanned_commits(docs, tracker_text)
    if found["head"] is None:
        print("none — the repository has no commit yet, so no work has been done "
              "outside the plan")
        return 0
    print("start: %s" % found["why"])
    print("read through: %s, HEAD" % found["head"])
    print("")
    for c in found["listed"]:
        print("%s  %s  %s" % (c.short, c.when[:10], c.subject))
        for path in c.files:
            print("    " + path)
    if found["listed"]:
        print("")
    skipped = "not counted: %d citing a task, %d merge(s), %d inside %s/" % (
        found["citing"], found["merges"], found["inside"], found["plan"])
    if found["listed"]:
        print("%d unplanned commit(s) since %s · %s"
              % (len(found["listed"]), found["start"], skipped))
    else:
        print("none since %s · %s" % (found["start"], skipped))
    return 0


def _show_scopes(scopes):
    return ", ".join(show_scope(sc) for sc in scopes)


def _print_chunks(cut, where):
    print("startable chunks%s (%d):%s" % (where, len(cut), "" if cut else " nothing"))
    for n, ch in enumerate(cut, 1):
        print("  %d. %s" % (n, ", ".join(ch.members)))
        print("     cut:  %s" % ch.reason)
        print("     runs: %s" % ("together — writes %s" % _show_scopes(ch.scopes)
                                 if ch.together else "alone — %s" % ch.why))


def _print_together(cut):
    together = ["chunk %d" % n for n, ch in enumerate(cut, 1) if ch.together]
    print("\ntogether (%d): %s" % (len(together), ", ".join(together) or "nothing"))
    print("sequential takes the %d chunk(s) in the order listed; parallel N and wave "
          "take the together set, and run each alone chunk by itself." % len(cut))
    if not together and all(ch.why.startswith("no Writes:") for ch in cut):
        # The honest output, not an empty one - the same thing `chunk` does
        # when no Read: list resolves. Every chunk is listed, because even a
        # sequential run sends each one to a worker; what is missing is only
        # the permission to run two at once.
        print("No chunk declares Writes: on every member, so none may run beside "
              "another. That is a tracker state, not a bug.")


def _unlink(text):
    """A markdown link's words, for a line read in a terminal."""
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)


def _flow_file_context(texts, docs, path):
    """The links in Resolve first must be relative to the flow file."""
    try:
        rel = os.path.relpath(os.path.abspath(docs), os.path.dirname(os.path.abspath(path)))
    except ValueError:
        sys.stderr.write("tracker.py: keep the flow file on the same drive as the plan set.\n")
        return None
    return flow_context(texts, rel.replace(os.sep, "/"))


def cmd_wave_flow(args):
    """`wave --flow`: one flow's chunks, cut fresh over its open members. A
    refusal, or a blocker on a member it would dispatch, prints with its ⚠
    line and exits 1, so a conductor never parses text to learn it must stop.
    A gate the person runs, and a deferral expiring at the goal's event, are
    printed for the handoff and never stop it. Writes nothing."""
    if len(args.flow) > 2 or args.phase is not None:
        sys.stderr.write("tracker.py wave: --flow takes a flow file or goal and at most one "
                         "flow, and never --phase - each chooses what is cut.\n")
        return 2
    docs = plan_dir(args)
    _, _, tasks = load(docs)
    path = flow_path(args.flow[0], docs)
    if path is None:
        print("no flow file for '%s' - looked for that path, and for flows/FLOW-%s.md "
              "in %s" % (args.flow[0], args.flow[0], docs))
        return 1
    ctx = _flow_file_context(plan_texts(docs), docs, path)
    if ctx is None:
        return 2
    got = flow_wave(tasks, parse_flow_file(read(path)), ctx,
                    args.flow[1] if len(args.flow) > 1 else None)

    print("flow file: %s" % path)
    if got["refused"]:
        for line in got["stop"]:
            print(line)
        if got["refused"] in ("stale", "grouping"):
            print("\nNothing was cut, and nothing written: bring the flow file up to date with "
                  "/kf:plan --goal %s, then run again." % args.flow[0])
        elif got["refused"] == "earlier":
            print("\nNothing was cut: the flows run in row order, each finished before the "
                  "next - name no flow to run the first one with an open task.")
        return 1

    f = got["flow"]
    if f is None:
        print("every flow's members are done - nothing left to cut.")
    else:
        print("flow: %s (%s)" % (f["cell"], "named" if len(args.flow) > 1 else
                                 "the first flow in row order with an open task"))
        if not got["cut"]:
            print("Flow %s has no open task - nothing to cut." % f["short"])
        else:
            _print_chunks(got["cut"], " in Flow %s" % f["short"])
            _print_together(got["cut"])
    if got["blockers"]:
        print("\n%s stop before dispatching - a blocker on a task this wave would dispatch:"
              % ERROR_MARK)
        for blocker, blocks, where in got["blockers"]:
            print("%s %s — blocks %s — recorded in %s" % (ERROR_MARK, blocker, blocks,
                                                         _unlink(where)))
    if got["gates"]:
        print("\nfor the handoff, never a stop - gates the person runs; a task carrying one "
              "lands unverified until they run it:")
        for gate, carried, where in got["gates"]:
            print("  %s — for %s — recorded in %s" % (gate, carried, _unlink(where)))
    if got["handoff"]:
        print("\nfor the handoff, never a stop - open deferrals expiring at the goal's event:")
        for blocker, _, where in got["handoff"]:
            print("  %s — recorded in %s" % (blocker, _unlink(where)))
    return 1 if got["blockers"] else 0


def cmd_wave(args):
    if args.flow is not None:
        return cmd_wave_flow(args)
    _, _, tasks = load(plan_dir(args))
    phase = args.phase
    cut = wave(tasks, phase)
    where = " in phase %s" % phase if phase is not None else ""

    _print_chunks(cut, where)
    if not cut:
        print("\nNo open task%s can start: each waits on an open dependency, or "
              "none is open." % where)
        return 0
    _print_together(cut)
    return 0


def plan_texts(docs):
    """{file name: text} for the plan-set files a flow's block reads."""
    out = {}
    for name in (TRACKER_FILE, QUESTIONS_FILE, DEFERRALS_FILE, AMENDMENTS_FILE):
        path = os.path.join(docs, name)
        if os.path.isfile(path):
            out[name] = read(path)
    return out


def _print_table(rows, notes=()):
    """The authored table, as the pass shows it, then a line for each note."""
    print("## The flows, as chosen\n\n| Flow | Takes |\n|---|---|")
    for cell, row_ids, phases in rows:
        print("| %s | %s |" % (cell, takes_cell(row_ids, phases)))
    print("")
    for note in notes:
        print(note)
    if notes:
        print("")


def cmd_flow(args):
    """Print a goal's generated block - from its flow file, or, with
    --targets, from a proposed grouping printed first as the authored table to
    correct, or, with both, from the file brought to those targets: its rows
    kept and the tasks that joined placed, the table printed first with
    a line for each row struck, dropped or placed above a kept one. Writes
    nothing. A membership error prints with its ⚠ line and exits 1, as does an
    update no place holds, which prints the moves that would.

    `--event` gives a proposal the goal's event, read as a flow file's
    `Event` line is, so its *Resolve first* lists the open deferrals expiring
    at it. A file's own `Event` line is its event: an override would print a
    block that disagrees with the file `doctor` compares it against."""
    if args.goal is None and not args.targets:
        sys.stderr.write("tracker.py flow: name a flow file or a goal, --targets with task "
                         "ids, or both to bring a goal's file to new targets.\n")
        return 2
    if args.event is not None and (args.goal is not None or not args.targets):
        sys.stderr.write("tracker.py flow: --event goes with --targets alone, never with a "
                         "file - a flow file's Event line is its event.\n")
        return 2
    docs = plan_dir(args)
    _, _, tasks = load(docs)
    texts = plan_texts(docs)
    ids = None
    if args.targets:
        ids = [i for part in args.targets for i in re.split(r"[,\s]+", part) if i]
        by_id = index(tasks)
        missing = [i for i in ids if i not in by_id]
        cancelled = [i for i in ids if i in by_id and by_id[i].state == "cancelled"]
        if missing or cancelled:
            said = []
            if missing:
                said.append("no such task(s): %s" % ", ".join(missing))
            if cancelled:
                said.append("cancelled, so never a target: %s" % ", ".join(cancelled))
            print("; ".join(said))
            return 1
    if args.goal is None:
        ctx = flow_context(texts)
        rows = propose_flows(tasks, ids, ctx)
        goal = {"goal": None, "targets": ids, "event": event_key(args.event), "rows": rows,
                "proposed": True}
        _print_table(rows)
    else:
        path = flow_path(args.goal, docs)
        if path is None:
            print("no flow file for '%s' - looked for that path, and for flows/FLOW-%s.md "
                  "in %s" % (args.goal, args.goal, docs))
            return 1
        ctx = _flow_file_context(texts, docs, path)
        if ctx is None:
            return 2
        goal = parse_flow_file(read(path))
        if ids is not None:
            got = update_flows(tasks, goal, ids, ctx)
            if got["stop"]:
                print("\n".join(got["stop"]))
                return 1
            goal = dict(goal, targets=ids, rows=got["rows"])
            _print_table(got["rows"], got["notes"])
    plan = lay_out(tasks, goal, ctx)
    print(flows_block(plan, tasks, args.date))
    return 1 if plan["errors"] else 0


def cmd_theme(args):
    """Preview by default; --write is the opt-in, as the one command that writes."""
    if args.set not in THEMES:
        print("unknown theme %r - known: %s" % (args.set, ", ".join(sorted(THEMES))))
        return 2
    docs = plan_dir(args)
    tracker_path = os.path.join(docs, TRACKER_FILE)
    readme_path = os.path.join(docs, README_FILE)
    tracker_text, readme_text = read_plan_set(docs)
    readme, tracker, rep = retheme(tracker_text, readme_text, args.set)

    print("theme: %s → %s" % (rep["from"], rep["to"]))
    for name in STATE_NAMES:
        count = rep["converted"].get(name, 0)
        mark = " (override kept)" if name in rep["kept"] else ""
        print("  %-11s → %-6s %4d task line(s)%s"
              % (name, rep["states"][name], count, mark))
    if rep["kept"]:
        print("\n%d declared override(s) survive the switch: %s"
              % (len(rep["kept"]), ", ".join(sorted(rep["kept"]))))
    for tid, glyph in rep["unknown"]:
        print("  LEFT ALONE  %-6s glyph %r is in no known set - lint will say so"
              % (tid, glyph))
    print("\nfiles: 00-README %s · 10-PROGRESS-TRACKER %s"
          % ("rewritten" if rep["readme_changed"] else "unchanged",
             "rewritten" if rep["tracker_changed"] else "unchanged"))

    if not args.write:
        print("\nPreview only - nothing written. Re-run with --write to apply.")
        return 0
    # Both files or neither. A tracker converted against a declaration that
    # still says the old theme is the half-converted state `lint` exists to
    # catch, manufactured by the tool that was asked to prevent it.
    with io.open(readme_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(readme)
    with io.open(tracker_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(tracker)
    print("\nWritten. Run `lint` to confirm the two files agree.")
    return 0


def _same_dir(a, b):
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def cmd_pipeline(args):
    """Print the workflow from the gate table and the deploy targets; never
    write it. Where the repository is not this plugin's own, kraftFlow is
    fetched at the release installed, pinned to the commit its tag names."""
    docs = plan_dir(args)
    tracker_text, _ = read_plan_set(docs)
    root = plan_root(docs)
    deploy_path = os.path.join(docs, DEPLOYMENT_FILE)
    deploy_text = read(deploy_path) if os.path.isfile(deploy_path) else ""
    workflow = args.workflow or os.path.join(root, *WORKFLOW_FILE.split("/"))
    existing = read(workflow) if os.path.isfile(workflow) else ""
    why = pipeline_refusals(tracker_text, deploy_text, existing)
    source = None
    if not why and not _same_dir(os.path.dirname(_HERE), root):
        source, reason = kraftflow_release(os.path.dirname(_HERE))
        why = [reason] if reason else []
    if why:
        for reason in why:
            sys.stderr.write("tracker.py: pipeline: %s.\n" % reason)
        sys.stderr.write("tracker.py: pipeline: nothing printed.\n")
        return 1
    sys.stdout.write(pipeline_text(tracker_text, deploy_text, existing, source))
    return 0


def cmd_gate(args):
    """Run one gate whose command arrives on stdin, as the workflow's step
    holds it, and report a pass, a failure or nothing to check."""
    lines = [l.strip() for l in sys.stdin.read().split("\n") if l.strip()]
    if len(lines) != 1:
        sys.stderr.write("tracker.py: gate: expected the gate's command as one line on "
                         "stdin, and read %d.\n" % len(lines))
        return 2
    return run_gate(args.name, lines[0], args.advisory)


def cmd_gate_open(args):
    """Say, for each target line on stdin, whether this push opens its deploy
    gate. Deploys nothing."""
    branch = args.branch or os.environ.get("GITHUB_REF_NAME", "")
    if not branch:
        sys.stderr.write("tracker.py: gate-open: no branch - GITHUB_REF_NAME is not set and "
                         "--branch names none.\n")
        return 2
    open_gates(sys.stdin.read().split("\n"), branch, os.environ.get("GITHUB_SHA", ""))
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="tracker.py", description=__doc__.split("\n")[0])
    p.add_argument("--docs", default=None,
                   help="the plan directory (default: the one top-level directory "
                        "holding %s, found by search)" % TRACKER_FILE)
    sub = p.add_subparsers(dest="command")
    sub.add_parser("lint", help="check the tracker against the grammar")
    g = sub.add_parser("graph", help="layers, longest chains, startable, blocked")
    g.add_argument("--emit", action="store_true", help="print the generated critical-path block")
    g.add_argument("--date", default="", help="absolute date to stamp the block with")
    sub.add_parser("next", help="what can start, and what is awaiting verification")
    i = sub.add_parser("impact", help="what a task blocks, transitively")
    i.add_argument("id")
    n = sub.add_parser("id", help="the next free id in a phase")
    n.add_argument("phase")
    sub.add_parser("stats", help="counts by state and by phase")
    c = sub.add_parser("chunk", help="generate a chunk prompt with Read: resolved")
    c.add_argument("ids", nargs="+")
    c.add_argument("--gates", nargs="*", help="extra gate names to list")
    w = sub.add_parser("wave", help="every startable chunk, why it was cut, and whether it "
                                    "runs together or alone")
    w.add_argument("--phase", help="limit to one phase")
    w.add_argument("--flow", nargs="+", metavar=("FILE", "FLOW"),
                   help="cut one flow's open tasks: a flow file or a goal's name, then the "
                        "flow's letter - or none, for the first flow with an open task")
    f = sub.add_parser("flow", help="a goal's flows, printed as their generated block - "
                                    "never written")
    f.add_argument("goal", nargs="?",
                   help="a flow file, or a goal's name - flows/FLOW-<NAME>.md in the plan set")
    f.add_argument("--targets", nargs="+", metavar="ID",
                   help="propose a grouping for a goal not yet written, from its target ids; "
                        "with a flow file, bring that file's rows to these targets, the tasks "
                        "that joined placed before what waits on them")
    f.add_argument("--event", default=None, metavar="EVENT",
                   help="with --targets only: the goal's event, read as a flow file's Event "
                        "line is, so Resolve first lists the open deferrals expiring at it")
    f.add_argument("--date", default="", help="absolute date to stamp the block with")
    th = sub.add_parser("theme", help="convert every glyph to a declared theme, in one pass")
    th.add_argument("--set", required=True, metavar="THEME",
                    help="the theme to convert to: %s" % ", ".join(sorted(THEMES)))
    th.add_argument("--write", action="store_true",
                    help="apply it. Without this the command previews and writes nothing")
    ch = sub.add_parser("chart", help="burn-up over time: done, implemented, scope")
    ch.add_argument("--ascii", action="store_true", help="plain-text bars")
    ch.add_argument("--by-phase", action="store_true", help="progress per phase, not over time")
    ch.add_argument("--date", default="", help="absolute date to stamp the block with")
    sub.add_parser("unplanned", help="the commits since the start point that cite no task, "
                                     "with the files each touched - what a refresh reads")
    pl = sub.add_parser("pipeline", help="the CI workflow, printed from the gate table and the "
                                         "deploy targets - never written")
    pl.add_argument("--workflow", default=None, metavar="FILE",
                    help="the workflow printed before, whose setup block is printed back "
                         "(default: %s beside the plan set)" % WORKFLOW_FILE)
    ga = sub.add_parser("gate", help="run one gate, its command read from stdin, and report "
                                     "a pass, a failure or nothing to check - what the "
                                     "workflow's steps call")
    ga.add_argument("name", help="the gate's name, as the gate table gives it")
    ga.add_argument("--advisory", action="store_true",
                    help="the row is Required: no - a red is reported and does not fail")
    go = sub.add_parser("gate-open", help="say which deploy targets' gates this push opens, "
                                          "from `<target> <pattern> ...` lines on stdin - "
                                          "deploys nothing")
    go.add_argument("--branch", default=None,
                    help="the branch pushed (default: GITHUB_REF_NAME)")
    return p


COMMANDS = {"lint": cmd_lint, "graph": cmd_graph, "next": cmd_next,
            "impact": cmd_impact, "id": cmd_id, "stats": cmd_stats,
            "chunk": cmd_chunk, "chart": cmd_chart, "theme": cmd_theme,
            "wave": cmd_wave, "flow": cmd_flow, "unplanned": cmd_unplanned,
            "pipeline": cmd_pipeline, "gate": cmd_gate, "gate-open": cmd_gate_open}


def main(argv=None):
    _utf8_stdout()
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in COMMANDS:
        try:
            return COMMANDS[args.command](args)
        except (PlanSetUnreadable, HistoryUnreadable) as why:
            # Every command reads the plan set before it prints anything, and
            # `unplanned` reads git before it does, so this sentence is the
            # whole of the output, and it goes to stderr.
            sys.stderr.write("%s: %s.\n" % (parser.prog, why))
            return why.code
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
