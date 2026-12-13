#!/usr/bin/env python3
"""kraftFlow preflight page server - a preflight's calls, asked on a page.

`/kf:preflight --ui` asks a run's calls on a page in the browser instead of
through the picker. This script is the page server: one process for one
preflight, on 127.0.0.1 at a port the system assigns, holding the interview in
memory, and the commands the session reaches it with. The procedure, the three
shapes it reads and the limits on them are references/preflight.md section 8;
where the two disagree, the reference wins and this file is the defect.

What it holds to:
- it binds 127.0.0.1 and nothing else. --port changes the port, never the
  host, and fails if the port is taken; it never scans;
- two unguessable tokens: the page's, in the URL the person opens, and the
  session's, printed only to the session. A request carrying neither is
  answered 404, and neither token reaches the other's commands;
- a request whose Host names anything but 127.0.0.1 or localhost, at any port,
  is refused, and no cross-origin header is ever sent. A write must be JSON,
  which a page on another origin cannot send without a preflight request this
  server never allows;
- it writes no file and is given no path. The session hands each round,
  drawing spec and thread reply over as a UTF-8 file in the system's temporary
  directory; the command reads the file and posts what it holds;
- picks are held here, so a thread, a reload or a second tab never loses one.
  An answer leaves only in a submission, and nothing said in a thread moves a
  pick;
- a round that breaks a picker rule is refused, naming the call, and never
  shown - and so is one whose call carries a drawing spec the drawing module
  refuses, so a call the person asked to see drawn arrives drawn;
- nothing the page sends asks for a drawing: the person asks in words, and a
  thread's request arrives as a question. `draw` turns a shown call's cards
  drawn, or drawn anew, and answers no request - the session's `reply` does. A
  call asked again keeps no drawing of options it no longer has;
- a call reads `recorded` only once the session posts its ids, after its
  submission;
- after 30 minutes with no word from the session it exits, and the page says
  so. A pending `wait` is word from the session.

Python 3 standard library only.

The page itself is preflight_page.html beside this file, served with a policy
that lets the browser run its own script and style and fetch nothing else.
`demo` serves it a canned round and answers from a script, so the page can be
checked without a preflight; it records nothing.

Usage:
    python scripts/preflight_ui.py serve [--port N] [--no-open]
    python scripts/preflight_ui.py demo [--port N] [--no-open]
    python scripts/preflight_ui.py --server <address> round <file>
    python scripts/preflight_ui.py --server <address> wait [--within SECONDS]
    python scripts/preflight_ui.py --server <address> reply <call> <file>
    python scripts/preflight_ui.py --server <address> draw <call> <file>
    python scripts/preflight_ui.py --server <address> recorded <call> <id> [<call> <id> ...]
    python scripts/preflight_ui.py --server <address> stop

`serve` prints the page's URL, then the session's address on a line of its
own; the address goes before every other command, as --server.

Exit codes:
    0   done - for `wait`, every pending event printed, one JSON object a line,
        or none, where --within ran out first
    1   refused or failed - a round, spec, reply or record refused, the message
        naming the call; no page server at the address, or one that has ended;
        for `serve`, a port --port names that cannot be bound
    2   a command line this script cannot use
"""

import argparse
import base64
import hashlib
import hmac
import html
import http.client
import http.server
import io
import json
import os
import re
import secrets
import socket
import socketserver
import sys
import threading
import time
import urllib.parse
import webbrowser

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
if __name__ == "__main__":
    # Run as a command, it writes no file - not even the interpreter's cache of
    # the module it imports, which would land beside it.
    sys.dont_write_bytecode = True
import preflight_draw  # noqa: E402

PROG = "preflight_ui.py"
HOST = "127.0.0.1"
NAMES = ("127.0.0.1", "localhost")   # the Host names it answers to, at any port
PAGE_FILE = os.path.join(_HERE, "preflight_page.html")

MAX_BODY = 64 * 1024     # bytes, a request's body
PAGE_POLL = 25           # s - the page's long-poll, under the 30 s proxies cut at
WAIT_HOLD = 50           # s - one long-poll of `wait`; it polls again until done
IDLE_AFTER = 5 * 60      # s - no tab polling, and `idle` fires, once per absence
EXPIRE_AFTER = 30 * 60   # s - no word from the session, and the server exits
TICK = 1.0               # s - how often the clocks above are read
GRACE = 1.0              # s - for a polling tab to hear the end before the close

HEADER_CHARS = 12                         # the picker's chip
LABEL_CHARS = preflight_draw.MAX_CHARS    # one line at the page's width
OPTIONS_LEAST, OPTIONS_MOST = 2, 4        # the picker's
ASK_CHARS = 2000         # a thread message, Other or a note, from the page
REPLY_CHARS = 8000       # a thread reply, from the session
RECOMMENDED = "(Recommended)"

CALL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
RECORD_ID = re.compile(r"^(?:D|Q|QS)-[1-9][0-9]*$")
CONTROL = preflight_draw.CONTROL
CONTROL_BUT_LINES = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def _utf8_streams():
    """Windows consoles default to a codepage that cannot print a star."""
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
        elif hasattr(stream, "buffer"):                      # pragma: no cover
            setattr(sys, name, io.TextIOWrapper(stream.buffer, encoding="utf-8",
                                                errors="replace"))


# -- a round, checked --------------------------------------------------------

class Refused(ValueError):
    """A request the server will not act on; `status` is the HTTP code it gets."""

    def __init__(self, message, status=400):
        ValueError.__init__(self, message)
        self.status = status


def _refuse(where, message, status=400):
    raise Refused("%s: %s" % (where, message) if where else message, status)


ROUND_KEYS = {"run", "round", "calls", "named"}
CALL_KEYS = {"id", "header", "question", "tasks", "found", "cites", "multi", "options",
             "drawing"}
OPTIONAL_KEYS = {"multi", "drawing"}
OPTION_KEYS = {"label", "description", "star", "why"}
NAMED_KEYS = {"kind", "text", "task"}
NAMED_KINDS = ("consent", "user-gate")


def _lines(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _string(where, value, what, most=None, lines=False):
    if not isinstance(value, str):
        _refuse(where, "%s is not a string" % what)
    if lines:
        value = _lines(value)
    if not value.strip():
        _refuse(where, "%s is empty" % what)
    if (CONTROL_BUT_LINES if lines else CONTROL).search(value):
        _refuse(where, "%s carries a control character" % what)
    if most is not None and len(value) > most:
        _refuse(where, "%s is %d characters, past the limit of %d"
                % (what, len(value), most))
    return value


def _strings(where, value, what, least):
    if not isinstance(value, list):
        _refuse(where, "%s is not a list" % what)
    if len(value) < least:
        _refuse(where, "%s names none" % what)
    return [_string(where, v, "%s %d" % (what, i + 1)) for i, v in enumerate(value)]


def _keys(where, value, allowed, what):
    unknown = sorted(set(value) - allowed)
    if unknown:
        _refuse(where, "%s has no key %s" % (what, ", ".join(unknown)))


def check_call(call):
    """One call of a round, checked as the picker would ask it.

    A call the person asked, in words, to see drawn carries its drawing spec as
    `drawing`; it is drawn here, with the call, so a spec the drawing module
    refuses refuses the call, and the call is held already drawn.
    """
    if not isinstance(call, dict):
        _refuse(None, "a call is not an object")
    cid = call.get("id")
    if not isinstance(cid, str) or not CALL_ID.match(cid):
        _refuse(None, "a call's id %r is not 1 to 32 letters, digits, '.', '_' or '-'"
                % (cid,))
    where = "call %s" % cid
    _keys(where, call, CALL_KEYS, "a call")
    missing = sorted(CALL_KEYS - OPTIONAL_KEYS - set(call))
    if missing:
        _refuse(where, "it has no %s" % ", ".join(missing))
    multi = call.get("multi", False)
    if not isinstance(multi, bool):
        _refuse(where, "multi is neither true nor false")
    checked = {
        "id": cid,
        "header": _string(where, call["header"], "the header", HEADER_CHARS),
        "question": _string(where, call["question"], "the question", lines=True),
        "tasks": _strings(where, call["tasks"], "tasks", 1),
        "found": _string(where, call["found"], "found", lines=True),
        "cites": _strings(where, call["cites"], "cites", 0),
        "multi": multi,
    }

    options = call["options"]
    if not isinstance(options, list):
        _refuse(where, "options is not a list")
    if not OPTIONS_LEAST <= len(options) <= OPTIONS_MOST:
        _refuse(where, "it has %d options, and a call has %d to %d"
                % (len(options), OPTIONS_LEAST, OPTIONS_MOST))
    for i, option in enumerate(options):
        if not isinstance(option, dict):
            _refuse(where, "option %d is not an object" % (i + 1))
        _keys(where, option, OPTION_KEYS, "option %d" % (i + 1))
        if not isinstance(option.get("star", False), bool):
            _refuse(where, "option %d's star is neither true nor false" % (i + 1))
    stars = [i for i, option in enumerate(options) if option.get("star") is True]
    if not stars:
        _refuse(where, "it has no ⭐ - a choice with none is asked in plain text, "
                       "never on the page")
    if len(stars) > 1:
        _refuse(where, "it has %d ⭐ options, and a call has exactly one" % len(stars))
    if stars[0] != 0:
        _refuse(where, "its ⭐ is option %d, and the ⭐ goes first" % (stars[0] + 1))

    checked["options"], labels = [], []
    for i, option in enumerate(options):
        what = "option %d's label" % (i + 1)
        label = _string(where, option.get("label"), what, LABEL_CHARS)
        if label in labels:
            _refuse(where, "it names option %r twice" % label)
        labels.append(label)
        star = option.get("star") is True
        if star and not label.endswith(RECOMMENDED):
            _refuse(where, "the ⭐'s label %r does not end %s" % (label, RECOMMENDED))
        if not star and label.endswith(RECOMMENDED):
            _refuse(where, "%r ends %s, and only the ⭐'s label does" % (label, RECOMMENDED))
        entry = {"label": label,
                 "description": _string(where, option.get("description"),
                                        "%r's description" % label, lines=True),
                 "star": star}
        if star:
            if "why" not in option:
                _refuse(where, "its ⭐ has no reason - a ⭐ never appears without its why")
            entry["why"] = _string(where, option["why"], "the ⭐'s why", lines=True)
        elif "why" in option:
            _refuse(where, "%r carries a why, and only the ⭐ does" % label)
        checked["options"].append(entry)

    checked["drawing"] = None
    if "drawing" in call:
        checked["drawing"] = _drawn(checked, call["drawing"])
    return checked


def _drawn(call, spec):
    """The call's cards drawn from `spec`, or Refused naming the call."""
    try:
        return preflight_draw.cards(spec, call)
    except preflight_draw.SpecError as refusal:
        raise Refused(str(refusal))


def check_round(data, run=None, after=0, recorded=()):
    """A round, checked whole before any of it is shown.

    `run` is the run this server already holds, if any; `after` the number of
    the last round posted; `recorded` the calls already recorded, which are
    never asked again. Returns the round as it will be held, or raises Refused
    naming the call.
    """
    if not isinstance(data, dict):
        _refuse(None, "a round is not a JSON object")
    _keys(None, data, ROUND_KEYS, "a round")
    name = _string(None, data.get("run"), "the round's run")
    if run is not None and name != run:
        _refuse(None, "this page server holds the preflight of %r, not %r" % (run, name))
    number = data.get("round")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        _refuse(None, "the round's number is not a whole number from 1")
    if number <= after:
        _refuse(None, "round %d is not past round %d, the last posted" % (number, after))

    calls = data.get("calls")
    if not isinstance(calls, list) or not calls:
        _refuse(None, "the round holds no call")
    checked, ids = [], set()
    for call in calls:
        call = check_call(call)
        where = "call %s" % call["id"]
        if call["id"] in ids:
            _refuse(where, "the round names it twice")
        if call["id"] in recorded:
            _refuse(where, "it is recorded already, and a recorded call is never "
                           "asked again")
        ids.add(call["id"])
        checked.append(call)

    named = data.get("named", [])
    if not isinstance(named, list):
        _refuse(None, "named is not a list")
    shown = []
    for i, item in enumerate(named):
        where = "named %d" % (i + 1)
        if not isinstance(item, dict):
            _refuse(where, "it is not an object")
        _keys(where, item, NAMED_KEYS, "it")
        if item.get("kind") not in NAMED_KINDS:
            _refuse(where, "its kind %r is neither consent nor user-gate"
                    % (item.get("kind"),))
        shown.append({"kind": item["kind"],
                      "text": _string(where, item.get("text"), "its text"),
                      "task": _string(where, item.get("task"), "its task")})
    return {"run": name, "round": number, "calls": checked, "named": shown}


# -- a thread reply, set as the page's only prose markup ---------------------

CODE = re.compile(r"`([^`\n]+)`")
BOLD = re.compile(r"\*\*(\S(?:[^*\n]*?\S)?)\*\*")


def _inline(text):
    escaped = html.escape(text, quote=True)
    escaped = BOLD.sub(lambda m: "<strong>%s</strong>" % m.group(1), escaped)
    return escaped.replace("\n", "<br>")


def reply_html(text):
    """A session's reply as the page shows it: paragraphs, `code` and **bold**.

    Every character of the text is escaped first; the only markup added is
    those three tags, around text already escaped.
    """
    paragraphs = []
    for paragraph in re.split(r"\n[ \t]*\n", _lines(text).strip()):
        parts, at = [], 0
        for match in CODE.finditer(paragraph):
            parts.append(_inline(paragraph[at:match.start()]))
            parts.append("<code>%s</code>" % html.escape(match.group(1), quote=True))
            at = match.end()
        parts.append(_inline(paragraph[at:]))
        paragraphs.append("<p>%s</p>" % "".join(parts))
    return "".join(paragraphs)


# -- the interview, in memory --------------------------------------------------

ENDED = {"stopped": "the page server was stopped",
         "expired": "no word from the session for %d minutes" % (EXPIRE_AFTER // 60)}


class Interview(object):
    """One preflight's interview, held in memory and nowhere else.

    Every public method takes the one lock. The page's methods and the
    session's are kept apart by the HTTP routes, never by trust in the caller.
    """

    def __init__(self, clock=time.monotonic, idle_after=IDLE_AFTER,
                 expire_after=EXPIRE_AFTER):
        self.clock = clock
        self.idle_after = idle_after
        self.expire_after = expire_after
        self.cond = threading.Condition()
        self.finished = threading.Event()
        self.version = 0
        self.run = None
        self.rounds = []       # oldest first
        self.calls = {}        # id -> the call as last posted, its thread, its drawing
        self.picks = {}        # id -> what its controls hold, for the round open on the page
        self.events = []       # every event, in seq order
        self.taken = 0         # how many of them a `wait` has taken
        self.requests = []     # every thread question, and the state it is in
        self.ended = None
        now = clock()
        self.last_contact = now
        self.last_page = now
        self.absence_told = False
        self.waits = 0
        self.page_polls = 0

    # -- the bookkeeping every change shares

    def _changed(self):
        self.version += 1
        self.cond.notify_all()

    def _event(self, kind, request=None, **fields):
        event = {"seq": len(self.events) + 1, "kind": kind}
        event.update(fields)
        self.events.append((event, request))
        return event["seq"]

    def _open_round(self):
        if self.rounds and not self.rounds[-1]["submitted"]:
            return self.rounds[-1]
        return None

    def _live(self):
        if self.ended:
            raise Refused("this preflight has ended - %s" % ENDED[self.ended], 410)

    def _call(self, call):
        if not isinstance(call, str) or call not in self.calls:
            _refuse(None, "no call %r is on the page" % (call,), 404)
        return self.calls[call]

    def _request(self, call):
        self.requests.append({"call": call, "state": "sent"})
        return len(self.requests) - 1

    # -- the clocks

    def contact(self):
        with self.cond:
            self.last_contact = self.clock()

    def page_seen(self):
        with self.cond:
            self.last_page = self.clock()
            self.absence_told = False

    def tick(self):
        """Read the two clocks: `idle` once per absence, and the server's end."""
        with self.cond:
            now = self.clock()
            if self.waits:
                self.last_contact = now
            if self.page_polls:
                self.last_page = now
                self.absence_told = False
            if self.ended:
                return
            if not self.absence_told and now - self.last_page >= self.idle_after:
                self.absence_told = True
                self._event("idle")
                self._changed()
            if now - self.last_contact >= self.expire_after:
                self._end("expired")

    def _end(self, why):
        self.ended = why
        self._changed()
        self.finished.set()

    # -- the session's commands

    def post_round(self, data):
        with self.cond:
            self._live()
            showing = self._open_round()
            if showing:
                _refuse(None, "round %d is on the page and not yet sent - the next round "
                              "is posted once it is" % showing["round"], 409)
            recorded = set()
            for past in self.rounds:
                for cid, entry in past["entries"].items():
                    if entry["state"] == "recorded":
                        recorded.add(cid)
            after = self.rounds[-1]["round"] if self.rounds else 0
            checked = check_round(data, self.run, after, recorded)
            self.run = checked["run"]
            for past in self.rounds:
                for cid in past["calls"]:
                    if cid in [c["id"] for c in checked["calls"]]:
                        past["entries"][cid]["again"] = checked["round"]
            for call in checked["calls"]:
                held = self.calls.get(call["id"])
                call["thread"] = held["thread"] if held else []
                # Its drawing is the round's own, drawn by check_call, or None: one
                # drawn before was of the options as they were, so it is never
                # carried to a call asked again.
                self.calls[call["id"]] = call
            self.rounds.append({"round": checked["round"],
                                "calls": [c["id"] for c in checked["calls"]],
                                "named": checked["named"], "submitted": False,
                                "delivered": False, "took_stars": False, "entries": {}})
            self.picks = dict((c["id"], {"picked": [], "other": None, "note": ""})
                              for c in checked["calls"])
            self._changed()
            return checked

    def take_events(self, hold):
        """Every event no `wait` has taken yet, waiting up to `hold` s for one."""
        with self.cond:
            self.waits += 1
            self.last_contact = self.clock()
            try:
                deadline = time.monotonic() + hold
                while self.taken == len(self.events) and not self.ended:
                    left = deadline - time.monotonic()
                    if left <= 0:
                        break
                    self.cond.wait(left)
                taken = self.events[self.taken:]
                self.taken = len(self.events)
                for event, request in taken:
                    if request is not None and self.requests[request]["state"] == "sent":
                        self.requests[request]["state"] = "with the session"
                    if event["kind"] == "submit":
                        for past in self.rounds:
                            if past.get("seq") == event["seq"]:
                                past["delivered"] = True
                if taken:
                    self._changed()
                return [event for event, _ in taken], self.ended
            finally:
                self.waits -= 1
                self.last_contact = self.clock()

    def reply(self, call, text):
        with self.cond:
            self._live()
            held = self._call(call)
            text = _string("call %s" % call, text, "the reply", REPLY_CHARS, lines=True)
            held["thread"].append({"from": "session", "html": reply_html(text)})
            for request in self.requests:
                if request["call"] == call and request["state"] == "with the session":
                    request["state"] = "answered"
            self._changed()

    def draw(self, call, spec):
        """A shown call's cards drawn - or drawn anew, replacing the drawing they
        had. It moves no pick, and answers no request: the `reply` after it does."""
        with self.cond:
            self._live()
            held = self._call(call)
            showing = self._open_round()
            if showing is None or call not in showing["calls"]:
                _refuse("call %s" % call, "it is not open on the page - only a call in the "
                                          "round not yet sent is drawn", 409)
            held["drawing"] = _drawn(held, spec)
            self._changed()

    def recorded(self, records):
        """Mark sent calls recorded, with the ids the registers now hold."""
        with self.cond:
            self._live()
            if not isinstance(records, list) or not records:
                _refuse(None, "no call and id to record")
            marks = []
            for pair in records:
                if (not isinstance(pair, list) or len(pair) != 2
                        or not all(isinstance(x, str) for x in pair)):
                    _refuse(None, "a record is not a call and an id")
                call, rid = pair
                self._call(call)
                if not RECORD_ID.match(rid):
                    _refuse("call %s" % call, "%r is not a D-, Q- or QS- id" % rid)
                entry = None
                for past in reversed(self.rounds):
                    if call in past["calls"]:
                        entry = past["entries"].get(call)
                        break
                if entry is None:
                    _refuse("call %s" % call, "it has not been sent - a call reads "
                                              "recorded only after its submission", 409)
                marks.append((entry, rid))
            for entry, rid in marks:
                entry["state"] = "recorded"
                if rid not in entry["ids"]:
                    entry["ids"].append(rid)
            self._changed()

    def stop(self):
        with self.cond:
            if not self.ended:
                self._end("stopped")

    # -- the page's

    def pick(self, call, picked, other, note):
        with self.cond:
            self._live()
            showing = self._open_round()
            if showing is None or call not in showing["calls"]:
                _refuse(None, "call %r is not open for picking" % (call,), 409)
            where = "call %s" % call
            held = self.calls[call]
            labels = [option["label"] for option in held["options"]]
            if not isinstance(picked, list) or not all(isinstance(p, str) for p in picked):
                _refuse(where, "picked is not a list of labels")
            for label in picked:
                if label not in labels:
                    _refuse(where, "%r is not one of its options" % label)
            if len(set(picked)) != len(picked):
                _refuse(where, "it picks one option twice")
            picked = [label for label in labels if label in picked]
            if other is not None:
                if not isinstance(other, str):
                    _refuse(where, "Other is not text")
                other = _lines(other).strip() or None
            if other is not None and len(other) > ASK_CHARS:
                _refuse(where, "Other is %d characters, past the limit of %d"
                        % (len(other), ASK_CHARS))
            if not isinstance(note, str):
                _refuse(where, "the note is not text")
            note = _lines(note)
            if len(note) > ASK_CHARS:
                _refuse(where, "the note is %d characters, past the limit of %d"
                        % (len(note), ASK_CHARS))
            if not held["multi"] and (len(picked) > 1 or (picked and other)):
                _refuse(where, "a single choice takes one pick or Other, not both")
            self.picks[call] = {"picked": picked, "other": other, "note": note}
            self._changed()

    def ask(self, call, text):
        with self.cond:
            self._live()
            held = self._call(call)
            text = _string("call %s" % call, text, "the question", ASK_CHARS, lines=True)
            request = self._request(call)
            held["thread"].append({"from": "person", "text": text, "request": request})
            self._event("ask", request, call=call, text=text)
            self._changed()

    def submit(self, number, take_stars):
        """The round on the page, sent: the only way an answer leaves."""
        with self.cond:
            self._live()
            showing = self._open_round()
            if showing is None:
                _refuse(None, "no round is open on the page", 409)
            if number != showing["round"]:
                _refuse(None, "round %r is not the round on the page" % (number,), 409)
            if not isinstance(take_stars, bool):
                _refuse(None, "take_stars is neither true nor false")
            answers = []
            for cid in showing["calls"]:
                held = self.picks[cid]
                picked, other = list(held["picked"]), held["other"]
                if take_stars and not picked and other is None:
                    picked = [self.calls[cid]["options"][0]["label"]]
                answer = {"call": cid, "picked": picked, "other": other,
                          "note": held["note"]}
                if not picked and other is None:
                    answer["open"] = True
                answers.append(answer)
                showing["entries"][cid] = {"answer": answer, "state": "sent", "ids": [],
                                           "again": None}
            showing["submitted"] = True
            showing["took_stars"] = take_stars
            showing["seq"] = self._event("submit", took_stars=take_stars, answers=answers)
            self.picks = {}
            self._changed()

    def state(self, since, hold):
        """The page's view, once it differs from version `since`, or after `hold` s."""
        with self.cond:
            self.page_polls += 1
            self.last_page = self.clock()
            self.absence_told = False
            try:
                deadline = time.monotonic() + hold
                while self.version <= since and not self.ended:
                    left = deadline - time.monotonic()
                    if left <= 0:
                        break
                    self.cond.wait(left)
                return self._view()
            finally:
                self.page_polls -= 1
                self.last_page = self.clock()

    def _view(self):
        showing = self._open_round()
        rounds = []
        for past in self.rounds:
            calls = []
            for cid in past["calls"]:
                if past["submitted"]:
                    entry = past["entries"][cid]
                    calls.append({"id": cid, "state": entry["state"], "ids": list(entry["ids"]),
                                  "answer": entry["answer"], "again": entry["again"]})
                else:
                    held = self.picks[cid]
                    calls.append({"id": cid,
                                  "state": "picked" if held["picked"] or held["other"] else "open",
                                  "pick": dict(held, picked=list(held["picked"]))})
            rounds.append({"round": past["round"], "submitted": past["submitted"],
                           "delivered": past["delivered"], "took_stars": past["took_stars"],
                           "named": past["named"], "calls": calls})
        calls = {}
        for cid, held in self.calls.items():
            view = dict((k, held[k]) for k in ("id", "header", "question", "tasks", "found",
                                                "cites", "multi", "options"))
            thread = []
            for item in held["thread"]:
                if item["from"] == "person":
                    thread.append({"from": "person", "text": item["text"],
                                   "state": self.requests[item["request"]]["state"]})
                else:
                    thread.append({"from": "session", "html": item["html"]})
            view["thread"] = thread
            # The cards' SVGs in the call's order, the notes and the caption - or None.
            view["drawing"] = held["drawing"]
            calls[cid] = view
        return {"version": self.version, "run": self.run, "ended": self.ended,
                "why": ENDED.get(self.ended), "current": showing["round"] if showing else None,
                "rounds": rounds, "calls": calls}


# -- the server ----------------------------------------------------------------

class Handler(http.server.BaseHTTPRequestHandler):
    """Routes a request by the token it carries, after the Host check."""

    server_version = "preflight"
    sys_version = ""

    def log_message(self, *args):
        """Nothing is logged: every request line carries a token."""

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")

    def _handle(self, method):
        try:
            # Read first, refuse after: a body left unread makes some systems
            # reset the connection, and the refusal is lost with it.
            raw = self._raw_body() if method == "POST" else None
            if not self._host_is_ours():
                return self._send(403, {"error": "refused"})
            parts = urllib.parse.urlsplit(self.path)
            segments = parts.path.split("/")
            token = segments[1] if len(segments) > 1 else ""
            who = self.server.who(token)
            route = ROUTES.get((who, method, "/".join(segments[2:])))
            if route is None:
                return self._send(404, {"error": "not found"})
            if who == "session":
                self.server.interview.contact()
            else:
                self.server.interview.page_seen()
            body = self._json(raw) if method == "POST" else None
            return route(self, body, urllib.parse.parse_qs(parts.query))
        except Refused as refusal:
            self._send(refusal.status, {"error": str(refusal)})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _host_is_ours(self):
        """The Host names 127.0.0.1 or localhost, at any port: nothing else."""
        hosts = self.headers.get_all("Host") or []
        if len(hosts) != 1:
            return False
        host = hosts[0].strip().lower()
        name, colon, port = host.partition(":")
        if colon and not port.isdigit():
            return False
        return name in NAMES

    def _raw_body(self):
        length = self.headers.get("Content-Length")
        if length is None:
            raise Refused("a write carries its Content-Length", 411)
        try:
            length = int(length)
        except ValueError:
            raise Refused("the Content-Length is not a number")
        if length < 0:
            raise Refused("the Content-Length is not a number")
        if length > MAX_BODY:
            raise Refused("the request is %d bytes, past the limit of %d"
                          % (length, MAX_BODY), 413)
        return self.rfile.read(length)

    def _json(self, raw):
        """A write's body: JSON, which no page on another origin can send unasked."""
        kind = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if kind != "application/json":
            raise Refused("a write is application/json", 415)
        try:
            data = json.loads(raw.decode("utf-8"))
        except ValueError:
            raise Refused("the request is not JSON in UTF-8")
        if not isinstance(data, dict):
            raise Refused("the request is not a JSON object")
        return data

    def _send(self, status, payload, kind="application/json; charset=utf-8", headers=()):
        if isinstance(payload, bytes):
            body = payload
        else:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    # -- the page's routes

    def page(self, body, query):
        page = self.server.page()
        if page is None:
            return self._send(500, {"error": "the page file is missing beside the server"})
        markup, headers = page
        self._send(200, markup, "text/html; charset=utf-8", headers)

    def view(self, body, query):
        since = _number(query, "since", -1, int)
        hold = max(0.0, min(_number(query, "hold", PAGE_POLL, float), PAGE_POLL))
        self._send(200, self.server.interview.state(since, hold))

    def pick(self, body, query):
        self.server.interview.pick(body.get("call"), body.get("picked", []),
                                   body.get("other"), body.get("note", ""))
        self._send(200, {"ok": True})

    def ask(self, body, query):
        self.server.interview.ask(body.get("call"), body.get("text"))
        self._send(200, {"ok": True})

    def submit(self, body, query):
        self.server.interview.submit(body.get("round"), body.get("take_stars", False))
        self._send(200, {"ok": True})

    # -- the session's routes

    def post_round(self, body, query):
        checked = self.server.interview.post_round(body)
        self._send(200, {"ok": True, "round": checked["round"], "calls": len(checked["calls"])})

    def wait(self, body, query):
        hold = body.get("hold", WAIT_HOLD)
        if isinstance(hold, bool) or not isinstance(hold, (int, float)):
            raise Refused("hold is not a number of seconds")
        events, ended = self.server.interview.take_events(max(0.0, min(hold, WAIT_HOLD)))
        self._send(200, {"events": events, "ended": ended, "why": ENDED.get(ended)})

    def reply(self, body, query):
        self.server.interview.reply(body.get("call"), body.get("text"))
        self._send(200, {"ok": True})

    def drawing(self, body, query):
        self.server.interview.draw(body.get("call"), body.get("spec"))
        self._send(200, {"ok": True})

    def recorded(self, body, query):
        self.server.interview.recorded(body.get("records"))
        self._send(200, {"ok": True})

    def stop(self, body, query):
        self.server.interview.stop()
        self._send(200, {"ok": True})


def _number(query, name, default, kind):
    try:
        return kind(query[name][0])
    except (KeyError, IndexError, ValueError):
        return default


ROUTES = {
    ("page", "GET", ""): Handler.page,
    ("page", "GET", "state"): Handler.view,
    ("page", "POST", "pick"): Handler.pick,
    ("page", "POST", "ask"): Handler.ask,
    ("page", "POST", "submit"): Handler.submit,
    ("session", "POST", "round"): Handler.post_round,
    ("session", "POST", "wait"): Handler.wait,
    ("session", "POST", "reply"): Handler.reply,
    ("session", "POST", "draw"): Handler.drawing,
    ("session", "POST", "recorded"): Handler.recorded,
    ("session", "POST", "stop"): Handler.stop,
}


class PageServer(http.server.ThreadingHTTPServer):
    """The listener: 127.0.0.1 alone, at the port asked for or one the OS assigns."""

    allow_reuse_address = False   # a taken --port fails; it is never shared
    daemon_threads = True

    def __init__(self, interview, port=0, page_file=PAGE_FILE):
        self.interview = interview
        self.page_file = page_file
        self.page_token = secrets.token_urlsafe(32)
        self.session_token = secrets.token_urlsafe(32)
        http.server.ThreadingHTTPServer.__init__(self, (HOST, port), Handler)

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):    # Windows: no socket shares the port
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        # Not HTTPServer's own, which asks the resolver for a name it never needs.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]

    @property
    def port(self):
        return self.server_address[1]

    @property
    def page_url(self):
        return "http://%s:%d/%s/" % (HOST, self.port, self.page_token)

    @property
    def session_address(self):
        return "http://%s:%d/%s" % (HOST, self.port, self.session_token)

    def who(self, token):
        """`page`, `session` or None - compared in constant time."""
        given = token.encode("latin-1", "replace")
        if hmac.compare_digest(given, self.page_token.encode("ascii")):
            return "page"
        if hmac.compare_digest(given, self.session_token.encode("ascii")):
            return "session"
        return None

    def page(self):
        """The page's markup and the headers it is served with, or None."""
        try:
            with open(self.page_file, "rb") as source:
                markup = source.read().replace(b"\r\n", b"\n")
        except OSError:
            return None
        return markup, (("Content-Security-Policy", page_policy(markup)),
                        ("X-Frame-Options", "DENY"))


SCRIPT_BLOCK = re.compile(rb"<script>(.*?)</script>", re.S)
STYLE_BLOCK = re.compile(rb"<style>(.*?)</style>", re.S)


def _hashes(blocks):
    return " ".join("'sha256-%s'" % base64.b64encode(hashlib.sha256(b).digest()).decode("ascii")
                    for b in blocks) or "'none'"


def page_policy(markup):
    """What the browser may do with the page: run its own script and style -
    matched by hash, so nothing inserted later runs - talk to this server, and
    fetch nothing else at all."""
    return ("default-src 'none'; script-src %s; style-src %s; connect-src 'self'; "
            "img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
            % (_hashes(SCRIPT_BLOCK.findall(markup)), _hashes(STYLE_BLOCK.findall(markup))))


def _keep(interview, tick):
    while not interview.finished.wait(tick):
        interview.tick()


def run(server, out, open_browser, tick=TICK, grace=GRACE):
    """Serve until the session stops it or the clock does; returns the exit code."""
    interview = server.interview
    listener = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.2})
    listener.daemon = True
    listener.start()
    keeper = threading.Thread(target=_keep, args=(interview, tick))
    keeper.daemon = True
    keeper.start()
    out.write("page    %s\nserver  %s\n" % (server.page_url, server.session_address))
    out.flush()
    if open_browser:
        try:
            opened = webbrowser.open(server.page_url)
        except Exception:                                    # pragma: no cover
            opened = False
        if not opened:                                       # pragma: no cover
            out.write("no browser opened - give the person the page's URL\n")
            out.flush()
    try:
        while not interview.finished.wait(0.5):
            pass
    except KeyboardInterrupt:
        interview.stop()
    time.sleep(grace)
    server.shutdown()
    server.server_close()
    out.write("stopped: %s\n" % ENDED[interview.ended])
    out.flush()
    return 0


# -- the session's commands ------------------------------------------------------

class Unreachable(Exception):
    """No page server answered at the address."""


def parse_address(text):
    """(host, port, token) from the address `serve` printed, or None."""
    try:
        parts = urllib.parse.urlsplit(text)
        port = parts.port
    except ValueError:
        return None
    token = parts.path.strip("/")
    if (parts.scheme != "http" or parts.hostname not in NAMES or not port
            or not token or "/" in token or parts.query or parts.fragment):
        return None
    return parts.hostname, port, token


def post(address, command, payload, timeout=30):
    """POST one command as JSON; (status, the JSON answered). No proxy is consulted."""
    host, port, token = address
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    connection = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        connection.request("POST", "/%s/%s" % (token, command), body=body,
                           headers={"Content-Type": "application/json; charset=utf-8"})
        response = connection.getresponse()
        raw = response.read()
    except (OSError, http.client.HTTPException) as why:
        raise Unreachable("no page server answers at %s:%d (%s) - it has stopped, or "
                          "the address is not this preflight's"
                          % (host, port, why.__class__.__name__))
    finally:
        connection.close()
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError:
        data = {}
    return response.status, data if isinstance(data, dict) else {}


def _fail(message):
    sys.stderr.write("%s: %s\n" % (PROG, message))
    return 1


def _answered(status, data, done):
    if status == 200:
        print(done)
        return 0
    if status == 404 and data.get("error") == "not found":
        return _fail("the page server does not know this address - is it from another "
                     "preflight?")
    return _fail("refused: %s" % data.get("error", "status %d" % status))


def _read(path):
    """A hand-over file's text: UTF-8, with or without a byte-order mark."""
    try:
        with open(path, encoding="utf-8-sig") as source:
            return source.read()
    except UnicodeDecodeError:
        raise Refused("%s is not UTF-8" % path)
    except OSError as why:
        raise Refused("cannot read %s (%s)" % (path, why.__class__.__name__))


def _read_json(path):
    try:
        return json.loads(_read(path))
    except ValueError as why:
        raise Refused("%s is not JSON - %s" % (path, why))


def cmd_round(args, address):
    data = _read_json(args.file)
    status, answer = post(address, "round", data)
    return _answered(status, answer, "round %s posted: %s call(s) on the page"
                     % (answer.get("round"), answer.get("calls")))


def cmd_wait(args, address):
    start = time.monotonic()
    while True:
        if args.within is None:
            hold = WAIT_HOLD
        else:
            hold = min(WAIT_HOLD, max(0.0, args.within - (time.monotonic() - start)))
        status, answer = post(address, "wait", {"hold": hold}, timeout=hold + 30)
        if status != 200:
            return _answered(status, answer, "")
        for event in answer.get("events", []):
            print(json.dumps(event, ensure_ascii=False))
        if answer.get("events"):
            sys.stdout.flush()
            return 0
        if answer.get("ended"):
            return _fail("the page server has ended - %s" % answer.get("why"))
        if args.within is not None and time.monotonic() - start >= args.within:
            return 0


def cmd_reply(args, address):
    status, answer = post(address, "reply", {"call": args.call, "text": _read(args.file)})
    return _answered(status, answer, "replied in call %s's thread" % args.call)


def cmd_draw(args, address):
    spec = _read_json(args.file)
    status, answer = post(address, "draw", {"call": args.call, "spec": spec})
    return _answered(status, answer, "call %s's cards drawn" % args.call)


def cmd_recorded(args, address):
    if len(args.pairs) % 2:
        sys.stderr.write("%s: recorded takes a call and an id, in pairs\n" % PROG)
        return 2
    pairs = [args.pairs[i:i + 2] for i in range(0, len(args.pairs), 2)]
    status, answer = post(address, "recorded", {"records": pairs})
    return _answered(status, answer, "recorded: %s"
                     % ", ".join("%s %s" % (call, rid) for call, rid in pairs))


def cmd_stop(args, address):
    status, answer = post(address, "stop", {})
    return _answered(status, answer, "stopped")


def cmd_serve(args):
    try:
        server = PageServer(Interview(), args.port)
    except OSError as why:
        return _fail("cannot listen on %s:%d (%s) - --port never scans; leave it out for a "
                     "port the system assigns" % (HOST, args.port, why.__class__.__name__))
    return run(server, sys.stdout, not args.no_open)


# -- demo: a canned round and scripted replies, to check the page by ------------

DEMO_RUN = "--phase 4 (demo)"
DEMO_NAMED = [{"kind": "consent", "text": "the deploy to staging", "task": "4.6"},
              {"kind": "user-gate", "text": "e2e", "task": "4.5"}]
DEMO_ROUNDS = (("c1", "c2", "c3"), ("c4",))
DEMO_DRAWN = ("c1", "c4")   # drawn as each arrives, as if the words `--ui` came with
                            # named them - Remainder freely


def _option(label, description, why=None):
    option = {"label": label, "description": description}
    if why:
        option.update(star=True, why=why)
    return option


def demo_calls():
    """The demo's calls: two single choices, a multiple choice whose text holds
    tags the page must show as typed, and one the first round's answer opens."""
    return {
        "c1": {"id": "c1", "header": "Rounding", "question": "How do refunds round?",
               "tasks": ["4.2", "4.3"], "found": "a choice 4.2 leaves open",
               "cites": ["05 §Billing", "08 §Decisions"], "multi": False, "options": [
                   _option("To the cent (Recommended)", "Every refund is exact to 0.01.",
                           "the ledger already stores cents, so nothing is lost or invented"),
                   _option("To the unit", "Refunds round to whole units, and the remainder "
                                          "stays in the ledger.")]},
        "c2": {"id": "c2", "header": "Retries",
               "question": "How often does a failed payout retry before a person is told?",
               "tasks": ["4.4"], "found": "an open question the plan carries",
               "cites": ["06 §Payouts"], "multi": False, "options": [
                   _option("Three times, backing off (Recommended)",
                           "After a minute, ten minutes and an hour; then support is told.",
                           "a bank outage rarely outlasts an hour, and a person still "
                           "hears the same day"),
                   _option("Once", "One retry after a minute; then support is told."),
                   _option("Until it succeeds", "Every hour, for as long as it takes; "
                                                "nobody is told.")]},
        "c3": {"id": "c3", "header": "Notices", "question": "Which notices does a refund send?",
               "tasks": ["4.4"], "found": "a choice 4.4 leaves open",
               "cites": ["05 §Notifications"], "multi": True, "options": [
                   _option("Email (Recommended)", "Sent by the mailer the receipts use.",
                           "every customer has an address on file"),
                   _option("In-app", "A banner at the next sign-in. This text holds <b>tags</b> "
                                     "on purpose: the page shows them as typed."),
                   _option("SMS", "A text message, which costs per message and needs the "
                                  "customer's consent.")]},
        "c4": {"id": "c4", "header": "Remainder",
               "question": "Where is a refund's rounding remainder kept?",
               "tasks": ["4.3"], "found": "a choice that waited on Rounding",
               "cites": ["05 §Billing"], "multi": False, "options": [
                   _option("In the ledger (Recommended)", "A remainder row per refund, "
                                                          "reconciled monthly.",
                           "the ledger is already the record finance reads"),
                   _option("Nowhere", "Dropped; the books differ by under one unit a refund.")]},
    }


def _node(nid, text, kind="step", **more):
    node = {"id": nid, "text": text, "kind": kind}
    node.update(more)
    return node


def _edge(start, end, text=None, line="solid"):
    edge = {"from": start, "to": end, "line": line}
    if text:
        edge["text"] = text
    return edge


def _msg(start, end, text, line="solid"):
    return {"from": start, "to": end, "text": text, "line": line}


def _fact(mark, text):
    return {"mark": mark, "text": text}


def _item(track, at, text, kind="step", to=None):
    item = {"track": track, "at": at, "text": text, "kind": kind}
    if to is not None:
        item["to"] = to
    return item


def _level(level, text):
    return {"level": level, "text": text}


# Remainder's two free drawings, as a session draws one: a viewBox 600 wide,
# its text at the root's 24 px, its colour through the page's classes alone,
# and its words on the card's ground, a kf-panel or a kf-fill - never a kf-solid.
LEDGER_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 290">'
    '<defs><linearGradient id="band" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" class="kf-stop-step"/><stop offset="1" class="kf-stop-data"/>'
    '</linearGradient><marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"'
    ' markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 Z" class="kf-solid-data"/>'
    '</marker></defs>'
    '<rect x="24" y="26" width="330" height="220" rx="14" class="kf-shadow"/>'
    '<rect x="20" y="20" width="330" height="220" rx="14" class="kf-panel kf-line"'
    ' stroke-width="1.5"/>'
    '<rect x="20" y="20" width="330" height="12" rx="6" fill="url(#band)"/>'
    '<text x="40" y="72" class="kf-text kf-bold">Ledger</text>'
    '<rect x="36" y="92" width="298" height="52" rx="10" class="kf-fill-step kf-stroke-step"/>'
    '<text x="52" y="126" class="kf-text">Refund</text>'
    '<text x="318" y="126" text-anchor="end" class="kf-text kf-bold">10.00</text>'
    '<rect x="36" y="160" width="298" height="52" rx="10" class="kf-fill-data kf-stroke-data"/>'
    '<text x="52" y="194" class="kf-text">Remainder</text>'
    '<text x="318" y="194" text-anchor="end" class="kf-text kf-bold">0.004</text>'
    '<path d="M336 186 C380 186 390 140 414 136" fill="none" class="kf-stroke-data"'
    ' stroke-width="3" stroke-dasharray="7 5" marker-end="url(#tip)"/>'
    '<circle cx="480" cy="130" r="56" class="kf-fill-outcome kf-stroke-outcome"'
    ' stroke-width="3"/>'
    '<path d="M456 130 L474 148 L506 112" fill="none" class="kf-stroke-outcome"'
    ' stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="480" y="228" text-anchor="middle" class="kf-text kf-bold">reconciled</text>'
    '<text x="480" y="262" text-anchor="middle" class="kf-muted">every month</text>'
    '</svg>')

DROPPED_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 290">'
    '<defs><marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"'
    ' markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 Z" class="kf-solid-risk"/>'
    '</marker></defs>'
    '<rect x="24" y="26" width="330" height="220" rx="14" class="kf-shadow"/>'
    '<rect x="20" y="20" width="330" height="220" rx="14" class="kf-panel kf-line"'
    ' stroke-width="1.5"/>'
    '<text x="40" y="72" class="kf-text kf-bold">Ledger</text>'
    '<rect x="36" y="92" width="298" height="52" rx="10" class="kf-fill-step kf-stroke-step"/>'
    '<text x="52" y="126" class="kf-text">Refund</text>'
    '<text x="318" y="126" text-anchor="end" class="kf-text kf-bold">10.00</text>'
    '<rect x="36" y="160" width="298" height="52" rx="10" fill="none" class="kf-line"'
    ' stroke-width="1.5" stroke-dasharray="6 5"/>'
    '<text x="52" y="194" class="kf-muted">no remainder row</text>'
    '<path d="M336 118 C376 118 386 132 404 134" fill="none" class="kf-stroke-risk"'
    ' stroke-width="3" stroke-dasharray="7 5" marker-end="url(#tip)"/>'
    '<rect x="410" y="84" width="140" height="104" rx="14" class="kf-fill-risk kf-stroke-risk"'
    ' stroke-width="3"/>'
    '<text x="480" y="128" text-anchor="middle" class="kf-text kf-bold">0.004</text>'
    '<text x="480" y="164" text-anchor="middle" class="kf-text-risk kf-bold">dropped</text>'
    '<text x="480" y="228" text-anchor="middle" class="kf-muted">the books differ</text>'
    '<text x="480" y="262" text-anchor="middle" class="kf-muted">by under one unit</text>'
    '</svg>')

# Each call's own drawing: the shape it is drawn in when it arrives drawn, or
# when its thread asks to see it drawn and names no other.
DEMO_SPECS = {
    "c1": {"call": "c1", "shape": "zones", "sources": ["05 §Billing"], "numbered": True,
           "zones": ["Customer", "Refund service", "Ledger"],
           "overview": {"kind": "quadrant",
                        "x": {"name": "precision", "low": "whole units", "high": "to the cent"},
                        "y": {"name": "new work", "low": "none", "high": "a new row"},
                        "points": {"To the cent (Recommended)": {"x": 3, "y": 0},
                                   "To the unit": {"x": 0, "y": 2}}},
           "options": {
               "To the cent (Recommended)": {
                   "nodes": [_node("ask", "Asks for a refund", "person", zone="Customer"),
                             _node("cents", "Cents, as stored", "data", zone="Ledger"),
                             _node("sum", "Works out the amount to 0.01", zone="Refund service"),
                             _node("paid", "Paid in full, to the cent", "outcome",
                                   zone="Customer")],
                   "edges": [_edge("ask", "sum", "refund request"), _edge("cents", "sum", "read"),
                             _edge("sum", "paid", "exact amount")]},
               "To the unit": {
                   "nodes": [_node("ask", "Asks for a refund", "person", zone="Customer"),
                             _node("round", "Rounds to a whole unit", zone="Refund service"),
                             _node("paid", "Paid in whole units", "outcome", zone="Customer"),
                             _node("rest", "Remainder row", "data", zone="Ledger")],
                   "edges": [_edge("ask", "round", "refund request"),
                             _edge("round", "paid", "whole units"),
                             _edge("round", "rest", "the part under one unit", "dashed")]}},
           "notes": ["The ledger stores cents either way."]},
    "c2": {"call": "c2", "shape": "state", "sources": ["06 §Payouts"], "options": {
        "Three times, backing off (Recommended)": {
            "nodes": [_node("fail", "Payout fails", "start"),
                      _node("wait", "Waiting", note="1 min, then 10 min, then 1 h"),
                      _node("try", "Retrying"),
                      _node("paid", "Paid", "outcome"),
                      _node("told", "Support is told", "person")],
            "edges": [_edge("fail", "wait"), _edge("wait", "try", "timer ends"),
                      _edge("try", "paid", "bank answers"),
                      _edge("try", "told", "third retry fails"),
                      _edge("try", "wait", "fails, under 3 tries", "dashed")]},
        "Once": {
            "nodes": [_node("fail", "Payout fails", "start"),
                      _node("wait", "Waiting", note="one minute"),
                      _node("try", "Retrying"),
                      _node("paid", "Paid", "outcome"),
                      _node("told", "Support is told", "person")],
            "edges": [_edge("fail", "wait"), _edge("wait", "try", "timer ends"),
                      _edge("try", "paid", "bank answers"), _edge("try", "told", "fails")]},
        "Until it succeeds": {
            "nodes": [_node("fail", "Payout fails", "start"),
                      _node("wait", "Waiting", note="an hour, every time"),
                      _node("try", "Retrying", "risk", note="nobody is told, however long"),
                      _node("paid", "Paid", "outcome")],
            "edges": [_edge("fail", "wait"), _edge("wait", "try", "timer ends"),
                      _edge("try", "paid", "bank answers"),
                      _edge("try", "wait", "fails", "dashed")]}}},
    "c3": {"call": "c3", "shape": "sequence", "sources": ["05 §Notifications"],
           "actors": [{"name": "Refund service", "kind": "step"},
                      {"name": "Mailer", "kind": "data"},
                      {"name": "App", "kind": "data"},
                      {"name": "SMS gateway", "kind": "decision"},
                      {"name": "Customer", "kind": "person"}],
           "overview": {"kind": "quadrant",
                        "x": {"name": "customers reached", "low": "few", "high": "every customer"},
                        "y": {"name": "cost to send", "low": "free", "high": "per message"},
                        "points": {"Email (Recommended)": {"x": 3, "y": 0},
                                   "In-app": {"x": 1, "y": 0}, "SMS": {"x": 1, "y": 3}}},
           "options": {
               "Email (Recommended)": {"messages": [
                   _msg("Refund service", "Mailer", "send the receipt"),
                   _msg("Mailer", "Customer", "email to the address on file")]},
               "In-app": {"messages": [
                   _msg("Refund service", "App", "queue a banner"),
                   _msg("App", "Customer", "shown at the next sign-in", "dotted")]},
               "SMS": {"messages": [
                   _msg("Refund service", "SMS gateway", "send a text"),
                   _msg("SMS gateway", "SMS gateway", "check consent"),
                   _msg("SMS gateway", "Customer", "text, charged per message")]}}},
    "c4": {"call": "c4", "shape": "svg", "sources": ["05 §Billing"], "options": {
        "In the ledger (Recommended)": {"svg": LEDGER_SVG,
                                        "facts": [_fact("+", "Finance already reads the ledger")]},
        "Nowhere": {"svg": DROPPED_SVG, "facts": [_fact("+", "Nothing extra to write")]}}},
}

# The shapes a thread may name - "draw it as bars" - and each call's drawing in
# it, so every shape, a left-out card and both captions reach the page.
DEMO_SHAPES = {
    "c1": {
        "flow": {"call": "c1", "shape": "flow", "sources": ["05 §Billing"], "numbered": True,
                 "options": {
                     "To the cent (Recommended)": {
                         "nodes": [_node("ask", "Customer asks for a refund", "person"),
                                   _node("ledger", "Ledger stores cents", "data"),
                                   _node("sum", "Amount worked out to 0.01",
                                         note="the ledger already stores cents"),
                                   _node("paid", "Paid in full, to the cent", "outcome")],
                         "edges": [_edge("ask", "sum"), _edge("ledger", "sum", "read as stored"),
                                   _edge("sum", "paid")],
                         "facts": [_fact("+", "Nothing is lost or invented")]},
                     "To the unit": {
                         "nodes": [_node("ask", "Customer asks for a refund", "person"),
                                   _node("round", "Rounded to a whole unit"),
                                   _node("check", "Any part under one unit?", "decision"),
                                   _node("paid", "Paid in whole units", "outcome"),
                                   _node("rest", "Remainder kept in the ledger", "data")],
                         "edges": [_edge("ask", "round"), _edge("round", "check"),
                                   _edge("check", "paid", "no"),
                                   _edge("check", "rest", "yes", "dashed"),
                                   _edge("rest", "paid", "then paid", "dotted")],
                         "facts": [_fact("-", "A refund differs from its charge by under "
                                              "one unit")]}}},
        "bars": {"call": "c1", "shape": "bars", "sources": ["05 §Billing"],
                 "measures": ["exactness", "largest difference a refund", "new ledger rows"],
                 "options": {
                     "To the cent (Recommended)": {"values": [
                         _level(3, "exact to 0.01"), {"value": 0.5, "unit": "cents"},
                         _level(0, "none")]},
                     "To the unit": {"values": [
                         _level(1, "off by under one unit"), {"value": 50, "unit": "cents"},
                         _level(2, "a remainder row each")]}}},
        "facts": {"call": "c1", "shape": "facts", "sources": ["05 §Billing"], "options": {
            "To the cent (Recommended)": {"facts": [
                _fact("+", "Nothing is lost or invented"),
                _fact("=", "The ledger already stores cents")]},
            "To the unit": {"facts": [
                _fact("-", "A refund differs from its charge by under one unit"),
                _fact("+", "Whole numbers on every receipt")]}}},
    },
    "c2": {
        "timeline": {"call": "c2", "shape": "timeline", "sources": ["06 §Payouts"],
                     "marks": ["fails", "1 min", "10 min", "1 h", "each hour after"],
                     "tracks": ["payout", "support"], "options": {
                         "Three times, backing off (Recommended)": {"items": [
                             _item("payout", 0, "payout fails", "risk"),
                             _item("payout", 1, "retry"), _item("payout", 2, "retry"),
                             _item("payout", 3, "retry"),
                             _item("support", 3, "a person is told", "person")]},
                         "Once": {"items": [
                             _item("payout", 0, "payout fails", "risk"),
                             _item("payout", 1, "retry"),
                             _item("support", 1, "a person is told", "person")]},
                         "Until it succeeds": {"items": [
                             _item("payout", 0, "payout fails", "risk"),
                             _item("payout", 3, "retry every hour", to=4)]}}},
    },
    "c3": {
        # In-app is left out: the cited section says nothing of the app's banner.
        "bars": {"call": "c3", "shape": "bars", "sources": ["05 §Notifications"],
                 "measures": ["customers it reaches", "cost to send", "consent needed"],
                 "options": {
                     "Email (Recommended)": {"values": [
                         _level(3, "every address on file"), _level(0, "free"),
                         _level(0, "no")]},
                     "SMS": {"values": [
                         _level(1, "only with consent"), _level(2, "per message"),
                         _level(3, "yes")]}}},
    },
    "c4": {
        "facts": {"call": "c4", "shape": "facts", "sources": ["05 §Billing"], "options": {
            "In the ledger (Recommended)": {"facts": [
                _fact("=", "A remainder row per refund"), _fact("+", "Reconciled monthly")]},
            "Nowhere": {"facts": [
                _fact("-", "The books differ by under one unit a refund")]}}},
    },
}
DEMO_WORDS = (("flow", "flow"), ("bars?", "bars"), ("timeline", "timeline"), ("facts?", "facts"))


def demo_spec(cid, text):
    """The drawing a thread's request to draw a call takes: the shape its words
    name, where the demo has the call in that shape, or the call's own."""
    for word, shape in DEMO_WORDS:
        if re.search(r"\b%s\b" % word, text, re.I) and shape in DEMO_SHAPES.get(cid, {}):
            return DEMO_SHAPES[cid][shape]
    return DEMO_SPECS[cid]


def demo_round(number, ids, drawn=DEMO_DRAWN, specs=None):
    """A canned round: the calls `ids`, each in `drawn` carrying its spec - the
    one in `specs` it was last drawn in, or its own - as a call the person
    asked to see drawn arrives drawn."""
    calls, specs = demo_calls(), specs or {}
    return {"run": DEMO_RUN, "round": number, "named": DEMO_NAMED,
            "calls": [dict(calls[cid], drawing=specs.get(cid, DEMO_SPECS[cid])) if cid in drawn
                      else calls[cid] for cid in ids]}


def demo_asks_to_draw(text):
    """Whether a thread question asks to see its call drawn: the demo's
    stand-in for a session reading the person's words."""
    return re.search(r"\bdraw", text, re.I) is not None


def demo_reply(call, text, drawn=None):
    """A scripted thread answer: an option named is read back, never taken; a
    call just drawn, from `drawn`, its spec, is said to be drawn."""
    asked = text.lower()
    said = []
    if drawn is not None:
        said.append("Drawn from %s: each card now carries its option's drawing. **A drawing "
                    "moves no pick**, and the options' text is authoritative."
                    % ", ".join("`%s`" % source for source in drawn["sources"]))
    for option in call["options"]:
        name = option["label"].replace(RECOMMENDED, "").strip().lower()
        if name and name in asked:
            said.append("That would be `%s`; pick it on the call to answer. **Nothing said in "
                        "a thread is recorded as an answer.**" % option["label"])
            break
    if said:
        return "\n\n".join(said + ["This is the demo's scripted reply."])
    star = call["options"][0]
    return ("This is the demo's scripted reply. In a preflight the session answers here, and "
            "the call stays open: **only its pick, Other and note answer it**.\n\n"
            "The ⭐ is `%s`, because %s." % (star["label"], star["why"]))


def demo_session(address, page_url, out, pause=0.6):
    """The session's side of the demo, scripted, through the same commands a
    session runs: round 1 with one call drawn from the start, a canned reply to
    every question - a question asking to see its call drawn drawn first, with
    `draw`, in the shape its words name where the demo has one, then answered -
    and every submission recorded under ids made up on the spot. A call whose
    note asks something is not yet answered, so it is asked again in the next
    round, as a preflight asks it, and drawn again, as it was last drawn, if it
    was drawn. Nothing is written anywhere."""
    calls = demo_calls()
    rounds = [list(ids) for ids in DEMO_ROUNDS]
    drawn, specs = set(DEMO_DRAWN), {}
    made_up = {"D": 0, "Q": 0}
    number = [1]

    def a_round(ids):
        return demo_round(number[0], ids, drawn, specs)

    try:
        post(address, "round", a_round(rounds.pop(0)))
        while True:
            status, answer = post(address, "wait", {"hold": WAIT_HOLD}, timeout=WAIT_HOLD + 30)
            if status != 200 or answer.get("ended"):
                return
            for event in answer.get("events", []):
                time.sleep(pause)
                if event["kind"] == "ask":
                    cid, spec = event["call"], None
                    if demo_asks_to_draw(event["text"]):
                        asked = demo_spec(cid, event["text"])
                        drew, _ = post(address, "draw", {"call": cid, "spec": asked})
                        if drew == 200:
                            drawn.add(cid)
                            specs[cid] = spec = asked
                    post(address, "reply", {"call": cid,
                                            "text": demo_reply(calls[cid], event["text"], spec)})
                elif event["kind"] == "idle":
                    out.write("the page seems closed - it is at %s\n" % page_url)
                    out.flush()
                elif event["kind"] == "submit":
                    again, records = [], []
                    for given in event["answers"]:
                        if not given.get("open") and given["note"].strip().endswith("?"):
                            again.append(given["call"])
                            post(address, "reply", {"call": given["call"], "text":
                                 "Your note asks something, so the call is not answered "
                                 "yet: it comes back in the next round."})
                            continue
                        letter = "Q" if given.get("open") else "D"
                        made_up[letter] += 1
                        records.append([given["call"], "%s-%d" % (letter, made_up[letter])])
                    if records:
                        post(address, "recorded", {"records": records})
                    ids = again + (rounds.pop(0) if rounds else [])
                    if ids:
                        number[0] += 1
                        post(address, "round", a_round(ids))
                    else:
                        out.write("every call is recorded - Ctrl+C ends the demo\n")
                        out.flush()
    except Unreachable:
        return


def cmd_demo(args):
    try:
        server = PageServer(Interview(), args.port)
    except OSError as why:
        return _fail("cannot listen on %s:%d (%s) - --port never scans; leave it out for a "
                     "port the system assigns" % (HOST, args.port, why.__class__.__name__))
    sys.stdout.write("demo - a canned round with scripted replies; nothing is recorded, "
                     "and Ctrl+C ends it\n")
    session = threading.Thread(target=demo_session, args=(
        (HOST, server.port, server.session_token), server.page_url, sys.stdout))
    session.daemon = True
    session.start()
    return run(server, sys.stdout, not args.no_open)


def build_parser():
    p = argparse.ArgumentParser(prog=PROG, description=__doc__.split("\n")[0])
    p.add_argument("--server", metavar="ADDRESS",
                   help="the session's address `serve` printed - before the command")
    sub = p.add_subparsers(dest="command")
    s = sub.add_parser("serve", help="start the page server for one preflight, and print "
                                     "the page's URL and the session's address")
    s.add_argument("--port", type=int, default=0,
                   help="a port to listen on, failing if it is taken - never scanned "
                        "(default: one the system assigns)")
    s.add_argument("--no-open", action="store_true",
                   help="print the URL and open no browser")
    m = sub.add_parser("demo", help="serve a canned round, one call drawn, with scripted "
                                    "replies - a call drawn when its thread asks - to check "
                                    "the page without a preflight")
    m.add_argument("--port", type=int, default=0,
                   help="a port to listen on, failing if it is taken - never scanned")
    m.add_argument("--no-open", action="store_true",
                   help="print the URL and open no browser")
    r = sub.add_parser("round", help="post a round from a UTF-8 file of JSON")
    r.add_argument("file")
    w = sub.add_parser("wait", help="every pending event, one JSON object a line - "
                                    "waiting until there is one")
    w.add_argument("--within", type=int, metavar="SECONDS",
                   help="return with no event after this many seconds")
    y = sub.add_parser("reply", help="answer in a call's thread, from a UTF-8 file")
    y.add_argument("call")
    y.add_argument("file")
    d = sub.add_parser("draw", help="turn a shown call's cards drawn, from a spec in a UTF-8 "
                                    "file - replacing a drawing it has; it answers no "
                                    "request, and `reply` does")
    d.add_argument("call")
    d.add_argument("file")
    c = sub.add_parser("recorded", help="mark sent calls recorded, with their ids")
    c.add_argument("pairs", nargs="+", metavar="CALL ID")
    sub.add_parser("stop", help="stop the page server; the page says the preflight ended")
    return p


SESSION = {"round": cmd_round, "wait": cmd_wait, "reply": cmd_reply, "draw": cmd_draw,
           "recorded": cmd_recorded, "stop": cmd_stop}
LOCAL = {"serve": cmd_serve, "demo": cmd_demo}


def _usage(message):
    sys.stderr.write("%s: %s\n" % (PROG, message))
    return 2


def main(argv=None):
    _utf8_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in LOCAL:
        if args.server is not None:
            return _usage("%s takes no --server" % args.command)
        if not 0 <= args.port <= 65535:
            return _usage("--port is 1 to 65535, or 0 for one the system assigns")
        return LOCAL[args.command](args)
    if args.command not in SESSION:
        parser.print_help()
        return 2
    if args.server is None:
        return _usage("%s needs --server <address>, before the command" % args.command)
    address = parse_address(args.server)
    if address is None:
        return _usage("--server is not an address serve printed - "
                      "http://127.0.0.1:<port>/<token>")
    if args.command == "wait" and args.within is not None and args.within < 1:
        return _usage("--within is a whole number of seconds from 1")
    try:
        return SESSION[args.command](args, address)
    except Refused as refusal:
        return _fail(str(refusal))
    except Unreachable as why:
        return _fail(str(why))


if __name__ == "__main__":
    sys.exit(main())
