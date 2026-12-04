"""Tests for scripts/preflight_draw.py.

The module draws a call's options a card at a time for the preflight page. What
these hold it to: one SVG per option, in the call's order, each one option's
lane or column and no other's, labelled with its option; every card at most
300 px wide, a step, an axis or a cell wrapped at a word and never cut, and a
word wider than a line broken across it with every character shown; the notes
and the caption given once, as text. And what a drawing always was: exactly the
call's options - none added, dropped, renamed or reordered - from sources among
the call's cites; a spec past a limit refused rather than cut; every string
escaped; and no colour, script, style, link or id of its own. It has no command
line: the page server imports it.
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


def root(svg):
    return ET.fromstring(svg)


def lines(el):
    """The lines one text element shows, unescaped."""
    return [span.text for span in el.iter(SVG + "tspan")]


def shown(svg):
    """Every string the drawing shows, its lines joined by a space, in order."""
    return [" ".join(lines(el)) for el in root(svg).iter(SVG + "text")]


def drawn(base, call=CALL):
    return pd.cards(base, call)


def svgs(base, call=CALL):
    return [card["svg"] for card in drawn(base, call)["cards"]]


class DrawsACardAtATime(unittest.TestCase):

    def test_one_card_per_option_in_the_calls_order_whatever_the_specs(self):
        for base, reordered in (
                (LANES, spec(LANES, lanes=list(reversed(LANES["lanes"])))),
                (GRID, spec(GRID, columns=dict(reversed(list(GRID["columns"].items())))))):
            with self.subTest(shape=base["shape"]):
                for s in (base, reordered):
                    self.assertEqual([STAR, OTHER],
                                     [card["option"] for card in drawn(s)["cards"]])

    def test_a_lane_card_holds_its_own_steps_top_to_bottom_and_no_other(self):
        star, other = svgs(LANES)
        self.assertEqual(LANES["lanes"][0]["steps"], shown(star))
        self.assertEqual(LANES["lanes"][1]["steps"], shown(other))
        self.assertNotIn("remainder kept", shown(star))
        tops = [float(r.get("y")) for r in root(other).iter(SVG + "rect")]
        self.assertEqual(sorted(tops), tops)
        arrows = list(root(other).iter(SVG + "line"))
        self.assertEqual(len(LANES["lanes"][1]["steps"]) - 1, len(arrows))

    def test_a_grid_card_names_every_axis_with_its_own_cell(self):
        star, other = svgs(GRID)
        self.assertEqual(["what the customer sees", "exact", "reversible later", "yes"],
                         shown(star))
        self.assertEqual(["what the customer sees", "off by < 1", "reversible later", "no"],
                         shown(other))
        for svg in (star, other):
            axes = [" ".join(lines(el)) for el in root(svg).iter(SVG + "text")
                    if el.get("class") == "kf-axis"]
            self.assertEqual(GRID["axes"], axes)

    def test_a_cells_level_is_its_fill_strength_and_its_text_is_always_shown(self):
        levels = []
        for svg in svgs(GRID):
            for g in root(svg).iter(SVG + "g"):
                if "kf-cell" not in g.get("class", ""):
                    continue
                level = int(re.search(r"kf-level-(\d)", g.get("class")).group(1))
                levels.append(level)
                self.assertEqual(pd.LEVEL_OPACITY[level],
                                 g.find(SVG + "rect").get("fill-opacity"))
                self.assertTrue(lines(g.find(SVG + "text")))
        self.assertEqual([3, 3, 1, 0], levels)
        strengths = [float(pd.LEVEL_OPACITY[n]) for n in pd.LEVELS]
        self.assertEqual(sorted(strengths), strengths)

    def test_each_card_is_labelled_with_its_option_for_a_screen_reader(self):
        for base in (LANES, GRID):
            for card in drawn(base)["cards"]:
                svg = root(card["svg"])
                self.assertEqual("img", svg.get("role"))
                self.assertEqual(card["option"], svg.get("aria-label"))
                self.assertEqual(card["option"], svg.find(SVG + "title").text)

    def test_the_recommended_option_is_marked_where_the_call_marks_it(self):
        reordered = spec(LANES, lanes=list(reversed(LANES["lanes"])))
        marked = [card["option"] for card in drawn(reordered)["cards"]
                  if "kf-star" in root(card["svg"]).get("class").split()]
        self.assertEqual([STAR], marked)

    def test_the_notes_and_the_caption_are_given_once_as_text(self):
        hostile = "<b>cents</b> & more"
        result = drawn(spec(LANES, sources=["05 §Billing", "08 §Decisions"],
                            notes=["The ledger stores cents either way.", hostile]))
        self.assertEqual(["The ledger stores cents either way.", hostile], result["notes"])
        self.assertEqual("drawn from 05 §Billing, 08 §Decisions — "
                         "the options' text is authoritative", result["caption"])
        self.assertEqual(result["caption"], pd.caption(["05 §Billing", "08 §Decisions"]))
        for card in result["cards"]:
            for text in result["notes"] + [result["caption"]]:
                self.assertNotIn(text, shown(card["svg"]))
        self.assertEqual([], drawn(GRID)["notes"])
        self.assertEqual(("lanes", "grid"), (result["shape"], drawn(GRID)["shape"]))

    def test_the_limits_themselves_are_drawn(self):
        at = "x" * pd.MAX_CHARS
        call = copy.deepcopy(CALL)
        call["options"][1]["label"] = at
        lanes = spec(LANES, lanes=[
            {"option": STAR, "steps": [at] * pd.MAX_STEPS},
            {"option": at, "steps": ["one"]}], notes=[at] * pd.MAX_NOTES)
        result = drawn(lanes, call)
        self.assertEqual([at] * pd.MAX_STEPS,
                         ["".join(lines(el))
                          for el in root(result["cards"][0]["svg"]).iter(SVG + "text")])
        self.assertEqual([at] * pd.MAX_NOTES, result["notes"])
        grid = spec(GRID, axes=[at] * pd.MAX_AXES, columns={
            STAR: [{"text": at, "level": 0}] * pd.MAX_AXES,
            at: [{"text": "y", "level": 3}] * pd.MAX_AXES})
        self.assertEqual(2, len(drawn(grid, call)["cards"]))

    def test_the_spec_and_the_call_are_not_changed(self):
        before, call = copy.deepcopy(LANES), copy.deepcopy(CALL)
        drawn(LANES)
        self.assertEqual((before, call), (LANES, CALL))

    def test_the_whole_call_in_one_svg_is_gone(self):
        self.assertFalse(hasattr(pd, "draw"))


class FitsACard(unittest.TestCase):
    """At most 300 px wide; wrapped at a word and never cut."""

    WIDE = "漢"          # a CJK ideograph: east_asian_width W
    FULL = "ａ"          # a fullwidth a: F
    EMOJI = "\U0001F642"     # W

    def assert_fits(self, svg):
        """Every line and box ends inside the card, by the module's own estimate."""
        el = root(svg)
        width = float(el.get("width"))
        self.assertLessEqual(width, pd.MAX_WIDTH)
        self.assertEqual("0 0 %s %s" % (el.get("width"), el.get("height")), el.get("viewBox"))
        for span in el.iter(SVG + "tspan"):
            end = float(span.get("x")) + pd.units(span.text) * pd.CHAR
            self.assertLessEqual(end, width - pd.PAD + 1e-6, span.text)
        for rect in el.iter(SVG + "rect"):
            self.assertLessEqual(float(rect.get("x")) + float(rect.get("width")),
                                 width - pd.PAD + 1e-6)
        return width

    def at_the_limits(self, text):
        lanes = spec(LANES, lanes=[{"option": STAR, "steps": [text] * pd.MAX_STEPS},
                                   {"option": OTHER, "steps": [text]}])
        grid = spec(GRID, axes=[text] * pd.MAX_AXES, columns={
            STAR: [{"text": text, "level": 2}] * pd.MAX_AXES,
            OTHER: [{"text": text, "level": 1}] * pd.MAX_AXES})
        return svgs(lanes) + svgs(grid)

    def test_every_card_is_at_most_300_px_wide_at_the_limits(self):
        self.assertEqual(300, pd.MAX_WIDTH)
        for text in ("x" * pd.MAX_CHARS, "word " * 11 + "words",
                     self.WIDE * pd.MAX_CHARS, self.EMOJI * 30 + self.FULL * 30):
            with self.subTest(text=text[:12]):
                widths = [self.assert_fits(svg) for svg in self.at_the_limits(text)]
                self.assertEqual(pd.MAX_WIDTH, max(widths))

    def test_every_card_of_a_call_is_as_wide_as_the_others(self):
        for base in (LANES, GRID):
            widths = {root(svg).get("width") for svg in svgs(base)}
            self.assertEqual(1, len(widths))
            self.assertLess(float(widths.pop()), pd.MAX_WIDTH)

    def test_a_step_too_long_for_a_line_is_wrapped_at_a_word_never_cut(self):
        step = "the refund is rounded to the nearest unit and the remainder kept"[:60]
        self.assertEqual(60, len(step))
        star, _ = svgs(spec(LANES, lanes=[{"option": STAR, "steps": [step]},
                                          LANES["lanes"][1]]))
        text = root(star).find(SVG + "g").find(SVG + "text")
        self.assertGreater(len(lines(text)), 1)
        self.assertEqual(step.split(), " ".join(lines(text)).split())
        for line in lines(text):
            self.assertEqual(line, line.strip())
            self.assertTrue(step.startswith(line) or (" " + line) in step, line)
        self.assert_fits(star)

    def test_a_word_wider_than_a_line_is_broken_across_it_every_character_shown(self):
        word = "x" * pd.MAX_CHARS
        for svg in self.at_the_limits(word):
            for el in root(svg).iter(SVG + "text"):
                self.assertGreater(len(lines(el)), 1)
                self.assertEqual(word, "".join(lines(el)))
            self.assert_fits(svg)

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
        ok = spec(LANES, lanes=[{"option": STAR, "steps": [self.WIDE * pd.MAX_CHARS]},
                                LANES["lanes"][1]])
        self.assert_fits(svgs(ok)[0])
        past = spec(LANES, lanes=[{"option": STAR, "steps": [self.WIDE * (pd.MAX_CHARS + 1)]},
                                  LANES["lanes"][1]])
        with self.assertRaises(pd.SpecError):
            pd.cards(past, CALL)


class RefusesMoreThanTheOptions(unittest.TestCase):

    def refused(self, s, call=CALL, says=None):
        with self.assertRaises(pd.SpecError) as raised:
            pd.cards(s, call)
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
            "a width of its own": spec(LANES, width=600),
            "a spec that is not an object": ["lanes"],
        }
        for level in (-1, 4, 2.5, "2", True, None):
            cases["level %r" % (level,)] = spec(GRID, columns=dict(
                GRID["columns"], **{OTHER: [{"text": "a", "level": level},
                                            {"text": "b", "level": 0}]}))
        for name, s in cases.items():
            with self.subTest(name):
                with self.assertRaises(pd.SpecError):
                    pd.cards(s, CALL)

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
            root(card["svg"])                     # well-formed, the attributes included
        star, other = (root(card["svg"]) for card in result["cards"])
        self.assertEqual(self.HOSTILE, " ".join(lines(star.find(SVG + "g").find(SVG + "text"))))
        self.assertEqual("<b>unit</b>", other.get("aria-label"))
        self.assertEqual("<b>unit</b>", other.find(SVG + "title").text)
        self.assertEqual([self.HOSTILE], result["notes"], "the notes are text, for the page")
        self.assertIn('05 "§<Billing>"', result["caption"])

    def test_a_grid_is_escaped_too(self):
        for svg in svgs(spec(GRID, axes=[self.HOSTILE, "b"])):
            self.assertNotIn("<script", svg)
            self.assertIn(self.HOSTILE, shown(svg))


class CarriesNothingOfItsOwn(unittest.TestCase):

    def test_no_colour_script_style_link_or_id(self):
        for base in (LANES, GRID):
            for svg in svgs(base):
                with self.subTest(shape=base["shape"]):
                    self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", svg))
                    for word in ("<script", "<style", "style=", "href", "url(",
                                 "<foreignObject", " id="):
                        self.assertNotIn(word, svg)
                    self.assertIsNone(re.search(r"\son[a-z]+=", svg))
                    for el in root(svg).iter():
                        for paint in ("fill", "stroke"):
                            if el.get(paint) is not None:
                                self.assertIn(el.get(paint), ("none", "currentColor"))

    def test_only_svg_elements(self):
        allowed = {"svg", "title", "g", "text", "tspan", "rect", "line", "path"}
        for base in (LANES, GRID):
            for svg in svgs(base):
                for el in root(svg).iter():
                    self.assertTrue(el.tag.startswith(SVG), el.tag)
                    self.assertIn(el.tag[len(SVG):], allowed)


class HasNoCommandLine(unittest.TestCase):

    def test_the_page_server_imports_it_and_nothing_runs_it(self):
        with open(SCRIPT, encoding="utf-8") as f:
            source = f.read()
        self.assertNotIn("__main__", source)
        self.assertNotIn("argparse", source)
        self.assertFalse(source.startswith("#!"))
        for name in ("cards", "check", "caption", "wrap", "units"):
            self.assertTrue(callable(getattr(pd, name)), name)


if __name__ == "__main__":
    unittest.main()
