"""Tests for scripts/preflight_draw.py.

The module draws a call's options a card at a time for the preflight page. What
these hold it to: one card per option, in the call's order, each drawn option's
drawing laid out at 600 px and at 296 px and labelled with its option, and an
option left out saying so in fixed words; every shape - a flow, a state
diagram, zones, a sequence, bars, a timeline, facts - checked and drawn, and
`lanes` and `grid` read as a flow and as bars; a node's kind drawn as a class,
a shape and an icon, never a colour, the recommended option's drawing as every
other's; badges, callouts, the overview and the key; every part inside its
card at both widths, a string wrapped at a word and never cut; the notes and
the caption given once, as text. And what a drawing always was: only the call's
options, from sources among its cites; a spec past a limit refused rather than
cut; every string escaped; and no colour, script, style, link or id of its own.
And a free drawing - the session's own SVG - read and never trusted: every
element and attribute checked against its allow-list, the whole drawing refused
at the first thing outside it, naming it, each known attack among them; what
passes written out again from what was parsed, its ids renamed for its card,
laid out once, its facts twice, and captioned as the session's.
It has no command line: the page server imports it.
"""

import copy
import os
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import preflight_draw as pd  # noqa: E402

SCRIPT = os.path.join(ROOT, "scripts", "preflight_draw.py")
SVG = "{http://www.w3.org/2000/svg}"

STAR = "To the cent (Recommended)"
OTHER = "To the unit"
THIRD = "To the dollar"
LONG = "x" * pd.MAX_CHARS
WORDS = "word " * 11 + "words"          # 60 characters, twelve words

CALL = {
    "id": "c1", "header": "Rounding", "question": "How do refunds round?",
    "cites": ["05 §Billing", "08 §Decisions"], "multi": False,
    "options": [
        {"label": STAR, "description": "...", "star": True, "why": "..."},
        {"label": OTHER, "description": "..."},
    ],
}
CALL3 = dict(copy.deepcopy(CALL), options=CALL["options"] + [{"label": THIRD, "description": "."}])

LANES = {
    "call": "c1", "shape": "lanes", "sources": ["05 §Billing"],
    "lanes": [
        {"option": STAR, "steps": ["refund requested", "rounded to 0.01", "paid"]},
        {"option": OTHER, "steps": ["refund requested", "rounded to 1", "paid",
                                    "remainder kept"]},
    ],
    "notes": ["The ledger stores cents either way."],
}

GRID = {
    "call": "c1", "shape": "grid", "sources": ["05 §Billing"],
    "axes": ["what the customer sees", "reversible later"],
    "columns": {
        STAR: [{"text": "exact", "level": 3}, {"text": "yes", "level": 3}],
        OTHER: [{"text": "off by < 1", "level": 1}, {"text": "no", "level": 0}],
    },
}


def graph(*texts, **kinds):
    """Nodes n1, n2, ... with these texts, joined in order."""
    ids = ["n%d" % (i + 1) for i in range(len(texts))]
    return {"nodes": [dict({"id": nid, "text": text}, **({"kind": kinds[nid]} if nid in kinds
                                                         else {}))
                      for nid, text in zip(ids, texts)],
            "edges": [{"from": a, "to": b} for a, b in zip(ids, ids[1:])]}


FLOW = {
    "call": "c1", "shape": "flow", "sources": ["05 §Billing"],
    "options": {
        STAR: {"nodes": [{"id": "ask", "text": "refund requested", "kind": "person"},
                         {"id": "round", "text": "rounded to 0.01", "kind": "decision",
                          "note": "half a cent rounds up"},
                         {"id": "ledger", "text": "ledger", "kind": "data"},
                         {"id": "paid", "text": "paid", "kind": "outcome"},
                         {"id": "late", "text": "paid late", "kind": "risk"}],
               "edges": [{"from": "ask", "to": "round"},
                         {"from": "round", "to": "ledger", "text": "always"},
                         {"from": "ledger", "to": "paid"},
                         {"from": "round", "to": "late", "text": "on a holiday", "line": "dashed"},
                         {"from": "late", "to": "round", "text": "retried", "line": "dotted"}],
               "facts": [{"mark": "+", "text": "exact to the cent"}]},
        OTHER: graph("refund requested", "rounded to 1", "paid"),
    },
    "notes": ["The ledger stores cents either way."],
}

STATE = {
    "call": "c1", "shape": "state", "sources": ["05 §Billing"], "numbered": True,
    "options": {
        STAR: {"nodes": [{"id": "fail", "text": "Payout fails", "kind": "start"},
                         {"id": "wait", "text": "Waiting", "note": "1 min, then 10 min, then 1 h"},
                         {"id": "try", "text": "Retrying"},
                         {"id": "paid", "text": "Paid", "kind": "outcome"},
                         {"id": "done", "text": "Closed", "kind": "end"}],
               "edges": [{"from": "fail", "to": "wait"}, {"from": "wait", "to": "try"},
                         {"from": "try", "to": "wait", "text": "fails", "line": "dashed"},
                         {"from": "try", "to": "try", "text": "again"},
                         {"from": "try", "to": "paid"}, {"from": "paid", "to": "done"}]},
        OTHER: {"nodes": [{"id": "fail", "text": "Payout fails", "kind": "start"},
                          {"id": "ops", "text": "A person looks", "kind": "person"}],
                "edges": [{"from": "fail", "to": "ops"}]},
    },
}

ZONES = {
    "call": "c1", "shape": "zones", "sources": ["05 §Billing"], "numbered": True,
    "zones": ["the browser", "our server", "the bank"],
    "options": {
        STAR: {"nodes": [{"id": "a", "text": "asks", "zone": "the browser", "kind": "person"},
                         {"id": "b", "text": "rounds", "zone": "our server"},
                         {"id": "c", "text": "pays", "zone": "the bank", "kind": "outcome"}],
               "edges": [{"from": "a", "to": "b", "text": "post"}, {"from": "b", "to": "c"}]},
        OTHER: {"nodes": [{"id": "a", "text": "asks", "zone": "the browser"},
                          {"id": "b", "text": "rounds", "zone": "our server"}],
                "edges": [{"from": "a", "to": "b"}]},
    },
}

SEQUENCE = {
    "call": "c1", "shape": "sequence", "sources": ["05 §Billing"],
    "actors": [{"name": "Customer", "kind": "person"}, {"name": "Server"},
               {"name": "Ledger", "kind": "data"}],
    "options": {
        STAR: {"messages": [{"from": "Customer", "to": "Server", "text": "asks for a refund"},
                            {"from": "Server", "to": "Ledger", "text": "writes cents"},
                            {"from": "Server", "to": "Server", "text": "rounds", "line": "dashed"},
                            {"from": "Ledger", "to": "Customer", "text": "pays"}]},
        OTHER: {"messages": [{"from": "Customer", "to": "Server", "text": "asks"}]},
    },
}

BARS = {
    "call": "c1", "shape": "bars", "sources": ["05 §Billing"],
    "measures": ["latency", "what the customer sees"],
    "options": {
        STAR: {"values": [{"value": 120, "unit": "ms", "text": "p95"},
                          {"level": 3, "text": "exact"}]},
        OTHER: {"values": [{"value": 60, "unit": "ms"}, {"level": 1, "text": "off by < 1"}]},
    },
}

TIMELINE = {
    "call": "c1", "shape": "timeline", "sources": ["05 §Billing"],
    "marks": ["day 1", "week 1", "month 1"], "tracks": ["build", "ship"],
    "options": {
        STAR: {"items": [{"track": "build", "at": 0, "to": 1, "text": "rounding"},
                         {"track": "ship", "at": 2, "text": "live", "kind": "outcome"}]},
        OTHER: {"items": [{"track": "ship", "at": 1, "text": "live", "kind": "risk"}]},
    },
}

FACTS = {
    "call": "c1", "shape": "facts", "sources": ["05 §Billing"],
    "options": {
        STAR: {"facts": [{"mark": "+", "text": "exact"}, {"mark": "-", "text": "more rows"},
                         {"mark": "=", "text": "cents stored"}]},
        OTHER: {"facts": [{"mark": "=", "text": "cents stored"}]},
    },
}

QUADRANT = {"kind": "quadrant", "x": {"name": "cost", "low": "cheap", "high": "dear"},
            "y": {"name": "exactness", "low": "rough", "high": "exact"},
            "points": {STAR: {"x": 2, "y": 3}, OTHER: {"x": 0, "y": 1}}}

SAMPLES = {"lanes": LANES, "grid": GRID, "flow": FLOW, "state": STATE, "zones": ZONES,
           "sequence": SEQUENCE, "bars": BARS, "timeline": TIMELINE, "facts": FACTS}

# A free drawing - the session's own SVG - using every part its allow-list
# holds: a gradient and a marker, each with an id another part refers to,
# text in a tspan, a transform, and colour through the page's classes alone.
FREE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 300" width="600" height="300">'
    '<title>A ledger</title><desc>one row per refund</desc>'
    '<defs><linearGradient id="band" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">'
    '<stop offset="0" class="kf-stop-step"/><stop offset="100%" class="kf-stop-soft-data"'
    ' stop-color="currentColor" stop-opacity="0.8"/></linearGradient>'
    '<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5" fx="0.4" fy="0.4"'
    ' gradientTransform="scale(1 0.8)"><stop offset="0" class="kf-stop-outcome"/></radialGradient>'
    '<marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7"'
    ' markerUnits="strokeWidth" orient="auto-start-reverse">'
    '<path d="M0 0 L10 5 L0 10 Z" class="kf-solid-data"/></marker></defs>'
    '<g transform="translate(0 4) rotate(2 300 150)" opacity="0.95">'
    '<rect x="22" y="22" width="300" height="160" rx="12" class="kf-shadow"/>'
    '<rect x="20" y="18" width="300" height="160" rx="12" ry="12" class="kf-panel kf-line"'
    ' stroke-width="1.5" fill-opacity="1" stroke-opacity="1"/>'
    '<rect x="20" y="18" width="300" height="40" fill="url(#band)"/>'
    '<text x="38" y="48" class="kf-text kf-bold" font-size="24" font-weight="700"'
    ' text-anchor="start" dominant-baseline="auto" letter-spacing="0.5">Ledger'
    ' <tspan dx="6" dy="0" class="kf-muted" font-style="italic">rows</tspan></text>'
    '</g>'
    '<line x1="330" y1="100" x2="380" y2="100" class="kf-line" stroke-dasharray="5 4"'
    ' stroke-linecap="round"/>'
    '<polyline points="380,100 400,90 414,104" fill="none" class="kf-stroke-data"'
    ' stroke-linejoin="round" marker-end="url(#tip)"/>'
    '<polygon points="500,40 540,80 500,120" class="kf-fill-risk kf-stroke-risk"'
    ' marker-start="url(#tip)" marker-mid="url(#tip)"/>'
    '<ellipse cx="470" cy="200" rx="46" ry="30" fill="url(#glow)" stroke="currentColor"/>'
    '<circle cx="470" cy="100" r="46" class="kf-fill-outcome kf-stroke-outcome" stroke-width="2"/>'
    '<text x="470" y="270" class="kf-text-outcome" text-anchor="middle">reconciled</text>'
    '</svg>')

FREE = {
    "call": "c1", "shape": "svg", "sources": ["05 §Billing"],
    "options": {STAR: {"svg": FREE_SVG, "facts": [{"mark": "+", "text": "finance reads it"}]},
                OTHER: {"svg": FREE_SVG}},
}


def spec(base, **changes):
    s = copy.deepcopy(base)
    for key, value in changes.items():
        if value is None:
            s.pop(key, None)
        else:
            s[key] = value
    return s


def with_option(base, label, value):
    s = copy.deepcopy(base)
    s["options"][label] = value
    return s


def split(markup):
    """The SVGs one string of markup holds, each parsed."""
    return [ET.fromstring(part) for part in re.findall(r"<svg\b.*?</svg>", markup, re.S)]


def classes(el):
    return (el.get("class") or "").split()


def lines(el):
    """The lines one text element shows, unescaped."""
    return [span.text for span in el.iter(SVG + "tspan")]


def said(svg, cls=None):
    """Every string a drawing shows, its lines joined by a space, in order - or
    only those of one class."""
    return [" ".join(lines(el)) for el in svg.iter(SVG + "text")
            if cls is None or cls in classes(el)]


def found(svg, cls):
    return [el for el in svg.iter() if cls in classes(el)]


def drawn(base, call=CALL):
    return pd.cards(base, call)


def layouts(base, call=CALL):
    """Each card's two SVGs, wide and narrow, in the call's order."""
    return [split(card["svg"]) for card in drawn(base, call)["cards"]]


def free(markup):
    """A flow whose overview is the free drawing `markup` - drawn, or refused."""
    return drawn(spec(FLOW, overview={"kind": "svg", "svg": markup}))


def inside(body, box="0 0 100 100"):
    """`body` inside a free drawing's one root."""
    return '<svg viewBox="%s">%s</svg>' % (box, body)


def outside(svg):
    """Every text, box and circle that leaves its drawing, by the module's own
    estimate of a line's width at its size."""
    width, height = float(svg.get("width")), float(svg.get("height"))
    out = []
    for text in svg.iter(SVG + "text"):
        size = int(text.get("font-size") or svg.get("font-size"))
        anchor = text.get("text-anchor", "start")
        for span in text.iter(SVG + "tspan"):
            x, y = float(span.get("x")), float(span.get("y"))
            w = pd.units(span.text) * pd.CHAR_AT[size]
            x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
            if x0 < -0.01 or x0 + w > width + 0.01 or y - size < -0.5 or y > height + 0.01:
                out.append("text %r at %.1f-%.1f, %.1f" % (span.text, x0, x0 + w, y))
    for rect in svg.iter(SVG + "rect"):
        x, y = float(rect.get("x")), float(rect.get("y"))
        w, h = float(rect.get("width")), float(rect.get("height"))
        if x < -0.01 or x + w > width + 0.01 or y < -0.01 or y + h > height + 0.01:
            out.append("box %s at %.1f-%.1f, %.1f-%.1f" % (rect.get("class"), x, x + w, y, y + h))
    for circle in svg.iter(SVG + "circle"):
        cx, cy, r = (float(circle.get(k)) for k in ("cx", "cy", "r"))
        if cx - r < -0.01 or cx + r > width + 0.01 or cy - r < -0.01 or cy + r > height + 0.01:
            out.append("circle at %.1f, %.1f" % (cx, cy))
    return out


class DrawsACardAtATime(unittest.TestCase):

    def test_one_card_per_option_in_the_calls_order_whatever_the_specs(self):
        for shape, base in SAMPLES.items():
            with self.subTest(shape=shape):
                if shape == "lanes":
                    reordered = spec(base, lanes=list(reversed(base["lanes"])))
                elif shape == "grid":
                    reordered = spec(base, columns=dict(reversed(list(base["columns"].items()))))
                else:
                    reordered = spec(base, options=dict(reversed(list(base["options"].items()))))
                for s in (base, reordered):
                    self.assertEqual([STAR, OTHER], [c["option"] for c in drawn(s)["cards"]])

    def test_each_drawn_card_is_laid_out_wide_and_narrow(self):
        for shape, base in SAMPLES.items():
            with self.subTest(shape=shape):
                for wide, narrow in layouts(base):
                    self.assertEqual((pd.WIDE, pd.NARROW), (600, 296))
                    self.assertEqual(str(pd.WIDE), wide.get("width"))
                    self.assertEqual(str(pd.NARROW), narrow.get("width"))
                    self.assertIn("kf-wide", classes(wide))
                    self.assertIn("kf-narrow", classes(narrow))
                    for svg in (wide, narrow):
                        self.assertEqual("0 0 %s %s" % (svg.get("width"), svg.get("height")),
                                         svg.get("viewBox"))
                        self.assertIn("kf-card", classes(svg))

    def test_each_card_is_labelled_with_its_option_for_a_screen_reader(self):
        for shape, base in SAMPLES.items():
            for card in drawn(base)["cards"]:
                for svg in split(card["svg"]):
                    self.assertEqual("img", svg.get("role"))
                    self.assertEqual(card["option"], svg.get("aria-label"))
                    self.assertEqual(card["option"], svg.find(SVG + "title").text)

    def test_the_recommended_option_is_marked_on_its_root_where_the_call_marks_it(self):
        reordered = spec(FLOW, options=dict(reversed(list(FLOW["options"].items()))))
        for card in drawn(reordered)["cards"]:
            for svg in split(card["svg"]):
                self.assertEqual(card["option"] == STAR, "kf-star" in classes(svg))
                for el in svg.iter():
                    if el is not svg:
                        self.assertNotIn("kf-star", classes(el))

    def test_the_notes_and_the_caption_are_given_once_as_text(self):
        hostile = "<b>cents</b> & more"
        result = drawn(spec(FLOW, sources=["05 §Billing", "08 §Decisions"],
                            notes=["The ledger stores cents either way.", hostile]))
        self.assertEqual(["The ledger stores cents either way.", hostile], result["notes"])
        self.assertEqual("drawn from 05 §Billing, 08 §Decisions — "
                         "the options' text is authoritative", result["caption"])
        self.assertEqual(result["caption"], pd.caption(["05 §Billing", "08 §Decisions"]))
        for card in result["cards"]:
            for svg in split(card["svg"]):
                for text in result["notes"] + [result["caption"]]:
                    self.assertNotIn(text, said(svg))
        self.assertEqual([], drawn(GRID)["notes"])

    def test_the_shape_returned_is_the_specs(self):
        for shape, base in SAMPLES.items():
            self.assertEqual(shape, drawn(base)["shape"])

    def test_the_spec_and_the_call_are_not_changed(self):
        for base in SAMPLES.values():
            before, call = copy.deepcopy(base), copy.deepcopy(CALL)
            drawn(base)
            self.assertEqual((before, call), (base, CALL))


class ReadsTheOldShapes(unittest.TestCase):
    """`lanes` and `grid` are still read: a lane as a flow, a grid as bars."""

    def test_a_lane_is_a_flow_of_its_own_steps_joined_in_order(self):
        for steps, (wide, narrow) in zip([lane["steps"] for lane in LANES["lanes"]],
                                         layouts(LANES)):
            for svg in (wide, narrow):
                self.assertIn("kf-flow", classes(svg))
                self.assertEqual(steps, said(svg, "kf-node-text"))
                nodes = found(svg, "kf-node")
                self.assertEqual(len(steps), len(nodes))
                for node in nodes:
                    self.assertIn("kf-k-step", classes(node))
                edges = found(svg, "kf-edge")[0]
                self.assertEqual(len(steps) - 1, len(edges.findall(SVG + "path"))
                                 - len(found(edges, "kf-head")))
                self.assertEqual(len(steps) - 1, len(found(edges, "kf-head")))
                self.assertNotIn("stroke-dasharray", ET.tostring(edges, encoding="unicode"))
                tops = [float(n.find(SVG + "rect").get("y")) for n in nodes
                        if n.find(SVG + "rect") is not None]
                self.assertEqual(sorted(tops), tops, "steps run top to bottom")

    def test_a_grid_is_bars_each_axis_a_measure_and_each_cell_a_level_with_its_words(self):
        for cells, (wide, narrow) in zip(GRID["columns"].values(), layouts(GRID)):
            for svg in (wide, narrow):
                self.assertIn("kf-bars", classes(svg))
                self.assertEqual(GRID["axes"], said(svg, "kf-bar-name"))
                self.assertEqual([c["text"] for c in cells], said(svg, "kf-bar-value"))
                track = float(found(svg, "kf-bar-track")[0].get("width"))
                bars = [float(b.get("width")) for b in found(svg, "kf-bar")]
                self.assertEqual([round(track * c["level"] / 3, 1) for c in cells
                                  if c["level"]], [round(b, 1) for b in bars])

    def test_an_old_shape_may_leave_an_option_out(self):
        lanes = spec(LANES, lanes=[LANES["lanes"][0], {"option": THIRD, "steps": ["paid"]}])
        cards = drawn(lanes, CALL3)["cards"]
        self.assertEqual([pd.NOTHING], said(split(cards[1]["svg"])[0]))
        grid = spec(GRID, columns={STAR: GRID["columns"][STAR],
                                   THIRD: GRID["columns"][OTHER]})
        cards = drawn(grid, CALL3)["cards"]
        self.assertEqual([pd.NOTHING], said(split(cards[1]["svg"])[0]))


class DrawsEachShape(unittest.TestCase):

    def test_a_flow_draws_its_nodes_by_kind_and_its_lines_by_style(self):
        wide = layouts(FLOW)[0][0]
        nodes = found(wide, "kf-node")
        kinds = [[c for c in classes(n) if c.startswith("kf-k-")] for n in nodes]
        self.assertEqual(sorted([["kf-k-person"], ["kf-k-decision"], ["kf-k-data"],
                                 ["kf-k-outcome"], ["kf-k-risk"]]), sorted(kinds))
        self.assertEqual(sorted(n["text"] for n in FLOW["options"][STAR]["nodes"]),
                         sorted(said(wide, "kf-node-text")))
        self.assertEqual(["always", "on a holiday", "retried"], sorted(said(wide, "kf-edge-text")))
        paths = found(wide, "kf-edge")[0].findall(SVG + "path")
        dashes = sorted(p.get("stroke-dasharray") or "" for p in paths
                        if "kf-head" not in classes(p))
        self.assertEqual(sorted(["", "", "", pd.DASH["dashed"], pd.DASH["dotted"]]), dashes)

    def test_a_kind_has_its_own_shape_as_well_as_its_class(self):
        tags = {}
        for node in found(layouts(FLOW)[0][0], "kf-node"):
            kind = [c for c in classes(node) if c.startswith("kf-k-")][0][5:]
            shape = [el for el in node if "kf-shape" in classes(el)][0]
            tags[kind] = shape.tag[len(SVG):]
        self.assertEqual({"person": "rect", "decision": "polygon", "data": "path",
                          "outcome": "rect", "risk": "polygon"}, tags)

    def test_a_state_diagram_has_its_start_its_end_and_a_loop_to_itself(self):
        wide = layouts(STATE)[0][0]
        self.assertEqual(1, len(found(wide, "kf-k-start")))
        self.assertEqual(1, len(found(wide, "kf-k-end")))
        self.assertEqual(1, len(found(wide, "kf-end-ring")))
        self.assertIn("again", said(wide, "kf-edge-text"))
        for shape, base in (("flow", FLOW), ("zones", ZONES)):
            looped = copy.deepcopy(base)
            first = next(iter(looped["options"].values()))
            node = first["nodes"][0]["id"]
            first["edges"].append({"from": node, "to": node})
            with self.subTest(shape):
                with self.assertRaises(pd.SpecError):
                    drawn(looped)

    def test_zones_name_each_zone_and_hold_each_node_in_its_own(self):
        wide, narrow = layouts(ZONES)[0]
        self.assertEqual(ZONES["zones"], said(wide, "kf-zone-name"))
        boxes = [(float(z.get("x")), float(z.get("x")) + float(z.get("width")))
                 for z in found(wide, "kf-zone") if "kf-shadow" not in classes(z)]
        for node, zone in zip(ZONES["options"][STAR]["nodes"], (0, 1, 2)):
            el = [n for n in found(wide, "kf-node") if node["text"] in said(n)][0]
            shape = [s for s in el if "kf-shape" in classes(s)][0]
            x = float(shape.get("x") or shape.get("points").split(",")[0])
            self.assertTrue(boxes[zone][0] <= x <= boxes[zone][1], node["text"])
        self.assertEqual(ZONES["zones"], said(narrow, "kf-chip"),
                         "a narrow card's every node names its zone")
        self.assertEqual([], found(narrow, "kf-zone"))

    def test_a_sequence_draws_lifelines_and_numbered_messages(self):
        wide, narrow = layouts(SEQUENCE)[0]
        self.assertEqual(3, len(found(wide, "kf-lifeline")))
        messages = SEQUENCE["options"][STAR]["messages"]
        self.assertEqual([m["text"] for m in messages], said(wide, "kf-msg-text"))
        self.assertEqual(["1", "2", "3", "4"], said(wide, "kf-badge-text"))
        self.assertEqual(["Customer → Server", "Server → Ledger", "Server, to itself",
                          "Ledger → Customer"], said(narrow, "kf-seq-head"))
        self.assertEqual(["1", "2", "3", "4"], said(narrow, "kf-badge-text"))

    def test_bars_draw_a_level_as_its_share_and_a_number_against_the_largest(self):
        expected = {STAR: (["120 ms · p95", "exact"], [1.0, 1.0]),
                    OTHER: (["60 ms", "off by < 1"], [0.5, 1 / 3.0])}
        for card in drawn(BARS)["cards"]:
            words, shares = expected[card["option"]]
            for svg in split(card["svg"]):
                self.assertEqual(BARS["measures"], said(svg, "kf-bar-name"))
                self.assertEqual(words, said(svg, "kf-bar-value"))
                track = float(found(svg, "kf-bar-track")[0].get("width"))
                widths = [float(b.get("width")) for b in found(svg, "kf-bar")]
                for share, width in zip(shares, widths):
                    self.assertAlmostEqual(track * share, width, delta=0.1)

    def test_a_bar_at_level_0_or_at_0_draws_no_bar_and_still_says_so(self):
        nothing = with_option(BARS, OTHER, {"values": [{"value": 0, "unit": "ms"},
                                                       {"level": 0, "text": "none"}]})
        wide = layouts(nothing)[1][0]
        self.assertEqual([], found(wide, "kf-bar"))
        self.assertEqual(["0 ms", "none"], said(wide, "kf-bar-value"))

    def test_a_timeline_draws_its_marks_and_its_items_on_their_tracks(self):
        wide, narrow = layouts(TIMELINE)[0]
        for svg in (wide, narrow):
            self.assertEqual(TIMELINE["marks"], said(svg, "kf-tl-mark"))
            self.assertEqual(TIMELINE["tracks"], said(svg, "kf-tl-track"))
            self.assertEqual(["rounding", "live"], said(svg, "kf-tl-text"))
            items = found(svg, "kf-item")
            self.assertEqual(["kf-k-step", "kf-k-outcome"],
                             [[c for c in classes(i) if c.startswith("kf-k-")][0] for i in items])
            self.assertEqual("rect", items[0][0].tag[len(SVG):], "a range runs mark to mark")
            self.assertEqual("circle", items[1][0].tag[len(SVG):], "a point sits at its mark")

    def test_facts_alone_and_facts_under_any_shape(self):
        wide = layouts(FACTS)[0][0]
        self.assertEqual(["exact", "more rows", "cents stored"], said(wide, "kf-fact-text"))
        self.assertEqual(["kf-mark-gain", "kf-mark-cost", "kf-mark-fact"],
                         [[c for c in classes(f) if c.startswith("kf-mark-")][0]
                          for f in found(wide, "kf-fact")])
        for shape, base in SAMPLES.items():
            if shape in ("lanes", "grid", "facts"):
                continue
            under = copy.deepcopy(base)
            next(iter(under["options"].values()))["facts"] = [{"mark": "-", "text": "a cost"}]
            with self.subTest(shape):
                for svg in layouts(under)[0]:
                    self.assertEqual(["a cost"], said(svg, "kf-fact-text"))

class DrawsAFreeDrawing(unittest.TestCase):

    def test_what_passes_is_written_out_again_from_what_was_parsed(self):
        given = ("<SVG VIEWBOX='0 0 100  50'  Width='100'>\n  <RECT  X='1' Y = \"2\" WIDTH='3'"
                 " HEIGHT='4' CLASS=' kf-panel   kf-line '/>\n  <TEXT x=\"5\" y=\"6\">a &lt;b&gt;"
                 " &amp; &quot;c&quot; <TSPAN>d</TSPAN></TEXT>\n</SVG>")
        svg = split(free(given)["overview"])[0]
        self.assertEqual("0 0 100 50", svg.get("viewBox"))
        markup = free(given)["overview"]
        self.assertIn('<rect x="1" y="2" width="3" height="4" class="kf-panel kf-line"/>'
                      '<text x="5" y="6">a &lt;b&gt; &amp; &quot;c&quot; <tspan>d</tspan></text>',
                      markup)
        self.assertNotIn("\n", markup)
        self.assertNotIn("'", markup)
        # Text that spells markup stays text: escaped, never a tag.
        smuggled = free(inside("<text>&lt;script&gt;alert(1)&lt;/script&gt;</text>"))["overview"]
        self.assertNotIn("<script", smuggled)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", smuggled)
        self.assertEqual(["<script>alert(1)</script>"],
                         [el.text for el in split(smuggled)[0].iter(SVG + "text")])

    def test_every_part_of_the_allow_list_passes_in_its_own_spelling(self):
        svg = split(drawn(FREE)["cards"][0]["svg"])[0]
        tags = set(el.tag[len(SVG):] for el in svg.iter())
        self.assertEqual({"svg", "title", "desc", "defs", "linearGradient", "radialGradient",
                          "stop", "marker", "path", "g", "rect", "text", "tspan", "line",
                          "polyline", "polygon", "ellipse", "circle"}, tags)
        self.assertEqual(["To the cent (Recommended)", "A ledger"],
                         [el.text for el in svg.iter(SVG + "title")])
        marker = next(svg.iter(SVG + "marker"))
        for name in ("viewBox", "refX", "refY", "markerWidth", "markerHeight", "markerUnits"):
            self.assertIsNotNone(marker.get(name), name)
        self.assertIsNotNone(next(svg.iter(SVG + "radialGradient")).get("gradientTransform"))

    def test_its_ids_are_renamed_for_its_card_and_every_reference_with_them(self):
        result = drawn(spec(FREE, overview={"kind": "svg", "svg": FREE_SVG}))
        prefixes = []
        for markup in [result["cards"][0]["svg"], result["cards"][1]["svg"], result["overview"]]:
            svg = split(markup)[0]
            ids = [el.get("id") for el in svg.iter() if el.get("id")]
            self.assertEqual(3, len(ids))
            prefix = ids[0].rsplit("-", 1)[0]
            self.assertEqual(sorted(prefix + "-" + i for i in ("band", "glow", "tip")), sorted(ids))
            refs = re.findall(r"url\(#([^)]+)\)", markup)
            self.assertEqual(5, len(refs))
            self.assertTrue(set(refs) <= set(ids), refs)
            self.assertNotIn('id="band"', markup)
            self.assertNotIn("url(#tip)", markup)
            prefixes.append(prefix)
        self.assertEqual(3, len(set(prefixes)), "two cards of one call share an id")
        again = drawn(spec(FREE, overview={"kind": "svg", "svg": FREE_SVG}))
        self.assertEqual(result, again, "the names are not the same from one drawing to the next")
        other = drawn(dict(FREE, call="c2"), dict(CALL, id="c2"))["cards"][0]["svg"]
        self.assertNotIn(prefixes[0], other, "two calls' cards share an id")

    def test_it_is_laid_out_once_and_scaled_and_its_facts_twice(self):
        star, other = layouts(FREE)
        self.assertEqual(3, len(star))
        self.assertEqual(["kf-card", "kf-drawing", "kf-free", "kf-star"], sorted(classes(star[0])))
        self.assertEqual(("600", "300", "0 0 600 300"),
                         (star[0].get("width"), star[0].get("height"), star[0].get("viewBox")))
        self.assertEqual(str(pd.FREE_FONT), star[0].get("font-size"))
        self.assertEqual([("kf-facts", "kf-wide", "600"), ("kf-facts", "kf-narrow", "296")],
                         [(c, l, s.get("width")) for s in star[1:]
                          for c, l in [(classes(s)[2], classes(s)[3])]])
        self.assertEqual(["finance reads it"], said(star[1], "kf-fact-text"))
        self.assertEqual(1, len(other), "a free drawing with no facts is one SVG")
        self.assertNotIn("kf-star", classes(other[0]))
        for box, size in (("0 0 1200 900", ("600", "450")), ("0 0 300 100", ("300", "100")),
                          ("0 0 2000 3000", ("600", "900"))):
            svg = split(free(inside("<g/>", box))["overview"])[0]
            self.assertEqual(size, (svg.get("width"), svg.get("height")), box)
            self.assertEqual(box, svg.get("viewBox"))

    def test_the_caption_names_it_as_the_sessions(self):
        freely = "drawn freely by the session from 05 §Billing — the options' text is authoritative"
        self.assertEqual(freely, drawn(FREE)["caption"])
        self.assertEqual(freely, free(FREE_SVG)["caption"])
        self.assertEqual("drawn from 05 §Billing — the options' text is authoritative",
                         drawn(spec(FLOW, overview=QUADRANT))["caption"])
        self.assertEqual(freely, pd.caption(["05 §Billing"], free=True))

    def test_a_free_overview_is_drawn_once_above_the_cards(self):
        result = free(FREE_SVG)
        self.assertEqual(1, len(split(result["overview"])))
        overview = split(result["overview"])[0]
        self.assertEqual(["kf-drawing", "kf-free", "kf-overview"], sorted(classes(overview)))
        self.assertEqual("Overview, drawn freely by the session", overview.get("aria-label"))
        self.assertEqual(2, len(split(drawn(spec(FLOW, overview=QUADRANT))["overview"])))
        with self.assertRaises(pd.SpecError) as caught:
            drawn(spec(FLOW, overview={"kind": "svg", "svg": FREE_SVG, "x": QUADRANT["x"]}))
        self.assertIn("the overview has no key x", str(caught.exception))

    def test_its_colour_comes_only_through_the_pages_classes(self):
        result = drawn(spec(FREE, overview={"kind": "svg", "svg": FREE_SVG}))
        for markup in [c["svg"] for c in result["cards"]] + [result["overview"]]:
            self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", markup))
            for word in ("<script", "<style", " style=", "href", "<foreignObject", "<image",
                         "<use", "javascript:"):
                self.assertNotIn(word, markup)
            self.assertIsNone(re.search(r"\son[a-z]+=", markup))
            for svg in split(markup):
                for el in list(svg.iter())[1:]:
                    self.assertIsNone(el.get("style"))
                    for paint in ("fill", "stroke"):
                        if el.get(paint) is not None:
                            self.assertRegex(el.get(paint), r"^(none|currentColor|url\(#kf"
                                                            r"[0-9a-f]{10}-[a-z]+\))$")
                    if el.get("stop-color") is not None:
                        self.assertEqual("currentColor", el.get("stop-color"))
                    for name in classes(el):
                        self.assertIn(name, pd.FREE_CLASSES | {"kf-facts-box", "kf-shadow",
                                                               "kf-fact", "kf-mark-gain",
                                                               "kf-sym", "kf-fact-text"})

    def test_the_rest_of_a_drawing_holds_for_a_free_one(self):
        with self.assertRaises(pd.SpecError):
            drawn(spec(FREE, options={STAR: {"svg": FREE_SVG}, THIRD: {"svg": FREE_SVG}}))
        with self.assertRaises(pd.SpecError):
            drawn(spec(FREE, options={STAR: {"svg": FREE_SVG}}))
        with self.assertRaises(pd.SpecError):
            drawn(spec(FREE, sources=["07 §Nowhere"]))
        for wrong in (spec(FREE, numbered=True),
                      with_option(FLOW, STAR, dict(FLOW["options"][STAR], svg=FREE_SVG)),
                      with_option(FREE, STAR, {"facts": [{"mark": "+", "text": "x"}]}),
                      with_option(FREE, STAR, {"svg": FREE_SVG, "note": "x"}),
                      with_option(FREE, STAR, {"svg": 7})):
            with self.assertRaises(pd.SpecError):
                drawn(wrong)
        left_out = drawn(spec(FREE, options={STAR: {"svg": FREE_SVG}, THIRD: {"svg": FREE_SVG}}),
                         CALL3)["cards"]
        self.assertIn("kf-none", classes(split(left_out[1]["svg"])[0]))


class RefusesAFreeDrawingAtTheFirstThingOutsideIt(unittest.TestCase):
    """Each attack, refused whole, and named in the refusal."""

    def refused(self, cases):
        for name, markup, named in cases:
            with self.subTest(name):
                with self.assertRaises(pd.SpecError) as caught:
                    free(markup)
                message = str(caught.exception)
                self.assertIn("the free overview is refused: ", message)
                self.assertIn(named, message)

    def test_an_element_outside_its_list(self):
        self.refused([
            ("script", inside("<script>alert(1)</script>"), "<script>"),
            ("script, in capitals", inside("<SCRIPT>alert(1)</SCRIPT>"), "<script>"),
            ("a link", inside('<a href="https://example.com"><rect/></a>'), "<a>"),
            ("use", inside('<use href="#x"/>'), "<use>"),
            ("style as an element", inside("<style>rect { fill: red }</style>"), "<style>"),
            ("foreignObject", inside("<foreignObject><div>hi</div></foreignObject>"),
             "<foreignobject>"),
            ("image", inside('<image href="x.png" width="9" height="9"/>'), "<image>"),
            ("a filter", inside('<filter id="f"/>'), "<filter>"),
            ("an animation", inside('<rect><set attributeName="x" to="1"/></rect>'), "<set>"),
            ("a nested svg", inside('<svg viewBox="0 0 9 9"></svg>'), "an <svg> inside"),
            ("a tspan outside text", inside("<tspan>a</tspan>"), "<tspan> outside <text>"),
            ("an element inside text", inside("<text>a<rect/></text>"), "<rect> inside <text>"),
            ("an element inside a desc", inside("<desc>a<g/></desc>"), "<g> inside <desc>"),
            ("a stop outside a gradient", inside('<stop offset="0"/>'), "<stop> outside"),
        ])

    def test_an_attribute_outside_its_list(self):
        self.refused([
            ("an event attribute", inside('<rect onclick="alert(1)"/>'), "onclick"),
            ("an event attribute whose value is a plain word", inside('<rect onclick="go"/>'),
             "onclick"),
            ("an event on the root", '<svg viewBox="0 0 9 9" onload="alert(1)"></svg>', "onload"),
            ("a link", inside('<rect href="https://example.com"/>'), "href"),
            ("an xlink", inside('<linearGradient id="g" xlink:href="#h"/>'), "xlink:href"),
            ("style as an attribute", inside('<rect style="fill: red"/>'), "style"),
            ("a font of its own", inside('<text font-family="x">a</text>'), "font-family"),
            ("a clip leaving the drawing", inside('<rect clip-path="url(x.svg#c)"/>'),
             "clip-path"),
            ("a root's class", '<svg viewBox="0 0 9 9" class="kf-panel"></svg>', "class"),
            ("an attribute twice", inside('<rect x="1" x="2"/>'), "x twice"),
            ("an attribute with no value", inside("<rect hidden/>"), "hidden"),
            ("a marker's viewBox elsewhere", inside('<rect viewBox="0 0 1 1"/>'),
             "only a <marker>"),
            ("a path's d elsewhere", inside('<rect d="M0 0"/>'), "only a <path>"),
            ("a word that is not one", inside('<text text-anchor="url(#x)">a</text>'),
             "not a plain word"),
            ("a number that is not one", inside('<rect x="calc(1px)"/>'), "not a number"),
            ("a path that is not one", inside('<path d="M0 0 url(#x)"/>'), "not a path"),
        ])

    def test_a_colour_or_a_link_of_its_own(self):
        self.refused([
            ("a named colour", inside('<rect fill="red"/>'), "'red'"),
            ("a hex colour", inside('<rect stroke="#ff0000"/>'), "#ff0000"),
            ("an rgb colour", inside('<rect fill="rgb(255,0,0)"/>'), "rgb("),
            ("a stop's colour", inside('<linearGradient id="g"><stop stop-color="#fff"/>'
                                       '</linearGradient>'), "stop-color"),
            ("a url() out", inside('<rect fill="url(https://example.com/x.svg#a)"/>'),
             "url(https://"),
            ("a url() to another file", inside('<path d="M0 0" marker-end="url(x.svg#m)"/>'),
             "marker-end"),
            ("javascript: in a transform", inside('<rect transform="javascript:alert(1)"/>'),
             "javascript:"),
            ("javascript: as a paint", inside('<rect fill="javascript:alert(1)"/>'),
             "javascript:"),
            ("an unknown class", inside('<rect class="kf-panel evil"/>'), "'evil'"),
            ("a class of the page's not for drawing", inside('<rect class="kf-star"/>'),
             "'kf-star'"),
        ])

    def test_an_id_or_a_reference_outside_its_list(self):
        self.refused([
            ("an id outside a gradient or a marker", inside('<rect id="r"/>'), "id 'r'"),
            ("an id that is not a plain name",
             inside('<marker id="a b"/>'), "not a plain name"),
            ("an id twice", inside('<marker id="m"/><marker id="m"/>'), "'m' is given twice"),
            ("a reference to an undefined id", inside('<rect fill="url(#nope)"/>'), "#nope"),
            ("a paint naming a marker", inside('<marker id="m"/><rect fill="url(#m)"/>'),
             "not a gradient"),
            ("a marker naming a gradient",
             inside('<linearGradient id="g"/><path d="M0 0" marker-end="url(#g)"/>'),
             "not a marker"),
        ])

    def test_a_drawing_not_one_whole_svg(self):
        self.refused([
            ("a comment", inside("<!-- hi -->"), "a comment"),
            ("a declaration", '<!DOCTYPE svg><svg viewBox="0 0 9 9"></svg>', "a declaration"),
            # A comment or a declaration, by the Python release's parser: refused either way.
            ("a CDATA section", inside("<![CDATA[x]]>"), "refused: a "),
            ("a processing instruction", '<?xml version="1.0"?><svg viewBox="0 0 9 9"></svg>',
             "a processing instruction"),
            ("stray text", inside("loose words"), "text outside <text>"),
            ("text after the root", inside("<g/>") + "after", "text outside <text>"),
            ("no viewBox", '<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>', "no viewBox"),
            ("a viewBox away from 0 0", inside("<g/>", "10 0 90 90"), "viewBox"),
            ("a viewBox of three numbers", inside("<g/>", "0 0 90"), "viewBox"),
            ("another namespace", '<svg viewBox="0 0 9 9" xmlns="http://example.com/x"></svg>',
             "xmlns"),
            ("two roots", inside("<g/>") + inside("<g/>"), "a second <svg>"),
            ("a part outside the root", inside("<g/>") + "<rect/>", "<rect> outside its <svg>"),
            ("an empty root", '<svg viewBox="0 0 9 9"/>', "holds nothing"),
            ("an unclosed element", inside("<g><rect/>"), "<g> is never closed"),
            ("an unclosed root", '<svg viewBox="0 0 9 9"><rect/>', "<svg> is never closed"),
            ("a close that closes nothing", inside("</g>"), "</g> closes nothing open"),
            ("no svg at all", "<!-- -->", "a comment"),
            ("a control character", inside("<text>a\x01b</text>"), "control character"),
        ])
        for given in ("", "   ", None, 7):
            with self.assertRaises(pd.SpecError):
                free(given)

    def test_entity_smuggling(self):
        self.refused([
            ("a url() spelled in entities",
             inside('<rect fill="&#117;rl(https://example.com/x)"/>'), "url(https://"),
            ("javascript: spelled in entities",
             inside('<rect fill="&#x6A;avascript:alert(1)"/>'), "javascript:"),
            ("a class spelled with an entity space",
             inside('<rect class="kf-panel&#32;evil"/>'), "'evil'"),
            ("an event attribute's name spelled in an entity",
             inside('<rect on&#99;lick="alert(1)"/>'), "on&#99;lick"),
            ("an entity declared in a doctype",
             '<!DOCTYPE svg [<!ENTITY s "<script>">]><svg viewBox="0 0 9 9"><text>&s;</text>'
             '</svg>', "a declaration"),
            ("a control character spelled as an entity",
             inside("<text>a&#x81;b</text>"), "control character"),
        ])

    def test_past_its_limits_rather_than_cut(self):
        at, past = pd.FREE_ELEMENTS, pd.FREE_ELEMENTS + 1
        free(inside("<g/>" * at))
        free(inside("<text>%s</text>" % ("x" * pd.FREE_RUN)))
        free(inside("<g/>", "0 0 %d %d" % pd.FREE_BOX))
        filler = inside("<g/>")
        free(filler[:-6] + " " * (pd.FREE_CHARS - len(filler)) + filler[-6:])
        self.refused([
            ("past %d elements" % at, inside("<g/>" * past), "more than %d elements" % at),
            ("a run of text past %d" % pd.FREE_RUN,
             inside("<text>%s</text>" % ("x" * (pd.FREE_RUN + 1))), "past the limit of 200"),
            ("a viewBox too wide", inside("<g/>", "0 0 2001 3000"), "at most 2000 by 3000"),
            ("a viewBox too tall", inside("<g/>", "0 0 2000 3001"), "at most 2000 by 3000"),
            ("a viewBox of nothing", inside("<g/>", "0 0 0 10"), "viewBox"),
            ("an attribute past its length", inside('<path d="M%s"/>' % ("0 " * 2001)),
             "past the limit of 4000"),
        ])
        with self.assertRaises(pd.SpecError) as caught:
            free(filler[:-6] + " " * (pd.FREE_CHARS - len(filler) + 1) + filler[-6:])
        self.assertIn("past the limit of %d" % pd.FREE_CHARS, str(caught.exception))


class FinishesEveryNode(unittest.TestCase):

    def test_every_node_carries_its_kinds_icon_and_a_soft_shadow(self):
        for shape in ("flow", "state", "zones"):
            for svg in layouts(SAMPLES[shape])[0]:
                for node in found(svg, "kf-node"):
                    if {"kf-k-start", "kf-k-end"} & set(classes(node)):
                        continue
                    with self.subTest(shape=shape, node=said(node)):
                        self.assertEqual(1, len(found(node, "kf-icon")))
                        self.assertEqual(1, len(found(node, "kf-shadow")))

    def test_numbered_puts_a_badge_on_each_node_in_reading_order(self):
        wide = layouts(STATE)[0][0]
        self.assertEqual(["1", "2", "3"], said(wide, "kf-badge-text"),
                         "every node but the start and the end")
        badges = [b.find(SVG + "circle") for b in found(wide, "kf-badge")]
        tops = [float(b.get("cy")) for b in badges]
        self.assertEqual(sorted(tops), tops)
        self.assertEqual([], found(layouts(FLOW)[0][0], "kf-badge"), "not numbered, no badge")

    def test_a_note_is_a_callout_where_a_side_has_room(self):
        wide, narrow = layouts(FLOW)[0]
        self.assertEqual(["half a cent rounds up"], said(wide, "kf-callout-text"))
        cramped = with_option(FLOW, STAR, {
            "nodes": [{"id": "n%d" % i, "text": WORDS, "note": "a note"} for i in range(4)],
            "edges": []})
        for svg in layouts(cramped)[0]:
            self.assertEqual([], found(svg, "kf-callout"), "four abreast leave no side free")

    def test_a_note_is_a_flows_and_a_state_diagrams_alone(self):
        noted = copy.deepcopy(ZONES)
        noted["options"][STAR]["nodes"][0]["note"] = "a note"
        with self.assertRaises(pd.SpecError):
            drawn(noted)
        with self.assertRaises(pd.SpecError):
            drawn(spec(BARS, numbered=True))


class LeavesAnOptionOut(unittest.TestCase):

    def test_an_option_left_out_says_so_in_fixed_words(self):
        for shape, base in SAMPLES.items():
            if shape in ("lanes", "grid"):
                continue
            left_out = spec(base, options={STAR: base["options"][STAR],
                                           OTHER: base["options"][OTHER]})
            with self.subTest(shape):
                cards = drawn(left_out, CALL3)["cards"]
                self.assertEqual([STAR, OTHER, THIRD], [c["option"] for c in cards])
                svgs = split(cards[2]["svg"])
                self.assertEqual(1, len(svgs), "the fixed words, at every width")
                self.assertEqual([pd.NOTHING], said(svgs[0]))
                self.assertIn("kf-none", classes(svgs[0]))
                self.assertEqual(THIRD + " - " + pd.NOTHING, svgs[0].get("aria-label"))
        self.assertEqual("Nothing in the cited sections to draw for this option.", pd.NOTHING)

    def test_at_least_two_options_are_drawn(self):
        for shape, base in SAMPLES.items():
            if shape == "lanes":
                one = spec(base, lanes=base["lanes"][:1])
            elif shape == "grid":
                one = spec(base, columns={STAR: base["columns"][STAR]})
            else:
                one = spec(base, options={STAR: base["options"][STAR]})
            with self.subTest(shape):
                with self.assertRaises(pd.SpecError) as raised:
                    drawn(one, CALL3)
                self.assertIn("missing", str(raised.exception))
                self.assertIn("at least 2", str(raised.exception))


class TheOverviewAndTheKey(unittest.TestCase):

    def test_a_quadrant_places_exactly_the_options_drawn_at_both_widths(self):
        result = drawn(spec(FLOW, overview=QUADRANT))
        wide, narrow = split(result["overview"])
        self.assertEqual((str(pd.WIDE), str(pd.NARROW)), (wide.get("width"), narrow.get("width")))
        for svg in (wide, narrow):
            self.assertIn("kf-overview", classes(svg))
            self.assertEqual(["To the cent", OTHER], sorted(said(svg, "kf-q-label")))
            self.assertEqual(["cost", "exactness"], sorted(said(svg, "kf-q-axis-name")))
            dots = [d for d in found(svg, "kf-q-dot") if "kf-shadow" not in classes(d)]
            self.assertEqual(2, len(dots))
        left_out = spec(FLOW, options={STAR: FLOW["options"][STAR], OTHER: FLOW["options"][OTHER]},
                        overview=QUADRANT)
        self.assertEqual(2, len([d for d in found(split(drawn(left_out, CALL3)["overview"])[0],
                                                  "kf-q-dot") if "kf-shadow" not in classes(d)]))
        self.assertEqual("", drawn(FLOW)["overview"])

    def test_a_quadrant_placing_other_than_the_options_drawn_is_refused(self):
        short = copy.deepcopy(QUADRANT)
        del short["points"][OTHER]
        extra = copy.deepcopy(QUADRANT)
        extra["points"][THIRD] = {"x": 1, "y": 1}
        left_out = spec(FLOW, options={STAR: FLOW["options"][STAR], OTHER: FLOW["options"][OTHER]},
                        overview=extra)
        for s, call, says in ((spec(FLOW, overview=short), CALL, "leaves out"),
                              (left_out, CALL3, "not an option the cards draw"),
                              (spec(FLOW, overview=dict(QUADRANT, points={
                                  STAR: {"x": 4, "y": 0}, OTHER: {"x": 0, "y": 0}})), CALL,
                               "a level is")):
            with self.subTest(says):
                with self.assertRaises(pd.SpecError) as raised:
                    drawn(s, call)
                self.assertIn(says, str(raised.exception))

    def test_the_key_names_every_kind_mark_and_line_style_the_call_uses_once(self):
        result = drawn(FLOW)
        wide, narrow = split(result["legend"])
        self.assertEqual((str(pd.WIDE), str(pd.NARROW)), (wide.get("width"), narrow.get("width")))
        for svg in (wide, narrow):
            self.assertIn("kf-legend", classes(svg))
            self.assertEqual(["step", "decision", "data", "outcome", "risk", "person",
                              "always", "only sometimes", "later", "gain"],
                             said(svg, "kf-key-text"))
        for card in result["cards"]:
            for svg in split(card["svg"]):
                self.assertEqual([], said(svg, "kf-key-text"), "the key is the call's, once")

    def test_line_styles_join_the_key_once_any_line_is_not_solid(self):
        self.assertEqual(["step"], said(split(drawn(LANES)["legend"])[0], "kf-key-text"))
        sometimes = {"nodes": [{"id": "a", "text": "a"}, {"id": "b", "text": "b"}],
                     "edges": [{"from": "a", "to": "b", "line": "dashed"}]}
        dashed = spec(FLOW, options={STAR: sometimes, OTHER: sometimes})
        self.assertEqual(["step", "only sometimes"],
                         said(split(drawn(dashed)["legend"])[0], "kf-key-text"))
        self.assertEqual("", drawn(GRID)["legend"], "bars of levels have nothing to explain")


class FitsBothLayouts(unittest.TestCase):
    """Every part inside its card, at 600 px and at 296 px; wrapped, never cut."""

    WIDE = "漢"              # a CJK ideograph: east_asian_width W
    FULL = "ａ"              # a fullwidth a: F
    EMOJI = "\U0001F642"     # W

    def at_the_limits(self, text):
        """A spec of every shape, every string `text`, every count at its limit."""
        ids = ["n%d" % i for i in range(pd.MAX_NODES)]
        kinds = pd.KINDS
        flow = {"nodes": [{"id": nid, "text": text, "kind": kinds[i % 6], "note": text}
                          for i, nid in enumerate(ids)],
                "edges": ([{"from": "n0", "to": nid, "text": text} for nid in ids[1:]]
                          + [{"from": ids[-1], "to": "n0", "text": text, "line": "dotted"}]
                          + [{"from": ids[i], "to": ids[i + 1]} for i in range(1, 5)])}
        chain = {"nodes": [{"id": nid, "text": text, "kind": kinds[i % 6], "note": text}
                           for i, nid in enumerate(ids)],
                 "edges": [{"from": a, "to": b, "text": text} for a, b in zip(ids, ids[1:])]
                 + [{"from": ids[-1], "to": ids[0], "text": text}]}
        state = copy.deepcopy(chain)
        state["nodes"][0]["kind"], state["nodes"][-1]["kind"] = "start", "end"
        state["edges"].append({"from": "n3", "to": "n3", "text": text})
        zones = [text[:-1] + str(z) for z in range(4)]
        zoned = {"nodes": [{"id": nid, "text": text, "zone": zones[i % 4]}
                           for i, nid in enumerate(ids)],
                 "edges": [{"from": a, "to": b, "text": text} for a, b in zip(ids, ids[1:])]
                 + [{"from": ids[-1], "to": ids[0], "text": text}]}
        actors = [text[:-1] + str(a) for a in range(5)]
        sequence = {"messages": [{"from": actors[i % 5], "to": actors[(i * 3) % 5], "text": text}
                                 for i in range(pd.MAX_MESSAGES)]}
        marks = [text[:-1] + str(m) for m in range(7)]
        tracks = [text[:-1] + str(t) for t in range(4)]
        items = {"items": [{"track": tracks[i % 4], "at": i % 7, "text": text}
                           for i in range(pd.MAX_ITEMS - 1)]
                 + [{"track": tracks[0], "at": 0, "to": 6, "text": text}]}
        facts = [{"mark": m, "text": text} for m in "+-=+-"]
        measures = [text[:-1] + str(m) for m in range(pd.MAX_MEASURES)]
        quadrant = {"kind": "quadrant", "x": {"name": text, "low": text, "high": text},
                    "y": {"name": text, "low": text, "high": text},
                    "points": {STAR: {"x": 1, "y": 3}, OTHER: {"x": 2, "y": 3}}}

        def both(shape, option, **extra):
            return dict({"call": "c1", "shape": shape, "sources": ["05 §Billing"],
                         "numbered": shape in ("flow", "state", "zones"),
                         "options": {STAR: dict(option, facts=facts), OTHER: option},
                         "overview": quadrant}, **extra)

        specs = [both("flow", flow), both("flow", chain), both("state", state),
                 both("zones", zoned, zones=zones),
                 dict(both("sequence", sequence, actors=[{"name": a} for a in actors]),
                      numbered=None),
                 dict(both("bars", {"values": [{"level": n % 4, "text": text}
                                               for n in range(6)]}, measures=measures),
                      numbered=None),
                 dict(both("bars", {"values": [{"value": 10 ** n, "unit": text, "text": text}
                                               for n in range(6)]}, measures=measures),
                      numbered=None),
                 dict(both("timeline", items, marks=marks, tracks=tracks), numbered=None),
                 dict(both("facts", {"facts": facts}), numbered=None),
                 spec(LANES, lanes=[{"option": STAR, "steps": [text] * pd.MAX_STEPS},
                                    {"option": OTHER, "steps": [text]}], notes=[text] * 3),
                 spec(GRID, axes=[text] * pd.MAX_AXES, columns={
                     STAR: [{"text": text, "level": 2}] * pd.MAX_AXES,
                     OTHER: [{"text": text, "level": 1}] * pd.MAX_AXES})]
        out = []
        for s in specs:
            s = dict((k, v) for k, v in s.items() if v is not None)
            result = pd.cards(s, CALL)
            for card in result["cards"]:
                out += split(card["svg"])
            out += split(result["legend"]) + split(result["overview"])
        return out

    def test_every_part_sits_inside_its_card_at_both_widths_at_the_limits(self):
        for text in (LONG, WORDS, self.WIDE * pd.MAX_CHARS, self.EMOJI * 30 + self.FULL * 30):
            with self.subTest(text=text[:12]):
                svgs = self.at_the_limits(text)
                self.assertGreater(len(svgs), 40)
                for svg in svgs:
                    self.assertIn(svg.get("width"), (str(pd.WIDE), str(pd.NARROW)))
                    self.assertEqual([], outside(svg), " ".join(classes(svg)))

    def test_every_sample_sits_inside_its_card(self):
        for shape, base in SAMPLES.items():
            result = drawn(spec(base, overview=QUADRANT) if "options" in base else base)
            for svg in (sum((split(c["svg"]) for c in result["cards"]), [])
                        + split(result["legend"]) + split(result["overview"])):
                with self.subTest(shape=shape, svg=" ".join(classes(svg))):
                    self.assertEqual([], outside(svg))

    def test_a_string_too_long_for_its_line_is_wrapped_at_a_word_never_cut(self):
        node = with_option(FLOW, OTHER, graph(WORDS, "b"))
        for svg in layouts(node)[1]:
            text = [el for el in svg.iter(SVG + "text") if "kf-node-text" in classes(el)][0]
            self.assertGreater(len(lines(text)), 1)
            self.assertEqual(WORDS.split(), " ".join(lines(text)).split())
            for line in lines(text):
                self.assertEqual(line, line.strip())
                self.assertTrue(WORDS.startswith(line) or (" " + line) in WORDS, line)

    def test_a_word_wider_than_a_line_is_broken_across_it_every_character_shown(self):
        node = with_option(FLOW, OTHER, graph(LONG, "b"))
        for svg in layouts(node)[1]:
            text = [el for el in svg.iter(SVG + "text") if "kf-node-text" in classes(el)][0]
            self.assertGreater(len(lines(text)), 1)
            self.assertEqual(LONG, "".join(lines(text)))

    def test_a_row_too_wide_for_the_card_carries_on_below(self):
        wide_row = with_option(FLOW, OTHER, {
            "nodes": [{"id": "r", "text": "root"}] + [{"id": "n%d" % i, "text": "leaf"}
                                                      for i in range(9)],
            "edges": [{"from": "r", "to": "n%d" % i} for i in range(9)]})
        wide, narrow = layouts(wide_row)[1]
        for svg, most in ((wide, 5), (narrow, 2)):
            rows = {}
            for node in found(svg, "kf-node"):
                rect = node.find(SVG + "rect")
                rows.setdefault(rect.get("y"), []).append(rect)
            self.assertLessEqual(max(len(r) for r in rows.values()), most)
            self.assertEqual([], outside(svg))

    def test_wrap_breaks_at_a_word_and_counts_wide_characters_double(self):
        self.assertEqual(["one two", "three"], pd.wrap("one two three", 8))
        self.assertEqual(["one two three"], pd.wrap("one two three", 13))
        self.assertEqual(["abcd", "efgh", "ij k"], pd.wrap("abcdefghij k", 4))
        self.assertEqual(["ab", "cd"], pd.wrap("ab   cd", 3))
        self.assertEqual([self.WIDE * 2, self.WIDE], pd.wrap(self.WIDE * 3, 5))
        self.assertEqual(["a" + self.EMOJI, self.FULL + "b"],
                         pd.wrap("a" + self.EMOJI + self.FULL + "b", 3))
        self.assertEqual(["x"], pd.wrap("x", 1))

    def test_units_counts_a_wide_or_fullwidth_character_as_two(self):
        self.assertEqual(2, pd.units("ab"))
        self.assertEqual(2, pd.units(self.WIDE))
        self.assertEqual(2, pd.units(self.FULL))
        self.assertEqual(2, pd.units(self.EMOJI))
        self.assertEqual(2 + 4 + 2 + 2, pd.units("ab" + self.WIDE * 2 + self.EMOJI + self.FULL))

    def test_the_limit_still_counts_characters(self):
        drawn(with_option(FLOW, OTHER, graph(self.WIDE * pd.MAX_CHARS, "b")))
        with self.assertRaises(pd.SpecError):
            drawn(with_option(FLOW, OTHER, graph(self.WIDE * (pd.MAX_CHARS + 1), "b")))


class RefusesMoreThanTheOptions(unittest.TestCase):

    def refused(self, s, call=CALL, says=None):
        with self.assertRaises(pd.SpecError) as raised:
            pd.cards(s, call)
        message = str(raised.exception)
        self.assertTrue(message.startswith("call %s:" % call.get("id")), message)
        if says:
            self.assertIn(says, message)
        return message

    def test_an_option_the_call_does_not_have_is_refused(self):
        self.refused(with_option(FLOW, THIRD, graph("a")), says="not an option of the call")
        lanes = LANES["lanes"] + [{"option": THIRD, "steps": ["paid"]}]
        self.refused(spec(LANES, lanes=lanes), says="not an option of the call")
        renamed = copy.deepcopy(LANES["lanes"])
        renamed[0]["option"] = "To the cent"
        self.refused(spec(LANES, lanes=renamed), says="not an option of the call")
        added = dict(GRID["columns"], **{THIRD: GRID["columns"][OTHER]})
        self.refused(spec(GRID, columns=added), says="not an option of the call")

    def test_an_option_drawn_twice_is_refused(self):
        lanes = LANES["lanes"] + [copy.deepcopy(LANES["lanes"][0])]
        self.refused(spec(LANES, lanes=lanes), says="twice")

    def test_a_source_the_call_does_not_cite_is_refused(self):
        for base in SAMPLES.values():
            self.refused(spec(base, sources=["07 §Threats"]), says="not among the call's cites")

    def test_a_drawing_from_no_source_or_one_named_twice_is_refused(self):
        self.refused(spec(FLOW, sources=[]))
        self.refused(spec(FLOW, sources=None))
        self.refused(spec(FLOW, sources=["05 §Billing", "05 §Billing"]), says="twice")

    def test_a_spec_for_another_call_is_refused(self):
        self.refused(spec(FLOW, call="c2"), says="for call 'c2'")


class RefusesPastItsLimitsRatherThanCutting(unittest.TestCase):

    def assert_refused(self, cases):
        for name, s in cases.items():
            with self.subTest(name):
                with self.assertRaises(pd.SpecError):
                    pd.cards(s, CALL)

    def test_the_old_shapes_limits_and_malformed_parts(self):
        long = "x" * (pd.MAX_CHARS + 1)
        lane = lambda steps: [{"option": STAR, "steps": steps},  # noqa: E731
                              copy.deepcopy(LANES["lanes"][1])]
        cases = {
            "a step past 60 characters": spec(LANES, lanes=lane([long])),
            "more than 8 steps": spec(LANES, lanes=lane(["s"] * (pd.MAX_STEPS + 1))),
            "a lane with no step": spec(LANES, lanes=lane([])),
            "an empty step": spec(LANES, lanes=lane(["  "])),
            "a step carrying a newline": spec(LANES, lanes=lane(["one\ntwo"])),
            "a step that is not a string": spec(LANES, lanes=lane([3])),
            "more than 3 notes": spec(LANES, notes=["n"] * (pd.MAX_NOTES + 1)),
            "a note past 60 characters": spec(LANES, notes=[long]),
            "notes that are not a list": spec(LANES, notes="a note"),
            "a lane with a key of its own": spec(LANES, lanes=[
                dict(LANES["lanes"][0], colour="red"), LANES["lanes"][1]]),
            "more than 6 axes": spec(GRID, axes=["a"] * (pd.MAX_AXES + 1)),
            "no axis": spec(GRID, axes=[]),
            "an axis past 60 characters": spec(GRID, axes=[long, "b"]),
            "a column short of a cell": spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: GRID["columns"][OTHER][:1]})),
            "a cell with no level": spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: [{"text": "a"}, {"text": "b", "level": 0}]})),
            "an unknown shape": spec(LANES, shape="sankey"),
            "a key its shape does not have": spec(LANES, axes=["a"]),
            "an overview on an old shape": spec(LANES, overview=QUADRANT),
            "markup carried in a key of its own": spec(GRID, html="<b>x</b>"),
            "a width of its own": spec(LANES, width=600),
            "a spec that is not an object": ["lanes"],
        }
        for level in (-1, 4, 2.5, "2", True, None):
            cases["level %r" % (level,)] = spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: [{"text": "a", "level": level},
                                            {"text": "b", "level": 0}]}))
        self.assert_refused(cases)

    def test_a_flows_a_state_diagrams_and_zones_limits_and_malformed_parts(self):
        many = ["n%d" % i for i in range(pd.MAX_NODES + 1)]
        nodes = lambda **c: with_option(FLOW, OTHER, dict(graph("a", "b"), **c))  # noqa: E731
        node = lambda **c: nodes(nodes=[dict({"id": "a", "text": "a"}, **c),  # noqa: E731
                                        {"id": "b", "text": "b"}])
        edges = lambda *e: with_option(FLOW, OTHER, dict(graph("a", "b"), edges=list(e)))  # noqa
        zoned = lambda **c: with_option(ZONES, OTHER, {  # noqa: E731
            "nodes": [dict({"id": "a", "text": "a", "zone": "the browser"}, **c)], "edges": []})
        cases = {
            "more than 10 nodes": nodes(nodes=[{"id": i, "text": i} for i in many]),
            "no node": nodes(nodes=[]),
            "more than 14 edges": edges(*([{"from": "a", "to": "b"}] * 15)),
            "two edges joining the same two nodes": edges({"from": "a", "to": "b"},
                                                          {"from": "a", "to": "b"}),
            "an edge to no node": edges({"from": "a", "to": "z"}),
            "an edge from a node to itself, in a flow": edges({"from": "a", "to": "a"}),
            "an unknown line": edges({"from": "a", "to": "b", "line": "wavy"}),
            "an edge with a key of its own": edges({"from": "a", "to": "b", "colour": "red"}),
            "an edge label past 60 characters": edges({"from": "a", "to": "b",
                                                       "text": "x" * 61}),
            "a node named twice": nodes(nodes=[{"id": "a", "text": "a"}, {"id": "a", "text": "b"}],
                                        edges=[]),
            "an unknown kind": node(kind="actor"),
            "a start in a flow": node(kind="start"),
            "a colour of its own": node(colour="#f00"),
            "a note past 60 characters": node(note="x" * 61),
            "a node with no text": nodes(nodes=[{"id": "a"}], edges=[]),
            "an option with no edges": with_option(FLOW, OTHER, {"nodes": [{"id": "a",
                                                                             "text": "a"}]}),
            "numbered that is not true or false": spec(FLOW, numbered="yes"),
            "a node in no zone": zoned(zone="the moon"),
            "a node without a zone": with_option(ZONES, OTHER, {
                "nodes": [{"id": "a", "text": "a"}], "edges": []}),
            "a note in zones": zoned(note="a note"),
            "one zone": spec(ZONES, zones=["the browser"]),
            "five zones": spec(ZONES, zones=["a", "b", "c", "d", "e"]),
            "a zone named twice": spec(ZONES, zones=["the browser", "the browser", "the bank"]),
            "zones with no zones": spec(ZONES, zones=None),
            "an end in a flow": node(kind="end"),
        }
        self.assert_refused(cases)

    def test_a_sequences_bars_a_timelines_and_facts_limits_and_malformed_parts(self):
        said = lambda *m: with_option(SEQUENCE, OTHER, {"messages": list(m)})  # noqa: E731
        valued = lambda *v: with_option(BARS, OTHER, {"values": list(v)})  # noqa: E731
        timed = lambda *i: with_option(TIMELINE, OTHER, {"items": list(i)})  # noqa: E731
        cases = {
            "one actor": spec(SEQUENCE, actors=[{"name": "Customer"}]),
            "six actors": spec(SEQUENCE, actors=[{"name": str(i)} for i in range(6)]),
            "an actor named twice": spec(SEQUENCE, actors=[{"name": "a"}, {"name": "a"}]),
            "a message to no actor": said({"from": "Customer", "to": "Bank", "text": "hi"}),
            "a message with no text": said({"from": "Customer", "to": "Server"}),
            "more than 10 messages": said(*[{"from": "Customer", "to": "Server",
                                             "text": "hi"}] * 11),
            "no message": said(),
            "a value a measure short": valued({"value": 1, "unit": "ms"}),
            "a number below 0": valued({"value": -1, "unit": "ms"}, {"level": 1, "text": "a"}),
            "a number past its bound": valued({"value": 2e9, "unit": "ms"},
                                              {"level": 1, "text": "a"}),
            "a number that is not one": valued({"value": "60", "unit": "ms"},
                                               {"level": 1, "text": "a"}),
            "a number that is a truth": valued({"value": True, "unit": "ms"},
                                               {"level": 1, "text": "a"}),
            "a number without its unit": valued({"value": 1}, {"level": 1, "text": "a"}),
            "a level without its words": valued({"value": 1, "unit": "ms"}, {"level": 1}),
            "a level past 3": valued({"value": 1, "unit": "ms"}, {"level": 4, "text": "a"}),
            "a value with both": valued({"value": 1, "unit": "ms", "level": 1},
                                        {"level": 1, "text": "a"}),
            "a measure mixing levels and numbers": valued({"level": 1, "text": "a"},
                                                          {"level": 1, "text": "a"}),
            "more than 6 measures": spec(BARS, measures=["m"] * 7),
            "one mark": spec(TIMELINE, marks=["day 1"]),
            "eight marks": spec(TIMELINE, marks=[str(i) for i in range(8)]),
            "five tracks": spec(TIMELINE, tracks=[str(i) for i in range(5)]),
            "a track named twice": spec(TIMELINE, tracks=["build", "build"]),
            "an item on no track": timed({"track": "test", "at": 0, "text": "a"}),
            "an item past the last mark": timed({"track": "ship", "at": 3, "text": "a"}),
            "an item ending at its start": timed({"track": "ship", "at": 1, "to": 1, "text": "a"}),
            "an item at a mark given by name": timed({"track": "ship", "at": "day 1", "text": "a"}),
            "more than 10 items": timed(*[{"track": "ship", "at": 0, "text": "a"}] * 11),
            "more than 5 facts": with_option(FACTS, OTHER, {"facts": [{"mark": "+",
                                                                      "text": "a"}] * 6}),
            "no fact": with_option(FACTS, OTHER, {"facts": []}),
            "an unknown mark": with_option(FACTS, OTHER, {"facts": [{"mark": "!", "text": "a"}]}),
            "a fact without its text": with_option(FACTS, OTHER, {"facts": [{"mark": "+"}]}),
            "a numbered sequence": spec(SEQUENCE, numbered=True),
            "options that are not an object": spec(FACTS, options=[FACTS["options"][STAR]]),
            "no options": spec(FACTS, options=None),
            "an option's drawing of the wrong shape": with_option(FACTS, OTHER, graph("a")),
        }
        self.assert_refused(cases)

    def test_a_call_naming_one_option_twice_is_refused(self):
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = STAR
        with self.assertRaises(pd.SpecError):
            pd.cards(spec(LANES, lanes=[LANES["lanes"][0]]), call)


class EscapesEveryString(unittest.TestCase):

    HOSTILE = '<script>alert("x")</script> & \'q\''

    def test_text_from_the_spec_and_the_call_is_escaped(self):
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = "<b>unit</b>"
        call["cites"].append('05 "§<Billing>"')
        s = spec(LANES, sources=['05 "§<Billing>"'], notes=[self.HOSTILE], lanes=[
            {"option": STAR, "steps": [self.HOSTILE]},
            {"option": "<b>unit</b>", "steps": ["a & b"]}])
        result = pd.cards(s, call)
        for card in result["cards"]:
            self.assertNotIn("<script", card["svg"])
            self.assertNotIn("<b>", card["svg"])
        star, other = (split(card["svg"])[0] for card in result["cards"])
        self.assertEqual([self.HOSTILE], said(star, "kf-node-text"))
        self.assertEqual("<b>unit</b>", other.get("aria-label"))
        self.assertEqual("<b>unit</b>", other.find(SVG + "title").text)
        self.assertEqual([self.HOSTILE], result["notes"], "the notes are text, for the page")
        self.assertIn('05 "§<Billing>"', result["caption"])

    def test_every_shape_escapes_every_string_it_draws(self):
        swapped = ("refund requested", "Payout fails", "asks", "the browser", "Customer",
                   "latency", "rounding", "day 1", "exact")

        def swap(value):
            """Every shown string the samples hold, made hostile, everywhere it is
            named - so a node's zone and a message's actor still resolve."""
            if isinstance(value, dict):
                return dict((k, swap(v)) for k, v in value.items())
            if isinstance(value, list):
                return [swap(v) for v in value]
            return self.HOSTILE if value in swapped else value

        hostile = "".join(self.HOSTILE.split())
        for shape, base in SAMPLES.items():
            result = drawn(swap(base))
            shown = []
            for markup in [c["svg"] for c in result["cards"]] + [result["legend"]]:
                self.assertNotIn("<script", markup)
                for svg in split(markup):
                    shown += ["".join(s.split()) for s in said(svg)]
            with self.subTest(shape):
                self.assertIn(hostile, shown)


class CarriesNothingOfItsOwn(unittest.TestCase):

    def every_svg(self):
        for base in SAMPLES.values():
            result = drawn(spec(base, overview=QUADRANT) if "options" in base else base)
            for markup in [c["svg"] for c in result["cards"]] + [result["legend"],
                                                                  result["overview"]]:
                for svg in split(markup):
                    yield markup, svg

    def test_no_colour_script_style_link_or_id(self):
        for markup, svg in self.every_svg():
            self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", markup))
            for word in ("<script", "<style", "style=", "href", "url(", "<foreignObject",
                         " id=", "<image", "<use"):
                self.assertNotIn(word, markup)
            self.assertIsNone(re.search(r"\son[a-z]+=", markup))
            for el in svg.iter():
                for paint in ("fill", "stroke", "color", "stop-color"):
                    if el.get(paint) is not None:
                        self.assertIs(el, svg, "a paint below the root")
                        self.assertEqual("currentColor", el.get(paint))

    def test_only_svg_elements(self):
        allowed = {"svg", "title", "g", "text", "tspan", "rect", "line", "path", "circle",
                   "polygon"}
        for _, svg in self.every_svg():
            for el in svg.iter():
                self.assertTrue(el.tag.startswith(SVG), el.tag)
                self.assertIn(el.tag[len(SVG):], allowed)

    def test_the_recommended_options_drawing_is_drawn_as_every_others(self):
        for shape, base in SAMPLES.items():
            if shape == "lanes":
                same = spec(base, lanes=[{"option": STAR, "steps": base["lanes"][1]["steps"]},
                                         base["lanes"][1]])
            elif shape == "grid":
                same = spec(base, columns={STAR: base["columns"][OTHER],
                                           OTHER: base["columns"][OTHER]})
            else:
                same = spec(base, options={STAR: base["options"][OTHER],
                                           OTHER: base["options"][OTHER]})
            star, other = (card["svg"] for card in drawn(same)["cards"])
            with self.subTest(shape):
                self.assertEqual(other, star.replace(" kf-star", "").replace(STAR, OTHER))


class HasNoCommandLine(unittest.TestCase):

    def test_the_page_server_imports_it_and_nothing_runs_it(self):
        with open(SCRIPT, encoding="utf-8") as f:
            source = f.read()
        self.assertNotIn("__main__", source)
        self.assertNotIn("argparse", source)
        self.assertFalse(source.startswith("#!"))
        for name in ("cards", "check", "caption", "wrap", "units"):
            self.assertTrue(callable(getattr(pd, name)), name)
        self.assertFalse(hasattr(pd, "draw"), "the whole call in one SVG is gone")


if __name__ == "__main__":
    unittest.main()
