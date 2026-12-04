"""Tests for scripts/preflight_draw.py.

The module draws one call's options as SVG for the preflight page. What these
hold it to: a drawing is exactly the call's options - none added, dropped,
renamed or reordered - from sources among the call's cites; a spec past a limit
is refused rather than cut; every string is escaped; and the SVG carries no
colour, script, style, link or id of its own. It has no command line: the page
server imports it.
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

CALL = {
    "id": "c1", "header": "Rounding", "question": "How do refunds round?",
    "cites": ["05 §Billing", "08 §Decisions"], "multi": False,
    "options": [
        {"label": STAR, "description": "...", "star": True, "why": "..."},
        {"label": OTHER, "description": "..."},
    ],
}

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


def spec(base, **changes):
    s = copy.deepcopy(base)
    for key, value in changes.items():
        if value is None:
            s.pop(key, None)
        else:
            s[key] = value
    return s


def texts(svg):
    """Every line of text the drawing shows, unescaped, in document order."""
    return [el.text for el in ET.fromstring(svg).iter(SVG + "text")]


class DrawsTheShapes(unittest.TestCase):

    def test_lanes_draws_every_option_and_step(self):
        shown = texts(pd.draw(LANES, CALL))
        for lane in LANES["lanes"]:
            self.assertIn(lane["option"], shown)
            for step in lane["steps"]:
                self.assertIn(step, shown)
        self.assertIn("The ledger stores cents either way.", shown)

    def test_grid_draws_every_axis_and_cell(self):
        svg = pd.draw(GRID, CALL)
        shown = texts(svg)
        for name in GRID["axes"] + [STAR, OTHER, "exact", "yes", "off by < 1", "no"]:
            self.assertIn(name, shown)

    def test_a_cells_level_is_its_fill_strength_and_its_text_is_always_shown(self):
        root = ET.fromstring(pd.draw(GRID, CALL))
        cells = [g for g in root.iter(SVG + "g") if "kf-cell" in g.get("class", "")]
        self.assertEqual(4, len(cells))
        for g in cells:
            level = int(re.search(r"kf-level-(\d)", g.get("class")).group(1))
            rect = g.find(SVG + "rect")
            self.assertEqual(pd.LEVEL_OPACITY[level], rect.get("fill-opacity"))
            self.assertTrue(g.find(SVG + "text").text)
        strengths = [float(pd.LEVEL_OPACITY[n]) for n in pd.LEVELS]
        self.assertEqual(sorted(strengths), strengths)

    def test_every_drawing_ends_with_its_caption(self):
        for base in (LANES, GRID):
            with self.subTest(shape=base["shape"]):
                svg = pd.draw(spec(base, sources=["05 §Billing", "08 §Decisions"]), CALL)
                expected = ("drawn from 05 §Billing, 08 §Decisions — "
                            "the options' text is authoritative")
                self.assertEqual(expected, texts(svg)[-1])
                self.assertEqual(expected, ET.fromstring(svg).get("aria-label"))

    def test_options_are_drawn_in_the_calls_order_whatever_the_specs(self):
        reordered = spec(LANES, lanes=list(reversed(LANES["lanes"])))
        shown = texts(pd.draw(reordered, CALL))
        self.assertLess(shown.index(STAR), shown.index(OTHER))
        columns = dict(reversed(list(GRID["columns"].items())))
        shown = texts(pd.draw(spec(GRID, columns=columns), CALL))
        self.assertLess(shown.index(STAR), shown.index(OTHER))

    def test_the_recommended_option_is_marked_where_the_call_marks_it(self):
        root = ET.fromstring(pd.draw(spec(LANES, lanes=list(reversed(LANES["lanes"]))),
                                     CALL))
        starred = [g for g in root.iter(SVG + "g") if "kf-star" in g.get("class", "")]
        self.assertEqual(1, len(starred))
        self.assertEqual(STAR, starred[0].find(SVG + "text").text)

    def test_the_limits_themselves_are_drawn(self):
        at = "x" * pd.MAX_CHARS
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = at
        lanes = spec(LANES, lanes=[
            {"option": STAR, "steps": [at] * pd.MAX_STEPS},
            {"option": at, "steps": ["one"]}], notes=[at] * pd.MAX_NOTES)
        self.assertIn(at, texts(pd.draw(lanes, call)))
        grid = spec(GRID, axes=[at] * pd.MAX_AXES, columns={
            STAR: [{"text": at, "level": 0}] * pd.MAX_AXES,
            at: [{"text": "y", "level": 3}] * pd.MAX_AXES})
        self.assertIn(at, texts(pd.draw(grid, call)))

    def test_the_spec_is_not_changed(self):
        before = copy.deepcopy(LANES)
        pd.draw(LANES, CALL)
        self.assertEqual(before, LANES)


class RefusesMoreThanTheOptions(unittest.TestCase):

    def refused(self, s, call=CALL, says=None):
        with self.assertRaises(pd.SpecError) as raised:
            pd.draw(s, call)
        message = str(raised.exception)
        self.assertTrue(message.startswith("call %s:" % call.get("id")), message)
        if says:
            self.assertIn(says, message)
        return message

    def test_a_lane_missing_is_refused(self):
        self.refused(spec(LANES, lanes=LANES["lanes"][:1]), says="missing 'To the unit'")

    def test_a_lane_added_is_refused(self):
        lanes = LANES["lanes"] + [{"option": "To the dollar", "steps": ["paid"]}]
        self.refused(spec(LANES, lanes=lanes), says="not an option of the call")

    def test_a_lane_renamed_is_refused(self):
        lanes = copy.deepcopy(LANES["lanes"])
        lanes[0]["option"] = "To the cent"
        self.refused(spec(LANES, lanes=lanes), says="not exactly the call's options")

    def test_a_lane_twice_is_refused(self):
        lanes = LANES["lanes"] + [copy.deepcopy(LANES["lanes"][0])]
        self.refused(spec(LANES, lanes=lanes), says="twice")

    def test_a_column_missing_or_added_is_refused(self):
        missing = {STAR: GRID["columns"][STAR]}
        self.refused(spec(GRID, columns=missing), says="missing")
        added = dict(GRID["columns"], **{"To the dollar": GRID["columns"][OTHER]})
        self.refused(spec(GRID, columns=added), says="not an option of the call")

    def test_a_source_the_call_does_not_cite_is_refused(self):
        self.refused(spec(LANES, sources=["07 §Threats"]),
                     says="not among the call's cites")
        self.refused(spec(GRID, sources=["05 §Billing", "07 §Threats"]),
                     says="not among the call's cites")

    def test_a_drawing_from_no_source_is_refused(self):
        self.refused(spec(LANES, sources=[]))
        self.refused(spec(LANES, sources=None))

    def test_a_source_named_twice_is_refused(self):
        self.refused(spec(LANES, sources=["05 §Billing", "05 §Billing"]))

    def test_a_spec_for_another_call_is_refused(self):
        self.refused(spec(LANES, call="c2"), says="for call 'c2'")


class RefusesPastItsLimitsRatherThanCutting(unittest.TestCase):

    def test_each_limit_and_malformed_part_is_refused(self):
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
            "a cell past 60 characters": spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: [{"text": long, "level": 1},
                                            {"text": "no", "level": 0}]})),
            "a cell with no level": spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: [{"text": "a"}, {"text": "b", "level": 0}]})),
            "an unknown shape": spec(LANES, shape="sankey"),
            "a key its shape does not have": spec(LANES, axes=["a"]),
            "markup carried in a key of its own": spec(GRID, html="<b>x</b>"),
            "a spec that is not an object": ["lanes"],
        }
        for level in (-1, 4, 2.5, "2", True, None):
            cases["level %r" % (level,)] = spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: [{"text": "a", "level": level},
                                            {"text": "b", "level": 0}]}))
        for name, s in cases.items():
            with self.subTest(name):
                with self.assertRaises(pd.SpecError):
                    pd.draw(s, CALL)

    def test_a_call_naming_one_option_twice_is_refused(self):
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = STAR
        with self.assertRaises(pd.SpecError):
            pd.draw(spec(LANES, lanes=[LANES["lanes"][0]]), call)


class EscapesEveryString(unittest.TestCase):

    HOSTILE = '<script>alert("x")</script> & \'q\''

    def test_text_from_the_spec_and_the_call_is_escaped(self):
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = "<b>unit</b>"
        call["cites"].append('05 "§<Billing>"')
        s = spec(LANES, sources=['05 "§<Billing>"'], notes=[self.HOSTILE], lanes=[
            {"option": STAR, "steps": [self.HOSTILE]},
            {"option": "<b>unit</b>", "steps": ["a & b"]}])
        svg = pd.draw(s, call)
        self.assertNotIn("<script", svg)
        self.assertNotIn("<b>", svg)
        root = ET.fromstring(svg)   # well-formed, the attribute included
        shown = [el.text for el in root.iter(SVG + "text")]
        self.assertIn(self.HOSTILE, shown)
        self.assertIn("<b>unit</b>", shown)
        self.assertIn('05 "§<Billing>"', root.get("aria-label"))

    def test_a_grid_is_escaped_too(self):
        s = spec(GRID, axes=[self.HOSTILE, "b"])
        svg = pd.draw(s, CALL)
        self.assertNotIn("<script", svg)
        self.assertIn(self.HOSTILE, texts(svg))


class CarriesNothingOfItsOwn(unittest.TestCase):

    def test_no_colour_script_style_link_or_id(self):
        for base in (LANES, GRID):
            with self.subTest(shape=base["shape"]):
                svg = pd.draw(base, CALL)
                self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", svg))
                for word in ("<script", "<style", "style=", "href", "url(",
                             "<foreignObject", " id="):
                    self.assertNotIn(word, svg)
                self.assertIsNone(re.search(r"\son[a-z]+=", svg))
                root = ET.fromstring(svg)
                for el in root.iter():
                    for paint in ("fill", "stroke"):
                        if el.get(paint) is not None:
                            self.assertIn(el.get(paint), ("none", "currentColor"))

    def test_only_svg_elements(self):
        allowed = {"svg", "title", "g", "text", "rect", "line", "path"}
        for base in (LANES, GRID):
            root = ET.fromstring(pd.draw(base, CALL))
            for el in root.iter():
                self.assertTrue(el.tag.startswith(SVG), el.tag)
                self.assertIn(el.tag[len(SVG):], allowed)


class CountsWideCharactersDouble(unittest.TestCase):

    WIDE = "漢"          # a CJK ideograph: east_asian_width W
    FULL = "ａ"          # a fullwidth a: F
    EMOJI = "\U0001F642"     # W

    def lane_width(self, label, steps=("one",)):
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = label
        s = spec(LANES, lanes=[LANES["lanes"][0],
                               {"option": label, "steps": list(steps)}])
        root = ET.fromstring(pd.draw(s, call))
        for g in root.iter(SVG + "g"):
            if g.find(SVG + "text").text == label:
                return float(g.find(SVG + "rect").get("width"))
        self.fail("no lane drawn for %r" % label)

    def test_a_mixed_label_sums_its_units(self):
        self.assertEqual(2, pd.units("ab"))
        self.assertEqual(2, pd.units(self.WIDE))
        self.assertEqual(2, pd.units(self.FULL))
        self.assertEqual(2, pd.units(self.EMOJI))
        self.assertEqual(2 + 4 + 2 + 2, pd.units("ab" + self.WIDE * 2 + self.EMOJI + self.FULL))
        label = "abc" + self.WIDE * 15
        self.assertAlmostEqual((3 + 30) * pd.CHAR + 2 * pd.PAD, self.lane_width(label),
                               places=1)

    def test_a_wide_label_gets_two_units_a_character(self):
        label = self.WIDE * 20
        self.assertGreaterEqual(self.lane_width(label), 2 * len(label) * pd.CHAR)
        grid = spec(GRID, axes=[label, "b"])
        root = ET.fromstring(pd.draw(grid, CALL))
        first = min(float(r.get("x")) for r in root.iter(SVG + "rect"))
        self.assertGreaterEqual(first, 2 * len(label) * pd.CHAR)

    def test_the_limit_still_counts_characters(self):
        self.lane_width(self.WIDE * pd.MAX_CHARS)
        with self.assertRaises(pd.SpecError):
            self.lane_width(self.WIDE * (pd.MAX_CHARS + 1))


class HasNoCommandLine(unittest.TestCase):

    def test_the_page_server_imports_it_and_nothing_runs_it(self):
        with open(SCRIPT, encoding="utf-8") as f:
            source = f.read()
        self.assertNotIn("__main__", source)
        self.assertNotIn("argparse", source)
        self.assertFalse(source.startswith("#!"))
        self.assertTrue(callable(pd.draw))
        self.assertTrue(callable(pd.check))


if __name__ == "__main__":
    unittest.main()
