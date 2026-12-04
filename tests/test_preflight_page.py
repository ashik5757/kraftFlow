"""Tests for scripts/preflight_page.html and `preflight_ui.py demo`.

What Python can hold the page to, read as a file and as served: one file, with
nothing fetched from the network and no framework; one script and one style,
and a policy that lets the browser run those two and nothing inserted later;
text from the round, the thread or the server never set as markup - the one
markup sink takes only what the page server built from escaped text; every
control the script builds carries a label; a dark theme; and the drawing's
container setting the colour the SVG draws in. And `demo`: a canned round the
server accepts, scripted replies, drawings and records, all through the
session's own commands.

What only a person can check - that the page reads well, that every control
is reachable by keyboard and named by a screen reader, in light and dark - is
the `page` gate's, run by hand against `demo`. Nothing here opens a browser.
"""

import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import preflight_draw  # noqa: E402
import preflight_ui as ui  # noqa: E402
from test_preflight_ui import as_json, http  # noqa: E402

PAGE = os.path.join(ROOT, "scripts", "preflight_page.html")
SCRIPT = os.path.join(ROOT, "scripts", "preflight_ui.py")


def page_text():
    with open(PAGE, encoding="utf-8") as source:
        return source.read()


class Tags(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags():
    parser = Tags()
    parser.feed(page_text())
    return parser.tags


def block(name):
    found = re.findall(r"<%s>(.*?)</%s>" % (name, name), page_text(), re.S)
    return found


class PageFileTest(unittest.TestCase):

    def test_one_script_and_one_style_both_inline(self):
        self.assertEqual(len(block("script")), 1)
        self.assertEqual(len(block("style")), 1)
        scripts = [attrs for tag, attrs in tags() if tag == "script"]
        self.assertEqual(scripts, [{}], "a script with attributes - a src, a type")

    def test_nothing_is_fetched_from_the_network(self):
        text = page_text()
        self.assertNotRegex(text, r"https?://", "an absolute URL in the page")
        self.assertNotIn("@import", text)
        self.assertNotIn("url(", block("style")[0])
        for tag, attrs in tags():
            self.assertNotIn("src", attrs, tag)
            if "href" in attrs:
                self.assertEqual((tag, attrs.get("rel"), attrs["href"]), ("link", "icon", "data:,"))
        calls = re.findall(r"\bfetch\(([^,)]+)", block("script")[0])
        self.assertTrue(calls, "the scan found no fetch at all")
        for target in calls:
            self.assertTrue(target.startswith("base + "), "fetch(%s)" % target)
        self.assertNotIn("XMLHttpRequest", text)
        self.assertNotIn("WebSocket", text)

    def test_text_is_never_set_as_markup(self):
        script = block("script")[0]
        for sink in ("outerHTML", "insertAdjacentHTML", "document.write", "eval(",
                     "new Function", "srcdoc", "javascript:", "DOMParser", "createContextualFragment"):
            self.assertNotIn(sink, script)
        self.assertEqual(script.count("innerHTML"), 1)
        sink = re.search(r"function serverMarkup\(node, markup\) \{\s*node\.innerHTML = markup;\s*\}",
                         script)
        self.assertTrue(sink, "innerHTML outside serverMarkup")
        uses = re.findall(r"serverMarkup\([^,]+, ([^)]+)\)", script)
        self.assertEqual(sorted(uses), ["call.drawing", "item.html", "markup"],
                         "serverMarkup fed something the page server did not build")
        self.assertNotRegex(script, r"setAttribute\(\s*[\"']on")
        self.assertNotRegex(page_text(), r"<[a-z]+[^>]*\son[a-z]+\s*=", "an inline handler")

    def test_every_control_the_script_builds_is_labelled(self):
        script = block("script")[0]
        ids = set(i.strip() for i in
                  re.findall(r'el\("(?:input|textarea)", \{[^}]*?\bid: ([^,}]+?)[,}]', script))
        labelled = set(f.strip() for f in re.findall(r'"for": ([^,}]+?)[,}]', script))
        self.assertTrue(ids, "the scan found no control")
        self.assertEqual(ids - labelled, set(), "a control with no label for it")
        for button in re.findall(r'el\("button", \{([^}]*)\}', script):
            self.assertIn('type: "button"', button)
        for tag, attrs in tags():
            if tag == "button":
                self.assertEqual(attrs.get("type"), "button")

    def test_light_and_dark_and_the_drawing_takes_the_page_colour(self):
        style = block("style")[0]
        self.assertIn("@media (prefers-color-scheme: dark)", style)
        self.assertRegex(style, r"\.drawing\s*\{[^}]*\bcolor\s*:")
        self.assertRegex(style, r":focus-visible\s*\{[^}]*outline")
        metas = [attrs for tag, attrs in tags() if tag == "meta"]
        self.assertIn({"name": "color-scheme", "content": "light dark"}, metas)
        self.assertIn({"charset": "utf-8"}, metas)
        self.assertEqual([attrs.get("lang") for tag, attrs in tags() if tag == "html"], ["en"])

    def test_the_page_names_every_state_a_call_and_a_request_can_be_in(self):
        script = block("script")[0]
        for state in ('"sent"', '"with the session"', '"recorded"'):
            self.assertIn(state, script)
        self.assertIn('"picked"', script)


class PageServedTest(unittest.TestCase):

    def setUp(self):
        self.interview = ui.Interview()
        self.server = ui.PageServer(self.interview, 0)
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={"poll_interval": 0.05})
        self.thread.daemon = True
        self.thread.start()
        self.addCleanup(self.close)

    def close(self):
        self.interview.stop()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)

    def test_the_page_is_served_with_a_policy_naming_its_own_script_alone(self):
        for path in ("/%s/" % self.server.page_token, "/%s" % self.server.page_token):
            status, headers, body = http(self.server.port, "GET", path)
            self.assertEqual(status, 200, path)
            headers = dict(headers)
            self.assertEqual(headers["content-type"], "text/html; charset=utf-8")
            self.assertEqual(headers["x-frame-options"], "DENY")
            policy = dict(part.strip().split(" ", 1)
                          for part in headers["content-security-policy"].split(";"))
            self.assertEqual(policy["default-src"], "'none'")
            self.assertEqual(policy["connect-src"], "'self'")
            self.assertEqual(policy["frame-ancestors"], "'none'")
            script = re.search(rb"<script>(.*?)</script>", body, re.S).group(1)
            digest = base64.b64encode(hashlib.sha256(script).digest()).decode("ascii")
            self.assertEqual(policy["script-src"], "'sha256-%s'" % digest)
            self.assertNotIn("unsafe", headers["content-security-policy"])
            self.assertNotIn(b"\r\n", body)


class DemoTest(unittest.TestCase):

    def test_every_canned_round_and_drawing_is_one_the_server_accepts(self):
        calls = ui.demo_calls()
        for number, ids in enumerate(ui.DEMO_ROUNDS, 1):
            ui.check_round({"run": ui.DEMO_RUN, "round": number, "named": ui.DEMO_NAMED,
                            "calls": [calls[cid] for cid in ids]})
        self.assertEqual(sorted(ui.DEMO_SPECS), sorted(calls))
        for cid, spec in ui.DEMO_SPECS.items():
            drawn = preflight_draw.cards(spec, calls[cid])
            self.assertEqual([o["label"] for o in calls[cid]["options"]],
                             [card["option"] for card in drawn["cards"]])
            for card in drawn["cards"]:
                self.assertTrue(card["svg"].startswith("<svg"))

    def test_a_scripted_reply_reads_an_option_back_and_never_takes_it(self):
        call = ui.demo_calls()["c1"]
        self.assertIn("That would be `To the unit`; pick it on the call to answer",
                      ui.demo_reply(call, "Is to the unit cheaper?"))
        self.assertIn("only its pick, Other and note answer it",
                      ui.demo_reply(call, "Why does this matter?"))

    def test_demo_serves_the_round_and_answers_from_its_script(self):
        proc = subprocess.Popen([sys.executable, SCRIPT, "demo", "--no-open"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                encoding="utf-8")

        def end():
            proc.kill()
            proc.wait(10)
            proc.stdout.close()
            proc.stderr.close()
        self.addCleanup(end)
        lines = [proc.stdout.readline() for _ in range(3)]
        self.assertTrue(lines[0].startswith("demo - "), lines[0])
        url = re.match(r"^page    http://127\.0\.0\.1:(\d+)/([A-Za-z0-9_-]{40,})/$",
                       lines[1].rstrip("\n"))
        self.assertTrue(url, lines[1])
        port, token = int(url.group(1)), url.group(2)

        def on_page(method, route, body=None):
            status, _, payload = http(port, method, "/%s/%s" % (token, route), body)
            self.assertEqual(status, 200, payload)
            return as_json(payload)

        def until(test, what):
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                state = on_page("GET", "state?hold=0")
                if test(state):
                    return state
                time.sleep(0.1)
            self.fail("the demo never " + what)

        state = until(lambda s: s["current"] == 1, "posted its first round")
        self.assertEqual(state["run"], ui.DEMO_RUN)
        self.assertEqual([c["id"] for c in state["rounds"][0]["calls"]], ["c1", "c2", "c3"])
        self.assertEqual(len(state["rounds"][0]["named"]), 2)
        self.assertEqual(http(port, "GET", "/%s/" % token)[0], 200)

        on_page("POST", "ask", {"call": "c1", "text": "Is To the unit cheaper?"})
        on_page("POST", "pick", {"call": "c3", "picked": ["SMS"], "note": "only if cheap?"})
        until(lambda s: len(s["calls"]["c1"]["thread"]) == 2, "answered the thread")
        state = on_page("GET", "state?hold=0")
        self.assertIn("<code>To the unit</code>", state["calls"]["c1"]["thread"][1]["html"])
        self.assertEqual(state["rounds"][0]["calls"][0]["state"], "open",
                         "a thread answer moved a pick")

        on_page("POST", "submit", {"round": 1, "take_stars": True})
        state = until(lambda s: s["current"] == 2, "posted its second round")
        first = dict((c["id"], c) for c in state["rounds"][0]["calls"])
        self.assertEqual((first["c1"]["state"], first["c2"]["state"]), ("recorded", "recorded"))
        self.assertRegex(first["c1"]["ids"][0], r"^D-\d+$")
        self.assertEqual((first["c3"]["state"], first["c3"]["again"]), ("sent", 2))
        self.assertTrue(state["rounds"][0]["took_stars"])
        self.assertEqual([c["id"] for c in state["rounds"][1]["calls"]], ["c3", "c4"])


if __name__ == "__main__":
    unittest.main()
