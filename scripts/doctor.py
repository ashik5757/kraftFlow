#!/usr/bin/env python3
"""kraftFlow doctor - check a plan set against itself.

Where `tracker.py lint` checks one file against a grammar, this checks the set
against its own claims: anchors that resolve - and, in what ships, resolve
where GitHub renders them - registers whose ids exist, a
decision citing one that carries a retirement mark, deferrals whose exposure
is tagged in the source, references nothing points at,
retired vocabulary that crept back, a Read: dispatched into superseded history,
an area claiming `planned` with nothing that checked it, a reader-role that
breaks its own six-field format, a machine path in anything the repository
would publish, a goal's flow file whose generated block is stale or whose
flows cannot reach the goal, a project's CLAUDE.md whose opening sentence names
a plan directory other than the one read, a layout in `00` that is not the
newest one known, a CI workflow `tracker.py pipeline` printed whose gate
commands or push filter no longer match the plan's - and, where `--root` has a
history of its own, done tasks against the commits that cite them and each
environment's commit against the default branch. What those two establish
without being a defect is one `info` line above the summary, which stays the
last line.

Python 3 standard library only. Reads; never writes.

Usage:
    python scripts/doctor.py [--docs DIR] [--root DIR] [--strict]

Without --docs the plan set is found by search: the one top-level directory of
--root that holds 10-PROGRESS-TRACKER.md. Every top-level directory is checked,
and docs/ is named first.

Exit codes:
    0   clean
    1   an error, a warning under --strict, or a directory --docs names that is
        there without its tracker
    2   a command line this script cannot use
    65  more than one plan set found, each one named; name one with --docs
    66  no plan set found, or none at the directory --docs names, so there was
        nothing to check
"""

import argparse
import collections
import io
import os
import re
import subprocess
import sys

REGISTERS = ("D", "Q", "QS", "DEF", "A", "R")

CODE_FENCE = re.compile(r"```.*?```", re.S)
CODE_SPAN = re.compile(r"`[^`]*`")
EXPLICIT_ANCHOR = re.compile(r"\{#([A-Za-z0-9_.:-]+)\}")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*$", re.M)
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
# A TAG, not a mention. The convention in references/deferrals.md is
#     skip("DEF-<n>: <what is not covered>")
# and the colon is what makes it decidable: prose names an id, a tag names it
# and then says what it covers. Without the colon this check cannot tell a skip
# from a sentence, and reports both. (This comment deliberately avoids writing
# a real tag - a file explaining the convention should not be an instance of
# it, which is the same mistake the gate-record check's first draft made.)
DEF_TAG = re.compile(r"\bDEF-(\d+):")

TRACKER_FILE = "10-PROGRESS-TRACKER.md"

# The sysexits value for "an input file did not exist", written out because
# `os.EX_NOINPUT` exists only on Unix. Here it means *there is no plan set to
# read*, and it is not 1 on purpose: a pipeline has to tell a checkout with
# nothing to check from a check that failed.
EX_NOINPUT = 66

# The sysexits value for "the input data was incorrect", written out for the
# same reason. Here it means *more than one plan set was found*: a state of the
# repository rather than of the command line, so not argparse's 2, and a
# failure rather than nothing to check, so not 66.
EX_DATAERR = 65

# The one directory named first when the search finds more than one.
DEFAULT_PLAN_DIR = "docs"


def _utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:                                   # pragma: no cover
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


class Finding(object):
    __slots__ = ("severity", "check", "where", "message")

    def __init__(self, severity, check, where, message):
        self.severity, self.check = severity, check
        self.where, self.message = where, message

    def __str__(self):
        return "%-5s %-20s %-28s %s" % (self.severity, self.check,
                                        self.where or "-", self.message)


class PlanSetUnreadable(Exception):
    """Why the plan set cannot be read: one sentence, and the exit code."""

    def __init__(self, sentence, code):
        Exception.__init__(self, sentence)
        self.code = code


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def strip_code(text):
    """Links and ids inside code are examples, not references. The same
    exclusion the link and gate-record checks make, for the same reason."""
    return CODE_SPAN.sub("", CODE_FENCE.sub("", text))


def slug(heading):
    text = re.sub(r"\{#[^}]*\}", "", heading)
    text = re.sub(r"[`*_\[\]()]", "", text).strip().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def anchors_of(text):
    out = set(EXPLICIT_ANCHOR.findall(text))
    for h in HEADING.findall(text):
        out.add(slug(h))
    return out


# --------------------------------------------------------------------------
# Anchors as GitHub renders them.
#
# Inside a plan set an anchor is an explicit `{#id}` or the slug above: the
# set's own convention, read by the set's own tools. A file that ships is read
# on GitHub, which renders no `{#id}` attribute - it shows it as text - and
# slugs a heading its own way, so a link into one resolves only where a
# reader's click lands. `tracker.py` takes these rules from here rather than
# keeping a copy: two implementations of one rule agree only where their tests
# happen to reach.

# A backtick fence's info string carries no backtick, so ```x``` on one line is
# a code span, not a fence that swallows the rest of the file.
FENCE_OPEN = re.compile(r"^\s*(`{3,}(?=[^`]*$)|~{3,})")
FENCE_CLOSE = re.compile(r"^\s*(`{3,}|~{3,})\s*$")
ATX_HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*?))??(?:[ \t]+#+)?[ \t]*$")
INLINE_CODE = re.compile(r"(`+)(.+?)(?<!`)\1(?!`)")
LINK_SYNTAX = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
# Underscore emphasis opens where no word character precedes it and closes
# where none follows, so `snake_case` keeps its underscore and `_word_` does
# not. An asterisk is never a word character, so the filter below drops it.
UNDERSCORE_EMPHASIS = re.compile(r"(?<!\w)(_+)(?=\S)(.*?\S)\1(?!\w)")
NOT_IN_SLUG = re.compile(r"[^\w\- ]")


def _rendered(markdown):
    """The text a reader sees for heading markdown outside code: link syntax
    gone and its text kept, underscore emphasis markers gone."""
    text = LINK_SYNTAX.sub(r"\1", markdown)
    while True:
        dropped = UNDERSCORE_EMPHASIS.sub(r"\2", text)
        if dropped == text:
            return text
        text = dropped


def github_slug(heading):
    """The anchor GitHub renders for one heading, from its markdown text.

    Modelled on the rendered text: emphasis markers and link syntax dropped,
    inline code kept without its backticks; then lowercased, every character
    that is not a letter, digit, space, hyphen or underscore removed, and each
    space made a hyphen - never collapsed, which is why `00 — README` is
    `00--readme`. An explicit `{#id}` is text there, and slugged as text.
    """
    parts, pos = [], 0
    for m in INLINE_CODE.finditer(heading):
        parts.append(_rendered(heading[pos:m.start()]))
        code = m.group(2)
        if code.startswith(" ") and code.endswith(" ") and code.strip():
            code = code[1:-1]
        parts.append(code)
        pos = m.end()
    parts.append(_rendered(heading[pos:]))
    return NOT_IN_SLUG.sub("", "".join(parts).lower()).replace(" ", "-")


def github_anchors(text):
    """Every anchor GitHub renders in one markdown file.

    A slug met again in the file takes `-1`, `-2`, ... in document order, as
    GitHub numbers it; a heading inside a code fence is not a heading."""
    seen, fence = {}, None
    for line in text.split("\n"):
        if fence:
            close = FENCE_CLOSE.match(line)
            if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= len(fence):
                fence = None
            continue
        opened = FENCE_OPEN.match(line)
        if opened:
            fence = opened.group(1)
            continue
        heading = ATX_HEADING.match(line)
        if not heading:
            continue
        base = github_slug(heading.group(1) or "")
        anchor = base
        while anchor in seen:
            seen[base] += 1
            anchor = "%s-%d" % (base, seen[base])
        seen[anchor] = 0
    return set(seen)


def leaves_plan_set(target):
    """True where a link target, as a path relative to the plan directory, is
    outside it - into what ships, which is read where GitHub renders it."""
    return (os.path.isabs(target) or target == os.pardir
            or target.startswith(os.pardir + os.sep))


def link_anchors(docs, target):
    """The anchors a link written inside the plan set may name in `target`,
    a path relative to the plan directory - or None where no markdown file is
    there to name them in.

    Inside the set, an explicit `{#id}` or the set's own slug. Leaving it,
    GitHub's slugs and nothing else."""
    full = os.path.join(docs, target)
    if not (target.endswith(".md") and os.path.isfile(full)):
        return None
    text = read(full)
    return github_anchors(text) if leaves_plan_set(target) else anchors_of(text)


def find_plan_set(root):
    """The plan directory, found by search when `--docs` names none.

    **A candidate is a top-level directory of `root`, and it is a plan set
    when it directly holds the tracker.** Every one is checked, always: a
    tracker in `docs/` does not end the search, because beside a live plan set
    is exactly where a stale copy would hide. `docs/` is looked at first, and
    that fixes only the order two are named in.

    One found is the plan set. **None is nothing to check** - a public clone of
    a repository that withholds its plan set, an adopter's repository before
    `bootstrap` - and a `docs/` with no tracker in it is a project's own docs,
    not a broken plan set. **Two or more is a question only the person can
    answer**, so every one is named and none is read.

    Written once, here: tracker.py calls it, so `lint` and `doctor` always
    read the same plan set.
    """
    try:
        names = sorted(os.listdir(root))
    except OSError:
        names = []
    found = [n for n in names if os.path.isfile(os.path.join(root, n, TRACKER_FILE))]
    found.sort(key=lambda n: n != DEFAULT_PLAN_DIR)          # stable: the rest stay sorted
    here = os.path.normpath(root) == os.curdir
    paths = [n if here else os.path.join(root, n) for n in found]
    place = "here" if here else "under '%s'" % root
    if not paths:
        raise PlanSetUnreadable(
            "no plan set found %s - no top-level directory holds %s - so there "
            "is nothing to check; run /kf:bootstrap to write one, or name its "
            "directory with --docs" % (place, TRACKER_FILE), EX_NOINPUT)
    if len(paths) > 1:
        named = ["'%s'" % p for p in paths]
        raise PlanSetUnreadable(
            "%d plan sets found %s, in %s and %s; name the one to read with "
            "--docs" % (len(paths), place, ", ".join(named[:-1]), named[-1]),
            EX_DATAERR)
    return paths[0]


# Beside the set, bootstrap copies a project's own documents into two
# directories - what is superseded into `_prior/`, what is still in force into
# `_reference/` - each with an INDEX.md the plan writes. A copy was written for
# its original's place, not the plan set's: its relative links resolve from
# there, and its ids belong to another register. So only each index is read as
# a plan file, and a copy is read only where a plan file links into it, for the
# anchors that link may name.
COPY_DIRS = ("_prior", "_reference")
COPY_INDEX = "INDEX.md"

# The lab's records sit beside the set too, and are not the plan's at all: one
# machine's labs, paths and ports, local to one clone and never cited. Nothing
# in them is read as a plan file - not even an index - so their links, their
# machine paths and anything shaped like an id report nothing; a plan file
# that cites them is the defect, below.
LAB_DIR = "_lab"


def copied(key):
    """True where a path relative to the plan directory, `/`-separated, lies
    inside one of the directories that hold a project's own copies."""
    return key.split("/", 1)[0] in COPY_DIRS


def collect(docs):
    """Return {relative path: text} for every markdown file in the plan set:
    the files at its top and those one level into each directory beside them,
    but the copies in `_prior/` and `_reference/`, whose INDEX.md alone is read,
    and nothing in `_lab/`, which is not the plan's.

    `docs` is the plan directory, found by search or named by `--docs`.
    **Named and absent, there is nothing to check**, and it exits EX_NOINPUT
    as finding none does. **Named and present without its tracker, the one
    file every plan set has, it is a broken plan set** rather than an absent
    one, and it fails - an empty one used to pass, as *0 file(s) checked,
    0 error(s)*. The search finds no directory without its tracker, so that
    reading holds only where `--docs` named one. An absent directory used to
    reach `os.listdir` and print a traceback where a sentence belonged.
    """
    if not os.path.exists(docs):
        raise PlanSetUnreadable(
            "no plan set at '%s', so there is nothing to check; run "
            "/kf:bootstrap to write one" % docs, EX_NOINPUT)
    if not os.path.isfile(os.path.join(docs, TRACKER_FILE)):
        raise PlanSetUnreadable(
            "'%s' is there and has no %s, so the plan set is broken rather "
            "than absent" % (docs, TRACKER_FILE), 1)
    out = {}
    for name in sorted(os.listdir(docs)):
        full = os.path.join(docs, name)
        if os.path.isdir(full):
            if name == LAB_DIR:
                continue
            for sub in sorted(os.listdir(full)):
                if sub.endswith(".md") and (name not in COPY_DIRS or sub == COPY_INDEX):
                    out[name + "/" + sub] = read(os.path.join(full, sub))
        elif name.endswith(".md"):
            out[name] = read(full)
    return out


# --------------------------------------------------------------------------
# checks

SHIPPED_ANCHOR = ("GitHub renders no such anchor there — a shipped file is read where "
                  "a heading's anchor is GitHub's slug and an explicit {#id} is text")


def check_anchors(files, docs):
    """Every link's file and fragment. A file the set does not read - one that
    ships, or a copy beside the set - is read for the anchors a link names."""
    out = []
    cache = dict((n, anchors_of(t)) for n, t in files.items())
    unread = {}
    for name, text in files.items():
        for href in LINK.findall(strip_code(text)):
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            path, _, frag = href.partition("#")
            if not path:
                if frag and frag not in cache[name]:
                    out.append(Finding("error", "anchor", name,
                                       "#%s does not exist in this file" % frag))
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(name), path))
            key = target.replace(os.sep, "/")
            if key not in files:
                if not os.path.exists(os.path.join(docs, target)):
                    out.append(Finding("error", "anchor", name,
                                       "%s does not exist" % href))
                elif frag and (leaves_plan_set(target) or copied(key)):
                    if key not in unread:
                        unread[key] = link_anchors(docs, target)
                    if unread[key] is not None and frag not in unread[key]:
                        why = ": " + SHIPPED_ANCHOR if leaves_plan_set(target) else ""
                        out.append(Finding("error", "anchor", name, "%s#%s does not "
                                           "exist%s" % (path, frag, why)))
                continue
            if frag and frag not in cache[key]:
                out.append(Finding("error", "anchor", name,
                                   "%s#%s does not exist" % (path, frag)))
    return out


def check_reference_links(root):
    """Every link inside `references/`, resolved as a reader's click on GitHub
    resolves it. The references ship and no plan set holds them, so no other
    check reads a link written there."""
    out = []
    refs = os.path.join(root, "references")
    if not os.path.isdir(refs):
        return out
    seen = {}

    def anchors(path):
        if path not in seen:
            seen[path] = github_anchors(read(path))
        return seen[path]

    for name in sorted(os.listdir(refs)):
        if not name.endswith(".md"):
            continue
        where, own = "references/" + name, os.path.join(refs, name)
        for href in LINK.findall(strip_code(read(own))):
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            path, _, frag = href.partition("#")
            target = os.path.normpath(os.path.join(refs, path)) if path else own
            if not os.path.exists(target):
                out.append(Finding("error", "anchor", where, "%s does not exist" % href))
            elif frag and target.endswith(".md") and os.path.isfile(target) \
                    and frag not in anchors(target):
                out.append(Finding("error", "anchor", where, "%s does not exist: %s"
                                   % (href, SHIPPED_ANCHOR)))
    return out


def check_temp_and_prior(files):
    """A plan file may never link into scratch, into the project's own past,
    or into the lab's records."""
    out = []
    for name, text in files.items():
        for href in LINK.findall(strip_code(text)):
            for forbidden, why in FORBIDDEN:
                if href.startswith(forbidden) or ("/" + forbidden) in href:
                    out.append(Finding("error", "forbidden-source", name,
                                       "links into %s — %s" % (forbidden, why)))
    return out


# A Read: value is a bare path as often as it is a markdown link, so the link
# scan above cannot see it. Both forms are checked, and they are reported as
# separate findings on purpose: "this document links to superseded history" and
# "this task is dispatched to read superseded history" are different defects,
# and only the second one sends an agent there.
ANNOTATION_LINE = re.compile(r"^[ \t]+- (\*\*\w+:\*\*.*)$", re.M)
ANNOTATION = re.compile(r"\*\*(\w+):\*\* ([^·]*)")

# One list for both checks: the link scan above and the Read: scan below refuse
# the same places, and two copies of a list are two places to forget an entry.
# A link into `_lab/` resolves on the machine that wrote it and nowhere else,
# so it passes every check there and breaks on every other clone.
FORBIDDEN = (("temp/", "scratch is never authoritative"),
             ("_prior/", "superseded; mined for content, never cited"),
             (LAB_DIR + "/", "the lab's records, local to one clone; never cited by the plan"))


def read_values(text):
    """Every Read: annotation value in a tracker, in file order."""
    out = []
    for line in ANNOTATION_LINE.findall(text):
        for key, value in ANNOTATION.findall(line):
            if key == "Read":
                out.append(value.strip())
    return out


def check_read_sources(files):
    """A Read: may never dispatch a chunk into scratch, into our own past, or
    into the lab's records."""
    out = []
    for name, text in files.items():
        for value in read_values(text):
            targets = LINK.findall(value) or [value]
            for href in targets:
                for forbidden, why in FORBIDDEN:
                    if href.startswith(forbidden) or ("/" + forbidden) in href:
                        out.append(Finding("error", "forbidden-read", name,
                                           "a Read: points into %s — %s"
                                           % (forbidden, why)))
    return out


# The register's own table, told apart from the state-meaning table beside it
# by its header. Rows whose Area is still an <angle-bracket> placeholder are
# skipped: an unfilled template is a different finding from a filled-in row
# that claims more than it checked, and this check owns only the second.
REGISTER_HEADER = re.compile(r"^\|\s*Area\s*\|.*\bVerified by\b", re.M)
TABLE_ROW = re.compile(r"^\|(.+)\|\s*$")
TASK_ID = re.compile(r"\b\d+\.\d+\b")


def authority_rows(text):
    """Return [(area, state, crossed, verified)] from the authority register."""
    m = REGISTER_HEADER.search(text)
    if not m:
        return []
    rows = []
    for line in text[m.end():].splitlines()[1:]:
        if not line.startswith("|"):
            break
        r = TABLE_ROW.match(line)
        if not r:
            break
        cells = [c.strip() for c in r.group(1).split("|")]
        if len(cells) < 4 or set(cells[0]) <= set("-: "):
            continue
        rows.append(tuple(cells[:4]))
    return rows


def check_authority_register(files):
    """An area may reach `planned` only when something checked it.

    The register overrides the source-of-truth ladder until every row has
    crossed, so a row that claims `planned` on nothing is not a tidiness
    problem: it hands authority over a live area to a document that was never
    checked against the system it is now allowed to contradict.
    """
    out = []
    for name, text in files.items():
        for area, state, _crossed, verified in authority_rows(text):
            if "planned" not in state or area.startswith("`<") or area.startswith("<"):
                continue
            # An em-dash and a hyphen are the same claim - nothing on record -
            # and a check that only knew one of them would pass the row that
            # was typed in a hurry, which is the row most likely to be empty.
            bare = verified.strip("`*— - ")
            if not bare:
                out.append(Finding("error", "authority-unverified", name,
                                   "%s is `planned` with nothing in Verified by — "
                                   "the docs now outrank the running system for this "
                                   "area on no evidence" % area))
            elif not TASK_ID.search(verified):
                out.append(Finding("warn", "authority-unverified", name,
                                   "%s is `planned` and Verified by names no task id — "
                                   "%r cannot be traced to the work that checked it"
                                   % (area, verified)))
            elif not TASK_ID.sub("", bare).strip("`*— -:·"):
                # The id alone names who, never what. The column is two
                # claims and the second is the one that cannot be faked by
                # writing more words elsewhere.
                out.append(Finding("warn", "authority-unverified", name,
                                   "%s is `planned` and Verified by names a task but not "
                                   "what it checked — a date with nothing beside it is the "
                                   "failure this column exists to catch" % area))
    return out


# A record's own heading defines its id: `### <id> —` or `#### <id> —` where a
# register keeps its records, and `## A-<n> —` as well, which is where a
# `12-AMENDMENTS` of its own keeps them - the level its template writes and
# tracker.py reads, one level above the folded layout's `### A-<n>`. Only an
# amendment takes `##`: no template puts another register's records there, so a
# decision or a question written a level too high stays undefined and is
# reported rather than quietly accepted.
RECORD_HEADING = re.compile(r"^(?:#{3,4}\s+\**([A-Z]+-\d+)|##\s+\**(A-\d+))\**\s*—", re.M)


def check_registers(files):
    """Every register id cited in prose must exist, and none may be defined twice."""
    out = []
    defined = {}
    for name, text in files.items():
        for m in re.finditer(r"\|\s*\*\*([A-Z]+-\d+)\*\*\s*\|", text):
            defined.setdefault(m.group(1), []).append(name)
        for m in RECORD_HEADING.finditer(text):
            defined.setdefault(m.group(1) or m.group(2), []).append(name)

    for rid, where in sorted(defined.items()):
        if len(where) > 1 and len(set(where)) > 1:
            out.append(Finding("error", "register-duplicate", rid,
                               "defined in %s" % ", ".join(sorted(set(where)))))

    pattern = re.compile(r"\b(%s)-(\d+)\b" % "|".join(REGISTERS))
    for name, text in files.items():
        for m in pattern.finditer(strip_code(text)):
            rid = "%s-%s" % (m.group(1), m.group(2))
            if m.group(1) == "R":
                continue                     # R-# lives in CLAUDE.md, outside the set
            if rid not in defined:
                out.append(Finding("error", "register-dangling", name,
                                   "%s is cited and never defined" % rid))
    return out


# --------------------------------------------------------------------------
# A decision that cites a retired one.
#
# A decision is a register row whose first cell is its bold id, plus its own
# `### D-<n> —` section when it has graduated to one - the two shapes the
# register check above reads as definitions, here held to a row's first cell,
# where a register puts the id. Code is blanked rather than stripped: an id or a
# mark inside code is an example, and the offsets have to survive so that the
# clause reported is the text as written.
DECISION_ROW = re.compile(r"^\|\s*\*\*(D-\d+)\*\*\s*\|(.*)$", re.M)
DECISION_HEADING = re.compile(r"^(#{3,4})\s+\**(D-\d+)\**\s*—", re.M)
DECISION_ID = re.compile(r"\bD-\d+\b")
# A RETIREMENT MARK, not a mention. It is two things together, made in the
# retired decision's own text: a struck clause, and the bold label that claims
# it - `**Retired <date> (A-<n>):**` for a whole decision, `**Clause retired by
# A-<n>:**` for one clause of it. A sentence elsewhere saying that some
# decision "retired" a thing marks nothing, because a mark is looked for only
# where it is made. A struck clause whose label says something else - a
# revision - is not a retirement either.
STRUCK = re.compile(r"~~(?=\S)([^~]+?)~~")
LABEL = re.compile(r"\*\*(?=[^\s*])([^*]+?):\*\*")
RETIRED = re.compile(r"\bretired\b", re.I)


def _blank_code(text):
    """Hide code, keep every offset - and every newline, so that a heading
    after a fence is still at the start of its line."""
    def blank(m):
        return re.sub(r"[^\n]", ".", m.group(0))
    return CODE_SPAN.sub(blank, CODE_FENCE.sub(blank, text))


def decision_texts(files):
    """Return {decision id: [(raw, blanked)]} - its row, and its own section
    when it has one. A section runs to the next heading at its level or above,
    so its rejected alternatives are part of it."""
    out = {}
    for _name, text in sorted(files.items()):
        blanked = _blank_code(text)
        for m in DECISION_ROW.finditer(blanked):
            out.setdefault(m.group(1), []).append(
                (text[m.start(2):m.end(2)], blanked[m.start(2):m.end(2)]))
        for m in DECISION_HEADING.finditer(blanked):
            nxt = re.compile(r"^#{1,%d}\s" % len(m.group(1)), re.M).search(
                blanked, m.end())
            end = nxt.start() if nxt else len(blanked)
            out.setdefault(m.group(2), []).append(
                (text[m.end():end], blanked[m.end():end]))
    return out


def retirement_marks(raw, blanked):
    """Return [(struck clause, label)] for each struck clause in one decision
    text that a retirement label claims.

    A struck clause is claimed by the first label after it, or, with none
    after it, by the last label before it - the order is not fixed by the
    notation, and a whole decision retired label-first is still retired.
    """
    labels = [(m.start(), m.end(), raw[m.start(1):m.end(1)], m.group(1))
              for m in LABEL.finditer(blanked)]
    out = []
    for s in STRUCK.finditer(blanked):
        after = [lab for lab in labels if lab[0] >= s.end()]
        before = [lab for lab in labels if lab[1] <= s.start()]
        claim = after[0] if after else (before[-1] if before else None)
        if claim and RETIRED.search(claim[3]):
            out.append((raw[s.start(1):s.end(1)], claim[2]))
    return out


LINK_TEXT = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def _trim(text, width):
    """One line, links reduced to their text, cut at `width`."""
    text = " ".join(LINK_TEXT.sub(r"\1", text).split())
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def check_stale_rationale(files):
    """A decision whose text cites a decision that carries a retirement mark.

    **A warning, never an error, and that is a claim about decidability.**
    Whether the citation is a reason the decision rests on or a historical
    mention of the retired half is a judgment no checker can make, and a check
    that failed the build on it would be switched off with the decidable half
    inside it. Only this half of staleness is mechanical: a question that
    resolved the other way, or a standing assumption that flipped, is for
    `challenge --sweep` to read.
    """
    texts = decision_texts(files)
    marks = {}
    for rid, pieces in texts.items():
        found = []
        for raw, blanked in pieces:
            found += retirement_marks(raw, blanked)
        if found:
            marks[rid] = found

    def number(rid):
        return int(rid.split("-")[1])

    out = []
    for rid in sorted(texts, key=number):
        cited = set()
        for _raw, blanked in texts[rid]:
            cited.update(DECISION_ID.findall(blanked))
        for other in sorted(cited - {rid}, key=number):
            if other not in marks:
                continue
            # A whole decision is usually struck in both cells under one
            # label, so clauses sharing a label are named once with it.
            grouped = []
            for clause, label in marks[other]:
                label = _trim(label, 40)
                if grouped and grouped[-1][1] == label:
                    grouped[-1][0].append(clause)
                else:
                    grouped.append(([clause], label))
            what = "; ".join(
                "%s (%s)" % (" / ".join('"%s"' % _trim(c, 60) for c in clauses), label)
                for clauses, label in grouped)
            out.append(Finding(
                "warn", "stale-rationale", rid,
                "cites %s, which carries a retirement mark: %s — a reason "
                "resting on a retired clause is stale and a mention of one is "
                "not, and only a reader can tell which; put it to "
                "/kf:challenge --sweep" % (other, what)))
    return out


MUST_BE_TAGGED = ("silent-wrong", "data-shape", "security")


def parse_deferrals(text):
    """Return {id: {'class':…, 'open': bool, …}} from a 13-DEFERRALS file.
    `expires` is the rest of the entry's `Expires.` line, and `status` the
    first word of its `Status.` - `accepted` is an open entry nobody owes."""
    open_part = text.split("## Closed")[0]
    entries = {}
    for part in (("open", open_part), ("closed", text[len(open_part):])):
        state, body = part
        chunks = re.split(r"^### (DEF-\d+)", body, flags=re.M)
        for i in range(1, len(chunks), 2):
            body_i = chunks[i + 1]
            cls = re.search(r"\*\*Class\.\*\*\s*`([a-z-]+)`", body_i)
            car = re.search(r"\*\*Carrier\.\*\*\s*task\s*\*\*(\d+\.\d+)\*\*", body_i)
            exp = re.search(r"\*\*Expires\.\*\*[ \t]*(.*)", body_i)
            status = re.search(r"\*\*Status\.\*\*[\s*]*([A-Za-z]+)", body_i)
            entries[chunks[i]] = {"class": cls.group(1) if cls else None,
                                  "carrier": car.group(1) if car else None,
                                  "open": state == "open",
                                  "expires": exp.group(1).strip() if exp else None,
                                  "status": status.group(1).lower() if status else None}
    return entries


def source_files(root):
    out = []
    # `examples/` holds OTHER projects - a worked example is an illustration,
    # never a rule - and their deferral ids restart at 1 like everyone else's.
    # Reading them as this project's source is not untidy, it is wrong in the
    # direction that matters: a foreign tag would SATISFY this register's
    # untagged check for an entry it has never heard of, and another would be
    # reported stale against a closed entry of ours. One silences a real
    # finding, which is the worse half.
    #
    # Written without a real tag in it, because the first draft of this comment
    # spelled one out and doctor promptly reported itself - the same mistake
    # DEF_TAG's own comment warns about, made four lines after reading it.
    skip = {"node_modules", "docs", "examples"}
    for base, dirs, names in os.walk(root):
        # Leading "." is tooling; leading "_" is the methodology's own
        # convention for "not ours" - `_prior/`, `_<OtherTeam>/`. Neither is
        # this project's source, so neither carries this project's tags.
        dirs[:] = [d for d in dirs
                   if d not in skip and not d.startswith((".", "_"))]
        for n in names:
            if n.endswith((".py", ".js", ".ts", ".tsx", ".go", ".rs", ".cs", ".java", ".rb")):
                out.append(os.path.join(base, n))
    return out


def check_deferral_tags(files, root):
    """Both directions (references/deferrals.md §7). Entry → code, and code → entry."""
    out = []
    reg = None
    for name, text in files.items():
        if name.endswith("13-DEFERRALS.md"):
            reg = parse_deferrals(text)
    if reg is None:
        return [Finding("warn", "deferral-tags", None, "no 13-DEFERRALS.md in the set")]

    tagged = {}
    for path in source_files(root):
        try:
            body = read(path)
        except (OSError, UnicodeDecodeError):                # pragma: no cover
            continue
        for m in DEF_TAG.finditer(body):
            tagged.setdefault("DEF-" + m.group(1), []).append(
                os.path.relpath(path, root).replace(os.sep, "/"))

    for rid, info in sorted(reg.items()):
        if not (info["open"] and info["class"] in MUST_BE_TAGGED and rid not in tagged):
            continue
        if info["carrier"]:
            out.append(Finding("warn", "deferral-untagged", rid,
                               "class %s with no tagged artifact — scheduled at task %s, "
                               "and unmonitored until it lands"
                               % (info["class"], info["carrier"])))
        else:
            out.append(Finding("error", "deferral-untagged", rid,
                               "class %s, no tagged artifact and no carrier — "
                               "the class rule demands a detection mechanism and "
                               "nothing is going to build one" % info["class"]))
    # Code -> entry is a WARNING, not an error: nothing mechanical separates a
    # tag from a mention. A docstring naming a deferral to explain what a test
    # covers is not a skip that outlived its deferral, and a check that cannot
    # tell them apart must not fail the build on the difference. `--strict`
    # is where this bites, which is what `--strict` is for.
    for rid, where in sorted(tagged.items()):
        here = ", ".join(sorted(set(where)))
        if rid not in reg:
            out.append(Finding("warn", "deferral-orphan-tag", rid,
                               "named in %s and no such entry exists — an id written "
                               "from memory may belong to something else" % here))
        elif not reg[rid]["open"]:
            out.append(Finding("warn", "deferral-stale-tag", rid,
                               "entry is closed; %s still names it — a skip that "
                               "outlives its deferral is reported every run forever" % here))
    return out


def check_orphans(root):
    """A reference nothing points at is a reference nobody loads.

    **The citing files are what the repository would publish**, the set the
    path check reads. A reference cited only from a withheld directory is cited
    on this machine and orphaned on every public clone, so a walk of the disk
    would pass the one case this check exists for. Where git cannot say what
    ships, the disk stands in and the finding says so, as the path check's does.
    """
    out = []
    refs = os.path.join(root, "references")
    if not os.path.isdir(refs):
        return out
    paths, degraded = publishable_files(root)
    citers = [rel for rel in paths if rel.endswith((".md", ".py", ".json"))]
    if degraded:
        out.append(Finding("warn", "orphan-reference", None,
                           "%s — %d file(s) read from the filesystem instead, so a "
                           "citation from a file that never ships counts here and "
                           "orphans the reference on a public clone"
                           % (degraded, len(paths))))
    texts = {}
    for rel in citers:
        try:
            texts[rel] = read(os.path.join(root, *rel.split("/")))
        except (OSError, UnicodeDecodeError):
            continue                 # unreadable is uncited, never cited
    for name in sorted(os.listdir(refs)):
        if not name.endswith(".md"):
            continue
        needle = "references/" + name
        if not any(needle in text for rel, text in texts.items() if rel != needle):
            out.append(Finding("warn", "orphan-reference", needle,
                               "nothing the repository would publish points at this file"))
    return out


def vocabulary_lock(files):
    """Return (file name, [(term, cells)]) for the vocabulary lock, or None
    when no file carries one. Read by the vocabulary check and by the role
    check, which holds a role's `Vocabulary` line to the same table."""
    lock = None
    for name, text in files.items():
        if "{#vocabulary-lock}" in text:
            lock = (name, text)
    if lock is None:
        return None
    name, text = lock
    section = text.split("{#vocabulary-lock}")[1]
    nxt = re.search(r"^#{1,4}\s", section, re.M)
    if nxt:
        section = section[:nxt.start()]      # the lock is one section, not the rest of the file
    rows = []
    for line in section.splitlines():
        m = re.match(r"^\|\s*\*\*([^*]+)\*\*\s*\|(.*)$", line)
        if m:
            rows.append((m.group(1), [c.strip() for c in m.group(2).split("|")]))
    return name, rows


def check_retired_vocabulary(files):
    """A locked word that crept back to its retired meaning.

    Only the explicit form is checked: the lock's third column says what the
    word is NOT, and a doc asserting the opposite is the finding. Anything
    cleverer would guess at meaning from context and be wrong often enough to
    be switched off.
    """
    out = []
    lock = vocabulary_lock(files)
    if lock is None:
        return [Finding("warn", "vocabulary", None, "no vocabulary lock found")]
    name, rows = lock
    if not rows:
        out.append(Finding("error", "vocabulary", name, "lock section has no terms"))
    elif not 5 <= len(rows) <= 12:
        out.append(Finding("error", "vocabulary", name,
                           "%d locked nouns — the lock holds 5 to 9, and the interview "
                           "refuses past 12" % len(rows)))
    for term, cells in rows:
        # The third column is checked on its own row, never on the 400
        # characters that follow: the next row's clause would satisfy it, and
        # a check satisfied by its neighbour is a check that passes a table
        # with one empty cell in the middle.
        clause = cells[1] if len(cells) > 1 else ""
        if "not" not in clause.lower():
            out.append(Finding("warn", "vocabulary", name,
                               "%r has no 'what it is not' clause — the third column "
                               "is the one that earns its keep" % term))
    return out


# --------------------------------------------------------------------------
# Reader-roles: a role definition held to its own format.
#
# A role is a `### Role:` heading in `00` - or in `14-ROLES.md`, once the table
# has graduated there - with six bold-labelled fields under it. The eight rules
# are references/interrogate.md §2's, and the severity split is the one every
# check here makes. Five are errors, because each is certain without reading for
# meaning: a label missing or standing blank, a file both read and never needed,
# a file the set's own table does not list, a cited term the lock does not hold.
# Three are warnings, because each may be legitimate: a substitution citing no
# locked term may be a word the lock never locked, two owners of one module may
# be real co-ownership, and the graduation bound is *about* four.
#
# A plan set that defines no role gets no finding here: the rules hold a
# definition to its format, and there is no definition to hold.

ROLE_FIELDS = ("Owns", "Consumes", "Reads, in order", "Never needs",
               "Vocabulary", "Cares about")
# What goes wrong when each field is blank - the reason a blank is an error,
# carried into the message so the finding says what it costs.
ROLE_FIELD_FAILURE = {
    "Owns": "the answer has no centre and falls back to the system's own structure",
    "Consumes": "the boundary is invisible, so a consumer is handed an implementation",
    "Reads, in order": "a reading list with no order is a pile",
    "Never needs": "nothing is ever dropped, so the answer grows back to the whole system",
    "Vocabulary": "every substitution is undeclared, and an undeclared rename reads "
                  "as a disagreement",
    "Cares about": "emphasis follows the author's order, never the reader's",
}
ROLE_HEADING = re.compile(r"^(#{2,4})\s+Role:\s*(.+?)\s*$", re.M)
FIELD_LABEL = re.compile(r"\*\*([^*\n]+?)[.:]\*\*")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
# `00`'s role table graduates into `14` past about four reader-roles
# (references/doc-set.md §3), so the fifth role in `00` is the warning.
ROLE_BOUND = 4
# A plan file named in a field: a link, a number in code (`05`, `05 §4`), a
# spelled file name, or a number before a section sign (04 §3). A bare number
# in prose is not one - "within 10 minutes" is not a file.
FILE_MENTION = re.compile(
    r"\[(?P<text>[^\]]*)\]\((?P<href>[^)\s]+)\)"
    r"|`(?P<code>\d{2})(?P<codesec>\s*§[^`]*)?`"
    r"|(?<![\w./#-])(?P<fname>(?P<fnum>\d{2})-[A-Za-z0-9-]+\.md)(?P<ffrag>#[\w.:-]+)?"
    r"|(?<![\w.§])(?P<snum>\d{2})\s*§")
PLAN_FILE = re.compile(r"^(\d{2})-[^/]*\.md$")
# What makes a mention name part of a file rather than the whole of it:
# `06`'s scheduled jobs, `15` beyond the run path, `05 §4`.
PART_OF = re.compile(r"(?:'s|’s|\s*§|\s+(?:beyond|except|outside|other than|apart from)\b)",
                     re.I)
FILE_ROW = re.compile(r"^\|\s*(\d{2})\s*\|([^|\n]*)\|", re.M)
# A citation of a locked term is *the lock's <term>* - the template's own
# wording - or *the locked term <term>*. A term in bold, italics or code is a
# claim that it is locked; a bare word counts only when the lock holds it.
LOCK_CITATION = re.compile(
    r"\block(?:'s|’s|ed\s+(?:term|noun|word))\s+"
    r"(?:\*\*(?P<b>[^*\n]+)\*\*|\*(?P<i>[^*\n]+)\*|_(?P<u>[^_\n]+)_|`(?P<c>[^`\n]+)`"
    r"|(?P<bare>[\w-]+(?:\s+[\w-]+){0,3}))", re.I)
NO_SUBSTITUTION = re.compile(r"^(?:nothing|none|not yet established)\b", re.I)
BARE_NOTHING = re.compile(r"^(?:nothing|none)[\s.]*$", re.I)


def _hide(text, pattern):
    """Blank what `pattern` matches and keep every newline, so that a heading
    after the hidden text is still at the start of its line."""
    return pattern.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def roles_in(name, text):
    """Return [{'file', 'role', 'where', 'fields'}] for every `Role:` heading in
    one file. `fields` maps each label to its text, or is missing the label.

    A field runs from its bold label at the start of a line to the next label,
    a blank line, or the end of the block; a block ends at the next heading at
    its level or above, or at a horizontal rule. Comments and code fences are
    hidden first: a role inside either is an example of the format, not a
    definition.
    """
    text = _hide(_hide(text, HTML_COMMENT), CODE_FENCE)
    out = []
    for m in ROLE_HEADING.finditer(text):
        end = re.compile(r"^(?:#{1,%d}\s|-{3,}\s*$)" % len(m.group(1)), re.M)
        nxt = end.search(text, m.end())
        body = text[m.end():nxt.start() if nxt else len(text)]
        # Looser than EXPLICIT_ANCHOR on purpose: a heading still carrying the
        # template's `{#role-<role>}` is a role, and is named as one.
        anchor = re.search(r"\{#([^}\s]+)\}", m.group(2))
        role = re.sub(r"\{#[^}]*\}", "", m.group(2)).strip().strip("`").strip()
        fields, current = {}, None
        for line in body.splitlines():
            label = FIELD_LABEL.match(line)
            if label:
                current = label.group(1).strip()
                if current in fields:
                    current = None               # the first definition stands
                else:
                    fields[current] = [line[label.end():]]
            elif not line.strip():
                current = None
            elif current is not None:
                fields[current].append(line)
        out.append({"file": name, "role": role,
                    "where": "%s#%s" % (name, anchor.group(1)) if anchor
                             else "%s %s" % (name, role),
                    "fields": dict((k, " ".join(s.strip() for s in v).strip())
                                   for k, v in fields.items())})
    return out


def file_table(text):
    """Return {number: file name or None} from `00`'s *How to read this plan*
    table, or None when `00` has no such table.

    **Every number keeps its row whether or not its file exists**, so a row is
    what a role is checked against, never the disk: a file waiting for its
    trigger is in the set, and a number with no row is not. The name is None
    where the row carries none a role could spell - the template's
    placeholder titles.
    """
    text = _hide(text, HTML_COMMENT)
    start = None
    for m in re.finditer(r"^(#{1,6})\s+(.*)$", text, re.M):
        if start is None:
            if "{#the-set}" in m.group(2) or "how to read this plan" in m.group(2).lower():
                start, level = m.end(), len(m.group(1))
        elif len(m.group(1)) <= level:
            text = text[:m.start()]
            break
    if start is None:
        return None
    table = {}
    for num, cell in FILE_ROW.findall(text[start:]):
        spelled = re.search(r"`([^`]+)`", cell)
        title = spelled.group(1).strip() if spelled else None
        if title and "<" not in title:
            table[num] = title if PLAN_FILE.match(title) else "%s-%s" % (num, title)
        else:
            table[num] = None
    return table or None


def files_named(value, home):
    """Return [(number, whole, section, spelled)] for each plan file one field
    names. `whole` is False where the mention names part of the file - a
    section, a possessive, *beyond* - and `section` is the anchor, where a
    link or a spelled name carries one. A link inside the file holding the
    role names that file, which is `home`."""
    out = []
    for m in FILE_MENTION.finditer(value):
        qualified = bool(PART_OF.match(value, m.end()))
        if m.group("href") is not None:
            href = m.group("href")
            if re.match(r"^[A-Za-z][\w+.-]*:", href):
                continue                         # a URL names no plan file
            path, _, frag = href.partition("#")
            if path:
                plan = PLAN_FILE.match(path.rsplit("/", 1)[-1])
                if not plan:
                    continue                     # a file outside the set
                num, spelled = plan.group(1), path.rsplit("/", 1)[-1]
            elif home:
                num, spelled = home, None
            else:
                continue
            whole = not (frag or "§" in m.group("text") or qualified)
            out.append((num, whole, frag or None, spelled))
        elif m.group("code"):
            out.append((m.group("code"), not (m.group("codesec") or qualified),
                        None, None))
        elif m.group("fname"):
            frag = (m.group("ffrag") or "#")[1:]
            out.append((m.group("fnum"), not (frag or qualified), frag or None,
                        m.group("fname")))
        else:
            out.append((m.group("snum"), False, None, None))
    return out


def _cited_terms(value, locked):
    """Return [(term, marked)] for each locked term a `Vocabulary` line cites.
    A marked term is returned as written; a bare one only where the words that
    follow *the lock's* begin with a term the lock holds."""
    out = []
    for m in LOCK_CITATION.finditer(value):
        marked = m.group("b") or m.group("i") or m.group("u") or m.group("c")
        if marked:
            out.append((marked.strip(), True))
            continue
        words = m.group("bare").split()
        for n in range(len(words), 0, -1):
            if _locked(" ".join(words[:n]), locked):
                out.append((" ".join(words[:n]), False))
                break
    return out


def _locked(term, locked):
    term = term.strip().strip(".,;:").lower()
    return term in locked or (term.endswith("s") and term[:-1] in locked)


def check_roles(files):
    """The eight rules a reader-role definition is held to.

    Five errors - all six labels present; none blank; no file both read and
    never needed; every named file in `00`'s table; a cited term one the lock
    holds - and three warnings: a substitution citing no locked term, two roles
    owning one module, and more roles in `00` than the bound past which the
    table graduates into `14`. A `Reads, in order` anchor that does not
    resolve is not here: ordinary anchor resolution owns it, and a second
    check would give the set two answers to one question.
    """
    readme = next((n for n in sorted(files) if n.startswith("00-")), None)
    roles_file = next((n for n in sorted(files) if n.startswith("14-")), None)
    roles = []
    for name in (readme, roles_file):
        if name:
            roles += roles_in(name, files[name])
    if not roles:
        return []

    out = []
    table = file_table(files[readme]) if readme else None
    lock = vocabulary_lock(files)
    locked = set(t.strip().lower() for t, _ in lock[1]) if lock else None
    owners = []

    for r in roles:
        fields, where = r["fields"], r["where"]
        home = re.match(r"(\d{2})-", r["file"]).group(1)
        # 1-2. Every label present, and none standing blank.
        for label in ROLE_FIELDS:
            value = fields.get(label)
            failure = ROLE_FIELD_FAILURE[label]
            if value is None:
                out.append(Finding("error", "role-fields", where,
                                   "no `%s` field — %s; all six are present in every "
                                   "role" % (label, failure)))
            elif not value:
                out.append(Finding("error", "role-fields", where,
                                   "`%s` stands with nothing after it — %s; a field "
                                   "with nothing to say writes `Nothing — <why>`"
                                   % (label, failure)))
            elif BARE_NOTHING.match(value):
                out.append(Finding("error", "role-fields", where,
                                   "`%s` says %r without saying why — a considered "
                                   "nothing names its reason, or it reads as a blank"
                                   % (label, value)))

        # 3. No file both read and never needed. A file read and a part of it
        # never needed - `06`, and `06`'s scheduled jobs - is the rest of the
        # file being read, not a file in common: only a whole file never
        # needed, or one section named in both, is certain.
        reads = files_named(fields.get("Reads, in order") or "", home)
        never = files_named(fields.get("Never needs") or "", home)
        read_files = set(n for n, _, _, _ in reads)
        read_sections = set((n, s) for n, _, s, _ in reads if s)
        both = []
        for num, whole, section, _ in never:
            if whole and num in read_files:
                both.append("`%s`" % num)
            elif section and (num, section) in read_sections:
                both.append("`%s#%s`" % (num, section))
        for what in sorted(set(both)):
            out.append(Finding("error", "role-files", where,
                               "%s is in both `Reads, in order` and `Never needs` — a "
                               "file in both is a contradiction, not an emphasis: the "
                               "lens cannot lead with it and drop it" % what))

        # 4. Every file a role names has a row in `00`'s table.
        named = []
        for label in ROLE_FIELDS:
            named += files_named(fields.get(label) or "", home)
        if table is None:
            if named:
                out.append(Finding("warn", "role-files", where,
                                   "names plan files, and `00` has no *How to read "
                                   "this plan* table to check them against — reported "
                                   "rather than passed, because a check that did not "
                                   "run is not one that came back clean"))
        else:
            missing, stale = set(), set()
            for num, _whole, _section, spelled in named:
                if num not in table:
                    missing.add(num)
                elif spelled and table[num] and spelled.lower() != table[num].lower():
                    stale.add((spelled, table[num]))
            for num in sorted(missing):
                out.append(Finding("error", "role-files", where,
                                   "names `%s`, which has no row in `00`'s file table — "
                                   "every file in the set has a row, created or not, so "
                                   "a number without one is not in the set" % num))
            for spelled, listed in sorted(stale):
                out.append(Finding("error", "role-files", where,
                                   "names `%s`, and `00`'s file table lists that number "
                                   "as `%s` — the number is fixed and the title is not, "
                                   "so the name points at nothing" % (spelled, listed)))

        # 5-6. A cited term is locked; a substitution cites one.
        vocab = fields.get("Vocabulary") or ""
        if vocab and not NO_SUBSTITUTION.match(vocab):
            cited = _cited_terms(vocab, locked or set())
            if not cited:
                out.append(Finding("warn", "role-vocabulary", where,
                                   "`Vocabulary` declares a substitution and cites no "
                                   "locked term — a rename nobody can check, unless "
                                   "the word is one the lock never locked; cite it as "
                                   "*the lock's **<term>***"))
            elif locked is not None:
                for term, _marked in cited:
                    if not _locked(term, locked):
                        out.append(Finding("error", "role-vocabulary", where,
                                           "`Vocabulary` cites %r as locked, and the lock "
                                           "in %s holds no such term — a substitution "
                                           "for a word nobody locked is a rename with a "
                                           "citation that does not resolve"
                                           % (term, lock[0])))

        # 7. Two roles owning one module. A module is a name in code: prose
        # cannot be told apart from a module named in it.
        owns = set()
        for span in re.findall(r"`([^`\n]+)`", fields.get("Owns") or ""):
            key = span.strip().rstrip("/").lower()
            if key and "<" not in key and not re.match(r"^\d{2}$", key):
                owns.add(key)
        for other, theirs in owners:
            for module in sorted(owns & theirs):
                out.append(Finding("warn", "role-owns", where,
                                   "`Owns` names `%s`, as role `%s` does — real "
                                   "co-ownership or a slip, and `03`'s ownership matrix "
                                   "decides which, not the role table" % (module, other)))
        owners.append((r["role"], owns))

    # 8. More roles in `00` than the bound. Roles already in `14` have
    # graduated, so only `00`'s are counted.
    in_readme = [r for r in roles if r["file"] == readme]
    if len(in_readme) > ROLE_BOUND:
        out.append(Finding("warn", "role-count", readme,
                           "%d reader-roles in `00` — past about %d the table graduates "
                           "into `14-ROLES.md`, and the later it moves, the more "
                           "`Read:` lines point at the old place"
                           % (len(in_readme), ROLE_BOUND)))
    return out


# --------------------------------------------------------------------------
# No absolute path in anything this repository would publish.
#
# Every pattern below is assembled from parts rather than written out as a
# path. A check that spells out an instance of what it forbids reports its own
# source file - the mistake DEF_TAG's comment warns about nine lines into this
# module, and the one this project has now made twice.

_HOME_ROOTS = ("home", "Users", "mnt", "media", "cygdrive", "var/folders")
_LONE_ROOTS = ("root",)              # the superuser home, one segment shallower
_SEG = r"[A-Za-z0-9._~-]"

# Every alternative below consumes the whole path, not merely enough of it
# to be recognised. An escaped Windows path carries a doubled separator in
# its middle, which is also how a host-and-share path opens - so a pattern
# that stopped at recognition reported one leak twice, under two different
# names, and the second name was wrong.
_TAIL = r"[^\s\"'`<>|,;)\]}]*"

MACHINE_PATH = re.compile(
    # A drive letter, a colon, a separator. One separator or two, because a
    # path inside a source-code string literal is escaped, and the doubled
    # form is how a leak actually reaches a repository.
    r"(?P<drive>(?<![A-Za-z0-9_])[A-Za-z]:[\\/]{1,2}[A-Za-z0-9_.$~-]%s)"
    # A host and a share - the same leak carrying an internal hostname.
    r"|(?P<unc>\\{2,4}[A-Za-z0-9._-]{2,}\\{1,2}[A-Za-z0-9._$-]%s)"
    # A user-directory root, a name under it, and something inside that. The
    # third segment is the entire difference between a home directory and a
    # site-root-relative link, and a route reported as a leak is how a check
    # stops being read.
    r"|(?P<home>/(?:%s)/%s+/%s%s|/(?:%s)/%s%s)"
    % (_TAIL, _TAIL, "|".join(_HOME_ROOTS), _SEG, _SEG, _TAIL,
       "|".join(_LONE_ROOTS), _SEG, _TAIL))

SHAPE = {"drive": "a drive-letter path", "unc": "a host-and-share path",
         "home": "a user-home path"}

# What is deliberately NOT matched, because each would cost more than it
# catches. A bare leading slash: a markdown link, an API route, a regex and an
# anchor are all far commoner than a path, and **a check that cries wolf is one
# people stop reading**. And the system roots - usr, opt, etc, tmp, and var
# outside the macOS temp tree - because a system path is identical on every
# machine and names nobody, and matching one would report the env shebang at
# the head of both scripts in this repository on every single run. Measured
# rather than assumed: broadened to any leading slash, this check reports
# 590 findings here and every one of them is a false alarm. The rule being
# enforced is the one `references/operations.md` states - a MACHINE path,
# which tells a reader the author's username and directory layout.
URL = re.compile(r"\bhttps?://[^\s)\]<>\"'`]*")


def _blank_urls(text):
    """Hide http(s) URLs, keep every offset.

    A URL path is not a filesystem path, and the two commonest user-home roots
    are also commonplace route segments - so a URL has to be out of the way
    before matching, and a reported line number still has to point at the line
    it names. Blanking rather than deleting is the split tracker.py's gate-record
    reader makes for code spans: hide the text, keep the geometry.

    `file:` URIs are deliberately left alone. That is a filesystem path with a
    scheme in front of it.
    """
    return URL.sub(lambda m: "#" * (m.end() - m.start()), text)


def scan_text(text):
    """Return [(line, shape, excerpt)] for every machine path in `text`.

    Code fences and code spans are **not** excluded, and this is the one place
    this check parts company with the anchor and register checks beside it.
    *An example is not a reference* holds for a link; it does not hold here,
    because the no-absolute-path rule names a test fixture explicitly - a
    machine path quoted as an example is still the author's machine.
    """
    out = []
    blanked = _blank_urls(text)
    for m in MACHINE_PATH.finditer(blanked):
        start = m.start()
        out.append((blanked.count("\n", 0, start) + 1,
                    SHAPE[m.lastgroup], text[start:m.end()][:60]))
    return out


def _git_files(root):
    """Ask git which files this repository would publish, or None when it
    cannot say. `doctor` reads and never writes, and `ls-files` is a read --
    but a read of the one fact the filesystem does not hold."""
    cmd = ["git", "-C", root, "ls-files", "--cached", "--others",
           "--exclude-standard", "-z"]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=30)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    names = proc.stdout.decode("utf-8", "replace").split("\0")
    return sorted(set(n for n in names if n))


def _walk_files(root):
    """The degraded file set: everything on disk, minus the directories that
    are nobody's published source. Less precise than git by construction, which
    is why the caller says so out loud rather than reporting as if it knew."""
    out = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs
                   if d not in ("node_modules", ".git") and not d.startswith("_")]
        for n in names:
            rel = os.path.relpath(os.path.join(base, n), root)
            out.append(rel.replace(os.sep, "/"))
    return sorted(out)


def publishable_files(root):
    """Every file this repository would publish, and whether git said so.

    Returns `(paths, degraded)` — `degraded` is None when git answered, and
    otherwise the reason, which the caller reports rather than swallows.

    **`--others --exclude-standard` is the design decision, not thoroughness.**
    A check reading only the committed set would scan one file in this
    repository today and report clean for the whole of v1, which is a gate that
    did not run reporting green. And the moment this rule exists for is the
    first commit of a public repository: a file staged for that commit is not
    tracked yet, so a check that waits for git to agree finds the leak one
    commit too late.

    The ignore rules do the other half. A one-time sweep found every carrier to
    be a compiled artifact, and `.gitignore` keeps those out of this set — so
    this tool holds no ignore list of its own, which would be one more pair of
    rules free to disagree with each other.
    """
    names = _git_files(root)
    if names:
        return names, None
    why = "git listed no file here" if names is not None else "git could not be read"
    return _walk_files(root), why


def check_absolute_paths(root):
    """A machine path in anything this repository would publish.

    **Severity is a claim about decidability, as in every check here.** All three
    shapes are errors: once URLs are out of the way none of them has a second
    meaning — a drive letter and a separator, a host and a share, a user-home
    root with a directory inside it. What warns is only what this check could
    not read: a file that is not text, or a file set git would not hand over.
    **Those warnings are the check saying what it does not know**, which is the
    one thing a leak-finder may never do silently (invariant 9).
    """
    out = []
    paths, degraded = publishable_files(root)
    if degraded:
        out.append(Finding("warn", "absolute-path", None,
                           "%s — %d file(s) scanned from the filesystem instead. "
                           "An untracked file reported here is noise; a tracked "
                           "file missed here is the leak this check exists for"
                           % (degraded, len(paths))))
    for rel in paths:
        full = os.path.join(root, *rel.split("/"))
        if os.path.isdir(full):
            continue                 # a submodule gitlink is a path, not a file
        try:
            with open(full, "rb") as fh:
                raw = fh.read()
        except OSError:
            out.append(Finding("warn", "absolute-path", rel,
                               "could not be opened — reported rather than "
                               "passed, because a file nobody read is not a "
                               "file that came back clean"))
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            # Binaries are reported, never decoded and guessed at. The one-time
            # sweep found every carrier to be a compiled artifact, and the
            # publication surface's second question — is it generated? — keeps
            # those out of this set entirely. Scanning a container this check
            # does not understand would turn a miss inside a compressed stream
            # into a clean report on a file nobody actually read.
            out.append(Finding("warn", "absolute-path", rel,
                               "not text, and not scanned — the question it "
                               "raises is whether a binary belongs in a "
                               "published repository at all"))
            continue
        seen = {}
        for line, shape, excerpt in scan_text(text):
            if excerpt in seen:
                seen[excerpt][1] += 1
            else:
                seen[excerpt] = [line, 1, shape]
        # One finding per distinct path, not per occurrence: a generated file
        # carries the same build directory on every line, and two hundred
        # findings for one leak is how a report stops being read.
        #
        # The excerpt IS the leak. It belongs in a terminal, in front of the
        # person who can delete it — never copied into an as-built note, which
        # is a tracked file and would publish the thing just found.
        for excerpt in sorted(seen, key=lambda e: seen[e][0]):
            line, count, shape = seen[excerpt]
            more = "" if count == 1 else ", %d times in this file" % count
            out.append(Finding("error", "absolute-path", rel,
                               "line %d: %s `%s`%s — a machine path names the "
                               "author's username and directory layout, and it "
                               "is the one leak a code review never catches"
                               % (line, shape, excerpt, more)))
    return out


# --------------------------------------------------------------------------
# History: the commits that cite tasks, and what each environment runs.
#
# Both checks read git and never a network, and both run only where `--root` is
# the top level of its own repository. A plan set kept inside another project's
# repository - a worked example inside the method that ships it - would
# otherwise be held to commits that were never about it.
#
# What they establish without being a defect - where the cross-check starts,
# how far behind an environment is - goes on one informational line above the
# summary, counted as neither an error nor a warning. Printing nothing would
# leave "started at this commit" looking exactly like "found nothing".

GIT_TIMEOUT = 30
OWN, FOREIGN, UNREADABLE = "own", "foreign", "unreadable"

# A commit cites the tasks it implements in a git trailer - the message's last
# paragraph, `Tasks: 2.4, 2.5` - read by git's own trailer parsing. A bare id
# anywhere else in a message cannot be told from a version number, so nothing
# else counts as a citation.
TRAILER = "Tasks"
TRAILER_FIELD = "%(trailers:key=" + TRAILER + ",valueonly,unfold)"
CITATION_LOG = "--format=%H%x1f%cI%x1f" + TRAILER_FIELD + "%x1e"
ABSOLUTE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def cited_ids(trailer_values):
    """The task ids one commit cites, from the values of its `Tasks:`
    trailers as git prints them: split on commas and whitespace, so
    `2.4, 2.5` and two trailers of one id each read the same."""
    return [tok for tok in re.split(r"[,\s]+", trailer_values) if tok]


def _git_read(root, *args):
    """(exit code, output) of one git command that reads, run in `root` - or
    None where git cannot be run at all."""
    try:
        proc = subprocess.run(["git", "-C", root] + list(args),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=GIT_TIMEOUT)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def own_history(root):
    """OWN where `root` is the top level of its own git repository, FOREIGN
    where it is not - a directory inside another repository, or inside none -
    and UNREADABLE where git could not say.

    The top level is where `.git` is, so a directory without one has no
    history of its own, whatever git would answer from a parent's."""
    if not os.path.exists(os.path.join(root, ".git")):
        return FOREIGN
    got = _git_read(root, "rev-parse", "--show-cdup")
    if got is None or got[0] != 0:
        return UNREADABLE
    return FOREIGN if got[1].strip() else OWN


def _count(root, revision):
    """How many commits `revision` reaches, itself included, or None."""
    got = _git_read(root, "rev-list", "--count", revision)
    if got is None or got[0] != 0 or not got[1].strip().isdigit():
        return None
    return int(got[1].strip())


def citing_commits(root):
    """Every commit in HEAD's history whose message carries a `Tasks:`
    trailer, newest first, as (sha, committer timestamp, [cited ids]) - or
    None where git cannot say. A repository with no commit yet cites nothing.
    """
    got = _git_read(root, "rev-parse", "--verify", "-q", "HEAD")
    if got is None:
        return None
    if got[0] != 0:
        return []
    got = _git_read(root, "log", CITATION_LOG, "HEAD")
    if got is None or got[0] != 0:
        return None
    out = []
    for record in got[1].split("\x1e"):
        fields = record.strip("\r\n").split("\x1f")
        if len(fields) != 3:
            continue
        ids = cited_ids(fields[2])
        if ids:
            out.append((fields[0].strip(), fields[1].strip(), ids))
    return out


# The commits after a start point, each with the files it touched - what
# `tracker.py unplanned` lists. Read here, beside the cross-check, so a
# citation means one thing to both: the same trailer, split the same way.
Commit = collections.namedtuple("Commit", "sha short when subject ids files merge")
COMMIT_LOG = "--format=%x1e%H%x1f%h%x1f%P%x1f%cI%x1f%s%x1f" + TRAILER_FIELD + "%x1f"


def commit_named(root, revision):
    """(sha, short sha) of the commit `revision` names - () where it names
    none, or more than one, and None where git cannot be read."""
    got = _git_read(root, "rev-parse", "--verify", "-q", revision + "^{commit}")
    if got is None:
        return None
    if got[0] != 0 or not got[1].strip():
        return ()
    sha = got[1].strip()
    short = _git_read(root, "rev-parse", "--short", sha)
    if short is None or short[0] != 0:
        return None
    return sha, short[1].strip()


def first_added(root, path):
    """The oldest commit in HEAD's history that adds `path`, relative to
    `root` - a file moved there counts, as an add at its new path - as a full
    sha; "" where no commit does, and None where git cannot be read."""
    got = _git_read(root, "log", "--no-renames", "--diff-filter=A", "--format=%H",
                    "HEAD", "--", path)
    if got is None or got[0] != 0:
        return None
    shas = got[1].split()
    return shas[-1] if shas else ""


def commits_after(root, start):
    """Every commit HEAD reaches and `start` does not, oldest first, as
    Commit tuples - or None where git cannot be read.

    `files` is every path the commit touched, relative to `root`; a rename is
    read as a delete and an add, so a file moved out of a directory names
    both sides. **A merge is marked and lists no file**: what it brings is in
    its parents. `ids` is what its `Tasks:` trailer cites, read as
    `citing_commits` reads it."""
    got = _git_read(root, "-c", "core.quotepath=off", "-c", "log.showroot=true",
                    "log", "--reverse", "--no-show-signature", "--no-renames",
                    "--name-only", COMMIT_LOG, start + "..HEAD", "--")
    if got is None or got[0] != 0:
        return None
    out = []
    for record in got[1].split("\x1e")[1:]:
        fields = record.split("\x1f", 6)
        if len(fields) != 7:
            continue
        sha, short, parents, when, subject, trailers, rest = fields
        files = [line.rstrip("\r") for line in rest.split("\n") if line.strip()]
        out.append(Commit(sha.strip(), short.strip(), when.strip(), subject.strip(),
                          cited_ids(trailers), files, len(parents.split()) > 1))
    return out


def done_closures(files):
    """(known ids, {done task id: the newest absolute date of a changelog
    heading closing it}). Read with `tracker.py`'s own parser - the grammar
    lives there, and a second reading of it here would agree only where the
    tests happen to reach. Imported here rather than at the top because
    `tracker.py` imports this module for the anchor rules."""
    import tracker
    text = files.get(TRACKER_FILE, "")
    decl = tracker.parse_declaration(files.get("00-README.md", ""))
    tasks, _ = tracker.parse_tasks(text, decl)
    known = set(t.id for t in tasks)
    done = set(t.id for t in tasks if t.state == "done")
    closed = {}
    for date, _raw, ids in tracker.parse_changelog(text):
        date = date.strip()
        if not ABSOLUTE_DATE.match(date):
            continue                 # `lint` reports it; it dates nothing here
        for tid in tracker.expand(ids, known):
            if tid in done and date > closed.get(tid, ""):
                closed[tid] = date
    return known, closed


def check_citations(files, root):
    """Commits against the tracker, both ways, from the first commit that
    cites a task. Returns (findings, notes); `root` must be OWN.

    **Both directions warn, and neither is an error.** A commit is history:
    once pushed its message cannot be fixed, so an error there could never
    clear, and one mistyped id would hold `doctor` red for good.

    **The check starts at the boundary - the oldest commit carrying a trailer
    - read from git every run and stored nowhere.** A history from before the
    convention, one commit or a thousand that cite nothing, is reported once
    as that boundary and never as every task done before it: only a task
    whose closing heading is dated on or after the boundary's day is expected
    to be cited. A task no heading dates cannot be placed after it, and is
    not reported either.
    """
    commits = citing_commits(root)
    if commits is None:
        return [Finding("warn", "commit-unread", None,
                        "git could not be read, so the commit cross-check did "
                        "not run — reported rather than passed, because a "
                        "check that did not run is not one that came back clean")], []
    if not commits:
        total = _count(root, "HEAD") or 0
        return [], ["history: no commit cites a task id yet — %d commit(s) "
                    "read, and the cross-check starts at the first that does"
                    % total]
    sha, when, _ = commits[-1]
    reached = _count(root, sha)
    since = when[:10]
    before = ("%d commit(s) before it predate the convention and are not "
              "checked" % (reached - 1) if reached else
              "the commits before it could not be counted")
    notes = ["history: the cross-check starts at %s (%s), the first commit to "
             "cite a task id; %s" % (sha[:7], since, before)]
    known, closed = done_closures(files)
    cited = set()
    out = []
    for c_sha, _when, ids in commits:
        cited.update(ids)
        unknown = [tid for tid in ids if tid not in known]
        if unknown:
            out.append(Finding(
                "warn", "commit-unknown-id", c_sha[:7],
                "cites %s in its `%s:` trailer, and the tracker has no such "
                "task — a commit's message cannot be fixed once pushed, so this "
                "warns rather than fails" % (", ".join(unknown), TRAILER)))
    for tid in sorted(closed, key=lambda t: [int(n) for n in t.split(".")]):
        if closed[tid] >= since and tid not in cited:
            out.append(Finding(
                "warn", "commit-uncited", tid,
                "closed on %s, once the convention had begun on %s, and no "
                "commit cites it in a `%s:` trailer" % (closed[tid], since, TRAILER)))
    return out, notes


# What each environment runs, against the default branch. Two tables in `15`
# name an environment's commit: the section recording what each environment
# runs - written at adoption, and by a person whenever an environment changed
# outside the method - and the deploy record, one row per deploy made through
# it. A table is told by its columns, never by its heading or its number, and a
# row whose environment or commit is a placeholder or a dash is no row.
ENVIRONMENT_COLUMNS = ("Environment", "Observed", "Commit")
DEPLOY_COLUMNS = ("Target", "Date", "Commit")
# A deploy that failed left its target in a state nobody planned, so its row
# says when the environment changed and never what it runs. The template
# writes the outcome as "**failed at <step>** — <what is believed live>".
FAILED = re.compile(r"^failed\b", re.I)
NO_VALUE = ("", "—", "–", "-")
TABLE_RULE = re.compile(r"^:?-+:?$")


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _plain(cell):
    return re.sub(r"[`*]", "", cell).strip()


def _tables(text):
    """Every markdown table outside comments and code fences, as (header
    cells, [row cells])."""
    lines = _hide(_hide(text, HTML_COMMENT), CODE_FENCE).split("\n")
    out, i = [], 0
    while i < len(lines) - 1:
        if (lines[i].lstrip().startswith("|")
                and all(TABLE_RULE.match(c) for c in _cells(lines[i + 1]))):
            head, rows, i = _cells(lines[i]), [], i + 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            out.append((head, rows))
        else:
            i += 1
    return out


def _columns(head, wanted):
    """The index of each wanted column, a header matching by its first words
    - `Observed (date)` is `Observed` - or None where one is missing."""
    plain = [_plain(h) for h in head]
    found = []
    for name in wanted:
        hit = [k for k, h in enumerate(plain) if h == name or h.startswith(name + " ")]
        if not hit:
            return None
        found.append(hit[0])
    return found


def environment_rows(files):
    """(observed, deployed) from `15`, each a list of (environment, date,
    commit, failed) in table order: the rows of what each environment runs,
    and the deploy record's. `failed` marks a deploy whose outcome is a
    failure, which supplies no commit whatever its Commit cell holds. Neither
    table, or neither with a row, is nothing to check."""
    name = next((n for n in sorted(files) if re.match(r"^15-[^/]*\.md$", n)), None)
    observed, deployed = [], []
    for head, rows in (_tables(files[name]) if name else ()):
        for wanted, into in ((ENVIRONMENT_COLUMNS, observed), (DEPLOY_COLUMNS, deployed)):
            cols = _columns(head, wanted)
            if cols is None:
                continue
            outcome = _columns(head, ("Outcome",)) if into is deployed else None
            for row in rows:
                env, date, commit = [_plain(row[k]) if k < len(row) else "" for k in cols]
                failed = bool(outcome and outcome[0] < len(row)
                              and FAILED.match(_plain(row[outcome[0]])))
                if (env in NO_VALUE or "<" in env or "<" in commit
                        or (commit in NO_VALUE and not failed)):
                    continue
                into.append((env, date, commit, failed))
            break
    return observed, deployed


def default_branch(root):
    """(ref, name) of the default branch - what the remote's HEAD names, else
    a local `main`, else `master` - or None where none resolves. Read from git
    every run and stored nowhere, and never guessed."""
    got = _git_read(root, "symbolic-ref", "-q", "refs/remotes/origin/HEAD")
    candidates = []
    if got is not None and got[0] == 0 and got[1].strip():
        ref = got[1].strip()
        candidates.append((ref, ref[len("refs/remotes/"):]))
    candidates += [("refs/heads/main", "main"), ("refs/heads/master", "master")]
    for ref, name in candidates:
        got = _git_read(root, "rev-parse", "--verify", "-q", ref + "^{commit}")
        if got is not None and got[0] == 0:
            return ref, name
    return None


def check_drift(files, root):
    """Each environment's newest commit against the default branch. Returns
    (findings, notes); `root` must be OWN.

    An environment's commit is the newest row by date for it, from either
    table; on one date an observation outranks a deploy, as it is no older.
    **A warning is real drift**: the commit is not on the default branch at
    all - a hotfix, or a branch deployed and never merged - or the newest
    observation is older than the latest deploy, so the schema and config it
    recorded describe what ran before. **An environment merely behind is
    normal between deploys**, and how far behind it is goes on the
    informational line. Schema and config are recorded for the map; only
    commits are compared, offline.

    **A failed deploy supplies no commit.** Where it is an environment's
    newest row, what the environment runs is unknown until somebody records an
    observation, and that is the warning; an observation dated after it is
    compared as usual, and a failed deploy older than a good one changes
    nothing.
    """
    observed, deployed = environment_rows(files)
    if not observed and not deployed:
        return [], []
    out, dated = [], {}
    for source, rows in ((1, observed), (0, deployed)):
        for order, (env, date, commit, failed) in enumerate(rows):
            if not ABSOLUTE_DATE.match(date):
                out.append(Finding("warn", "drift-unread", env,
                                   "a row dated %r cannot be placed in time, so it is "
                                   "not compared — dates are YYYY-MM-DD" % date))
                continue
            dated.setdefault(env.lower(), (env, []))[1].append(
                (date, source, order, commit, failed))
    branch = default_branch(root)
    if branch is None:
        out.append(Finding("warn", "drift-unread", None,
                           "no default branch resolves — the remote names no HEAD and "
                           "there is no local main or master — so %d environment(s) "
                           "went uncompared rather than compared against a guess"
                           % len(dated)))
        return out, []
    ref, name = branch
    behind = []
    for key in sorted(dated):
        env, rows = dated[key]
        date, _source, _order, commit, failed = max(rows)
        if failed:
            out.append(Finding("warn", "drift-unknown", env,
                               "its newest row is a deploy that failed on %s, and a "
                               "failed deploy supplies no commit — what it runs is "
                               "unknown until somebody records an observation" % date))
            continue
        seen = [r[0] for r in rows if r[1] == 1]
        done = [r[0] for r in rows if r[1] == 0 and not r[4]]
        if seen and done and max(seen) < max(done):
            out.append(Finding("warn", "drift-stale", env,
                               "last observed on %s, before its deploy on %s — the "
                               "schema and config recorded for it describe what ran "
                               "before" % (max(seen), max(done))))
        # A cell is text somebody typed, so one that opens like an option never
        # reaches git as one.
        got = (None if commit.startswith("-") else
               _git_read(root, "rev-parse", "--verify", "-q", commit + "^{commit}"))
        if got is None or got[0] != 0:
            out.append(Finding("warn", "drift-unread", env,
                               "runs %s (%s), which this repository does not have, so "
                               "whether it is on %s cannot be read" % (commit, date, name)))
            continue
        sha = got[1].strip()
        got = _git_read(root, "merge-base", "--is-ancestor", sha, ref)
        if got is not None and got[0] == 1:
            out.append(Finding("warn", "drift-off-branch", env,
                               "runs %s (%s), which is not on %s at all — a hotfix or "
                               "an unmerged branch, and the next deploy from %s "
                               "takes it away" % (commit, date, name, name)))
            continue
        count = _count(root, "%s..%s" % (sha, ref)) if got and got[0] == 0 else None
        if count is None:
            out.append(Finding("warn", "drift-unread", env,
                               "runs %s (%s), and git could not say how it stands "
                               "against %s" % (commit, date, name)))
            continue
        behind.append("%s %d behind" % (env, count))
    notes = ["environments against %s: %s" % (name, ", ".join(behind))] if behind else []
    return out, notes


def check_history(files, root):
    """The checks that read git, under one rule about `root`. Returns
    (findings, notes) - the notes are the informational line's parts."""
    where = own_history(root)
    if where == FOREIGN:
        return [], ["history: %s has no history of its own — it is not the "
                    "top level of a git repository, so nothing in git is read "
                    "against this plan" % root]
    if where == UNREADABLE:
        return [Finding("warn", "commit-unread", None,
                        "git could not be read at %s, so neither its commits nor "
                        "its environments were checked — reported rather than "
                        "passed, because a check that did not run is not one "
                        "that came back clean" % root)], []
    found, notes = check_citations(files, root)
    drift, more = check_drift(files, root)
    return found + drift, notes + more


# --------------------------------------------------------------------------
# A goal's flow file, against the tracker it is a view of.
#
# The file's generated half is regenerated here with the one generator,
# tracker.py's, and compared by structure - what each flow holds and how it is
# laid out - never by the date or the done marks, so a box a run flips between
# waves is not a stale block and a task added, cancelled, regrouped or
# rewired is. tracker.py imports this module at its top, so the import runs
# inside the check, when both are already loaded: one generator, no second
# module, no subprocess whose output would have to be parsed back.

FLOW_FINDING = {"task": "flow-task", "later": "flow-later", "uncovered": "flow-uncovered",
                "no-goal": "flow-no-goal"}


def check_flows(files):
    """Errors: a stale generated block, a goal or flow naming a task that does
    not exist or is cancelled, a flow waiting on an open task in a later flow,
    a needed task no flow takes, a file naming no goal. Warnings: a member no
    target needs waiting on an open task no flow takes - the goal can still be
    reached - and every target done while the status still reads `Active` -
    the status lags legitimately. A plan set with no `flows/` reports nothing."""
    names = sorted(n for n in files if n.startswith("flows/")
                   and re.match(r"^FLOW-.+\.md$", n[len("flows/"):]))
    if not names or TRACKER_FILE not in files:
        return []
    import tracker                                           # at call time - see above
    tasks, _ = tracker.parse_tasks(files[TRACKER_FILE],
                                   tracker.parse_declaration(files.get("00-README.md", "")))
    by_id = tracker.index(tasks)
    ctx = tracker.flow_context(files)
    out = []
    for name in names:
        goal = tracker.parse_flow_file(files[name])
        plan = tracker.lay_out(tasks, goal, ctx)
        for kind, message in plan["errors"]:
            if kind in FLOW_FINDING:     # a dependency cycle is lint's to report
                out.append(Finding("error", FLOW_FINDING[kind], name, message))
        for _, message in plan["warnings"]:
            out.append(Finding("warn", "flow-stranded", name,
                               message + " — the goal can still be reached, and the flow "
                               "will not finish what it took"))
        fresh = tracker.flow_structure(tracker.flows_block(plan, tasks, ""))
        if goal["block"] is None:
            out.append(Finding("error", "flow-stale", name,
                               "no generated block — regenerate it with tracker.py flow"))
        else:
            held = tracker.flow_structure(goal["block"])
            if held != fresh:
                at = next((k for k, (a, b) in enumerate(zip(held, fresh)) if a != b),
                          min(len(held), len(fresh)))
                line = (fresh[at] if at < len(fresh) else held[at]).strip()
                out.append(Finding("error", "flow-stale", name,
                                   "the generated block no longer matches the tracker, first "
                                   "at: %s — regenerate it with tracker.py flow; a box flipped "
                                   "since is never the reason" % _trim(line, 80)))
        targets = plan["targets"]
        if (goal["status"] or "").lower() == "active" and targets \
                and all(by_id[t].state == "done" for t in targets):
            out.append(Finding("warn", "flow-reached", name,
                               "every target is done and the status still reads Active — "
                               "it should read Reached, with the date"))
    return out


# --------------------------------------------------------------------------
# The plan directory a project's CLAUDE.md names.
#
# Bootstrap writes the directory it chose into the opening sentence the
# CLAUDE.md template carries - *This project is planned in [`docs/`](docs/).* -
# so that every session reads where the plan set lives. **The line is a hint and
# never the authority**: the search decides, and a line naming another directory
# misleads a reader, never a script. So it warns, and where neither file
# carries the sentence nothing is said.
#
# The sentence's first link names the directory or, where it has none, its
# first code span: a stale hint misleads a session as surely without a link. A
# link is read both ways it may have been written - from its own file's
# directory, as GitHub follows it, and from the repository root, as a session
# reads it - and warns only where neither lands inside the plan set. The two
# differ only for `.claude/CLAUDE.md`.

CLAUDE_FILES = ("CLAUDE.md", ".claude/CLAUDE.md")
PLANNED_IN = re.compile(r"\bThis project is planned in\b", re.I)
LINK_OR_SPAN = re.compile(r"!?\[[^\]]*\]\([^)]*\)|`[^`]*`")
SENTENCE_END = re.compile(r"[.!?](?=[\s*_]|$)")
PARAGRAPH_END = re.compile(r"\n[ \t]*\n")


def _link_path(target):
    """A link target's path: an <angle-bracketed> one unwrapped, a title and
    a fragment dropped."""
    target = target.strip()
    if target.startswith("<"):
        target = target[1:].split(">", 1)[0]
    elif target:
        target = target.split()[0]
    return target.split("#", 1)[0].split("?", 1)[0]


def plan_hint(text):
    """The directory the opening sentence names, as written - its first
    link's path, else its first code span - or None where the sentence is
    absent or names nothing a path can be read from."""
    text = HTML_COMMENT.sub("", CODE_FENCE.sub("", text))
    m = PLANNED_IN.search(text)
    if not m:
        return None
    rest = PARAGRAPH_END.split(text[m.end():], 1)[0]
    # A period inside a link's target or a code span - `../docs/` - ends nothing.
    masked = LINK_OR_SPAN.sub(lambda x: "x" * len(x.group(0)), rest)
    end = SENTENCE_END.search(masked)
    sentence = rest[:end.start()] if end else rest
    link = LINK.search(sentence)
    if link:
        named = _link_path(link.group(1))
    else:
        span = CODE_SPAN.search(sentence)
        named = span.group(0).strip("`").strip() if span else ""
    if not named or "://" in named or named.startswith("mailto:"):
        return None
    return named


def _real(path):
    return os.path.normcase(os.path.realpath(path))


def check_plan_hint(docs, root):
    """Warn where the opening sentence of `CLAUDE.md` or `.claude/CLAUDE.md`
    names a directory other than the plan set this run reads."""
    out = []
    plan = _real(docs)
    for name in CLAUDE_FILES:
        path = os.path.join(root, *name.split("/"))
        if not os.path.isfile(path):
            continue
        try:
            named = plan_hint(read(path))
        except (OSError, UnicodeDecodeError):
            continue
        if named is None:
            continue
        # A leading slash is the repository's root, as GitHub reads a link.
        bases = (root,) if named.startswith("/") else (os.path.dirname(path), root)
        landed = [_real(os.path.join(base, named.lstrip("/"))) for base in bases]
        if any(p == plan or p.startswith(plan.rstrip(os.sep) + os.sep) for p in landed):
            continue
        out.append(Finding("warn", "plan-hint", name,
                           "its opening sentence says the project is planned in '%s', "
                           "and the plan set this run reads is '%s' — the line is a hint "
                           "every session reads, so a session looks in the wrong place; "
                           "the search decides, and the line is the one to correct"
                           % (named, docs)))
    return out


# --------------------------------------------------------------------------
# The CI workflow `tracker.py pipeline` printed.
#
# The workflow carries the gate table's commands because a checkout without the
# plan set has none to read, so it is a copy - and a copy that drifts is a
# second definition of green, CI passing on commands the table no longer
# names. **An error, because nothing about a difference is undecidable.** Both
# generated halves are compared as written: the gate steps - their names, what
# each runs and whether it is advisory - and the push filter, against the one
# the deploy targets' Trigger cells give, present or absent. **Only the setup
# block the project keeps between its markers is never compared.** A workflow
# nothing printed is not read, and a repository with no workflow has nothing to
# check.

WORKFLOW_DIR = (".github", "workflows")
DEPLOYMENT_FILE = "15-DEPLOYMENT.md"


def check_workflow(files, root):
    """Error, once per printed workflow: its gate steps differ from the gate
    table's agent-run, task-scope rows and its `doctor` row, its push filter
    from the one the targets' Trigger cells give, or the plan has a row or a
    target it would carry and cannot copy."""
    folder = os.path.join(root, *WORKFLOW_DIR)
    if TRACKER_FILE not in files or not os.path.isdir(folder):
        return []
    import tracker                                           # at call time - see above
    wanted, why, out = None, None, []
    branches = tracker.trigger_branches(files.get(DEPLOYMENT_FILE, ""))
    push, push_why = tracker.push_filter(branches)
    for name in sorted(os.listdir(folder)):
        if not name.endswith((".yml", ".yaml")):
            continue
        try:
            text = read(os.path.join(folder, name))
        except (OSError, UnicodeDecodeError):
            continue
        if not tracker.is_generated_workflow(text):
            continue
        if wanted is None:
            wanted, why = tracker.ci_gates(files[TRACKER_FILE])
            why = why + push_why
        where = "/".join(WORKFLOW_DIR + (name,))
        if why:
            out.append(Finding("error", "workflow-stale", where,
                               "the plan cannot be copied into it: %s — fix the row or the "
                               "cell, then regenerate it with tracker.py pipeline" % why[0]))
            continue
        differs = (tracker.workflow_difference(tracker.workflow_gates(text), wanted)
                   or tracker.push_difference(tracker.workflow_push(text), push))
        if differs:
            out.append(Finding("error", "workflow-stale", where,
                               "%s — regenerate it with tracker.py pipeline; CI would "
                               "otherwise run a second definition of green" % differs))
    return out


# --------------------------------------------------------------------------
# The layout `00` declares.
#
# A layout is the shape a whole plan set is written in - what a task may be,
# what sits beside the numbered files - numbered by the kraftFlow release that
# defined it. `00`'s declaration block carries it as a top-level key beside
# `glyphs:`, because no shape on disk says it: a set with nothing to move looks
# the same under two layouts. **A set with no such line was written before
# there was one, and reads as the oldest.** Older and newer both warn, since
# either set is still valid and a pipeline cannot say when to move it; a value
# naming no layout is an error, because nothing can be read from it. The block
# is found with tracker.py's own pattern: one block, one way to find it.

README_FILE = "00-README.md"
LAYOUTS = ("1.0", "1.2")                 # every layout known, oldest first
LAYOUT_LINE = re.compile(r"^layout:(.*)$", re.M)
LAYOUT_NUMBER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def declared_layout(readme_text):
    """The layout `00`'s declaration block names, as written - its comment and
    quotes dropped - or None where the block, or the line in it, is absent. The
    last line wins where there are two, as it does for every other key."""
    import tracker                                           # at call time - see above
    block = tracker._YAML_FENCE.search(readme_text or "")
    lines = LAYOUT_LINE.findall(block.group(1)) if block else []
    if not lines:
        return None
    return lines[-1].split("#")[0].strip().strip('"').strip("'")


def check_layout(files):
    """Warn where the plan set's layout is older or newer than the newest one
    known; error where `00` declares a value that names no layout."""
    value, newest = declared_layout(files.get(README_FILE, "")), LAYOUTS[-1]
    layout = LAYOUTS[0] if value is None else value
    if layout == newest:
        return []
    if layout in LAYOUTS:
        says = ("declares no layout, so the plan set reads as %s" % layout
                if value is None else "declares layout %s" % layout)
        return [Finding("warn", "layout", README_FILE,
                        "%s, older than %s, the newest known — /kf:bootstrap "
                        "--restructure brings it up to date, and writes nothing "
                        "before a typed consent" % (says, newest))]
    number = LAYOUT_NUMBER.match(layout)
    if number and (tuple(int(n) for n in number.groups())
                   > tuple(int(n) for n in newest.split("."))):
        return [Finding("warn", "layout", README_FILE,
                        "declares layout %s, newer than %s, the newest known — a "
                        "newer kraftFlow wrote this plan set; update the plugin "
                        "before changing it" % (layout, newest))]
    return [Finding("error", "layout", README_FILE,
                    "declares layout '%s', which names no layout — the layouts are "
                    "%s; correct the line" % (layout, " and ".join(LAYOUTS)))]


CHECKS = ("anchors", "forbidden-source", "forbidden-read", "registers",
          "stale-rationale", "authority-unverified", "deferral-tags", "orphans",
          "vocabulary", "roles", "absolute-path", "commits", "drift", "flows",
          "plan-hint", "layout", "workflow")


def run(docs, root, notes=None):
    """(files, findings). Where `notes` is a list, the informational line's
    parts are appended to it."""
    files = collect(docs)
    findings, said = check_history(files, root)
    if notes is not None:
        notes.extend(said)
    findings += check_anchors(files, docs)
    findings += check_reference_links(root)
    findings += check_temp_and_prior(files)
    findings += check_read_sources(files)
    findings += check_authority_register(files)
    findings += check_registers(files)
    findings += check_stale_rationale(files)
    findings += check_deferral_tags(files, root)
    findings += check_orphans(root)
    findings += check_absolute_paths(root)
    findings += check_retired_vocabulary(files)
    findings += check_roles(files)
    findings += check_flows(files)
    findings += check_plan_hint(docs, root)
    findings += check_layout(files)
    findings += check_workflow(files, root)
    order = {"error": 0, "warn": 1}
    findings.sort(key=lambda f: (order[f.severity], f.check, f.where or ""))
    return files, findings


def main(argv=None):
    _utf8_stdout()
    p = argparse.ArgumentParser(prog="doctor.py", description=__doc__.split("\n")[0])
    p.add_argument("--docs", default=None,
                   help="the plan directory (default: the one top-level directory "
                        "of --root holding %s, found by search)" % TRACKER_FILE)
    p.add_argument("--root", default=".",
                   help="the repository (default: the current directory)")
    p.add_argument("--strict", action="store_true",
                   help="fail on warnings too — CI runs it only where the gate table's "
                        "doctor row carries it")
    args = p.parse_args(argv)

    notes = []
    try:
        docs = args.docs if args.docs is not None else find_plan_set(args.root)
        files, findings = run(docs, args.root, notes)
    except PlanSetUnreadable as why:
        # Ahead of --strict on purpose: with nothing read there is no warning
        # for it to promote, and the code has to mean the same in CI.
        sys.stderr.write("%s: %s.\n" % (p.prog, why))
        return why.code
    for f in findings:
        print(f)
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warn"]
    print("")
    # Directly above the summary and never below it: the summary is the last
    # line, and every gate reads the last line.
    if notes:
        print("info  " + " · ".join(notes))
    print("%d file(s) checked · %d error(s), %d warning(s)"
          % (len(files), len(errors), len(warns)))
    if args.strict and warns and not errors:
        print("--strict: warnings fail. A check that is advisory in CI is a check "
              "that is advisory everywhere.")
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
