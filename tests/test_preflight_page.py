"""Tests for scripts/preflight_page.html and `preflight_ui.py demo`.

What Python can hold the page to, read as a file and as served: one file, with
nothing fetched from the network and no framework; one script and one style,
and a policy that lets the browser run those two and nothing inserted later;
text from the round, the thread or the server never set as markup - the one
markup sink takes only what the page server built from escaped text, a card's
drawing and a thread reply; every control labelled; a dark theme. And the
layout as written: three panels at the window's height under a fixed bar, the
menu a drop-down below 860 px with nothing scrolling sideways, every option a
card picked through a radio button or a checkbox, nothing on the page that
draws or asks for a drawing, and a reply's unseen mark kept in the page's own
memory alone. And the look: every pair of text and ground it uses at 4.5:1 or
more in both its light and its dark colours, by the ratio WCAG 2 defines; the
progress segments hidden from a screen reader, which reads the summary; every
star icon hidden from one, with the star character beside it as hidden text; a
drawing styled through its own classes alone - every shape's sample, a free
drawing's colours and the key's and the overview's classes among them - a kind
coloured the same on every option, no option set apart and no drawing's text
sized; every text a drawing sets at 4.5:1 or more on every ground it sits on,
in both colour sets; a card's wide layout shown only where it has the room;
the overview set above the cards and the key under them, through the one
markup sink; and nothing styled from the script. And `demo`: a canned round
the server accepts with one call drawn from the start and one drawn freely in
round 2, a call drawn when its thread asks - in the shape its words name,
drawn before it is answered - scripted replies and records, all through the
session's own commands.

What only a person can check - that the page reads well, that the panels
scroll on their own, that every control is reachable by keyboard and named by
a screen reader, in light and dark - is the `page` gate's, run by hand against
`demo`. Nothing here opens a browser.
"""

import base64
import hashlib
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
import test_preflight_draw as samples  # noqa: E402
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


def rule(style, selector):
    """The declarations of every rule whose selector list names `selector`."""
    found = []
    style = re.sub(r"/\*.*?\*/", "", style, flags=re.S)
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", style):
        if selector in [s.strip() for s in selectors.split(",")]:
            found.append(body)
    return " ".join(found)


def narrow(style):
    """The rules inside the media query for a window under 860 px."""
    match = re.search(r"@media \(max-width: 860px\) \{(.*?)\n\}", style, re.S)
    return match.group(1) if match else ""


def css_length(expr, window):
    """A CSS length in px, in a window `window` px wide: px, vw and rem, a sum
    or a difference of those, and min(), max() and clamp() of any of them."""
    expr = expr.strip()
    call = re.fullmatch(r"(min|max|clamp)\((.*)\)", expr, re.S)
    if call:
        args, depth, start, inner = [], 0, 0, call.group(2)
        for at, char in enumerate(inner):
            depth += {"(": 1, ")": -1}.get(char, 0)
            if char == "," and depth == 0:
                args.append(inner[start:at])
                start = at + 1
        values = [css_length(arg, window) for arg in args + [inner[start:]]]
        if call.group(1) == "clamp":
            low, middle, high = values
            return max(low, min(middle, high))
        return min(values) if call.group(1) == "min" else max(values)
    parts = re.split(r"\s+([-+])\s+", expr)
    total = 0.0
    for sign, term in zip(["+"] + parts[1::2], parts[0::2]):
        number, unit = re.fullmatch(r"(-?[\d.]+)(px|vw|rem)", term).groups()
        value = float(number) * {"px": 1, "vw": window / 100.0, "rem": ROOT_FONT}[unit]
        total += value if sign == "+" else -value
    return total


# The root font size the page leaves at the browser's default.
ROOT_FONT = 16


def colour_sets():
    """The look's two sets of colour variables: the light one on :root, and
    the dark one on :root under prefers-color-scheme: dark."""
    style = re.sub(r"/\*.*?\*/", "", block("style")[0], flags=re.S)
    light = re.search(r"(?:^|\n):root \{([^}]*)\}", style)
    dark = re.search(r"@media \(prefers-color-scheme: dark\) \{\s*:root \{([^}]*)\}\s*\}", style)

    def parse(found):
        if not found:
            return {}
        return dict(re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+?)\s*;", found.group(1)))
    return parse(light), parse(dark)


def rgb(value):
    """A #rrggbb colour as three 0-255 channels, or None."""
    match = re.fullmatch(r"#([0-9a-fA-F]{6})", value)
    return tuple(int(match.group(1)[i:i + 2], 16) for i in (0, 2, 4)) if match else None


def contrast(one, other):
    """The contrast ratio WCAG 2 defines, between two colours."""
    def luminance(colour):
        lit = []
        for channel in colour:
            c = channel / 255.0
            lit.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
        return 0.2126 * lit[0] + 0.7152 * lit[1] + 0.0722 * lit[2]
    high, low = sorted([luminance(one), luminance(other)], reverse=True)
    return (high + 0.05) / (low + 0.05)


# Every pair of text and ground the look uses, by its colour variables: the
# text, the ground it sits on, and where. A pair the look adds is added here.
PAIRS = (
    ("fg", "bg", "the middle: a question, a legend, a label, what a sent call was sent with"),
    ("muted", "bg", "the middle: a hint, Found, Tasks and Cites, Clear the pick"),
    ("fg", "panel", "the bar, a card, a chip, a field, the thread, a sent round, a code span"),
    ("muted", "panel", "the bar's status, the thread's hint, a quiet pill, a sent call's answer"),
    ("accent", "panel", "the menu item chosen, picked; a sent call's thread to open"),
    ("ok", "panel", "the menu item chosen, recorded"),
    ("star", "panel", "the recommended option's label"),
    ("fg", "panel-2", "the menu, the button to ask, a sent round's heading"),
    ("muted", "panel-2", "the menu's heading, an item's state, a drawing's axes, notes and caption"),
    ("accent", "panel-2", "a menu item's state, picked"),
    ("ok", "panel-2", "a menu item's state, recorded"),
    ("fg", "line", "the count on Named, never asked and on Sent"),
    ("accent", "accent-soft", "the run's state, new reply, a picked pill"),
    ("on-accent", "accent", "Send the round"),
    ("fg", "star-soft", "the recommended option's reason"),
    ("star", "star-soft", "Why and its star, every star taken"),
    ("ok", "ok-soft", "a recorded pill"),
    ("warn", "warn-soft", "the run's state when ended, and the end banner"),
    ("fg", "person", "the person's message"),
    ("fg", "session", "the session's message"),
)

# A colour the look paints as a ground under no text: a segment not yet filled.
NOT_A_GROUND = ("line-strong",)

KINDS = ("step", "decision", "data", "outcome", "risk", "person")

# Every text a drawing sets, by the colour variable the page fills it with, on
# every ground it sits on. A free drawing's text is promised on the card's own
# ground, a kf-panel and every kf-fill - and never on a kf-solid, which is for
# marks. A text fill the look adds to a drawing is added here.
DRAWN_PAIRS = (
    [("fg", "k-%s-soft" % kind, "a node's text, in a %s" % kind) for kind in KINDS]
    + [("muted", "k-%s-soft" % kind, "its zone, named in a %s on a narrow card" % kind)
       for kind in KINDS]
    + [("fg", "panel-2", "a start's or an end's words, a bar's name, a track, an item, a message,"
                         " a narrow sequence's heading, a quadrant's axis and label"),
       ("muted", "panel-2", "a bar's value, a mark, a track with none, a left-out card, the key,"
                            " a quadrant's end"),
       ("fg", "panel", "a fact, a quadrant's label in a light cell"),
       ("muted", "panel", "a line's label, a callout, a zone's name, a quadrant's end"),
       ("k-step", "panel", "a callout's mark"),
       ("panel", "fg", "a badge's number"),
       ("k-outcome", "k-outcome-soft", "a gain's mark"),
       ("k-risk", "k-risk-soft", "a cost's mark"),
       ("k-step", "k-step-soft", "a fact's mark")]
    + [(text, ground, "a free drawing's text")
       for text in ("fg", "muted") + tuple("k-" + kind for kind in KINDS)
       for ground in ("panel-2", "panel") + tuple("k-%s-soft" % kind for kind in KINDS)]
)


def drawn_samples():
    """Every shape's sample, drawn: the drawing module's own - each with a
    quadrant over it, a free drawing and a free overview, a card left out, and
    bars on every measure a spec may hold - and every drawing the demo makes."""
    s = samples
    specs = [(base, s.CALL) for base in s.SAMPLES.values()]
    specs += [(s.spec(base, overview=s.QUADRANT), s.CALL) for base in s.SAMPLES.values()
              if "options" in base]
    specs += [(s.FREE, s.CALL), (s.spec(s.FLOW, overview={"kind": "svg", "svg": s.FREE_SVG}),
                                 s.CALL)]
    specs.append((s.spec(s.FLOW, options={s.STAR: s.FLOW["options"][s.STAR],
                                          s.THIRD: s.FLOW["options"][s.OTHER]}), s.CALL3))
    measures = ["measure %d" % (n + 1) for n in range(preflight_draw.MAX_MEASURES)]
    specs.append((s.spec(s.BARS, measures=measures, options={
        label: {"values": [{"level": 3, "text": "the whole track"} for _ in measures]}
        for label in (s.STAR, s.OTHER)}), s.CALL))
    calls = ui.demo_calls()
    specs += [(spec, calls[cid]) for cid, spec in ui.DEMO_SPECS.items()]
    specs += [(spec, calls[cid]) for cid, shapes in ui.DEMO_SHAPES.items()
              for spec in shapes.values()]
    out = []
    for spec, call in specs:
        result = preflight_draw.cards(spec, call)
        out += [card["svg"] for card in result["cards"]] + [result["legend"], result["overview"]]
    return [markup for markup in out if markup]


def drawing_rules():
    """Each rule of the look that reaches a drawing: its selectors and its body."""
    style = re.sub(r"/\*.*?\*/", "", block("style")[0], flags=re.S)
    found = []
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", style):
        names = [s.strip() for s in selectors.split(",")]
        if any("kf-" in name or re.search(r"\.card-drawing\s+\S", name) for name in names):
            found.append((names, body))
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
        self.assertEqual(sorted(uses), ["card.svg", "drawing.legend", "drawing.overview",
                                        "item.html", "markup"],
                         "serverMarkup fed something the page server did not build")
        self.assertNotRegex(script, r"setAttribute\(\s*[\"']on")
        self.assertNotRegex(page_text(), r"<[a-z]+[^>]*\son[a-z]+\s*=", "an inline handler")

    def test_a_drawing_notes_and_caption_are_set_as_text(self):
        script = block("script")[0]
        self.assertIn('el("li", { text: note })', script)
        self.assertIn("view.caption.textContent = drawing ? drawing.caption", script)

    def test_every_control_the_script_builds_is_labelled(self):
        script = block("script")[0]
        ids = set(i.strip() for i in
                  re.findall(r'el\("(?:input|textarea)", \{[^}]*?\bid: ([^,}]+?)[,}]', script))
        labelled = set(f.strip() for f in re.findall(r'"for": ([^,}]+?)[,}]', script))
        self.assertTrue(ids, "the scan found no control")
        self.assertEqual(ids - labelled, set(), "a control with no label for it")
        for button in re.findall(r'el\("button", \{([^}]*)\}', script):
            self.assertIn('type: "button"', button)

    def test_every_control_in_the_page_itself_is_labelled(self):
        found = tags()
        labels = set(attrs.get("for") for tag, attrs in found if tag == "label")
        controls = [attrs for tag, attrs in found if tag in ("input", "select", "textarea")]
        self.assertTrue(controls, "the page holds no control of its own")
        for attrs in controls:
            self.assertIn(attrs.get("id"), labels, attrs)
        for tag, attrs in found:
            if tag == "button":
                self.assertEqual(attrs.get("type"), "button")

    def test_light_and_dark_and_the_drawing_takes_the_page_colour(self):
        style = block("style")[0]
        self.assertIn("@media (prefers-color-scheme: dark)", style)
        self.assertRegex(rule(style, ".card-drawing"), r"\bcolor\s*:")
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

    def test_three_panels_at_the_windows_height_under_a_fixed_bar(self):
        style = block("style")[0]
        body = rule(style, "body")
        self.assertIn("height: 100vh", body)
        self.assertIn("overflow: hidden", body)
        self.assertIn("flex-direction: column", body)
        self.assertIn("flex: none", rule(style, ".bar"))
        for panel in (".menu", ".middle", ".thread"):
            self.assertIn("overflow-y: auto", rule(style, panel), panel)
        found = tags()
        ids = dict((attrs.get("id"), (tag, attrs)) for tag, attrs in found if attrs.get("id"))
        self.assertEqual(ids["middle"][0], "main")
        self.assertEqual(ids["thread"][0], "aside")
        self.assertEqual([attrs.get("class") for tag, attrs in found if tag == "nav"], ["menu"])
        # The bar: the run's name and state, the round's summary and its two buttons.
        bar = re.search(r'<header class="bar">(.*?)</header>', page_text(), re.S).group(1)
        for part in ('id="title"', 'id="runstate"', 'id="summary"', 'id="send"', 'id="stars"',
                     'id="status"'):
            self.assertIn(part, bar)

    def test_below_860_px_the_menu_is_a_drop_down_and_nothing_scrolls_sideways(self):
        style = block("style")[0]
        small = narrow(style)
        self.assertTrue(small, "no rule for a window under 860 px")
        self.assertIn("display: none", rule(style, "#choose"), "the drop-down shows when wide")
        self.assertIn("display: none", rule(small, ".menu-list"))
        self.assertIn("display: block", rule(small, "#choose"))
        self.assertIn("flex-direction: column", rule(small, ".panels"))
        self.assertIn("overflow-y: auto", rule(small, ".work"))
        self.assertIn("overflow: visible", rule(small, ".middle"))
        self.assertNotRegex(style, r"overflow-x\s*:\s*(auto|scroll)")
        self.assertIn("overflow-wrap: anywhere", rule(style, "body"))
        self.assertIn("min-width: 0", rule(style, "fieldset"))
        self.assertIn("max-width: 100%", rule(style, ".card-drawing svg"))

    def test_the_thread_widens_on_a_wide_window(self):
        """As wide as before at a laptop's width, then taking the room a wide
        window has, up to 560 px and never past it."""
        style = block("style")[0]
        wide = style.replace(narrow(style), "")
        thread = re.search(r"(?:^|;)\s*width:\s*([^;]+);", rule(wide, ".thread")).group(1)
        self.assertEqual(css_length(thread, 1280), css_length("clamp(288px, 26vw, 380px)", 1280))
        self.assertGreater(css_length(thread, 1440), 380)
        self.assertEqual(css_length(thread, 1920), 560)
        self.assertEqual(max(css_length(thread, w) for w in range(1280, 3841, 2)), 560)

    def test_a_calls_cards_run_top_to_bottom_at_every_width(self):
        """One card to a row, drawn or not: every rule for the cards, wide or
        narrow, lays them in a single column, and none fills a row with more."""
        style = re.sub(r"/\*.*?\*/", "", block("style")[0], flags=re.S)
        found = re.findall(r"([^{}]*\.cards\b[^{}]*)\{([^{}]*)\}", style)
        self.assertTrue(found, "no rule for the cards")
        for selectors, body in found:
            columns = re.search(r"grid-template-columns:\s*([^;]+);", body)
            if columns:
                self.assertEqual(columns.group(1).strip(), "minmax(0, 1fr)", selectors.strip())
            self.assertNotRegex(body, r"auto-(fill|fit)|columns:\s*\d", selectors.strip())
        self.assertIn("grid-template-columns: minmax(0, 1fr)", rule(style, ".cards"))

    def test_the_menu_and_the_thread_each_have_one_button_that_folds_it(self):
        """One button per side panel, named for it, controlling it and saying
        whether it is expanded - the same button open or folded - and a name
        the rail shows once the panel is folded."""
        found = tags()
        ids = set(attrs.get("id") for tag, attrs in found if attrs.get("id"))
        buttons = dict((attrs.get("id"), attrs) for tag, attrs in found if tag == "button")
        for button, panel, name in (("menu-toggle", "menu", "Questions"),
                                    ("thread-toggle", "thread-body", "Thread")):
            attrs = buttons[button]
            self.assertIn("panel-toggle", attrs.get("class", "").split(), button)
            self.assertEqual(attrs.get("aria-controls"), panel, button)
            self.assertIn(panel, ids, "%s controls nothing on the page" % button)
            self.assertEqual(attrs.get("aria-expanded"), "true", button)
            self.assertEqual(attrs.get("aria-label"), name, button)
        self.assertEqual(re.findall(r'<span class="rail-name" aria-hidden="true">([^<]*)</span>',
                                    page_text()), ["Questions", "Thread"])
        script = block("script")[0]
        self.assertIn('parts.button.setAttribute("aria-expanded", closed ? "false" : "true")',
                      script)
        self.assertIn('place($("thread-body"), panes.side)', script)

    def test_one_button_style_a_36_px_square_and_only_its_icon_changes(self):
        """The page's 44 px minimum for a button would make it 36 by 44, so the
        square sets its own; the menu's icon is the thread's, mirrored, and the
        thread's turns to the bottom below 860 px."""
        style = block("style")[0]
        wide = style.replace(narrow(style), "")
        toggle = rule(wide, ".panel-toggle")
        for prop in ("width", "height", "min-height"):
            self.assertRegex(toggle, r"(?:^|[;{\s])%s: 36px" % prop, prop)
        text, script = page_text(), block("script")[0]
        for name in ("panel-hide", "panel-show"):
            self.assertIn('data-icon="%s"' % name, text)
        self.assertIn('open: icon("panel-hide"), closed: icon("panel-show")', script)
        self.assertIn("transform: scaleX(-1)", rule(wide, ".menu-toggle .icon"))
        self.assertIn("transform: rotate(90deg)", rule(narrow(style), ".thread-toggle .icon"))

    def test_a_folded_panel_is_a_52_px_rail_naming_it_and_the_call_takes_the_room(self):
        style = block("style")[0]
        wide = style.replace(narrow(style), "")
        for panel in (".menu.menu-closed", ".work.thread-closed .thread"):
            self.assertIn("width: 52px", rule(wide, panel), panel)
        for body in (".menu.menu-closed .menu-list", ".work.thread-closed .thread-body"):
            self.assertIn("display: none", rule(wide, body), body)
        self.assertIn("display: none", rule(wide, ".rail-name"))
        for name in (".menu.menu-closed .rail-name", ".work.thread-closed .rail-name"):
            self.assertIn("display: block", rule(wide, name), name)
            self.assertIn("writing-mode: vertical-rl", rule(wide, name), name)
        self.assertIn("flex: 1 1 auto", rule(wide, ".middle"))

    def test_below_860_px_the_thread_folds_to_a_row_and_the_menu_has_no_button(self):
        """The menu is a drop-down there, already its folded form."""
        small = narrow(block("style")[0])
        self.assertIn("display: none", rule(small, ".menu-toggle"))
        self.assertIn("width: auto", rule(small, ".menu.menu-closed"))
        self.assertIn("display: none", rule(small, ".menu.menu-closed .rail-name"))
        row = rule(small, ".work.thread-closed .thread")
        self.assertIn("width: auto", row)
        self.assertIn("flex-direction: row", row)
        self.assertIn("writing-mode: horizontal-tb", rule(small, ".work.thread-closed .rail-name"))

    def test_a_folded_panel_is_held_in_page_memory_and_never_opens_by_itself(self):
        """Folded until its button is pressed again or the page reloads, in the
        page's own memory - nothing stored, as the test of unseen replies holds.
        A folded thread leaves the shown call's replies unseen, so a reply marks
        its button and opens nothing; the menu's marks any call's."""
        script = block("script")[0]
        for panel in ("threadClosed", "menuClosed"):
            self.assertIn("var %s = false;" % panel, script)
            self.assertEqual(re.findall(r"\b%s = [^=]" % panel, script),
                             ["%s = f" % panel, "%s = !" % panel],
                             "%s set anywhere but its button" % panel)
        self.assertIn('(chosen === "call:" + id && !threadClosed)', script)
        self.assertIn("parts.fresh.hidden = !(closed && fresh);", script)
        self.assertIn("Object.keys(unseen).length > 0", script)

    def test_every_option_is_a_card_picked_through_a_radio_button_or_a_checkbox(self):
        script = block("script")[0]
        self.assertIn('kind = call.multi ? "checkbox" : "radio"', script)
        card = re.search(r'var card = el\("label", \{ className: "card"[^;]*?;', script, re.S)
        self.assertTrue(card, "an option that is not a card")
        for part in ('"for": inputId', "input", "option.label", "option.description",
                     "option.why", "holder"):
            self.assertIn(part, card.group(0))
        self.assertIn('el("input", { type: kind, name: "pick-" + id, id: inputId', script)

    def test_nothing_on_the_page_draws_or_asks_for_a_drawing(self):
        text, script = page_text(), block("script")[0]
        self.assertNotIn("Draw these options", text)
        self.assertEqual(sorted(set(re.findall(r'\bpost\("([a-z]+)"', script))),
                         ["ask", "pick", "submit"])

    def test_a_reply_unseen_is_kept_in_the_pages_own_memory_alone(self):
        script = block("script")[0]
        self.assertIn("var seenReplies = {};", script)
        for store in ("localStorage", "sessionStorage", "indexedDB", "document.cookie"):
            self.assertNotIn(store, script)

    def test_every_pair_of_text_and_ground_reads_at_4_5_to_1_in_both_themes(self):
        light, dark = colour_sets()
        self.assertTrue(light, "no light set of colours on :root")
        self.assertTrue(dark, "no dark set of colours on :root under prefers-color-scheme")
        self.assertEqual(sorted(light), sorted(dark), "a colour set in one theme and not the other")
        # Every colour the look sets text in, or lays text on, is in a pair.
        style = re.sub(r"/\*.*?\*/", "", block("style")[0], flags=re.S)
        texts = set(text for text, _, _ in PAIRS)
        grounds = set(ground for _, ground, _ in PAIRS) | set(NOT_A_GROUND)
        for name in re.findall(r"(?<![-\w])color\s*:\s*var\(--([a-z0-9-]+)\)", style):
            self.assertIn(name, texts, "text in --%s, which no pair names" % name)
        for name in re.findall(r"(?<![-\w])background\s*:\s*var\(--([a-z0-9-]+)\)", style):
            self.assertIn(name, grounds, "a ground of --%s, which no pair names" % name)
        for theme, colours in (("light", light), ("dark", dark)):
            def colour(name):
                self.assertIn(name, colours, "--%s is missing from the %s set" % (name, theme))
                value = rgb(colours[name])
                self.assertTrue(value, "--%s is not #rrggbb in the %s set" % (name, theme))
                return value
            pairs = [(colour(text), colour(ground), "--%s on --%s, %s" % (text, ground, where))
                     for text, ground, where in PAIRS]
            for text, ground, what in pairs:
                ratio = contrast(text, ground)
                self.assertGreaterEqual(ratio, 4.5, "%s: %.2f:1 in %s" % (what, ratio, theme))

    def test_the_progress_segments_are_hidden_from_a_screen_reader(self):
        found = [attrs for tag, attrs in tags() if attrs.get("id") == "progress"]
        self.assertEqual(len(found), 1, "no one place for the segments")
        self.assertEqual(found[0].get("aria-hidden"), "true", "the segments read by a screen reader")
        bar = re.search(r'<header class="bar">(.*?)</header>', page_text(), re.S).group(1)
        self.assertIn('id="progress"', bar)
        self.assertIn('aria-live="polite"', re.search(r'<p id="summary"[^>]*>', bar).group(0),
                      "the summary a screen reader reads in their place")
        script = block("script")[0]
        paint = re.search(r"function paintProgress\(calls\) \{(.*?)\n  \}", script, re.S)
        self.assertTrue(paint, "nothing draws the segments")
        self.assertIn('$("progress")', paint.group(1))
        self.assertIn('el("span", { className: "seg" })', paint.group(1))
        self.assertEqual(script.count('"seg"'), 1, "a segment drawn outside the hidden bar")
        self.assertIn('entry.state === "picked"', paint.group(1))

    def test_every_star_icon_is_hidden_with_the_star_as_its_hidden_text_beside_it(self):
        markup = re.sub(r"<script>.*?</script>", "", page_text().split("<body>", 1)[1], flags=re.S)
        for svg in re.findall(r"<svg\b[^>]*>", markup):
            self.assertIn('aria-hidden="true"', svg, "an icon a screen reader meets")
        template = re.search(r'<template id="icons">(.*?)</template>', markup, re.S).group(1)
        star_icon = r'<svg data-icon="star"[^>]*>.*?</svg>'
        self.assertEqual(len(re.findall(star_icon, template, re.S)), 1)
        # In the page itself, each star icon has the star beside it as hidden text.
        page = markup.replace(template, "")
        beside = re.findall(star_icon + r'(<span class="vh">[^<]*</span>)?', page, re.S)
        self.assertTrue(beside, "Take every star draws no star")
        for text in beside:
            self.assertEqual(text, '<span class="vh">&#11088;</span>')
        visible = re.sub(r'<span[^>]*class="vh"[^>]*>.*?</span>', "", page, flags=re.S)
        self.assertNotIn("&#11088;", visible, "a star shown as the character")
        self.assertNotIn("⭐", visible, "a star shown as the character")
        self.assertIn("clip", rule(block("style")[0], ".vh"))
        # In the script, the one way the page says the star: its icon and the
        # character beside it as hidden text, and the character set nowhere else.
        script = block("script")[0]
        self.assertRegex(script, r'function star\(\) \{\s*return el\("span", \{ className: "star-mark" \}, '
                                 r'icon\("star"\), el\("span", \{ className: "vh", text: STAR \}\)\);\s*\}')
        self.assertEqual(script.count('icon("star")'), 1)
        self.assertEqual(script.count("STAR"), 2, "the star said other than through star()")
        self.assertEqual(script.count("⭐"), 1)
        for said in ("option.star ? star() : null", '"Why ", star(), ":"', '"every ", star(), " taken"',
                     '"left open - recorded as a question carrying its ", star()'):
            self.assertIn(said, script)

    def test_a_drawing_is_styled_through_its_own_classes_alone(self):
        drawn, texts = set(preflight_draw.FREE_CLASSES), set()
        for markup in drawn_samples():
            for names in re.findall(r'class="([^"]+)"', markup):
                drawn.update(names.split())
            for names in re.findall(r'<text class="([^"]+)"', markup):
                texts.update(names.split())
        rules = drawing_rules()
        for names, body in rules:
            for selector in names:
                self.assertNotIn("kf-star", selector, "the recommended option's drawing set apart")
                self.assertNotRegex(selector, r":(nth|first|last|only)-|\[",
                                    "one part set apart: " + selector)
                for name in re.findall(r"\.(kf-[a-z0-9-]+)", selector):
                    self.assertIn(name, drawn, "a class no drawing carries: " + selector)
            # The drawing sizes its own text, so its estimate of a line's width holds.
            for sized in ("font-size", "font-family", "letter-spacing", "word-spacing",
                          "text-transform", "font:"):
                self.assertNotIn(sized, body, "a drawing's text sized by %s" % ", ".join(names))
        filled = set()
        for names, body in rules:
            if re.search(r"(?<![-\w])fill\s*:", body):
                for selector in names:
                    filled.update(re.findall(r"\.(kf-[a-z0-9-]+)", selector.split()[-1]))
        self.assertTrue(texts, "no sample sets a text")
        self.assertEqual(set(), texts - filled, "a drawing's text the look never colours")
        style = block("style")[0]
        for kind in KINDS:
            for selector, needs in ((".kf-k-%s .kf-shape" % kind, ("fill", "stroke")),
                                    (".kf-k-%s .kf-icon" % kind, ("stroke",)),
                                    (".kf-item.kf-k-%s .kf-shape" % kind, ("fill",)),
                                    (".kf-fill-%s" % kind, ("fill",)),
                                    (".kf-stroke-%s" % kind, ("stroke",)),
                                    (".kf-text-%s" % kind, ("fill",)),
                                    (".kf-stop-%s" % kind, ("stop-color",))):
                for paint in needs:
                    self.assertRegex(rule(style, selector), r"(?<![-\w])%s\s*:\s*var\(--k-%s"
                                     % (paint, kind), selector)
        for name in preflight_draw.FREE_CLASSES:
            self.assertTrue(rule(style, "." + name), "a free drawing's class the page never "
                                                     "colours: " + name)

    def test_a_bar_is_coloured_by_its_measure_never_green_or_red(self):
        style = block("style")[0]
        bars = [markup for markup in drawn_samples() if "kf-bars" in markup]
        classes = [re.findall(r'class="kf-bar (kf-m-\d+)"', markup.split("</svg>")[0])
                   for markup in bars]
        widest = max(classes, key=len)
        self.assertEqual(preflight_draw.MAX_MEASURES, len(widest))
        hues = [re.search(r"fill\s*:\s*var\(--([a-z-]+)\)", rule(style, "." + name)).group(1)
                for name in widest]
        self.assertEqual(["k-step", "k-data", "k-person", "k-decision", "k-step", "k-data"], hues)

    def test_every_text_a_drawing_sets_reads_at_4_5_to_1_on_its_ground_in_both_themes(self):
        light, dark = colour_sets()
        texts = set(text for text, _, _ in DRAWN_PAIRS)
        textual = set()
        for markup in drawn_samples():
            for names in re.findall(r'<text class="([^"]+)"', markup):
                textual.update(names.split())
        textual |= {"kf-text", "kf-muted"} | {"kf-text-" + kind for kind in KINDS}
        for names, body in drawing_rules():
            paint = re.search(r"(?<![-\w])fill\s*:\s*var\(--([a-z0-9-]+)\)", body)
            if not paint:
                continue
            for selector in names:
                if set(re.findall(r"\.(kf-[a-z0-9-]+)", selector.split()[-1])) & textual:
                    self.assertIn(paint.group(1), texts, "a drawing's text in --%s, which no "
                                  "drawn pair names: %s" % (paint.group(1), selector))
        for theme, colours in (("light", light), ("dark", dark)):
            for text, ground, where in DRAWN_PAIRS:
                one, other = rgb(colours[text]), rgb(colours[ground])
                self.assertTrue(one and other, "--%s or --%s is not #rrggbb" % (text, ground))
                ratio = contrast(one, other)
                self.assertGreaterEqual(ratio, 4.5, "--%s on --%s, %s: %.2f:1 in %s"
                                        % (text, ground, where, ratio, theme))

    def test_a_card_shows_its_wide_layout_only_where_it_has_the_room(self):
        style = re.sub(r"/\*.*?\*/", "", block("style")[0], flags=re.S)
        for holder in (".card-drawing", ".key", ".overview-art"):
            self.assertIn("container-type: inline-size", rule(style, holder), holder)
        room = re.search(r"@container \(min-width: (\d+)px\) \{(.*?)\n\}", style, re.S)
        self.assertTrue(room, "nothing asks a drawing's room")
        # The wide layout where it needs shrinking by a twentieth at most - 570 px
        # of room - so a laptop's width with both panels open still takes it.
        self.assertEqual(570, int(room.group(1)))
        self.assertGreaterEqual(int(room.group(1)), 0.95 * preflight_draw.WIDE)
        self.assertIn("display: block", rule(room.group(2), ".kf-drawing.kf-wide"))
        self.assertIn("display: none", rule(room.group(2), ".kf-drawing.kf-narrow"))
        outside = style.replace(room.group(0), "")
        self.assertEqual("display: none;", rule(outside, ".kf-drawing.kf-wide").strip())
        self.assertNotIn("kf-narrow", outside, "the narrow layout hidden however little room")
        self.assertNotRegex(narrow(style), r"kf-wide|kf-narrow",
                            "the window's width, not the drawing's room, picks a layout")

    def test_the_overview_sits_above_the_cards_and_the_key_under_them(self):
        script = block("script")[0]
        self.assertIn("view.overview, view.cardsBox, view.drawn, view.otherBox", script)
        self.assertIn('el("div", { className: "drawn", hidden: true }, view.key, view.notes, '
                      "view.caption)", script)
        paint = re.search(r"function paintDrawing\(view, drawing\) \{(.*?)\n  \}", script, re.S)
        for line in ("serverMarkup(view.overviewArt, drawing.overview)",
                     "view.overview.hidden = !(drawing && drawing.overview)",
                     "serverMarkup(view.key, drawing.legend)",
                     "view.key.hidden = !(drawing && drawing.legend)"):
            self.assertIn(line, paint.group(1))
        self.assertNotRegex(re.search(r"view\.overview = el\((.*?)\);", script, re.S).group(1),
                            r"addEventListener|button|input", "the overview is clicked")

    def test_the_look_is_carried_as_classes_never_as_a_style(self):
        script = block("script")[0]
        self.assertNotRegex(script, r"\.style\b", "a style set from the script")
        self.assertNotRegex(script, r"""setAttribute\(\s*["']style""")
        self.assertNotRegex(script, r"""\bstyle\s*:""", "a style attribute given to el()")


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
            style = re.search(rb"<style>(.*?)</style>", body, re.S).group(1)
            digest = base64.b64encode(hashlib.sha256(style).digest()).decode("ascii")
            self.assertEqual(policy["style-src"], "'sha256-%s'" % digest)
            self.assertNotIn("unsafe", headers["content-security-policy"])
            self.assertNotIn(b"\r\n", body)
            self.assertNotIn(b" style=", body, "an inline style the policy would block")


class DemoTest(unittest.TestCase):

    def test_every_canned_round_and_drawing_is_one_the_server_accepts(self):
        calls = ui.demo_calls()
        for number, ids in enumerate(ui.DEMO_ROUNDS, 1):
            for drawn in ((), ui.DEMO_DRAWN, tuple(calls)):
                held = ui.check_round(ui.demo_round(number, ids, drawn))
                for call in held["calls"]:
                    self.assertEqual(call["drawing"] is not None, call["id"] in drawn)
        self.assertEqual([c for c in ui.DEMO_ROUNDS[0] if c in ui.DEMO_DRAWN], ["c1"],
                         "round 1 has one call drawn from the start")
        self.assertEqual([c for c in ui.DEMO_ROUNDS[1] if c in ui.DEMO_DRAWN], ["c4"],
                         "round 2's new call arrives drawn")
        self.assertEqual(sorted(ui.DEMO_SPECS), sorted(calls))
        shapes, captions, left_out = set(), set(), 0
        every = [(cid, spec) for cid, spec in ui.DEMO_SPECS.items()]
        every += [(cid, spec) for cid, named in ui.DEMO_SHAPES.items() for spec in named.values()]
        for cid, spec in every:
            drawn = preflight_draw.cards(spec, calls[cid])
            self.assertEqual([o["label"] for o in calls[cid]["options"]],
                             [card["option"] for card in drawn["cards"]])
            for card in drawn["cards"]:
                self.assertTrue(card["svg"].startswith("<svg"))
                left_out += "kf-none" in card["svg"]
            shapes.add(spec["shape"])
            captions.add(drawn["caption"].split(" from ")[0])
            if drawn["overview"]:
                shapes.add("overview")
        self.assertEqual(set(preflight_draw.RICH) | {"svg", "overview"}, shapes,
                         "a shape the demo never puts on the page")
        self.assertEqual({"drawn", "drawn freely by the session"}, captions)
        self.assertEqual(1, left_out, "no card left out on the page")
        for cid, named in ui.DEMO_SHAPES.items():
            for shape, spec in named.items():
                self.assertEqual((cid, shape), (spec["call"], spec["shape"]))
                self.assertNotEqual(shape, ui.DEMO_SPECS[cid]["shape"])

    def test_a_thread_naming_a_shape_draws_its_call_in_it(self):
        self.assertIs(ui.DEMO_SHAPES["c1"]["bars"], ui.demo_spec("c1", "Draw it as bars"))
        self.assertIs(ui.DEMO_SHAPES["c1"]["flow"], ui.demo_spec("c1", "could you DRAW a flow?"))
        self.assertIs(ui.DEMO_SHAPES["c3"]["bars"], ui.demo_spec("c3", "draw these as a bar"))
        self.assertIs(ui.DEMO_SHAPES["c2"]["timeline"], ui.demo_spec("c2", "Draw a timeline"))
        for cid, text in (("c1", "Draw it"), ("c1", "Draw it as a timeline"),
                          ("c2", "Draw it as bars"), ("c4", "Draw it freely")):
            self.assertIs(ui.DEMO_SPECS[cid], ui.demo_spec(cid, text), text)
        held = ui.check_round(ui.demo_round(2, ("c3", "c4"), ("c3", "c4"),
                                            {"c3": ui.DEMO_SHAPES["c3"]["bars"]}))
        self.assertEqual("bars", held["calls"][0]["drawing"]["shape"],
                         "a call asked again came back drawn in another shape")
        self.assertEqual("svg", held["calls"][1]["drawing"]["shape"])

    def test_a_scripted_reply_reads_an_option_back_and_never_takes_it(self):
        call = ui.demo_calls()["c1"]
        self.assertIn("That would be `To the unit`; pick it on the call to answer",
                      ui.demo_reply(call, "Is to the unit cheaper?"))
        self.assertIn("only its pick, Other and note answer it",
                      ui.demo_reply(call, "Why does this matter?"))

    def test_a_scripted_reply_to_a_drawing_says_it_is_drawn_and_reads_the_rest_back(self):
        call, spec = ui.demo_calls()["c1"], ui.DEMO_SPECS["c1"]
        said = ui.demo_reply(call, "Draw it, and go with to the unit", spec)
        self.assertTrue(said.startswith("Drawn from `05 §Billing`"), said)
        self.assertIn("**A drawing moves no pick**", said)
        self.assertIn("That would be `To the unit`; pick it on the call to answer", said)
        self.assertNotIn("Drawn", ui.demo_reply(call, "Draw it", None))

    def test_a_thread_asks_to_draw_in_words(self):
        for text in ("Could you draw these?", "Drawing, please", "DRAW IT"):
            self.assertTrue(ui.demo_asks_to_draw(text), text)
        for text in ("Why the first?", "Is a withdrawal refunded?", ""):
            self.assertFalse(ui.demo_asks_to_draw(text), text)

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
        drawing = state["calls"]["c1"]["drawing"]
        self.assertEqual([card["option"] for card in drawing["cards"]],
                         ["To the cent (Recommended)", "To the unit"])
        self.assertIn("the options' text is authoritative", drawing["caption"])
        self.assertIsNone(state["calls"]["c2"]["drawing"])
        self.assertIsNone(state["calls"]["c3"]["drawing"])

        on_page("POST", "ask", {"call": "c1", "text": "Is To the unit cheaper?"})
        on_page("POST", "ask", {"call": "c2", "text": "Could you draw these options?"})
        on_page("POST", "pick", {"call": "c3", "picked": ["SMS"], "note": "only if cheap?"})
        on_page("POST", "ask", {"call": "c3", "text": "Draw this one too, as bars, please."})
        state = until(lambda s: len(s["calls"]["c1"]["thread"]) == 2, "answered the thread")
        self.assertIn("<code>To the unit</code>", state["calls"]["c1"]["thread"][1]["html"])
        self.assertEqual(state["rounds"][0]["calls"][0]["state"], "open",
                         "a thread answer moved a pick")
        state = until(lambda s: len(s["calls"]["c2"]["thread"]) == 2, "answered the draw")
        self.assertIsNotNone(state["calls"]["c2"]["drawing"], "answered before it was drawn")
        self.assertEqual(len(state["calls"]["c2"]["drawing"]["cards"]), 3)
        self.assertEqual(state["calls"]["c2"]["drawing"]["shape"], "state")
        self.assertIn("Drawn from <code>06 §Payouts</code>",
                      state["calls"]["c2"]["thread"][1]["html"])
        self.assertEqual(state["rounds"][0]["calls"][1]["state"], "open",
                         "a drawing moved a pick")
        state = until(lambda s: len(s["calls"]["c3"]["thread"]) == 2, "drew the third call")
        self.assertEqual(state["calls"]["c3"]["drawing"]["shape"], "bars",
                         "a thread naming a shape drew the call in another")
        self.assertIn("kf-none", state["calls"]["c3"]["drawing"]["cards"][1]["svg"])

        on_page("POST", "submit", {"round": 1, "take_stars": True})
        state = until(lambda s: s["current"] == 2, "posted its second round")
        first = dict((c["id"], c) for c in state["rounds"][0]["calls"])
        self.assertEqual((first["c1"]["state"], first["c2"]["state"]), ("recorded", "recorded"))
        self.assertRegex(first["c1"]["ids"][0], r"^D-\d+$")
        self.assertEqual((first["c3"]["state"], first["c3"]["again"]), ("sent", 2))
        self.assertTrue(state["rounds"][0]["took_stars"])
        self.assertEqual([c["id"] for c in state["rounds"][1]["calls"]], ["c3", "c4"])
        self.assertEqual(state["calls"]["c3"]["drawing"]["shape"], "bars",
                         "a call drawn on its thread's request came back undrawn, or redrawn")
        self.assertEqual(state["calls"]["c4"]["drawing"]["shape"], "svg")
        self.assertTrue(state["calls"]["c4"]["drawing"]["caption"].startswith(
            "drawn freely by the session from 05 §Billing"))


if __name__ == "__main__":
    unittest.main()
