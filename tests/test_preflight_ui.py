"""Tests for scripts/preflight_ui.py - the preflight page server.

What these hold it to. The listener: 127.0.0.1 alone; two tokens, neither
reaching the other's routes and a request carrying neither answered 404; a Host
other than 127.0.0.1 or localhost refused; no cross-origin header ever sent,
and a write that is not JSON - all a page on another origin can send unasked -
refused. The interview: picks held by the server, so a reload or a second tab
sees them; an answer leaving only in a submission, and nothing said in a thread
moving a pick; a call reading recorded only once its ids are posted; a round
that breaks a picker rule refused, naming the call, and never shown; a call's
drawing carried in the round and checked with it, `draw` turning a shown call's
cards drawn and answering no request, nothing the page sends asking for a
drawing, and a call asked again keeping no drawing of its old options; `idle`
once per absence; the server's end after thirty minutes with no word from the
session, a pending `wait` counting as word. The commands: what `serve` prints,
a taken --port failing, a hand-over file read as UTF-8, and nothing written.

Every server here binds 127.0.0.1 at a port the system assigns, opens no
browser, and is stopped by the test that started it.
"""

import contextlib
import copy
import io
import json
import os
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import preflight_ui as ui  # noqa: E402

SCRIPT = os.path.join(ROOT, "scripts", "preflight_ui.py")

STAR = "To the cent (Recommended)"
OTHER = "To the unit"


def a_call(cid="c1", **changes):
    call = {
        "id": cid, "header": "Rounding", "question": "How do refunds round?",
        "tasks": ["4.2", "4.3"], "found": "a choice 4.2 leaves open",
        "cites": ["05 §Billing", "08 §Decisions"], "multi": False,
        "options": [
            {"label": STAR, "description": "Exact to the cent.", "star": True,
             "why": "The ledger stores cents."},
            {"label": OTHER, "description": "Whole units only."},
        ],
    }
    call.update(changes)
    return call


def a_round(number=1, calls=None, **changes):
    data = {"run": "--phase 4", "round": number,
            "calls": calls if calls is not None else [a_call()],
            "named": [{"kind": "consent", "text": "the deploy to staging", "task": "4.6"},
                      {"kind": "user-gate", "text": "e2e", "task": "4.5"}]}
    data.update(changes)
    return data


LANES = {
    "call": "c1", "shape": "lanes", "sources": ["05 §Billing"],
    "lanes": [{"option": STAR, "steps": ["refund requested", "rounded to 0.01"]},
              {"option": OTHER, "steps": ["refund requested", "rounded to 1"]}],
}
LANES_NOTED = dict(LANES, notes=["The ledger stores cents either way."])


class Clock(object):
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def interview(**limits):
    clock = Clock()
    return ui.Interview(clock=clock, **limits), clock


# -- a round -------------------------------------------------------------------

class RoundCheckTest(unittest.TestCase):

    def refused(self, data, *needles, **context):
        with self.assertRaises(ui.Refused) as caught:
            ui.check_round(data, **context)
        for needle in needles:
            self.assertIn(needle, str(caught.exception))
        return str(caught.exception)

    def options(self, *options):
        return a_round(calls=[a_call("c2", options=list(options))])

    def test_the_reference_round_is_accepted(self):
        checked = ui.check_round(a_round())
        self.assertEqual([c["id"] for c in checked["calls"]], ["c1"])
        self.assertEqual(checked["calls"][0]["options"][0]["why"], "The ledger stores cents.")
        self.assertEqual([n["kind"] for n in checked["named"]], ["consent", "user-gate"])

    def test_a_call_with_no_star_is_refused_naming_it(self):
        self.refused(self.options({"label": "A", "description": "a"},
                                  {"label": "B", "description": "b"}), "call c2", "no ⭐")

    def test_two_stars_are_refused(self):
        self.refused(self.options(
            {"label": "A (Recommended)", "description": "a", "star": True, "why": "w"},
            {"label": "B (Recommended)", "description": "b", "star": True, "why": "w"}),
            "call c2", "2 ⭐")

    def test_a_star_not_first_is_refused(self):
        self.refused(self.options(
            {"label": "A", "description": "a"},
            {"label": "B (Recommended)", "description": "b", "star": True, "why": "w"}),
            "call c2", "goes first")

    def test_a_star_without_its_reason_is_refused(self):
        self.refused(self.options(
            {"label": "A (Recommended)", "description": "a", "star": True},
            {"label": "B", "description": "b"}), "call c2", "no reason")

    def test_the_star_label_ends_recommended_and_no_other_does(self):
        self.refused(self.options(
            {"label": "A", "description": "a", "star": True, "why": "w"},
            {"label": "B", "description": "b"}), "call c2", "(Recommended)")
        self.refused(self.options(
            {"label": "A (Recommended)", "description": "a", "star": True, "why": "w"},
            {"label": "B (Recommended)", "description": "b"}), "call c2", "only the ⭐")

    def test_fewer_than_two_or_more_than_four_options_are_refused(self):
        star = {"label": "A (Recommended)", "description": "a", "star": True, "why": "w"}
        self.refused(self.options(star), "call c2", "1 options")
        more = [star] + [{"label": "O%d" % i, "description": "o"} for i in range(4)]
        self.refused(self.options(*more), "call c2", "5 options")

    def test_a_shape_past_its_limits_is_refused_never_cut(self):
        self.refused(a_round(calls=[a_call("c3", header="x" * 13)]), "call c3", "12")
        long = "x" * 49 + " (Recommended)"
        self.assertEqual(len(long), 63)
        self.refused(self.options(
            {"label": long, "description": "a", "star": True, "why": "w"},
            {"label": "B", "description": "b"}), "call c2", "60")

    def test_a_malformed_call_is_refused_naming_it(self):
        self.refused(a_round(calls=[a_call("c4", stars=1)]), "call c4", "no key stars")
        broken = a_call("c5")
        del broken["question"]
        self.refused(a_round(calls=[broken]), "call c5", "question")
        self.refused(a_round(calls=[a_call("c6", tasks=[])]), "call c6", "tasks")
        self.refused(a_round(calls=[a_call("c7"), a_call("c7")]), "call c7", "twice")
        self.refused(a_round(calls=[a_call("c8", header="a\x07b")]), "call c8", "control")

    def test_a_call_already_recorded_is_never_asked_again(self):
        self.refused(a_round(), "call c1", "recorded already", recorded={"c1"})

    def test_one_run_and_rounds_in_order(self):
        self.refused(a_round(run="--phase 5"), "--phase 4", run="--phase 4")
        self.refused(a_round(2), "not past round 2", after=2)
        self.refused(a_round(calls=[]), "no call")

    def test_named_holds_consents_and_user_gates_only(self):
        self.refused(a_round(named=[{"kind": "choice", "text": "x", "task": "4.1"}]),
                     "named 1", "neither consent nor user-gate")

    def test_a_call_may_carry_its_drawing_checked_with_the_round(self):
        checked = ui.check_round(a_round(calls=[a_call("c1", drawing=copy.deepcopy(LANES)),
                                                a_call("c2")]))
        first, second = checked["calls"]
        self.assertEqual([card["option"] for card in first["drawing"]["cards"]], [STAR, OTHER])
        self.assertIn("caption", first["drawing"])
        self.assertIsNone(second["drawing"])

    def test_a_refused_drawing_refuses_the_round_naming_the_call(self):
        dropped = dict(copy.deepcopy(LANES), call="c2", lanes=LANES["lanes"][:1])
        uncited = dict(copy.deepcopy(LANES), call="c2", sources=["07 §Threats"])
        wide = dict(copy.deepcopy(LANES), call="c2", width=600)
        cases = ((dropped, "missing"), (uncited, "not among the call's cites"),
                 (dict(copy.deepcopy(LANES)), "for call 'c1'"), (wide, "no key width"),
                 (None, "not an object"), ("lanes", "not an object"))
        for drawing, says in cases:
            with self.subTest(says):
                message = self.refused(a_round(calls=[a_call("c1"),
                                                      a_call("c2", drawing=drawing)]),
                                       "call c2", says)
                self.assertTrue(message.startswith("call c2:"), message)


# -- the interview -------------------------------------------------------------

class InterviewTest(unittest.TestCase):

    def setUp(self):
        self.iv, self.clock = interview()
        self.iv.post_round(a_round(calls=[
            a_call("c1"),
            a_call("c2", header="Retries"),
            a_call("c3", header="Notices", multi=True, options=[
                {"label": "Email (Recommended)", "description": "e", "star": True,
                 "why": "every customer has one"},
                {"label": "In-app", "description": "i"},
                {"label": "SMS", "description": "s"}]),
        ]))

    def view(self):
        return self.iv.state(-1, 0)

    def round_call(self, cid, view=None):
        view = view or self.view()
        for call in view["rounds"][-1]["calls"]:
            if call["id"] == cid:
                return call
        raise AssertionError("no call %s in the round" % cid)

    def test_picks_are_held_by_the_server_for_every_tab_and_reload(self):
        self.iv.pick("c1", [OTHER], None, "for now")
        first, second = self.view(), self.view()      # two tabs, or one reloaded
        for view in (first, second):
            self.assertEqual(self.round_call("c1", view)["pick"],
                             {"picked": [OTHER], "other": None, "note": "for now"})
            self.assertEqual(self.round_call("c1", view)["state"], "picked")
            self.assertEqual(self.round_call("c2", view)["state"], "open")

    def test_an_answer_leaves_only_in_a_submission(self):
        self.iv.pick("c1", [OTHER], None, "a note")
        self.iv.pick("c3", ["SMS"], "Push, later", "")
        self.assertEqual(self.iv.take_events(0)[0], [])
        self.iv.ask("c2", "What does option 2 cost?")
        events, _ = self.iv.take_events(0)
        self.assertEqual(events, [{"seq": 1, "kind": "ask", "call": "c2",
                                   "text": "What does option 2 cost?"}])
        self.iv.submit(1, False)
        events, _ = self.iv.take_events(0)
        self.assertEqual(events[0]["kind"], "submit")
        self.assertEqual(events[0]["answers"][0],
                         {"call": "c1", "picked": [OTHER], "other": None, "note": "a note"})
        self.assertEqual(events[0]["answers"][2],
                         {"call": "c3", "picked": ["SMS"], "other": "Push, later", "note": ""})

    def test_nothing_said_in_a_thread_moves_a_pick(self):
        self.iv.pick("c1", [STAR], None, "")
        self.iv.ask("c1", "Go with the second one, but cap it at 50.")
        self.iv.ask("c2", "The unit one, please.")
        self.iv.take_events(0)
        self.iv.reply("c1", "That would be `To the unit`; pick it on the call to answer.")
        self.iv.reply("c2", "That would be `To the unit`; pick it on the call to answer.")
        view = self.view()
        self.assertEqual(self.round_call("c1", view)["pick"]["picked"], [STAR])
        self.assertEqual(self.round_call("c2", view)["state"], "open")
        self.iv.submit(1, False)
        answers = self.iv.take_events(0)[0][0]["answers"]
        self.assertEqual(answers[0]["picked"], [STAR])
        self.assertEqual(answers[1], {"call": "c2", "picked": [], "other": None, "note": "",
                                      "open": True})

    def test_a_request_reads_sent_then_with_the_session_then_answered(self):
        self.iv.ask("c1", "Can I see it drawn?")
        self.assertEqual(self.view()["calls"]["c1"]["thread"][0]["state"], "sent")
        self.iv.take_events(0)
        self.assertEqual(self.view()["calls"]["c1"]["thread"][0]["state"], "with the session")
        self.iv.draw("c1", copy.deepcopy(LANES))
        call = self.view()["calls"]["c1"]
        self.assertEqual(call["thread"][0]["state"], "with the session",
                         "draw answered the thread's request")
        self.assertTrue(call["drawing"]["cards"][0]["svg"].startswith("<svg"))
        self.iv.reply("c1", "Drawn: each **card** carries its lane.")
        call = self.view()["calls"]["c1"]
        self.assertEqual(call["thread"][0]["state"], "answered")
        self.assertEqual(call["thread"][1], {"from": "session",
                                             "html": "<p>Drawn: each <strong>card</strong> "
                                                     "carries its lane.</p>"})
        self.assertNotIn("draw", call)

    def test_nothing_the_page_sends_asks_for_a_drawing(self):
        self.assertFalse(hasattr(self.iv, "ask_drawing"))
        self.iv.ask("c1", "Draw it, and go with the second.")
        self.iv.pick("c2", [OTHER], None, "")
        self.iv.submit(1, False)
        self.assertEqual([e["kind"] for e in self.iv.take_events(0)[0]], ["ask", "submit"])

    def test_a_call_named_in_the_words_arrives_drawn(self):
        iv, _ = interview()
        iv.post_round(a_round(calls=[a_call("c1", drawing=copy.deepcopy(LANES_NOTED)),
                                     a_call("c2", header="Retries")]))
        calls = iv.state(-1, 0)["calls"]
        drawing = calls["c1"]["drawing"]
        self.assertEqual([card["option"] for card in drawing["cards"]], [STAR, OTHER])
        for card in drawing["cards"]:
            self.assertTrue(card["svg"].startswith("<svg"))
            self.assertIn('aria-label="%s"' % card["option"], card["svg"])
        self.assertEqual(drawing["notes"], LANES_NOTED["notes"])
        self.assertEqual(drawing["caption"],
                         "drawn from 05 §Billing — the options' text is authoritative")
        self.assertIsNone(calls["c2"]["drawing"], "a call nobody named was drawn")

    def test_draw_on_a_drawn_call_replaces_it_and_moves_nothing_the_controls_hold(self):
        self.iv.pick("c3", ["SMS", "In-app"], "Push", "only if cheap")
        lanes = {"call": "c3", "shape": "lanes", "sources": ["05 §Billing"], "lanes": [
            {"option": label, "steps": ["sent"]} for label in ("Email (Recommended)",
                                                               "In-app", "SMS")]}
        self.iv.draw("c3", lanes)
        self.assertEqual(self.view()["calls"]["c3"]["drawing"]["shape"], "lanes")
        grid = {"call": "c3", "shape": "grid", "sources": ["05 §Billing"], "axes": ["cost"],
                "columns": {"Email (Recommended)": [{"text": "free", "level": 3}],
                            "In-app": [{"text": "free", "level": 3}],
                            "SMS": [{"text": "per message", "level": 0}]}}
        self.iv.draw("c3", grid)
        view = self.view()
        self.assertEqual(view["calls"]["c3"]["drawing"]["shape"], "grid")
        self.assertEqual(self.round_call("c3", view)["pick"],
                         {"picked": ["In-app", "SMS"], "other": "Push", "note": "only if cheap"})
        self.assertEqual([o["label"] for o in view["calls"]["c3"]["options"]],
                         ["Email (Recommended)", "In-app", "SMS"])

    def test_only_a_call_on_the_page_is_drawn(self):
        with self.assertRaises(ui.Refused) as caught:
            self.iv.draw("c9", copy.deepcopy(LANES))
        self.assertEqual(caught.exception.status, 404)
        self.iv.submit(1, False)
        with self.assertRaises(ui.Refused) as caught:
            self.iv.draw("c1", copy.deepcopy(LANES))
        self.assertEqual(caught.exception.status, 409)
        self.assertIn("call c1", str(caught.exception))
        self.assertIsNone(self.view()["calls"]["c1"]["drawing"])

    def test_a_call_asked_again_keeps_no_drawing_of_options_it_no_longer_has(self):
        self.iv.draw("c2", dict(copy.deepcopy(LANES), call="c2"))
        self.iv.submit(1, False)
        options = [{"label": "To the cent, capped (Recommended)", "description": "Capped.",
                    "star": True, "why": "The cap holds."},
                   {"label": OTHER, "description": "Whole units only."}]
        self.iv.post_round(a_round(2, calls=[a_call("c2", options=options)]))
        self.assertIsNone(self.view()["calls"]["c2"]["drawing"])
        old = dict(copy.deepcopy(LANES), call="c2")
        with self.assertRaises(ui.Refused):
            self.iv.draw("c2", old)                     # the options it no longer has
        self.iv.submit(2, False)
        fresh = {"call": "c2", "shape": "lanes", "sources": ["05 §Billing"], "lanes": [
            {"option": options[0]["label"], "steps": ["rounded to 0.01", "capped"]},
            {"option": OTHER, "steps": ["rounded to 1"]}]}
        self.iv.post_round(a_round(3, calls=[a_call("c2", options=options, drawing=fresh)]))
        drawing = self.view()["calls"]["c2"]["drawing"]
        self.assertEqual([card["option"] for card in drawing["cards"]],
                         [options[0]["label"], OTHER])

    def test_take_every_star_fills_only_what_is_not_picked(self):
        self.iv.pick("c1", [OTHER], None, "")
        self.iv.pick("c3", [], None, "only if cheap?")
        self.iv.submit(1, True)
        event = self.iv.take_events(0)[0][0]
        self.assertIs(event["took_stars"], True)
        self.assertEqual([a["picked"] for a in event["answers"]],
                         [[OTHER], [STAR], ["Email (Recommended)"]])
        self.assertEqual(event["answers"][2]["note"], "only if cheap?")
        self.assertFalse(any(a.get("open") for a in event["answers"]))
        self.assertEqual({c["state"] for c in self.view()["rounds"][0]["calls"]}, {"sent"})

    def test_a_call_reads_recorded_only_after_its_ids_are_posted(self):
        with self.assertRaises(ui.Refused) as caught:
            self.iv.recorded([["c1", "D-12"]])
        self.assertIn("not been sent", str(caught.exception))
        self.iv.submit(1, False)
        self.assertEqual(self.round_call("c1")["state"], "sent")
        self.iv.recorded([["c1", "D-12"], ["c2", "Q-3"]])
        self.assertEqual((self.round_call("c1")["state"], self.round_call("c1")["ids"]),
                         ("recorded", ["D-12"]))
        self.assertEqual(self.round_call("c3")["state"], "sent")
        for pair in (["c3", "X-1"], ["c9", "D-1"], ["c3", "D-0"]):
            with self.assertRaises(ui.Refused):
                self.iv.recorded([pair])

    def test_a_round_waits_for_the_one_on_the_page(self):
        with self.assertRaises(ui.Refused) as caught:
            self.iv.post_round(a_round(2, calls=[a_call("c4")]))
        self.assertEqual(caught.exception.status, 409)
        self.iv.submit(1, False)
        self.iv.recorded([["c1", "D-12"]])
        with self.assertRaises(ui.Refused):
            self.iv.post_round(a_round(2, calls=[a_call("c1")]))     # recorded already
        self.iv.post_round(a_round(2, calls=[a_call("c2"), a_call("c4")]))
        view = self.view()
        self.assertEqual(view["current"], 2)
        self.assertEqual(self.round_call("c2", view)["state"], "open")
        self.assertEqual([c.get("again") for c in view["rounds"][0]["calls"]], [None, 2, None])

    def test_a_refused_round_is_never_shown(self):
        iv, _ = interview()
        before = iv.state(-1, 0)
        with self.assertRaises(ui.Refused):
            iv.post_round(a_round(calls=[a_call("c1", options=[])]))
        after = iv.state(-1, 0)
        self.assertEqual((after["rounds"], after["calls"], after["version"]),
                         ([], {}, before["version"]))

    def test_a_pick_is_one_of_the_calls_own_options(self):
        cases = [("c1", ["Something else"], None, ""),
                 ("c1", [STAR, OTHER], None, ""),
                 ("c1", [STAR], "my own", ""),
                 ("c1", [], "x" * (ui.ASK_CHARS + 1), ""),
                 ("c1", [], None, "x" * (ui.ASK_CHARS + 1))]
        for call, picked, other, note in cases:
            with self.assertRaises(ui.Refused):
                self.iv.pick(call, picked, other, note)
        self.iv.pick("c3", ["SMS", "In-app"], "Push", "")
        self.assertEqual(self.round_call("c3")["pick"]["picked"], ["In-app", "SMS"])
        self.iv.submit(1, False)
        with self.assertRaises(ui.Refused) as caught:
            self.iv.pick("c1", [STAR], None, "")
        self.assertEqual(caught.exception.status, 409)
        with self.assertRaises(ui.Refused):
            self.iv.submit(1, False)

    def test_thread_text_has_its_limits(self):
        self.iv.ask("c1", "x" * ui.ASK_CHARS)
        self.iv.reply("c1", "y" * ui.REPLY_CHARS)
        for act in (lambda: self.iv.ask("c1", "x" * (ui.ASK_CHARS + 1)),
                    lambda: self.iv.ask("c1", "   "),
                    lambda: self.iv.reply("c1", "y" * (ui.REPLY_CHARS + 1)),
                    lambda: self.iv.ask("c9", "which call?")):
            with self.assertRaises(ui.Refused):
                act()

    def test_a_drawing_is_exactly_the_calls_options(self):
        dropped = copy.deepcopy(LANES)
        dropped["lanes"] = dropped["lanes"][:1]
        uncited = dict(copy.deepcopy(LANES), sources=["07 §Threats"])
        for spec in (dropped, uncited, dict(copy.deepcopy(LANES), call="c2"), None):
            with self.assertRaises(ui.Refused) as caught:
                self.iv.draw("c1", spec)
            self.assertIn("call c1", str(caught.exception))
        self.assertIsNone(self.view()["calls"]["c1"]["drawing"])

    def test_idle_fires_once_per_absence(self):
        iv, clock = self.iv, self.clock
        clock.now += ui.IDLE_AFTER - 1
        iv.tick()
        self.assertEqual(iv.take_events(0)[0], [])
        clock.now += 1
        iv.tick()
        self.assertEqual([e["kind"] for e in iv.take_events(0)[0]], ["idle"])
        clock.now += ui.IDLE_AFTER * 3
        iv.tick()
        self.assertEqual(iv.take_events(0)[0], [], "a second idle in the same absence")
        iv.state(-1, 0)                               # a tab polls
        clock.now += ui.IDLE_AFTER - 1
        iv.tick()
        self.assertEqual(iv.take_events(0)[0], [])
        clock.now += 1
        iv.tick()
        self.assertEqual([e["kind"] for e in iv.take_events(0)[0]], ["idle"])

    def test_thirty_minutes_without_the_session_ends_it(self):
        iv, clock = self.iv, self.clock
        clock.now += ui.EXPIRE_AFTER - 1
        iv.state(-1, 0)                               # the page is no word from the session
        iv.tick()
        self.assertIsNone(iv.ended)
        clock.now += 1
        iv.tick()
        view = iv.state(-1, 0)
        self.assertEqual(view["ended"], "expired")
        self.assertIn("30 minutes", view["why"])
        self.assertTrue(iv.finished.is_set())
        with self.assertRaises(ui.Refused) as caught:
            iv.pick("c1", [STAR], None, "")
        self.assertEqual(caught.exception.status, 410)

    def test_a_pending_wait_is_word_from_the_session(self):
        iv, clock = self.iv, self.clock
        waiting = threading.Thread(target=iv.take_events, args=(0.5,))
        waiting.start()
        try:
            deadline = time.monotonic() + 5
            while not iv.waits and time.monotonic() < deadline:
                time.sleep(0.01)
            clock.now += ui.EXPIRE_AFTER * 2
            iv.tick()
            self.assertIsNone(iv.ended, "a server with a pending wait ended")
        finally:
            waiting.join(5)
        clock.now += ui.EXPIRE_AFTER
        iv.tick()
        self.assertEqual(iv.ended, "expired")

    def test_a_polling_tab_hears_the_end(self):
        heard = {}
        since = self.view()["version"]
        tab = threading.Thread(target=lambda: heard.update(self.iv.state(since, 10)))
        tab.start()
        time.sleep(0.05)
        started = time.monotonic()
        self.iv.stop()
        tab.join(5)
        self.assertLess(time.monotonic() - started, 2)
        self.assertEqual(heard["ended"], "stopped")


class ReplyMarkupTest(unittest.TestCase):

    def test_a_reply_is_text_with_three_formats_and_nothing_else(self):
        out = ui.reply_html("<script>alert(1)</script> **bold** `<b>x</b>`\nline two"
                            "\n\n<img src=x onerror=alert(1)>")
        self.assertNotIn("<script", out)
        self.assertNotIn("<img", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertIn("<strong>bold</strong>", out)
        self.assertIn("<code>&lt;b&gt;x&lt;/b&gt;</code>", out)
        self.assertEqual(set(re.findall(r"</?([a-z]+)", out)), {"p", "strong", "code", "br"})
        self.assertEqual(out.count("<p>"), 2)

    def test_markup_inside_code_stays_literal(self):
        self.assertEqual(ui.reply_html("`**not bold**`"), "<p><code>**not bold**</code></p>")


# -- the listener --------------------------------------------------------------

def http(port, method, path, body=None, headers=None, host=True, content_type=True):
    """One request, written by hand so every header is the test's to choose."""
    lines = ["%s %s HTTP/1.1" % (method, path)]
    if host is True:
        lines.append("Host: 127.0.0.1:%d" % port)
    elif host:
        lines.extend("Host: %s" % h for h in (host if isinstance(host, list) else [host]))
    raw = b""
    if body is not None:
        raw = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        if content_type is True:
            lines.append("Content-Type: application/json")
        elif content_type:
            lines.append("Content-Type: %s" % content_type)
        lines.append("Content-Length: %d" % len(raw))
    for name, value in (headers or {}).items():
        lines.append("%s: %s" % (name, value))
    lines.append("Connection: close")
    with socket.create_connection(("127.0.0.1", port), timeout=10) as sock:
        sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode("latin-1") + raw)
        chunks = []
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
    head, _, payload = b"".join(chunks).partition(b"\r\n\r\n")
    head = head.decode("latin-1").split("\r\n")
    received = [tuple(part.strip() for part in line.split(":", 1)) for line in head[1:]]
    return int(head[0].split()[1]), [(k.lower(), v) for k, v in received], payload


def as_json(payload):
    return json.loads(payload.decode("utf-8"))


class Served(object):
    """A page server in this process, on a port the system assigns."""

    def __init__(self, **limits):
        self.interview = ui.Interview(**limits)
        self.server = ui.PageServer(self.interview, 0)
        self.port = self.server.port
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={"poll_interval": 0.05})
        self.thread.daemon = True
        self.thread.start()

    def page(self, method, route, body=None, **kw):
        return http(self.port, method, "/%s/%s" % (self.server.page_token, route), body, **kw)

    def session(self, route, body=None, **kw):
        return http(self.port, "POST", "/%s/%s" % (self.server.session_token, route),
                    {} if body is None else body, **kw)

    def close(self):
        self.interview.stop()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)


class ListenerTest(unittest.TestCase):

    def setUp(self):
        self.served = Served()
        self.addCleanup(self.served.close)

    def test_it_binds_127_0_0_1_alone_at_a_port_the_system_assigns(self):
        host, port = self.served.server.socket.getsockname()[:2]
        self.assertEqual(host, "127.0.0.1")
        self.assertNotEqual(port, 0)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                ui.main(["serve", "--host", "0.0.0.0", "--no-open"])
        self.assertEqual(caught.exception.code, 2, "serve took a host to bind")

    def test_two_tokens_unguessable_and_apart(self):
        server, other = self.served.server, Served()
        self.addCleanup(other.close)
        tokens = {server.page_token, server.session_token,
                  other.server.page_token, other.server.session_token}
        self.assertEqual(len(tokens), 4)
        for token in tokens:
            self.assertRegex(token, r"^[A-Za-z0-9_-]{40,}$")

    def test_a_request_carrying_neither_token_is_404(self):
        for path in ("/", "/favicon.ico", "/%s/state" % secrets.token_urlsafe(32),
                     "/%s/" % self.served.server.page_token[:-1]):
            self.assertEqual(http(self.served.port, "GET", path)[0], 404, path)
        stranger = "/%s/round" % secrets.token_urlsafe(32)
        self.assertEqual(http(self.served.port, "POST", stranger, a_round())[0], 404)
        self.assertEqual(self.served.interview.rounds, [])

    def test_the_page_token_reaches_no_session_command(self):
        for route in ("round", "wait", "reply", "draw", "recorded", "stop"):
            status = self.served.page("POST", route, a_round())[0]
            self.assertEqual(status, 404, route)
        self.assertEqual(self.served.interview.rounds, [])
        self.assertIsNone(self.served.interview.ended)
        self.assertEqual(self.served.session("round", a_round())[0], 200)
        # The page posts picks, thread questions and the submission - and
        # nothing that draws, or asks for a drawing.
        self.assertEqual(self.served.page("POST", "draw", {"call": "c1", "spec": LANES})[0], 404)
        self.assertEqual(self.served.page("POST", "draw", {"call": "c1"})[0], 404)
        self.assertIsNone(self.served.interview.calls["c1"]["drawing"])
        self.assertEqual(self.served.interview.take_events(0)[0], [])
        self.assertEqual(sorted(route for who, method, route in ui.ROUTES
                                if who == "page" and method == "POST"),
                         ["ask", "pick", "submit"])

    def test_a_round_carrying_a_drawing_arrives_drawn(self):
        status = self.served.session("round", a_round(calls=[a_call(
            "c1", drawing=copy.deepcopy(LANES_NOTED))]))[0]
        self.assertEqual(status, 200)
        drawing = as_json(self.served.page("GET", "state?hold=0")[2])["calls"]["c1"]["drawing"]
        self.assertEqual([card["option"] for card in drawing["cards"]], [STAR, OTHER])
        self.assertEqual(drawing["notes"], LANES_NOTED["notes"])
        self.assertTrue(drawing["caption"].startswith("drawn from 05 §Billing"))

    def test_the_session_token_reaches_no_page_route(self):
        self.served.session("round", a_round())
        status = http(self.served.port, "GET", "/%s/state" % self.served.server.session_token)[0]
        self.assertEqual(status, 404)
        for route, body in (("pick", {"call": "c1", "picked": [STAR]}),
                            ("ask", {"call": "c1", "text": "?"}),
                            ("submit", {"round": 1})):
            self.assertEqual(self.served.session(route, body)[0], 404, route)
        self.assertEqual(self.served.interview.picks["c1"]["picked"], [])

    def test_a_host_other_than_its_own_is_refused(self):
        self.served.session("round", a_round())
        for host in ("evil.example", "evil.example:%d" % self.served.port,
                     "127.0.0.1.evil.example", "localhost.evil.example:80", "[::1]:80",
                     "127.0.0.1:abc", ["127.0.0.1", "evil.example"], None):
            self.assertEqual(self.served.page("GET", "state?hold=0", host=host)[0], 403,
                             host)
        pick = {"call": "c1", "picked": [OTHER]}
        self.assertEqual(self.served.page("POST", "pick", pick, host="evil.example")[0], 403)
        self.assertEqual(self.served.interview.picks["c1"]["picked"], [])
        for host in ("localhost:1", "127.0.0.1", "LOCALHOST:%d" % self.served.port):
            self.assertEqual(self.served.page("GET", "state?hold=0", host=host)[0], 200, host)

    def test_no_cross_origin_header_is_ever_sent(self):
        origin = {"Origin": "http://evil.example"}
        responses = [
            self.served.page("GET", "", headers=origin),
            self.served.page("GET", "state?hold=0", headers=origin),
            self.served.session("round", a_round(), headers=origin),
            self.served.page("POST", "pick", {"call": "c1", "picked": [STAR]}, headers=origin),
            self.served.page("POST", "pick", {"call": "c9", "picked": []}, headers=origin),
            http(self.served.port, "GET", "/", headers=origin),
            self.served.page("GET", "state", host="evil.example", headers=origin),
            self.served.page("OPTIONS", "pick", headers=dict(
                origin, **{"Access-Control-Request-Method": "POST",
                           "Access-Control-Request-Headers": "content-type"})),
        ]
        for status, headers, _ in responses:
            for name, _ in headers:
                self.assertFalse(name.startswith("access-control-"),
                                 "a %d answer sent %s" % (status, name))
        self.assertGreaterEqual(responses[-1][0], 400, "a preflight request was allowed")

    def test_a_write_another_origin_could_send_unasked_is_refused(self):
        self.served.session("round", a_round())
        body = json.dumps({"call": "c1", "picked": [OTHER]}).encode("utf-8")
        for kind in ("text/plain", "application/x-www-form-urlencoded", None):
            status = self.served.page("POST", "pick", body, content_type=kind,
                                      headers={"Origin": "http://evil.example"})[0]
            self.assertEqual(status, 415, kind)
        self.assertEqual(self.served.interview.picks["c1"]["picked"], [])

    def test_a_body_past_64_kib_is_refused(self):
        path = "/%s/round" % self.served.server.session_token
        with socket.create_connection(("127.0.0.1", self.served.port), timeout=10) as sock:
            sock.sendall(("POST %s HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: "
                          "application/json\r\nContent-Length: %d\r\n\r\n"
                          % (path, ui.MAX_BODY + 1)).encode("latin-1"))
            self.assertIn(b" 413 ", sock.recv(4096))

    def test_a_page_long_poll_returns_when_the_session_posts(self):
        since = as_json(self.served.page("GET", "state?hold=0")[2])["version"]
        heard = {}
        tab = threading.Thread(target=lambda: heard.update(
            as_json(self.served.page("GET", "state?since=%d" % since)[2])))
        tab.start()
        time.sleep(0.1)
        started = time.monotonic()
        self.served.session("round", a_round())
        tab.join(10)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(heard["current"], 1)

    def test_a_refused_round_comes_back_naming_the_call(self):
        status, _, payload = self.served.session(
            "round", a_round(calls=[a_call("c2", options=[{"label": "A", "description": "a"},
                                                         {"label": "B", "description": "b"}])]))
        self.assertEqual(status, 400)
        self.assertIn("call c2", as_json(payload)["error"])
        dropped = dict(copy.deepcopy(LANES), call="c3", lanes=LANES["lanes"][:1])
        status, _, payload = self.served.session(
            "round", a_round(calls=[a_call("c1"), a_call("c3", drawing=dropped)]))
        self.assertEqual(status, 400)
        self.assertIn("call c3", as_json(payload)["error"])
        state = as_json(self.served.page("GET", "state?hold=0")[2])
        self.assertEqual((state["rounds"], state["calls"]), ([], {}))


class EndTest(unittest.TestCase):

    def test_the_server_exits_after_its_limit_and_a_polling_tab_hears_why(self):
        server = ui.PageServer(ui.Interview(expire_after=0.5), 0)
        port, heard, out = server.port, {}, io.StringIO()
        tab = threading.Thread(target=lambda: heard.update(as_json(http(
            port, "GET", "/%s/state?since=999" % server.page_token)[2])))
        tab.start()
        started = time.monotonic()
        code = ui.run(server, out, False, tick=0.05, grace=0.2)
        tab.join(5)
        self.assertEqual(code, 0)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(heard["ended"], "expired")
        self.assertIn("stopped: no word from the session", out.getvalue())
        with self.assertRaises(OSError):
            socket.create_connection(("127.0.0.1", port), timeout=2).close()


# -- the commands ----------------------------------------------------------------

def run(*args, **kw):
    return subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True,
                          timeout=kw.pop("timeout", 60), encoding="utf-8", **kw)


class CommandLineTest(unittest.TestCase):

    def setUp(self):
        self.cwd = tempfile.mkdtemp()
        self.handover = tempfile.mkdtemp()
        self.addCleanup(self._remove, self.cwd)
        self.addCleanup(self._remove, self.handover)

    @staticmethod
    def _remove(path):
        for name in os.listdir(path):
            os.remove(os.path.join(path, name))
        os.rmdir(path)

    def write(self, name, content, bom=False):
        path = os.path.join(self.handover, name)
        text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
        with open(path, "w", encoding="utf-8-sig" if bom else "utf-8") as sink:
            sink.write(text)
        return path

    def serve(self, *args):
        proc = subprocess.Popen([sys.executable, SCRIPT, "serve", "--no-open"] + list(args),
                                cwd=self.cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                encoding="utf-8")
        self.addCleanup(self._end, proc)
        return proc

    @staticmethod
    def _end(proc):
        if proc.poll() is None:
            proc.kill()
        proc.wait(10)
        proc.stdout.close()
        proc.stderr.close()

    def test_a_session_end_to_end_writing_nothing(self):
        proc = self.serve()
        page_line, server_line = proc.stdout.readline(), proc.stdout.readline()
        page = re.match(r"^page    http://127\.0\.0\.1:(\d+)/([A-Za-z0-9_-]{40,})/$",
                        page_line.rstrip("\n"))
        address = server_line.rstrip("\n").split()[-1]
        self.assertTrue(page, page_line)
        self.assertRegex(server_line, r"^server  http://127\.0\.0\.1:%s/[A-Za-z0-9_-]{40,}$"
                         % page.group(1))
        self.assertNotIn(page.group(2), address)
        port, page_token = int(page.group(1)), page.group(2)

        def on_page(method, route, body=None):
            status, _, payload = http(port, method, "/%s/%s" % (page_token, route), body)
            self.assertEqual(status, 200, payload)
            return as_json(payload)

        done = run("--server", address, "round", self.write("round.json", a_round(), bom=True))
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        quiet = run("--server", address, "wait", "--within", "1")
        self.assertEqual((quiet.returncode, quiet.stdout), (0, ""))

        on_page("POST", "ask", {"call": "c1", "text": "Why ⭐ — and can I see it drawn?"})
        waited = run("--server", address, "wait")
        self.assertEqual(waited.returncode, 0, waited.stderr)
        self.assertEqual([json.loads(line) for line in waited.stdout.splitlines()],
                         [{"seq": 1, "kind": "ask", "call": "c1",
                           "text": "Why ⭐ — and can I see it drawn?"}])

        bad = dict(copy.deepcopy(LANES), lanes=LANES["lanes"][:1])
        refused = run("--server", address, "draw", "c1", self.write("bad.json", bad))
        self.assertEqual(refused.returncode, 1)
        self.assertIn("call c1", refused.stderr)
        drawn = run("--server", address, "draw", "c1", self.write("spec.json", LANES_NOTED))
        self.assertEqual((drawn.returncode, drawn.stdout), (0, "call c1's cards drawn\n"),
                         drawn.stderr)
        call = on_page("GET", "state?hold=0")["calls"]["c1"]
        self.assertEqual([card["option"] for card in call["drawing"]["cards"]], [STAR, OTHER])
        self.assertTrue(call["drawing"]["cards"][0]["svg"].startswith("<svg"))
        self.assertEqual(call["drawing"]["notes"], LANES_NOTED["notes"])
        self.assertEqual(call["thread"][0]["state"], "with the session",
                         "draw answered the thread's request")

        replied = run("--server", address, "reply", "c1",
                      self.write("reply.txt", "Drawn. The ⭐ — `cents` — keeps **exact** sums."))
        self.assertEqual(replied.returncode, 0, replied.stderr)
        thread = on_page("GET", "state?hold=0")["calls"]["c1"]["thread"]
        self.assertEqual(thread[0]["state"], "answered")
        self.assertEqual(thread[1]["html"], "<p>Drawn. The ⭐ — <code>cents</code> — keeps "
                                            "<strong>exact</strong> sums.</p>")

        on_page("POST", "pick", {"call": "c1", "picked": [OTHER], "note": "for now"})
        on_page("POST", "submit", {"round": 1})
        submitted = run("--server", address, "wait", "--within", "5")
        event = json.loads(submitted.stdout)
        self.assertEqual((event["kind"], event["answers"][0]["picked"]), ("submit", [OTHER]))
        self.assertEqual(run("--server", address, "recorded", "c1", "D-12").returncode, 0)
        entry = on_page("GET", "state?hold=0")["rounds"][0]["calls"][0]
        self.assertEqual((entry["state"], entry["ids"]), ("recorded", ["D-12"]))

        self.assertEqual(run("--server", address, "stop").returncode, 0)
        self.assertEqual(proc.wait(15), 0)
        self.assertIn("stopped:", proc.stdout.read())
        self.assertEqual(os.listdir(self.cwd), [], "the page server wrote a file")
        gone = run("--server", address, "stop")
        self.assertEqual(gone.returncode, 1)
        self.assertIn("no page server answers", gone.stderr)
        self.assertNotIn(address.rsplit("/", 1)[1], gone.stderr, "the token was echoed")

    def test_a_refused_round_names_the_call_and_exits_1(self):
        proc = self.serve()
        proc.stdout.readline()
        address = proc.stdout.readline().split()[-1]
        starless = a_round(calls=[a_call("c2", options=[{"label": "A", "description": "a"},
                                                        {"label": "B", "description": "b"}])])
        done = run("--server", address, "round", self.write("round.json", starless))
        self.assertEqual(done.returncode, 1)
        self.assertIn("call c2", done.stderr)
        self.assertIn("no ⭐", done.stderr)
        uncited = dict(copy.deepcopy(LANES), call="c3", sources=["07 §Threats"])
        drawn = a_round(calls=[a_call("c1"), a_call("c3", drawing=uncited)])
        done = run("--server", address, "round", self.write("drawn.json", drawn))
        self.assertEqual(done.returncode, 1)
        self.assertIn("refused: call c3: source '07 §Threats' is not among the call's cites",
                      done.stderr)
        self.assertEqual(run("--server", address, "stop").returncode, 0)

    def test_a_taken_port_fails_and_is_never_scanned(self):
        holder = socket.socket()
        self.addCleanup(holder.close)
        holder.bind(("127.0.0.1", 0))
        holder.listen(1)
        proc = self.serve("--port", str(holder.getsockname()[1]))
        out, err = proc.communicate(timeout=30)
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn("page ", out)
        self.assertIn("never scans", err)

    def test_the_address_is_a_loopback_one_given_before_the_command(self):
        for argv in (["--server", "http://192.0.2.1:80/token", "stop"],
                     ["--server", "https://127.0.0.1:8000/token", "stop"],
                     ["--server", "http://127.0.0.1:8000/", "stop"],
                     ["--server", "http://127.0.0.1/token", "stop"],
                     ["stop"],
                     ["--server", "http://127.0.0.1:8000/token", "serve", "--no-open"],
                     ["--server", "http://127.0.0.1:8000/token", "recorded", "c1"],
                     ["--server", "http://127.0.0.1:8000/token", "wait", "--within", "0"]):
            done = run(*argv)
            self.assertEqual(done.returncode, 2, argv)

    def test_a_hand_over_file_that_is_not_utf8_is_refused(self):
        path = os.path.join(self.handover, "round.json")
        with open(path, "wb") as sink:
            sink.write(json.dumps(a_round()).encode("utf-8").replace(b"Rounding", b"R\xe9und"))
        done = run("--server", "http://127.0.0.1:9/token", "round", path)
        self.assertEqual(done.returncode, 1)
        self.assertIn("not UTF-8", done.stderr)


class WritesNothingTest(unittest.TestCase):

    def test_the_source_opens_no_file_to_write(self):
        with open(SCRIPT, encoding="utf-8") as source:
            text = source.read()
        opens = re.findall(r"\bopen\(([^)]*)\)", text)
        self.assertTrue(opens, "the scan found no open() at all")
        for args in opens:
            mode = re.search(r"""(?:^|,)\s*(?:mode\s*=\s*)?["']([rwabxt+]+)["']""", args)
            self.assertFalse(mode and set(mode.group(1)) & set("wax+"),
                             "open(%s) writes" % args)
        for call in ("makedirs", "mkdir(", "tempfile", "shutil", "os.replace", "os.rename",
                     "os.remove", "unlink(", "write_text", "write_bytes"):
            self.assertNotIn(call, text)

    def test_serve_is_given_no_path(self):
        parser = ui.build_parser()
        serve = parser._subparsers._group_actions[0].choices["serve"]
        flags = sorted(o for a in serve._actions for o in a.option_strings)
        self.assertEqual(flags, sorted(["--no-open", "--port", "-h", "--help"]))
        self.assertEqual([a.dest for a in serve._actions if not a.option_strings], [])


if __name__ == "__main__":
    unittest.main()
