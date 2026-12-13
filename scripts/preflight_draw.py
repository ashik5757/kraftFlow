"""kraftFlow preflight drawing - a call's options, drawn a card at a time.

The page server imports this module when the person has asked, in words, to
see a call drawn; it has no command line. The spec is the session's, written
from the call's options and the sections the call cites, and it covers the
whole call. The call is the round's, as the page server holds it. On the page
every option is a card - its label, its description and the recommended
option's reason, set as text by the page - and a drawn call's cards each carry
their option's drawing. A drawing persuades in a way a line of text does not,
and on a card it sits on the thing clicked, so it may say no more than the
options do:

- a spec that draws an option the call does not have, one option twice, or
  fewer than two is refused, never drawn. An option it leaves out had nothing
  in the cited sections to draw, and its card says so in words the spec cannot
  vary;
- a spec whose sources are not among the call's cites is refused;
- a spec past a limit is refused rather than cut, and so is an empty string, one
  carrying a control character, and a key its shape does not have;
- every string is escaped, and the SVG this module draws carries no markup
  from the spec, no script, no style sheet, no link, no id and no colour of its
  own. Each part carries a class saying what it is - a node its kind,
  `kf-k-step` or `kf-k-risk` - and the page colours a kind the same on every
  option, light or dark. The recommended option's drawing is drawn as every
  other is; only its root carries `kf-star`, as the call marks it.

A call is drawn in one shape, so its cards compare: a flow, a state diagram,
zones, a sequence, bars, a timeline or facts, and facts may sit under any of
them. `lanes` and `grid`, the shapes before these, are still read - a lane as a
flow of steps joined in order, a grid as bars of levels.

A free drawing - the `svg` shape, or an overview of kind `svg` - is an SVG the
session wrote itself, drawn only where the person asked for one. It is markup
from outside, so it is never trusted: it is parsed with the standard library's
HTML parser, every element and attribute checked against an allow-list, and
the whole drawing refused at the first thing outside it, naming it - nothing is
stripped and kept. Its colour comes only through the page's classes, its ids
sit only on a gradient or a marker and are renamed for its card, with every
reference to them, and it is written out again from what was parsed, never
from what was given. It is laid out once, and the page scales it to its card;
its caption names it as the session's. The page's content-security policy is
the second wall.

Each card's drawing is laid out twice, at WIDE px for a wide window and at
NARROW px for a narrow one, classed `kf-wide` and `kf-narrow` for the page to
show the one its width takes. A string wider than its line is wrapped at a word
and never cut; a word wider than a line is broken across lines, every character
shown. The module sets every text's size itself, so its estimate of a line's
width holds: the page colours a drawing and never sizes its text. Each SVG is
labelled with its option, for a screen reader. Cards come in the call's order,
whatever order the spec gives them. The key - every kind, fact mark and, once a
line is not solid, line style the drawings use - and the overview, a quadrant
placing exactly the options drawn on two axes, come once a call, at both widths.
The spec's notes and its caption - drawn from its sources, the options' text
authoritative, or drawn freely by the session from them where any of the
call's drawings is free - are given once, as text, for the page to set under
the cards. The shapes, the free drawing's allow-list and their limits are
references/preflight.md section 8's.

Python 3 standard library only. Writes nothing.

Use, from the page server:
    import preflight_draw
    try:
        drawn = preflight_draw.cards(spec, call)
    except preflight_draw.SpecError as refusal:
        ...  # str(refusal) names the call and what was refused
    # drawn["cards"]: [{"option": label, "svg": "<svg ...>..."}, ...], the call's order
    # drawn["legend"], drawn["overview"]: SVG markup set once, or ""
    # drawn["notes"], drawn["caption"]: text, set once under the cards
"""

import hashlib
import html
import math
import re
import unicodedata
from html.parser import HTMLParser

# -- the shapes and their limits -----------------------------------------------

RICH = ("flow", "state", "zones", "sequence", "bars", "timeline", "facts")
FREE = "svg"                     # a free drawing, the session's own SVG
OLD = ("lanes", "grid")          # still read, and drawn as a flow and as bars
SHAPES = RICH + (FREE,) + OLD
KINDS = ("step", "decision", "data", "outcome", "risk", "person")
ENDS = ("start", "end")          # a state diagram's alone
LINES = ("solid", "dashed", "dotted")
LINE_WORDS = {"solid": "always", "dashed": "only sometimes", "dotted": "later"}
DASH = {"solid": None, "dashed": "6 4", "dotted": "1.5 4.5"}
MARKS = {"+": "gain", "-": "cost", "=": "fact"}
SYMBOL = {"gain": "+", "cost": "−", "fact": "•"}
NOTHING = "Nothing in the cited sections to draw for this option."

MAX_CHARS = 60      # per string a spec holds
MAX_NOTES = 3       # per drawing
LEAST_DRAWN = 2     # options a drawn call draws
MAX_STEPS = 8       # per lane
MAX_AXES = 6        # per grid
LEVELS = (0, 1, 2, 3)
MAX_NODES = 10      # per option's flow, zones or state diagram
MAX_EDGES = 14
MAX_FACTS = 5
ZONES = (2, 4)
ACTORS = (2, 5)
MAX_MESSAGES = 10
MAX_MEASURES = 6
MARKS_ON = (2, 7)   # a timeline's marks
MAX_TRACKS = 4
MAX_ITEMS = 10
MAX_NUMBER = 1e9    # a bar's number, from 0

COMMON = {"call", "shape", "sources", "notes", "options", "overview"}
KEYS = {
    "flow": COMMON | {"numbered"},
    "state": COMMON | {"numbered"},
    "zones": COMMON | {"zones", "numbered"},
    "sequence": COMMON | {"actors"},
    "bars": COMMON | {"measures"},
    "timeline": COMMON | {"marks", "tracks"},
    "facts": COMMON,
    "svg": COMMON,
    "lanes": {"call", "shape", "sources", "lanes", "notes"},
    "grid": {"call", "shape", "sources", "axes", "columns", "notes"},
}
OPTION_KEYS = {"flow": {"nodes", "edges", "facts"}, "state": {"nodes", "edges", "facts"},
               "zones": {"nodes", "edges", "facts"}, "sequence": {"messages", "facts"},
               "bars": {"values", "facts"}, "timeline": {"items", "facts"}, "facts": {"facts"},
               "svg": {"svg", "facts"}}
OPTION_NEEDS = {"flow": {"nodes", "edges"}, "state": {"nodes", "edges"},
                "zones": {"nodes", "edges"}, "sequence": {"messages"}, "bars": {"values"},
                "timeline": {"items"}, "facts": {"facts"}, "svg": {"svg"}}
LANE_KEYS = {"option", "steps"}
CELL_KEYS = {"text", "level"}

CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")

# -- a free drawing's allow-list: references/preflight.md section 8 ---------------

FREE_CHARS = 100000      # a free drawing's markup, as given
FREE_ELEMENTS = 800      # below its root
FREE_RUN = 200           # characters in one run of its text
FREE_BOX = (2000, 3000)  # its viewBox at its widest and its tallest
FREE_ATTR_CHARS = 4000   # one attribute's value
FREE_FONT = 24           # its text's size where it names none
FREE_TAGS = dict((name.lower(), name) for name in (
    "svg", "g", "rect", "circle", "ellipse", "line", "polyline", "polygon", "path", "text",
    "tspan", "title", "desc", "defs", "linearGradient", "radialGradient", "stop", "marker"))
FREE_TEXT_TAGS = ("text", "tspan", "title", "desc")
FREE_GRADIENTS = ("linearGradient", "radialGradient")
FREE_ID_TAGS = FREE_GRADIENTS + ("marker",)
FREE_NUMBERS = (
    "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "width", "height", "dx",
    "dy", "offset", "fx", "fy", "markerWidth", "markerHeight", "refX", "refY", "stroke-width",
    "stroke-opacity", "fill-opacity", "opacity", "stop-opacity", "font-size", "letter-spacing",
    "points", "stroke-dasharray")
FREE_WORDS = (
    "stroke-linecap", "stroke-linejoin", "text-anchor", "dominant-baseline", "font-weight",
    "font-style", "orient", "gradientUnits", "markerUnits", "preserveAspectRatio")
FREE_ATTRS = dict(
    [(name.lower(), (name, "number")) for name in FREE_NUMBERS]
    + [(name.lower(), (name, "word")) for name in FREE_WORDS]
    + [("viewbox", ("viewBox", "box")), ("d", ("d", "path")),
       ("transform", ("transform", "transform")),
       ("gradienttransform", ("gradientTransform", "transform")),
       ("fill", ("fill", "paint")), ("stroke", ("stroke", "paint")),
       ("stop-color", ("stop-color", "current")), ("marker-start", ("marker-start", "marker")),
       ("marker-mid", ("marker-mid", "marker")), ("marker-end", ("marker-end", "marker")),
       ("class", ("class", "class")), ("id", ("id", "id"))])
FREE_ONLY_ON = {"viewBox": ("marker",), "d": ("path",)}   # a marker's viewBox, a path's d
FREE_CLASSES = frozenset(
    ["kf-%s-%s" % (use, kind) for use in ("fill", "solid", "stroke", "text", "stop", "stop-soft")
     for kind in ("step", "decision", "data", "outcome", "risk", "person")]
    + ["kf-panel", "kf-line", "kf-text", "kf-muted", "kf-shadow", "kf-bold"])
FREE_NUMBER = re.compile(r"[-+0-9.eE,\s%]+(px)?\Z")
FREE_PATH = re.compile(r"[MmLlHhVvCcSsQqTtAaZz0-9.eE,\s+-]+\Z")
FREE_TRANSFORM = re.compile(
    r"\s*(?:(?:translate|rotate|scale|matrix|skewX|skewY)\([-+0-9.eE,\s]*\)[\s,]*)+\Z")
FREE_WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9 -]{0,39}\Z")
FREE_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,30}\Z")
FREE_URL = re.compile(r"url\(#([A-Za-z][A-Za-z0-9_-]{0,30})\)\Z")
SVG_NS = "http://www.w3.org/2000/svg"

# -- the layouts ------------------------------------------------------------------

WIDE = 600          # px, a card on a wide window
NARROW = 296        # px, a card on a narrow one - the page switches at 860 px
LAYOUTS = ((WIDE, "kf-wide"), (NARROW, "kf-narrow"))
FONT = 13           # px, a node's text and most others; the root's size
SMALL = 12          # px, a line's label, a message, a mark, a callout, the key
TINY = 11           # px, a badge's number
CHAR_AT = {FONT: 7.8, SMALL: 7.2, TINY: 6.6}   # px a unit, at each size - an
                    # estimate erring wide; a wide or fullwidth character, most
                    # CJK and most emoji, counts two units
LEAD_AT = {FONT: 17, SMALL: 15, TINY: 13}      # one line to the next
PAD = 10            # round the drawing
INSET = 8           # above the first line in a node, and below the last
SIDE = 10           # either side of a node's text, inside its border
ICON = 22           # a kind's icon, and the gap after it
NODE_CAP = 260      # a node at its widest
NODE_FLOOR = 84     # and at its narrowest
HGAP = 24           # between two nodes in a row
VGAP = 54           # between two rows
LOOP = 36           # how far a loop swings out beside its nodes
NOTE_W = 170        # a callout at its widest
NOTE_ROOM = 96      # the least room beside a node that holds a callout


class SpecError(ValueError):
    """A spec this module refuses to draw. The message names the call and why."""


# -- checking ---------------------------------------------------------------------

def _refuse(call_id, message):
    raise SpecError("call %s: %s" % (call_id, message))


def _text(call_id, value, what):
    if not isinstance(value, str):
        _refuse(call_id, "%s is not a string" % what)
    if not value.strip():
        _refuse(call_id, "%s is empty" % what)
    if CONTROL.search(value):
        _refuse(call_id, "%s carries a control character" % what)
    if len(value) > MAX_CHARS:
        _refuse(call_id, "%s is %d characters, past the limit of %d"
                % (what, len(value), MAX_CHARS))
    return value


def _list(call_id, value, what, least, most):
    if not isinstance(value, list):
        _refuse(call_id, "%s is not a list" % what)
    if not least <= len(value) <= most:
        _refuse(call_id, "%s holds %d, and must hold %d to %d" % (what, len(value), least, most))
    return value


def _texts(call_id, value, what, least, most):
    return [_text(call_id, v, "%s %d" % (what, i + 1))
            for i, v in enumerate(_list(call_id, value, what, least, most))]


def _distinct(call_id, values, what):
    if len(set(values)) != len(values):
        _refuse(call_id, "%s name one twice" % what)
    return values


def _obj(call_id, value, what, allowed, needed):
    if not isinstance(value, dict):
        _refuse(call_id, "%s is not an object" % what)
    unknown = sorted(set(value) - allowed)
    if unknown:
        _refuse(call_id, "%s has no key %s" % (what, ", ".join(unknown)))
    missing = sorted(needed - set(value))
    if missing:
        _refuse(call_id, "%s has no %s" % (what, ", ".join(missing)))
    return value


def _choice(call_id, value, allowed, what):
    if not isinstance(value, str) or value not in allowed:
        _refuse(call_id, "%s is %r, and must be one of %s" % (what, value, ", ".join(allowed)))
    return value


def _level(call_id, value, what):
    if isinstance(value, bool) or value not in LEVELS:
        _refuse(call_id, "%s is %r, and a level is 0, 1, 2 or 3" % (what, value))
    return value


def _options(call):
    if not isinstance(call, dict):
        raise SpecError("the call is not an object")
    call_id = call.get("id")
    options = call.get("options")
    if not isinstance(options, list) or not options:
        _refuse(call_id, "the call has no options")
    labels, starred = [], None
    for option in options:
        label = option.get("label") if isinstance(option, dict) else None
        if not isinstance(label, str):
            _refuse(call_id, "an option of the call has no label")
        if label in labels:
            _refuse(call_id, "the call names option %r twice" % label)
        labels.append(label)
        if option.get("star") is True:
            starred = label
    cites = call.get("cites")
    if not isinstance(cites, list):
        cites = []
    return call_id, labels, starred, cites


def _drawn_options(call_id, given, labels, what):
    """The options a spec draws: each the call's, each once, at least two of them.

    An option it leaves out is one the cited sections gave nothing to draw."""
    seen = []
    for label in given:
        if label in seen:
            _refuse(call_id, "%s name option %r twice" % (what, label))
        seen.append(label)
    extra = [label for label in seen if label not in labels]
    if extra:
        _refuse(call_id, "%s name %s, not an option of the call"
                % (what, ", ".join(repr(e) for e in extra)))
    least = min(LEAST_DRAWN, len(labels))
    if len(seen) < least:
        missing = [label for label in labels if label not in seen]
        _refuse(call_id, "%s draw %d of the call's options, missing %s - a drawn call draws "
                "at least %d" % (what, len(seen), ", ".join(repr(m) for m in missing), least))
    return seen


def _facts(call_id, value, what):
    out = []
    for i, fact in enumerate(_list(call_id, value, what, 1, MAX_FACTS)):
        one = "%s %d" % (what, i + 1)
        fact = _obj(call_id, fact, one, {"mark", "text"}, {"mark", "text"})
        mark = _choice(call_id, fact["mark"], tuple(MARKS), one + "'s mark")
        out.append((MARKS[mark], _text(call_id, fact["text"], one)))
    return out


def _graph(call_id, option, what, shape, zones):
    """A flow's, zones' or state diagram's nodes and the edges between them."""
    kinds = KINDS + ENDS if shape == "state" else KINDS
    allowed = {"id", "text", "kind"}
    needed = {"id", "text"}
    if shape == "zones":
        allowed, needed = allowed | {"zone"}, needed | {"zone"}
    else:
        allowed = allowed | {"note"}        # a callout: a flow's and a state diagram's
    nodes = _list(call_id, option["nodes"], what + "'s nodes", 1, MAX_NODES)
    edges = _list(call_id, option["edges"], what + "'s edges", 0, MAX_EDGES)
    ids, out_nodes = [], []
    for i, node in enumerate(nodes):
        one = "%s's node %d" % (what, i + 1)
        node = _obj(call_id, node, one, allowed, needed)
        nid = _text(call_id, node["id"], one + "'s id")
        if nid in ids:
            _refuse(call_id, "%s names node %r twice" % (what, nid))
        ids.append(nid)
        made = {"id": nid, "text": _text(call_id, node["text"], one),
                "kind": _choice(call_id, node.get("kind", "step"), kinds, one + "'s kind"),
                "note": _text(call_id, node["note"], one + "'s note") if "note" in node else ""}
        if shape == "zones":
            made["zone"] = zones.index(_choice(call_id, node["zone"], tuple(zones),
                                               one + "'s zone"))
        out_nodes.append(made)
    out_edges, joined = [], set()
    for i, edge in enumerate(edges):
        one = "%s's edge %d" % (what, i + 1)
        edge = _obj(call_id, edge, one, {"from", "to", "text", "line"}, {"from", "to"})
        for end in ("from", "to"):
            if edge[end] not in ids:
                _refuse(call_id, "%s runs %s %r, which is no node" % (one, end, edge[end]))
        if edge["from"] == edge["to"] and shape != "state":
            _refuse(call_id, "%s runs from a node to itself, which only a state may" % one)
        if (edge["from"], edge["to"]) in joined:
            _refuse(call_id, "%s joins %r to %r twice" % (what, edge["from"], edge["to"]))
        joined.add((edge["from"], edge["to"]))
        out_edges.append({"from": edge["from"], "to": edge["to"],
                          "text": _text(call_id, edge["text"], one + "'s text")
                          if "text" in edge else "",
                          "line": _choice(call_id, edge.get("line", "solid"), LINES,
                                          one + "'s line")})
    return {"nodes": out_nodes, "edges": out_edges}


def _values(call_id, values, measures, what):
    """One value a measure: a level with its words, or a number with its unit."""
    values = _list(call_id, values, what + "'s values", len(measures), len(measures))
    out = []
    for i, value in enumerate(values):
        one = "%s's value %d" % (what, i + 1)
        if isinstance(value, dict) and "level" in value:
            value = _obj(call_id, value, one, {"level", "text"}, {"level", "text"})
            out.append({"level": _level(call_id, value["level"], one + "'s level"),
                        "text": _text(call_id, value["text"], one + "'s text")})
            continue
        value = _obj(call_id, value, one, {"value", "unit", "text"}, {"value", "unit"})
        number = value["value"]
        if (isinstance(number, bool) or not isinstance(number, (int, float))
                or number != number or not 0 <= number <= MAX_NUMBER):
            _refuse(call_id, "%s is %r, and a bar's number runs from 0" % (one, number))
        out.append({"value": float(number), "unit": _text(call_id, value["unit"], one + "'s unit"),
                    "text": _text(call_id, value["text"], one + "'s text")
                    if "text" in value else None})
    return out


def _items(call_id, items, marks, tracks, what):
    out = []
    for i, item in enumerate(_list(call_id, items, what + "'s items", 1, MAX_ITEMS)):
        one = "%s's item %d" % (what, i + 1)
        item = _obj(call_id, item, one, {"track", "at", "to", "text", "kind"},
                    {"track", "at", "text"})
        if item["track"] not in tracks:
            _refuse(call_id, "%s is on track %r, which the timeline has not" % (one, item["track"]))
        at = _mark(call_id, item["at"], len(marks), one + "'s at")
        to = _mark(call_id, item["to"], len(marks), one + "'s to") if "to" in item else None
        if to is not None and to <= at:
            _refuse(call_id, "%s ends at mark %d, not after its start, %d" % (one, to, at))
        out.append({"track": tracks.index(item["track"]), "at": at, "to": to,
                    "text": _text(call_id, item["text"], one),
                    "kind": _choice(call_id, item.get("kind", "step"), KINDS, one + "'s kind")})
    return out


def _mark(call_id, value, size, what):
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value < size:
        _refuse(call_id, "%s is %r, and must be a mark's place from 0 to %d"
                % (what, value, size - 1))
    return value


def _messages(call_id, messages, actors, what):
    names = [name for name, _ in actors]
    out = []
    for i, message in enumerate(_list(call_id, messages, what + "'s messages", 1, MAX_MESSAGES)):
        one = "%s's message %d" % (what, i + 1)
        message = _obj(call_id, message, one, {"from", "to", "text", "line"},
                       {"from", "to", "text"})
        for end in ("from", "to"):
            if message[end] not in names:
                _refuse(call_id, "%s runs %s %r, which is no actor" % (one, end, message[end]))
        out.append({"from": names.index(message["from"]), "to": names.index(message["to"]),
                    "text": _text(call_id, message["text"], one),
                    "line": _choice(call_id, message.get("line", "solid"), LINES, one + "'s line")})
    return out


def _overview(call_id, value, drawn):
    """An overview: a quadrant placing exactly the options drawn, on two axes, or
    a free drawing."""
    if not isinstance(value, dict):
        _refuse(call_id, "the overview is not an object")
    kind = _choice(call_id, value.get("kind"), ("quadrant", FREE), "the overview's kind")
    if kind == FREE:
        overview = _obj(call_id, value, "the overview", {"kind", "svg"}, {"kind", "svg"})
        return {"kind": FREE, "free": _free(call_id, overview["svg"], "the free overview",
                                            "overview")}
    overview = _obj(call_id, value, "the overview", {"kind", "x", "y", "points"},
                    {"kind", "x", "y", "points"})
    axes = {}
    for axis in ("x", "y"):
        one = "the overview's %s axis" % axis
        given = _obj(call_id, overview[axis], one, {"name", "low", "high"}, {"name", "low", "high"})
        axes[axis] = tuple(_text(call_id, given[k], "%s's %s" % (one, k))
                           for k in ("name", "low", "high"))
    points = overview["points"]
    if not isinstance(points, dict):
        _refuse(call_id, "the overview's points is not an object")
    extra = [label for label in points if label not in drawn]
    if extra:
        _refuse(call_id, "the overview places %s, not an option the cards draw"
                % ", ".join(repr(e) for e in extra))
    missing = [label for label in drawn if label not in points]
    if missing:
        _refuse(call_id, "the overview leaves out %s, which the cards draw - it places "
                "exactly the options drawn" % ", ".join(repr(m) for m in missing))
    placed = {}
    for label in drawn:
        one = "the overview's point for %r" % label
        point = _obj(call_id, points[label], one, {"x", "y"}, {"x", "y"})
        placed[label] = (_level(call_id, point["x"], one + "'s x"),
                         _level(call_id, point["y"], one + "'s y"))
    return {"kind": "quadrant", "x": axes["x"], "y": axes["y"], "points": placed}


def _lanes(call_id, spec, labels, drawing):
    """A lane read as a flow: its steps, joined in order."""
    lanes = spec.get("lanes")
    if not isinstance(lanes, list):
        _refuse(call_id, "lanes is not a list")
    steps = {}
    for i, lane in enumerate(lanes):
        if not isinstance(lane, dict) or set(lane) != LANE_KEYS:
            _refuse(call_id, "lane %d is not an option and its steps" % (i + 1))
        option = _text(call_id, lane["option"], "lane %d's option" % (i + 1))
        steps.setdefault(option, _texts(call_id, lane["steps"], "the steps of %r" % option,
                                        1, MAX_STEPS))
    _drawn_options(call_id, [lane["option"] for lane in lanes], labels, "lanes")
    drawing["shape"] = "flow"
    for label in labels:
        if label in steps:
            ids = ["s%d" % (n + 1) for n in range(len(steps[label]))]
            drawing["drawn"][label] = {
                "nodes": [{"id": nid, "text": text, "kind": "step", "note": ""}
                          for nid, text in zip(ids, steps[label])],
                "edges": [{"from": a, "to": b, "text": "", "line": "solid"}
                          for a, b in zip(ids, ids[1:])],
                "facts": []}


def _grid(call_id, spec, labels, drawing):
    """A grid read as bars: each axis a measure, each cell a level with its words."""
    axes = _texts(call_id, spec.get("axes"), "axes", 1, MAX_AXES)
    columns = spec.get("columns")
    if not isinstance(columns, dict):
        _refuse(call_id, "columns is not an object")
    _drawn_options(call_id, list(columns), labels, "columns")
    drawing["shape"] = "bars"
    drawing["measures"] = axes
    for label in labels:
        if label not in columns:
            continue
        column = columns[label]
        if not isinstance(column, list) or len(column) != len(axes):
            _refuse(call_id, "the column of %r does not hold one cell per axis" % label)
        values = []
        for i, cell in enumerate(column):
            what = "%r's cell %d" % (label, i + 1)
            if not isinstance(cell, dict) or set(cell) != CELL_KEYS:
                _refuse(call_id, "%s is not a text and a level" % what)
            values.append({"level": _level(call_id, cell["level"], what + "'s level"),
                           "text": _text(call_id, cell["text"], what)})
        drawing["drawn"][label] = {"values": values, "facts": []}


def _rich(call_id, spec, labels, drawing):
    shape = drawing["shape"]
    for key in {"options"} | KEYS[shape] - COMMON - {"numbered"}:
        if key not in spec:
            _refuse(call_id, "a %s spec has no %s" % (shape, key))
    options = spec["options"]
    if not isinstance(options, dict):
        _refuse(call_id, "options is not an object")
    drawn = _drawn_options(call_id, list(options), labels, "options")
    numbered = spec.get("numbered", False)
    if not isinstance(numbered, bool):
        _refuse(call_id, "numbered is %r, and must be true or false" % (numbered,))
    drawing["numbered"] = numbered
    if shape == "zones":
        drawing["zones"] = _distinct(call_id, _texts(call_id, spec["zones"], "zones", *ZONES),
                                     "zones")
    if shape == "sequence":
        actors = []
        for i, actor in enumerate(_list(call_id, spec["actors"], "actors", *ACTORS)):
            one = "actor %d" % (i + 1)
            actor = _obj(call_id, actor, one, {"name", "kind"}, {"name"})
            actors.append((_text(call_id, actor["name"], one),
                           _choice(call_id, actor.get("kind", "step"), KINDS, one + "'s kind")))
        _distinct(call_id, [name for name, _ in actors], "actors")
        drawing["actors"] = actors
    if shape == "bars":
        drawing["measures"] = _texts(call_id, spec["measures"], "measures", 1, MAX_MEASURES)
    if shape == "timeline":
        drawing["marks"] = _texts(call_id, spec["marks"], "marks", *MARKS_ON)
        drawing["tracks"] = _distinct(call_id, _texts(call_id, spec["tracks"], "tracks", 1,
                                                      MAX_TRACKS), "tracks")
    for label in labels:
        if label not in drawn:
            continue
        what = "the drawing of %r" % label
        option = _obj(call_id, options[label], what, OPTION_KEYS[shape], OPTION_NEEDS[shape])
        content = {"facts": _facts(call_id, option["facts"], what + "'s facts")
                   if "facts" in option else []}
        if shape in ("flow", "state", "zones"):
            content.update(_graph(call_id, option, what, shape, drawing.get("zones")))
        elif shape == "sequence":
            content["messages"] = _messages(call_id, option["messages"], drawing["actors"], what)
        elif shape == "bars":
            content["values"] = _values(call_id, option["values"], drawing["measures"], what)
        elif shape == "timeline":
            content["items"] = _items(call_id, option["items"], drawing["marks"],
                                      drawing["tracks"], what)
        elif shape == FREE:
            content["free"] = _free(call_id, option["svg"], "the free drawing of %r" % label,
                                    "option " + label)
        drawing["drawn"][label] = content
    if shape == "bars":
        for i, name in enumerate(drawing["measures"]):
            sorts = set("level" in content["values"][i] for content in drawing["drawn"].values())
            if len(sorts) > 1:
                _refuse(call_id, "measure %r mixes levels and numbers - one or the other for "
                        "every option on a measure" % name)
    if "overview" in spec:
        drawing["overview"] = _overview(call_id, spec["overview"],
                                        [label for label in labels if label in drawn])


# -- a free drawing, checked against its allow-list and written out again ------------

class _Free(HTMLParser):
    """One free drawing, read: every element and attribute checked against the
    allow-list, the first thing outside it refusing the whole drawing, and each
    part written out again from what was parsed - never from what was given."""

    def __init__(self, call_id, what, prefix):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.call_id, self.what, self.prefix = call_id, what, prefix
        self.out, self.open, self.count = [], [], 0
        self.box, self.closed = None, False
        self.ids, self.refs = {}, []    # an id and its element; (element, attribute, id)

    def no(self, message):
        _refuse(self.call_id, "%s is refused: %s" % (self.what, message))

    def _box(self, value):
        numbers = []
        if FREE_NUMBER.match(value):
            try:
                numbers = [float(part) for part in value.replace(",", " ").split()]
            except ValueError:
                numbers = []
        if (len(numbers) != 4 or numbers[:2] != [0, 0] or not 0 < numbers[2] <= FREE_BOX[0]
                or not 0 < numbers[3] <= FREE_BOX[1]):
            self.no("its viewBox is %r, not 0 0 <width> <height> at most %d by %d"
                    % (value, FREE_BOX[0], FREE_BOX[1]))
        return numbers[2], numbers[3]

    def _root(self, attrs, closed):
        seen = set()
        for key, value in attrs:
            if key in seen:
                self.no("its <svg> carries %s twice" % key)
            seen.add(key)
            if value is None:
                self.no("its <svg>'s %s has no value" % key)
            if key == "viewbox":
                self.box = self._box(value)
            elif key == "xmlns" and value == SVG_NS:
                continue
            elif key in ("width", "height") and FREE_NUMBER.match(value):
                continue
            else:
                self.no("its <svg> carries %s, which a free drawing's root may not" % key)
        if self.box is None:
            self.no("its <svg> has no viewBox")
        if closed:
            self.no("its <svg> holds nothing")
        self.open.append("svg")

    def _attributes(self, name, attrs):
        written, seen = [], set()
        for key, value in attrs:
            known = FREE_ATTRS.get(key)
            if known is None:
                self.no("<%s> carries %s, which a free drawing may not" % (name, key))
            attr, kind = known
            if key in seen:
                self.no("<%s> carries %s twice" % (name, attr))
            seen.add(key)
            if value is None:
                self.no("<%s>'s %s has no value" % (name, attr))
            if attr in FREE_ONLY_ON and name not in FREE_ONLY_ON[attr]:
                self.no("<%s> carries %s, which only a <%s> may"
                        % (name, attr, FREE_ONLY_ON[attr][0]))
            if CONTROL.search(re.sub(r"[\t\n\r]", " ", value)):
                self.no("<%s>'s %s carries a control character" % (name, attr))
            if len(value) > FREE_ATTR_CHARS:
                self.no("<%s>'s %s is %d characters, past the limit of %d"
                        % (name, attr, len(value), FREE_ATTR_CHARS))
            value = " ".join(value.split())
            if kind in ("number", "box") and not FREE_NUMBER.match(value):
                self.no("<%s>'s %s is %r, not a number" % (name, attr, value))
            elif kind == "path" and not FREE_PATH.match(value):
                self.no("<%s>'s d is %r, not a path" % (name, value))
            elif kind == "transform" and not FREE_TRANSFORM.match(value):
                self.no("<%s>'s %s is %r, not translate, rotate, scale, matrix, skewX or skewY"
                        % (name, attr, value))
            elif kind == "word" and not FREE_WORD.match(value):
                self.no("<%s>'s %s is %r, not a plain word" % (name, attr, value))
            elif kind == "current" and value != "currentColor":
                self.no("<%s>'s %s is %r, a colour of its own - colour comes only through the "
                        "page's classes" % (name, attr, value))
            elif kind in ("paint", "marker"):
                url = FREE_URL.match(value)
                if url:
                    self.refs.append((name, attr, url.group(1)))
                    value = "url(#%s-%s)" % (self.prefix, url.group(1))
                elif kind == "marker" or value not in ("none", "currentColor"):
                    self.no("<%s>'s %s is %r, a colour or a link of its own - colour comes only "
                            "through the page's classes, and a url() names an id of the drawing's "
                            "own" % (name, attr, value))
            elif kind == "class":
                for token in value.split():
                    if token not in FREE_CLASSES:
                        self.no("<%s>'s class %r is not one the page colours" % (name, token))
                if not value:
                    continue
            elif kind == "id":
                if name not in FREE_ID_TAGS:
                    self.no("<%s> carries id %r - an id sits on a gradient or a marker alone"
                            % (name, value))
                if not FREE_ID.match(value):
                    self.no("<%s>'s id %r is not a plain name" % (name, value))
                if value in self.ids:
                    self.no("id %r is given twice" % value)
                self.ids[value] = name
                value = "%s-%s" % (self.prefix, value)
            written.append(' %s="%s"' % (attr, _e(value)))
        return "".join(written)

    def _element(self, tag, attrs, closed):
        name = FREE_TAGS.get(tag)
        if name is None:
            self.no("<%s> is not an element a free drawing may hold" % tag)
        if not self.open:
            if self.closed and name == "svg":
                self.no("a second <svg> - a free drawing is one <svg> holding the rest")
            if name != "svg":
                self.no("<%s> outside its <svg> - a free drawing is one <svg> holding the rest"
                        % name)
            self._root(attrs, closed)
            return
        parent = self.open[-1]
        if name == "svg":
            self.no("an <svg> inside the drawing")
        if name == "tspan":
            if parent not in ("text", "tspan"):
                self.no("<tspan> outside <text>")
        elif parent in FREE_TEXT_TAGS:
            self.no("<%s> inside <%s>" % (name, parent))
        if name == "stop" and parent not in FREE_GRADIENTS:
            self.no("<stop> outside a gradient")
        self.count += 1
        if self.count > FREE_ELEMENTS:
            self.no("it holds more than %d elements" % FREE_ELEMENTS)
        written = "<" + name + self._attributes(name, attrs)
        if closed:
            self.out.append(written + "/>")
        else:
            self.out.append(written + ">")
            self.open.append(name)

    def handle_starttag(self, tag, attrs):
        self._element(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self._element(tag, attrs, True)

    def handle_endtag(self, tag):
        name = FREE_TAGS.get(tag, tag)
        if name not in self.open:
            self.no("</%s> closes nothing open" % tag)
        if name != self.open[-1]:
            self.no("<%s> is never closed" % self.open[-1])
        self.open.pop()
        if self.open:
            self.out.append("</%s>" % name)
        else:
            self.closed = True

    def handle_data(self, data):
        if CONTROL.search(re.sub(r"[\t\n\r]", " ", data)):
            self.no("its text carries a control character")
        inside = bool(self.open) and self.open[-1] in FREE_TEXT_TAGS
        if not data.strip():
            if inside:
                self.out.append(_e(data))
            return
        if not inside:
            self.no("text outside <text>: %r" % data.strip()[:40])
        if len(data) > FREE_RUN:
            self.no("a run of its text is %d characters, past the limit of %d"
                    % (len(data), FREE_RUN))
        self.out.append(_e(data))

    def handle_comment(self, data):
        self.no("a comment")

    def handle_decl(self, decl):
        self.no("a declaration, <!%s>" % decl[:40])

    def unknown_decl(self, data):
        self.no("a declaration, <![%s" % data[:40])

    def handle_pi(self, data):
        self.no("a processing instruction, <?%s" % data[:40])


def _free(call_id, markup, what, where):
    """A free drawing, checked and written out again: {"box": (width, height),
    "inner": its parts}, every id renamed for its card - `where`, within the
    call - with every reference to it. Raises SpecError at the first thing
    outside the allow-list."""
    if not isinstance(markup, str) or not markup.strip():
        _refuse(call_id, "%s is not a drawing" % what)
    if len(markup) > FREE_CHARS:
        _refuse(call_id, "%s is %d characters, past the limit of %d"
                % (what, len(markup), FREE_CHARS))
    prefix = "kf" + hashlib.sha256(("%s\0%s" % (call_id, where)).encode("utf-8")).hexdigest()[:10]
    reader = _Free(call_id, what, prefix)
    reader.feed(markup)
    reader.close()
    if reader.open:
        reader.no("<%s> is never closed" % reader.open[-1])
    if not reader.closed:
        reader.no("it holds no <svg>")
    for element, attr, ref in reader.refs:
        target = reader.ids.get(ref)
        if target is None:
            reader.no("<%s>'s %s names #%s, which it does not define" % (element, attr, ref))
        wanted = ("marker",) if attr.startswith("marker") else FREE_GRADIENTS
        if target not in wanted:
            reader.no("<%s>'s %s names #%s, a <%s> and not a %s"
                      % (element, attr, ref, target,
                         "marker" if attr.startswith("marker") else "gradient"))
    return {"box": reader.box, "inner": "".join(reader.out)}


def check(spec, call):
    """The spec, checked against its call, with its options in the call's order.

    Returns a dict: `given`, the spec's shape, and `shape`, the shape drawn -
    `flow` for `lanes` and `bars` for `grid`; `sources`, `notes`, `options` (the
    call's labels, in its order), `starred` (the recommended label, or None),
    `numbered`, `overview` (a quadrant, a free drawing, or None), the shape's
    shared parts - `zones`, `actors`, `measures`, `marks` and `tracks` - and
    `drawn`, each drawn option's label mapped to its parts, a free drawing's
    as `free`, its markup written out again. Raises SpecError on anything it
    would not draw.
    """
    call_id, labels, starred, cites = _options(call)
    if not isinstance(spec, dict):
        _refuse(call_id, "the spec is not an object")
    if spec.get("call") != call_id:
        _refuse(call_id, "the spec is for call %r" % (spec.get("call"),))
    shape = spec.get("shape")
    if shape not in SHAPES:
        _refuse(call_id, "shape %r is not one of %s" % (shape, ", ".join(SHAPES)))
    unknown = sorted(set(spec) - KEYS[shape])
    if unknown:
        _refuse(call_id, "a %s spec has no key %s" % (shape, ", ".join(unknown)))

    sources = _texts(call_id, spec.get("sources"), "sources", 1, len(cites) or 1)
    for source in sources:
        if source not in cites:
            _refuse(call_id, "source %r is not among the call's cites" % source)
    _distinct(call_id, sources, "sources")
    notes = _texts(call_id, spec.get("notes", []), "notes", 0, MAX_NOTES)

    drawing = {"given": shape, "shape": shape, "sources": sources, "notes": notes,
               "options": labels, "starred": starred, "numbered": False,
               "overview": None, "drawn": {}}
    if shape == "lanes":
        _lanes(call_id, spec, labels, drawing)
    elif shape == "grid":
        _grid(call_id, spec, labels, drawing)
    else:
        _rich(call_id, spec, labels, drawing)
    return drawing


# -- text ---------------------------------------------------------------------------

def _e(text):
    return html.escape(text, quote=True)


def _n(value):
    value = round(value, 1)
    return str(int(value)) if value == int(value) else str(value)


def units(text):
    """The width of a line in units: a wide or fullwidth character counts two."""
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def wrap(text, most):
    """`text` as lines of at most `most` units, broken at a word and never cut.

    A word wider than a line is broken across lines at the line's width, every
    character kept; the words of a line are joined by one space.
    """
    most = max(1, most)
    lines, line, used = [], "", 0
    for word in text.split():
        size = units(word)
        if line and used + 1 + size <= most:
            line, used = line + " " + word, used + 1 + size
            continue
        if line:
            lines.append(line)
        while size > most:
            taken, width = 0, 0
            for c in word:
                if width + units(c) > most and taken:
                    break
                width += units(c)
                taken += 1
            lines.append(word[:taken])
            word = word[taken:]
            size = units(word)
        line, used = word, size
    if line:
        lines.append(line)
    return lines


def _fit(text, width, size=FONT):
    """`text` wrapped to lines no wider than `width` px at `size`."""
    return wrap(text, int(math.floor(width / CHAR_AT[size] + 1e-6)))


def _wide(lines, size=FONT):
    """The widest of `lines`, in px at `size`."""
    return max([units(line) for line in lines] + [0]) * CHAR_AT[size]


def _say(x, baseline, lines, cls, size=FONT, anchor="start"):
    """Lines of text, one tspan each, at `size` - set here, never by the page."""
    sized = "" if size == FONT else ' font-size="%d"' % size
    spans = "".join('<tspan x="%s" y="%s">%s</tspan>'
                    % (_n(x), _n(baseline + i * LEAD_AT[size]), _e(line))
                    for i, line in enumerate(lines))
    return '<text class="%s" text-anchor="%s"%s>%s</text>' % (cls, anchor, sized, spans)


def _pts(points):
    return " ".join("%s,%s" % (_n(px), _n(py)) for px, py in points)


# -- the parts every shape shares ------------------------------------------------------

def _shadowed(shape, cls="kf-shape"):
    """A shape with a soft copy of itself under it, a little lower."""
    return (shape.replace('class="%s"' % cls, 'class="kf-shadow" transform="translate(1 3)"')
            + shape)


def _icon(kind, x, cy):
    """A kind's icon, about 14 px across, its left edge at x."""
    c = x + 7
    if kind == "person":
        body = ('<circle cx="%s" cy="%s" r="3.2"/><path d="M%s %s a6 5 0 0 1 12 0"/>'
                % (_n(c), _n(cy - 3.5), _n(c - 6), _n(cy + 6.5)))
    elif kind == "step":
        body = '<path class="kf-fill" d="M%s %s L%s %s L%s %s Z"/>' % (
            _n(c - 3), _n(cy - 5.5), _n(c + 5), _n(cy), _n(c - 3), _n(cy + 5.5))
    elif kind == "decision":
        body = ('<path d="M%s %s a3.4 3.4 0 1 1 3.4 3.4 v2.4"/>'
                '<circle class="kf-fill" cx="%s" cy="%s" r="1"/>'
                % (_n(c - 3.4), _n(cy - 3), _n(c), _n(cy + 5.2)))
    elif kind == "data":
        body = ('<path d="M%s %s a6 2.4 0 0 1 12 0 v8 a6 2.4 0 0 1 -12 0 Z"/>'
                '<path d="M%s %s a6 2.4 0 0 0 12 0"/>'
                % (_n(c - 6), _n(cy - 4), _n(c - 6), _n(cy - 4)))
    elif kind == "outcome":
        body = '<path d="M%s %s L%s %s L%s %s"/>' % (
            _n(c - 5.5), _n(cy), _n(c - 1.5), _n(cy + 4), _n(c + 6), _n(cy - 4.5))
    else:   # risk
        body = ('<path d="M%s %s L%s %s L%s %s Z"/><path d="M%s %s v3.6"/>'
                '<circle class="kf-fill" cx="%s" cy="%s" r="0.9"/>'
                % (_n(c), _n(cy - 6.5), _n(c + 7), _n(cy + 5.5), _n(c - 7), _n(cy + 5.5),
                   _n(c), _n(cy - 2.5), _n(c), _n(cy + 3)))
    return '<g class="kf-icon">%s</g>' % body


def _sides(kind):
    """How far in from a node's left and right edges its icon and text start."""
    return (15, 15) if kind == "decision" else (SIDE, SIDE)


def _node_size(node, cap):
    """A node's width, height, wrapped text, wrapped zone name, and the room above
    its text."""
    if node["kind"] in ENDS:
        lines = _fit(node["text"], cap - 30)
        width = min(cap, 30 + _wide(lines))
        return width, max(24, len(lines) * LEAD_AT[FONT] + 6), lines, [], 0
    left, right = _sides(node["kind"])
    natural = units(node["text"]) * CHAR_AT[FONT] + left + ICON + right
    width = min(cap, max(NODE_FLOOR, natural))
    lines = _fit(node["text"], width - left - ICON - right)
    chip = _fit(node["chip"], width - left - right, SMALL) if node.get("chip") else []
    top = (8 if node["kind"] == "data" else 0) + (len(chip) * LEAD_AT[SMALL] + 2 if chip else 0)
    return width, top + 2 * INSET + len(lines) * LEAD_AT[FONT], lines, chip, top


def _node(node, x, y, w, h, lines, chip, top):
    kind = node["kind"]
    if kind in ENDS:
        cy = y + h / 2
        ring = ('<circle class="kf-end-dot" cx="%s" cy="%s" r="9"/>' % (_n(x + 9), _n(cy))
                if kind == "start" else
                '<circle class="kf-end-ring" cx="%s" cy="%s" r="9.5"/>'
                '<circle class="kf-end-dot" cx="%s" cy="%s" r="5.5"/>'
                % (_n(x + 9), _n(cy), _n(x + 9), _n(cy)))
        first = cy - (len(lines) - 1) * LEAD_AT[FONT] / 2 + 4.5
        return '<g class="kf-node kf-k-%s">%s%s</g>' % (
            kind, ring, _say(x + 26, first, lines, "kf-node-text"))
    if kind == "decision":
        shape = '<polygon class="kf-shape" points="%s"/>' % _pts((
            (x, y + h / 2), (x + 13, y), (x + w - 13, y), (x + w, y + h / 2),
            (x + w - 13, y + h), (x + 13, y + h)))
    elif kind == "data":
        shape = ('<path class="kf-shape" d="M%s %s A%s 6 0 0 1 %s %s L%s %s A%s 6 0 0 1 %s %s Z"/>'
                 % (_n(x), _n(y + 6), _n(w / 2), _n(x + w), _n(y + 6), _n(x + w),
                    _n(y + h - 6), _n(w / 2), _n(x), _n(y + h - 6)))
    elif kind == "risk":
        c = 8
        shape = '<polygon class="kf-shape" points="%s"/>' % _pts((
            (x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c),
            (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)))
    else:
        radius = min(h / 2, 20) if kind == "outcome" else 9
        shape = '<rect class="kf-shape" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (
            _n(x), _n(y), _n(w), _n(h), _n(radius))
    shape = _shadowed(shape)
    if kind == "data":
        shape += '<path class="kf-rim" d="M%s %s A%s 6 0 0 0 %s %s"/>' % (
            _n(x), _n(y + 6), _n(w / 2), _n(x + w), _n(y + 6))
    left, right = _sides(kind)
    named = ""
    if chip:
        named = _say(x + left, y + INSET + SMALL - 1 + (8 if kind == "data" else 0), chip,
                     "kf-chip", SMALL)
    area_x = x + left + ICON
    area_w = w - left - ICON - right
    first = y + top + (h - top - len(lines) * LEAD_AT[FONT]) / 2 + FONT - 1
    icon = _icon(kind, x + left, first - 4.5 + (len(lines) - 1) * LEAD_AT[FONT] / 2)
    return '<g class="kf-node kf-k-%s">%s%s%s%s</g>' % (
        kind, shape, named, icon,
        _say(area_x + area_w / 2, first, lines, "kf-node-text", anchor="middle"))


def _badge(n, x, y):
    return ('<g class="kf-badge"><circle cx="%s" cy="%s" r="9.5"/>%s</g>'
            % (_n(x), _n(y), _say(x, y + 4, [str(n)], "kf-badge-text", TINY, "middle")))


def _head_down(x, tip):
    return '<path class="kf-head" d="M%s %s L%s %s L%s %s Z"/>' % (
        _n(x - 5), _n(tip - 9), _n(x + 5), _n(tip - 9), _n(x), _n(tip))


def _head_side(tip, y, leftward=True):
    back = 9 if leftward else -9
    return '<path class="kf-head" d="M%s %s L%s %s L%s %s Z"/>' % (
        _n(tip + back), _n(y - 5), _n(tip + back), _n(y + 5), _n(tip), _n(y))


def _dash(line):
    return ' stroke-dasharray="%s"' % DASH[line] if DASH[line] else ""


def _curve(x0, y0, c1x, c1y, c2x, c2y, x1, y1, line):
    return '<path d="M%s %s C%s %s %s %s %s %s"%s/>' % (
        _n(x0), _n(y0), _n(c1x), _n(c1y), _n(c2x), _n(c2y), _n(x1), _n(y1), _dash(line))


def _pill(cx, cy, text, width, placed):
    """A line's label, kept inside the drawing and clear of the labels before it."""
    lines = _fit(text, width * 0.9 - 14, SMALL)
    w = _wide(lines, SMALL) + 14
    h = len(lines) * LEAD_AT[SMALL] + 6
    cx = min(max(cx, PAD + w / 2), width - PAD - w / 2)
    for bx, by, bw, bh in placed:
        if abs(cx - bx) < (w + bw) / 2 + 4 and abs(cy - by) < (h + bh) / 2 + 2:
            shift = (w + bw) / 2 + 6 - abs(cx - bx)
            cx = cx + shift if cx >= bx else cx - shift
            cx = min(max(cx, PAD + w / 2), width - PAD - w / 2)
    placed.append((cx, cy, w, h))
    return ('<g class="kf-edge-label"><rect x="%s" y="%s" width="%s" height="%s" rx="%s"/>%s</g>'
            % (_n(cx - w / 2), _n(cy - h / 2), _n(w), _n(h), _n(min(h / 2, 9)),
               _say(cx, cy - h / 2 + 3 + SMALL - 1, lines, "kf-edge-text", SMALL, "middle")))


def _layers(nodes, edges):
    """Each node's layer, by the longest run of forward edges into it, and the
    edges that loop back."""
    ids = [n["id"] for n in nodes]
    after = dict((i, []) for i in ids)
    for k, edge in enumerate(edges):
        if edge["from"] != edge["to"]:
            after[edge["from"]].append((edge["to"], k))
    state, back = {}, set()

    def walk(node):
        state[node] = 1
        for nxt, k in after[node]:
            if state.get(nxt) == 1:
                back.add(k)
            elif nxt not in state:
                walk(nxt)
        state[node] = 2

    for i in ids:
        if i not in state:
            walk(i)
    waiting = dict((i, 0) for i in ids)
    for k, edge in enumerate(edges):
        if k not in back and edge["from"] != edge["to"]:
            waiting[edge["to"]] += 1
    layer = dict((i, 0) for i in ids)
    ready = [i for i in ids if not waiting[i]]
    while ready:
        node = ready.pop(0)
        for nxt, k in after[node]:
            if k in back:
                continue
            layer[nxt] = max(layer[nxt], layer[node] + 1)
            waiting[nxt] -= 1
            if not waiting[nxt]:
                ready.append(nxt)
    return layer, back


def _callout(note, x, y, w, h, bounds, band):
    """A note pinned beside its node by a leader, on whichever side has room -
    between the node's neighbours, and inside its row's band - or nothing."""
    left_room = x - bounds[0] - 14
    right_room = bounds[1] - (x + w) - 14
    room = max(left_room, right_room)
    if room < NOTE_ROOM:
        return "", None
    box_w = min(NOTE_W, room)
    lines = _fit(note, box_w - 32, SMALL)
    box_w = min(box_w, _wide(lines, SMALL) + 32)
    box_h = len(lines) * LEAD_AT[SMALL] + 12
    cy = y + h / 2
    by = min(max(cy - box_h / 2, band[0]), band[1] - box_h)
    if by < band[0]:
        return "", None
    if right_room >= left_room:
        bx, lx0, lx1 = x + w + 14, x + w + 1, x + w + 14
    else:
        bx, lx0, lx1 = x - 14 - box_w, x - 1, x - 14
    lead_y = min(max(cy, by + 8), by + box_h - 8)
    return ('<g class="kf-callout"><path class="kf-leader" d="M%s %s L%s %s"/>'
            '<rect x="%s" y="%s" width="%s" height="%s" rx="8"/>%s%s</g>'
            % (_n(lx0), _n(cy), _n(lx1), _n(lead_y), _n(bx), _n(by), _n(box_w), _n(box_h),
               _say(bx + 11, by + 6 + SMALL - 1, ["i"], "kf-callout-mark", SMALL, "middle"),
               _say(bx + 22, by + 6 + SMALL - 1, lines, "kf-callout-text", SMALL))), by + box_h


# -- the shapes, laid out --------------------------------------------------------------

def _flow(content, width, numbered):
    """A flow or a state diagram: rows by the longest run of edges into each node -
    a row too wide for the card carried on to the next - edges curving down, loops
    swinging out to the right, labels kept apart."""
    nodes, edges = content["nodes"], content["edges"]
    layer, back = _layers(nodes, edges)
    selfs = [k for k, e in enumerate(edges) if e["from"] == e["to"]]
    reserve = (LOOP + 14) if (back or selfs) else 0
    room = width - 2 * PAD - reserve
    per_row = max(1, int((room + HGAP) // (NODE_FLOOR + HGAP)))
    layers = []
    for node in nodes:
        while len(layers) <= layer[node["id"]]:
            layers.append([])
        layers[layer[node["id"]]].append(node)
    geo, y, rows = {}, PAD + (6 if numbered else 0), []
    for r, row in enumerate(layers):
        if r:
            def centre(node):
                above = [geo[e["from"]][0] + geo[e["from"]][2] / 2 for k, e in enumerate(edges)
                         if e["to"] == node["id"] and k not in back and e["from"] in geo
                         and e["from"] != e["to"]]
                return sum(above) / len(above) if above else 1e9
            row.sort(key=centre)
        for start in range(0, len(row), per_row):
            part = row[start:start + per_row]
            cap = min(NODE_CAP, (room - (len(part) - 1) * HGAP) / len(part))
            sized = [(node,) + _node_size(node, cap) for node in part]
            total = sum(s[1] for s in sized) + (len(part) - 1) * HGAP
            tall = max(s[2] for s in sized)
            x = PAD + (room - total) / 2
            for node, w, h, lines, chip, top in sized:
                geo[node["id"]] = (x, y + (tall - h) / 2, w, h, lines, chip, top)
                x += w + HGAP
            rows.append((y, tall, [s[0]["id"] for s in sized]))
            y += tall + VGAP
    height = y - VGAP + PAD

    outs = dict((n["id"], []) for n in nodes)
    ins = dict((n["id"], []) for n in nodes)
    for k, edge in enumerate(edges):
        if k not in back and edge["from"] != edge["to"]:
            outs[edge["from"]].append(k)
            ins[edge["to"]].append(k)

    def mid(nid):
        return geo[nid][0] + geo[nid][2] / 2

    port = {}
    for nid in outs:
        x, _, w = geo[nid][:3]
        for i, k in enumerate(sorted(outs[nid], key=lambda k: mid(edges[k]["to"]))):
            port[("out", k)] = x + w * (i + 1) / (len(outs[nid]) + 1)
        for i, k in enumerate(sorted(ins[nid], key=lambda k: mid(edges[k]["from"]))):
            port[("in", k)] = x + w * (i + 1) / (len(ins[nid]) + 1)

    lines, heads, labels, placed = [], [], [], []
    for k, edge in enumerate(edges):
        sx0, sy0, sw, sh = geo[edge["from"]][:4]
        tx0, ty0, tw, th = geo[edge["to"]][:4]
        if edge["from"] == edge["to"]:
            ax, top_y, bot_y = sx0 + sw, sy0 + sh * 0.28, sy0 + sh * 0.72
            lines.append(_curve(ax, top_y, ax + 34, top_y - 12, ax + 34, bot_y + 12,
                                ax + 9, bot_y, edge["line"]))
            heads.append(_head_side(ax, bot_y))
            if edge["text"]:
                labels.append(_pill(ax + 30, sy0 + sh / 2, edge["text"], width, placed))
            continue
        if k in back:
            sx, sy = sx0 + sw, sy0 + sh / 2
            tx, ty = tx0 + tw, ty0 + th / 2
            cx = max(sx, tx) + LOOP
            lines.append(_curve(sx, sy, cx, sy, cx, ty, tx + 9, ty, edge["line"]))
            heads.append(_head_side(tx, ty))
            if edge["text"]:
                labels.append(_pill(cx - 4, (sy + ty) / 2, edge["text"], width, placed))
            continue
        sx, sy = port[("out", k)], sy0 + sh
        tx, ty = port[("in", k)], ty0
        bend = max(18.0, (ty - sy) / 2)
        lines.append(_curve(sx, sy, sx, sy + bend, tx, ty - bend, tx, ty - 9, edge["line"]))
        heads.append(_head_down(tx, ty))
        if edge["text"]:
            t = 0.62
            lx = (1 - t) ** 3 * sx + 3 * (1 - t) ** 2 * t * sx + 3 * (1 - t) * t * t * tx + t ** 3 * tx
            ly = ((1 - t) ** 3 * sy + 3 * (1 - t) ** 2 * t * (sy + bend)
                  + 3 * (1 - t) * t * t * (ty - bend) + t ** 3 * (ty - 9))
            labels.append(_pill(lx, ly, edge["text"], width, placed))
    parts = ['<g class="kf-edge">%s%s</g>' % ("".join(lines), "".join(heads))]

    notes, badges, number = [], [], 0
    for r, (row_y, tall, ids) in enumerate(rows):
        band = (PAD if r == 0 else row_y - VGAP / 2 + 4, row_y + tall + VGAP / 2 - 4)
        for i, nid in enumerate(ids):
            node = [n for n in nodes if n["id"] == nid][0]
            x, y0, w, h, wrapped, chip, top = geo[nid]
            parts.append(_node(node, x, y0, w, h, wrapped, chip, top))
            if numbered and node["kind"] not in ENDS:
                number += 1
                badges.append(_badge(number, x + 4, y0 + 2))
            if node["note"]:
                left = geo[ids[i - 1]][0] + geo[ids[i - 1]][2] if i else PAD
                right = geo[ids[i + 1]][0] if i + 1 < len(ids) else width - PAD - reserve
                drawn, bottom = _callout(node["note"], x, y0, w, h, (left, right), band)
                if drawn:
                    notes.append(drawn)
                    height = max(height, bottom + PAD)
    return parts + notes + labels + badges, height


def _zones(drawing, content, width):
    """Zones side by side, each a container named at its head, the nodes in it in
    rows by the longest run of edges, and edges crossing between them."""
    zones, numbered = drawing["zones"], drawing["numbered"]
    nodes, edges = content["nodes"], content["edges"]
    layer, back = _layers(nodes, edges)
    gap = 14
    col = (width - 2 * PAD - (len(zones) - 1) * gap) / len(zones)
    names = [_fit(name, col - 16, SMALL) for name in zones]
    head = max(len(n) for n in names) * LEAD_AT[SMALL] + 14
    rows = max(layer.values()) + 1
    sized = dict((n["id"], _node_size(n, col - 16)) for n in nodes)

    def here(r, z):
        return [n for n in nodes if layer[n["id"]] == r and n["zone"] == z]

    def stack(ns):
        return sum(sized[n["id"]][1] for n in ns) + 10 * max(0, len(ns) - 1)

    geo, y = {}, PAD + head + 12 + (6 if numbered else 0)
    for r in range(rows):
        tall = max([stack(here(r, z)) for z in range(len(zones))] + [24])
        for z in range(len(zones)):
            ns = here(r, z)
            yy = y + (tall - stack(ns)) / 2
            for n in ns:
                w, h, lines, chip, top = sized[n["id"]]
                geo[n["id"]] = (PAD + z * (col + gap) + (col - w) / 2, yy, w, h, lines, chip, top)
                yy += h + 10
        y += tall + VGAP
    bottom = y - VGAP + 16
    parts = []
    for z, lines in enumerate(names):
        zx = PAD + z * (col + gap)
        parts.append(_shadowed('<rect class="kf-zone" x="%s" y="%s" width="%s" height="%s" rx="12"/>'
                               % (_n(zx), _n(PAD), _n(col), _n(bottom - PAD)), "kf-zone"))
        parts.append(_say(zx + col / 2, PAD + 8 + SMALL, lines, "kf-zone-name", SMALL, "middle"))
    lines, heads, labels, placed = [], [], [], []
    for k, edge in enumerate(edges):
        sx0, sy0, sw, sh = geo[edge["from"]][:4]
        tx0, ty0, tw, th = geo[edge["to"]][:4]
        if k in back or layer[edge["to"]] == layer[edge["from"]]:
            sy, ty = sy0 + sh / 2, ty0 + th / 2
            if k in back:
                sx, tx = sx0 + sw, tx0 + tw
                cx = min(max(sx, tx) + 18, width - PAD)
                lines.append(_curve(sx, sy, cx, sy, cx, ty, tx + 9, ty, edge["line"]))
                heads.append(_head_side(tx, ty))
                at = (cx, (sy + ty) / 2)
            else:
                leftward = tx0 + tw / 2 < sx0 + sw / 2
                sx = sx0 if leftward else sx0 + sw
                tx = tx0 + tw if leftward else tx0
                end = tx + (9 if leftward else -9)
                lines.append(_curve(sx, sy, (sx + end) / 2, sy, (sx + end) / 2, ty, end, ty,
                                    edge["line"]))
                heads.append(_head_side(tx, ty, leftward))
                at = ((sx + tx) / 2, (sy + ty) / 2)
        else:
            sx, sy = sx0 + sw / 2, sy0 + sh
            tx, ty = tx0 + tw / 2, ty0
            bend = max(18.0, (ty - sy) / 2)
            lines.append(_curve(sx, sy, sx, sy + bend, tx, ty - bend, tx, ty - 9, edge["line"]))
            heads.append(_head_down(tx, ty))
            at = ((sx + tx) / 2, (sy + ty - 9) / 2)
        if edge["text"]:
            labels.append(_pill(at[0], at[1], edge["text"], width, placed))
    parts.append('<g class="kf-edge">%s%s</g>' % ("".join(lines), "".join(heads)))
    order = sorted(nodes, key=lambda n: (layer[n["id"]], geo[n["id"]][0], geo[n["id"]][1]))
    badges = []
    for i, node in enumerate(order):
        x, y0, w, h, wrapped, chip, top = geo[node["id"]]
        parts.append(_node(node, x, y0, w, h, wrapped, chip, top))
        if numbered:
            badges.append(_badge(i + 1, x + 4, y0 + 2))
    return parts + labels + badges, bottom + PAD


def _zones_narrow(drawing, content, width):
    """On a narrow card, zones as a flow, each node naming its zone above its text."""
    named = {"nodes": [dict(n, chip=drawing["zones"][n["zone"]], note="")
                       for n in content["nodes"]],
             "edges": content["edges"]}
    return _flow(named, width, drawing["numbered"])


def _sequence(drawing, content, width):
    """Actors side by side, their lifelines, and the messages between them,
    numbered as sent."""
    actors = drawing["actors"]
    col = (width - 2 * PAD) / len(actors)
    xs = [PAD + col * (i + 0.5) for i in range(len(actors))]
    parts, heads_h, boxes = [], 0, []
    for (name, kind), x in zip(actors, xs):
        w = min(col - 8, max(units(name) * CHAR_AT[FONT] + ICON + 2 * SIDE, 70))
        lines = _fit(name, w - ICON - 2 * SIDE)
        h = 2 * INSET + len(lines) * LEAD_AT[FONT]
        boxes.append((kind, x - w / 2, w, h, lines))
        heads_h = max(heads_h, h)
    top = PAD
    y = top + heads_h + 22
    rows = []
    for i, message in enumerate(content["messages"]):
        a, b = xs[message["from"]], xs[message["to"]]
        if message["from"] == message["to"]:
            right = a < width / 2
            room = min(col * 1.6, (width - PAD - (a + 50)) if right else (a - 28 - PAD))
            said = _fit(message["text"], room, SMALL)
            rows.append((i + 1, message, said, y, right))
            y += len(said) * LEAD_AT[SMALL] + 40
            continue
        room = min(width - 2 * PAD, max(abs(b - a) - 18, col * 1.6))
        said = _fit(message["text"], room, SMALL)
        rows.append((i + 1, message, said, y, None))
        y += len(said) * LEAD_AT[SMALL] + 26
    bottom = y
    for kind, bx, w, h, lines in boxes:
        x = bx + w / 2
        parts.append('<line class="kf-lifeline" x1="%s" y1="%s" x2="%s" y2="%s"/>'
                     % (_n(x), _n(top + heads_h), _n(x), _n(bottom)))
    for kind, bx, w, h, lines in boxes:
        parts.append(_node({"kind": kind}, bx, top + (heads_h - h) / 2, w, h, lines, [], 0))
    for number, message, said, y0, right in rows:
        a, b = xs[message["from"]], xs[message["to"]]
        line_y = y0 + len(said) * LEAD_AT[SMALL] + 6
        if right is not None:
            parts.append('<g class="kf-edge">%s%s</g>' % (
                _curve(a, line_y - 6, a + 44, line_y - 14, a + 44, line_y + 22, a + 9,
                       line_y + 14, message["line"]), _head_side(a, line_y + 14)))
            if right:
                parts.append(_say(a + 50, y0 + 16, said, "kf-msg-text", SMALL))
            else:
                parts.append(_say(a - 28, y0 + 16, said, "kf-msg-text", SMALL, "end"))
            parts.append(_badge(number, a - 14, line_y + 4))
            continue
        rightward = b > a
        tip = b - (1 if rightward else -1)
        parts.append('<g class="kf-edge"><path d="M%s %s L%s %s"%s/>%s</g>' % (
            _n(a), _n(line_y), _n(tip + (-9 if rightward else 9)), _n(line_y),
            _dash(message["line"]), _head_side(tip, line_y, not rightward)))
        half = _wide(said, SMALL) / 2
        cx = min(max((a + b) / 2, PAD + half), width - PAD - half)
        parts.append(_say(cx, y0 + SMALL, said, "kf-msg-text", SMALL, "middle"))
        parts.append(_badge(number, a + (13 if rightward else -13), line_y))
    return parts, bottom + PAD


def _sequence_narrow(drawing, content, width):
    """On a narrow card, a sequence as its numbered messages, each from one actor
    to the next, its text under it and its line's style on the rule beside it."""
    actors = drawing["actors"]
    parts, y = [], PAD
    for i, message in enumerate(content["messages"]):
        start, end = actors[message["from"]][0], actors[message["to"]][0]
        said = ("%s, to itself" % start if message["from"] == message["to"]
                else "%s → %s" % (start, end))
        head = _fit(said, width - PAD - 28 - PAD)
        body = _fit(message["text"], width - PAD - 28 - PAD, SMALL)
        parts.append(_badge(i + 1, PAD + 10, y + 10))
        parts.append(_say(PAD + 28, y + 14, head, "kf-seq-head"))
        text_top = y + 14 + len(head) * LEAD_AT[FONT]
        parts.append(_say(PAD + 28, text_top + 1, body, "kf-msg-text", SMALL))
        end_y = text_top + len(body) * LEAD_AT[SMALL] - 6
        parts.append('<g class="kf-edge"><path d="M%s %s L%s %s"%s/></g>' % (
            _n(PAD + 10), _n(y + 22), _n(PAD + 10), _n(end_y), _dash(message["line"])))
        y = end_y + 18
    return parts, y - 18 + PAD


def _said(value):
    """What a bar says beside it: a level's words, or its number with its unit."""
    if "level" in value:
        return value["text"]
    number = _n(value["value"]) if value["value"] < 1e6 else "%g" % value["value"]
    said = "%s %s" % (number, value["unit"])
    return said if value["text"] is None else "%s · %s" % (said, value["text"])


def _bars(drawing, values, width):
    """Each measure's bar: a level's share of the track, or a number's share of the
    largest any option gives that measure."""
    parts, y = [], PAD
    track = width - 2 * PAD
    for i, (name, value) in enumerate(zip(drawing["measures"], values)):
        named = _fit(name, track * 0.56)
        shown = _fit(_said(value), track * 0.40)
        parts.append(_say(PAD, y + FONT, named, "kf-bar-name"))
        parts.append(_say(width - PAD, y + FONT, shown, "kf-bar-value", anchor="end"))
        y += max(len(named), len(shown)) * LEAD_AT[FONT] + 3
        parts.append('<rect class="kf-bar-track" x="%s" y="%s" width="%s" height="12" rx="6"/>'
                     % (_n(PAD), _n(y), _n(track)))
        if "level" in value:
            share = value["level"] / 3.0
        else:
            most = drawing["most"][i]
            share = value["value"] / most if most else 0
        if share > 0:
            parts.append('<rect class="kf-bar kf-m-%d" x="%s" y="%s" width="%s" height="12" rx="6"/>'
                         % (i % 4, _n(PAD), _n(y), _n(max(12, track * share))))
        y += 12 + 16
    return parts, y - 16 + PAD


def _timeline(drawing, items, width):
    """The marks every option shares across the top, and each track's items at a
    mark or running from one mark to a later one."""
    marks, tracks = drawing["marks"], drawing["tracks"]
    beside = width >= 420
    names = min(140, max(units(t) for t in tracks) * CHAR_AT[FONT] + 14) if beside else 0
    left = PAD + names
    step = (width - PAD - left) / len(marks)
    xs = [left + (i + 0.5) * step for i in range(len(marks))]
    parts, y = [], PAD
    marked = [_fit(m, step - 6, SMALL) for m in marks]
    for x, lines in zip(xs, marked):
        parts.append(_say(x, y + SMALL - 1, lines, "kf-tl-mark", SMALL, "middle"))
    y += max(len(l) for l in marked) * LEAD_AT[SMALL] + 6
    axis = y
    parts.append('<line class="kf-tl-axis" x1="%s" y1="%s" x2="%s" y2="%s"/>'
                 % (_n(left), _n(y), _n(width - PAD), _n(y)))
    y += 14
    drawn = []
    for t, name in enumerate(tracks):
        if t:
            drawn.append('<line class="kf-tl-rule" x1="%s" y1="%s" x2="%s" y2="%s"/>'
                         % (_n(PAD), _n(y - 8), _n(width - PAD), _n(y - 8)))
        named = _fit(name, (names - 12) if beside else (width - 2 * PAD))
        if not beside:
            drawn.append(_say(PAD, y + FONT, named, "kf-tl-track"))
            y += len(named) * LEAD_AT[FONT] + 4
        mine = [item for item in items if item["track"] == t]
        dot = y + 10
        tallest = 0
        for item in mine:
            x0 = xs[item["at"]]
            if item["to"] is not None:
                x1 = xs[item["to"]]
                marker = ('<rect class="kf-shape" x="%s" y="%s" width="%s" height="12" rx="6"/>'
                          % (_n(x0 - 6), _n(dot - 6), _n(x1 - x0 + 12)))
                cx, room = (x0 + x1) / 2, x1 - x0 + step - 8
            else:
                marker = '<circle class="kf-shape" cx="%s" cy="%s" r="6.5"/>' % (_n(x0), _n(dot))
                cx, room = x0, step - 8
            said = _fit(item["text"], room, SMALL)
            drawn.append('<g class="kf-item kf-k-%s">%s</g>' % (item["kind"], marker))
            drawn.append(_say(cx, dot + 24, said, "kf-tl-text", SMALL, "middle"))
            tallest = max(tallest, len(said) * LEAD_AT[SMALL])
        if not mine:
            drawn.append(_say(left + 4, dot + 4, ["none"], "kf-tl-none", SMALL))
            tallest = 0
        if beside:
            drawn.append(_say(PAD, dot + 5, named, "kf-tl-track"))
            tallest = max(tallest, len(named) * LEAD_AT[FONT] - 24)
        y = dot + 14 + tallest + 18
    grid = ['<line class="kf-tl-grid" x1="%s" y1="%s" x2="%s" y2="%s"/>'
            % (_n(x), _n(axis), _n(x), _n(y - 14)) for x in xs]
    return parts + grid + drawn, y - 18 + PAD


def _facts_card(facts, width, top):
    """A card of gains, costs and facts, from `top` down; its parts and its foot."""
    parts, y = [], top + 12
    left = PAD + 12
    for kind, text in facts:
        lines = _fit(text, width - left - 26 - PAD - 10)
        cy = y + 9
        parts.append('<g class="kf-fact kf-mark-%s"><circle cx="%s" cy="%s" r="9"/>%s</g>'
                     % (kind, _n(left + 9), _n(cy),
                        _say(left + 9, cy + 4.5, [SYMBOL[kind]], "kf-sym", FONT, "middle")))
        parts.append(_say(left + 26, y + FONT, lines, "kf-fact-text"))
        y += max(18, len(lines) * LEAD_AT[FONT]) + 9
    box = _shadowed('<rect class="kf-facts-box" x="%s" y="%s" width="%s" height="%s" rx="10"/>'
                    % (_n(PAD), _n(top), _n(width - 2 * PAD), _n(y - top + 3)), "kf-facts-box")
    return [box] + parts, y + 3


def _body(drawing, label, width):
    """One option's drawing at one width: its parts and its height."""
    content, shape = drawing["drawn"][label], drawing["shape"]
    narrow = width < 420
    if shape in ("flow", "state"):
        parts, height = _flow(content, width, drawing["numbered"])
    elif shape == "zones":
        parts, height = (_zones_narrow if narrow else _zones)(drawing, content, width)
    elif shape == "sequence":
        parts, height = (_sequence_narrow if narrow else _sequence)(drawing, content, width)
    elif shape == "bars":
        parts, height = _bars(drawing, content["values"], width)
    elif shape == "timeline":
        parts, height = _timeline(drawing, content["items"], width)
    else:
        parts, height = [], PAD
    if content["facts"]:
        top = height - PAD + 14 if parts else PAD
        more, end = _facts_card(content["facts"], width, top)
        parts, height = parts + more, end + PAD
    return parts, height


def _svg(width, height, label, classes, body):
    return "".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s" height="%s"'
        ' role="img" aria-label="%s" class="kf-drawing %s" font-size="%d" fill="currentColor">'
        % (_n(width), _n(height), _n(width), _n(height), _e(label), classes, FONT),
        "<title>%s</title>" % _e(label)] + body + ["</svg>"])


def _free_svg(free, label, classes):
    """A free drawing, once: on its own viewBox, at most WIDE px wide, for the page
    to scale to its card. Its text is FREE_FONT where it names no size."""
    box_w, box_h = free["box"]
    shown = min(box_w, WIDE)
    return "".join([
        '<svg xmlns="%s" viewBox="0 0 %s %s" width="%s" height="%s" role="img" aria-label="%s"'
        ' class="kf-drawing %s" font-size="%d" fill="currentColor">'
        % (SVG_NS, _n(box_w), _n(box_h), _n(shown), _n(box_h * shown / box_w), _e(label),
           classes, FREE_FONT),
        "<title>%s</title>" % _e(label), free["inner"], "</svg>"])


def _nothing(label, star):
    """The card of an option left out: the fixed words, and no drawing."""
    lines = _fit(NOTHING, NARROW - 2 * PAD)
    height = 2 * PAD + len(lines) * LEAD_AT[FONT] - 4
    return _svg(NARROW, height, label + " - " + NOTHING, "kf-card kf-none" + star,
                [_say(NARROW / 2, PAD + FONT, lines, "kf-none-text", anchor="middle")])


# -- the overview and the key -----------------------------------------------------------

def _quadrant(overview, labels, width):
    """Every option drawn, placed on two axes by level, never clicked."""
    (xname, xlow, xhigh), (yname, ylow, yhigh) = overview["x"], overview["y"]
    named_y = _fit(yname, width - 2 * PAD, SMALL)
    left, top = PAD + 6, PAD + len(named_y) * LEAD_AT[SMALL] + 10
    plot_w = width - left - PAD
    plot_h = 250 if width >= 420 else 210
    parts = [_say(PAD, PAD + SMALL - 1, named_y, "kf-q-axis-name", SMALL)]
    for qx in range(2):
        for qy in range(2):
            parts.append('<rect class="kf-q-%s" x="%s" y="%s" width="%s" height="%s"/>' % (
                "a" if (qx + qy) % 2 else "b", _n(left + qx * plot_w / 2),
                _n(top + qy * plot_h / 2), _n(plot_w / 2), _n(plot_h / 2)))
    base = top + plot_h
    parts.append('<g class="kf-q-axes"><path d="M%s %s L%s %s"/><path d="M%s %s L%s %s"/></g>'
                 % (_n(left), _n(base), _n(left + plot_w - 6), _n(base),
                    _n(left), _n(base), _n(left), _n(top + 6)))
    parts.append('<path class="kf-head" d="M%s %s L%s %s L%s %s Z"/>' % (
        _n(left + plot_w - 9), _n(base - 5), _n(left + plot_w - 9), _n(base + 5),
        _n(left + plot_w), _n(base)))
    parts.append('<path class="kf-head" d="M%s %s L%s %s L%s %s Z"/>' % (
        _n(left - 5), _n(top + 9), _n(left + 5), _n(top + 9), _n(left), _n(top)))
    half = plot_w / 2 - 12
    parts.append(_say(left + 8, top + 14, _fit(yhigh, half, SMALL), "kf-q-end", SMALL))
    low_y = _fit(ylow, half, SMALL)
    parts.append(_say(left + 8, base - 8 - (len(low_y) - 1) * LEAD_AT[SMALL], low_y,
                      "kf-q-end", SMALL))
    low_x, high_x = _fit(xlow, half, SMALL), _fit(xhigh, half, SMALL)
    parts.append(_say(left, base + 17, low_x, "kf-q-end", SMALL))
    parts.append(_say(left + plot_w, base + 17, high_x, "kf-q-end", SMALL, "end"))
    under = base + 17 + max(len(low_x), len(high_x)) * LEAD_AT[SMALL] + 4
    named_x = _fit(xname, width - 2 * PAD, SMALL)
    parts.append(_say(left + plot_w / 2, under, named_x, "kf-q-axis-name", SMALL, "middle"))
    cell_h = plot_h / 4
    shared = {}
    for label in labels:
        shared.setdefault(overview["points"][label], []).append(label)
    for (xv, yv), together in sorted(shared.items()):
        for j, label in enumerate(together):
            spread = cell_h / len(together)
            px = left + (xv + 0.5) / 4 * plot_w
            py = base - (yv + 1) * cell_h + spread * (j + 0.5)
            name = label.replace("(Recommended)", "").strip() or label
            lines = _fit(name, min(150, plot_w / 2 - 20), SMALL)
            parts.append(_shadowed('<circle class="kf-q-dot" cx="%s" cy="%s" r="8"/>'
                                   % (_n(px), _n(py)), "kf-q-dot"))
            first = py + 4.5 - (len(lines) - 1) * LEAD_AT[SMALL] / 2
            if px > left + plot_w / 2:
                parts.append(_say(px - 14, first, lines, "kf-q-label", SMALL, "end"))
            else:
                parts.append(_say(px + 14, first, lines, "kf-q-label", SMALL))
    return parts, under + (len(named_x) - 1) * LEAD_AT[SMALL] + PAD


def _overview_svg(drawing):
    overview = drawing["overview"]
    if not overview:
        return ""
    if overview["kind"] == FREE:
        return _free_svg(overview["free"], "Overview, drawn freely by the session",
                         "kf-overview kf-free")
    drawn =[label for label in drawing["options"] if label in drawing["drawn"]]
    out = []
    for width, layout in LAYOUTS:
        body, height = _quadrant(overview, drawn, width)
        out.append(_svg(width, height, "Overview: every option drawn, on two axes",
                        "kf-overview kf-quadrant " + layout, body))
    return "".join(out)


def _swatch(kind, x, cy):
    w, h = 26, 16
    y = cy - h / 2
    if kind in ENDS:
        inner = ('<circle class="kf-end-dot" cx="%s" cy="%s" r="6"/>' % (_n(x + 13), _n(cy))
                 if kind == "start" else
                 '<circle class="kf-end-ring" cx="%s" cy="%s" r="7"/><circle class="kf-end-dot"'
                 ' cx="%s" cy="%s" r="4"/>' % (_n(x + 13), _n(cy), _n(x + 13), _n(cy)))
        return '<g class="kf-node kf-k-%s">%s</g>' % (kind, inner)
    if kind == "decision":
        shape = '<polygon class="kf-shape" points="%s"/>' % _pts((
            (x, cy), (x + 6, y), (x + w - 6, y), (x + w, cy), (x + w - 6, y + h), (x + 6, y + h)))
    elif kind == "data":
        shape = ('<path class="kf-shape" d="M%s %s A13 3 0 0 1 %s %s L%s %s A13 3 0 0 1 %s %s Z"/>'
                 % (_n(x), _n(y + 3), _n(x + w), _n(y + 3), _n(x + w), _n(y + h - 3),
                    _n(x), _n(y + h - 3)))
    elif kind == "risk":
        c = 4
        shape = '<polygon class="kf-shape" points="%s"/>' % _pts((
            (x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c),
            (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)))
    else:
        shape = '<rect class="kf-shape" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (
            _n(x), _n(y), _n(w), _n(h), "8" if kind == "outcome" else "4")
    return '<g class="kf-node kf-k-%s">%s%s</g>' % (kind, shape, _icon(kind, x + 6, cy))


def _key(drawing):
    """Once a call: every kind, fact mark and - once a line is not solid - line
    style its drawings use, each beside its word; or "" where there is none."""
    kinds, lines, marks = set(), set(), set()
    for content in drawing["drawn"].values():
        for node in content.get("nodes", []):
            kinds.add(node["kind"])
        for edge in content.get("edges", []):
            lines.add(edge["line"])
        for item in content.get("items", []):
            kinds.add(item["kind"])
        for message in content.get("messages", []):
            lines.add(message["line"])
        for mark, _ in content["facts"]:
            marks.add(mark)
    for _, kind in drawing.get("actors", []):
        kinds.add(kind)
    entries = [("kind", k, k) for k in KINDS + ENDS if k in kinds]
    if lines - {"solid"}:
        entries += [("line", l, LINE_WORDS[l]) for l in LINES if l in lines]
    entries += [("mark", m, m) for m in ("gain", "cost", "fact") if m in marks]
    if not entries:
        return ""
    out = []
    for width, layout in LAYOUTS:
        parts, x, y, row = [], PAD, PAD + 10, 24
        for what, value, word in entries:
            size = 34 + units(word) * CHAR_AT[SMALL] + 18
            if x + size > width - PAD and x > PAD:
                x, y = PAD, y + row
            if what == "kind":
                parts.append(_swatch(value, x, y))
            elif what == "line":
                parts.append('<g class="kf-edge"><path d="M%s %s L%s %s"%s/></g>'
                             % (_n(x), _n(y), _n(x + 26), _n(y), _dash(value)))
            else:
                parts.append('<g class="kf-fact kf-mark-%s"><circle cx="%s" cy="%s" r="8"/>%s</g>'
                             % (value, _n(x + 13), _n(y),
                                _say(x + 13, y + 4, [SYMBOL[value]], "kf-sym", SMALL, "middle")))
            parts.append(_say(x + 34, y + 4.5, [word], "kf-key-text", SMALL))
            x += size
        out.append(_svg(width, y + 12 + PAD, "Key", "kf-legend " + layout, parts))
    return "".join(out)


# -- the call, drawn ------------------------------------------------------------------

def caption(sources, free=False):
    """The line set once under a drawn call's cards - naming the drawing as the
    session's own where any of the call's drawings is free."""
    return "drawn %sfrom %s — the options' text is authoritative" % (
        "freely by the session " if free else "", ", ".join(sources))


def cards(spec, call):
    """The call drawn a card at a time, or SpecError if the spec is refused.

    Returns a dict: `shape`, the spec's; `cards`, one {"option": label, "svg":
    text} per option in the call's order - a drawn option's drawing laid out at
    WIDE and at NARROW px, two SVGs classed `kf-wide` and `kf-narrow`, each
    labelled with its option; a free drawing once, classed `kf-free`, and its
    facts at both widths; an option left out, one SVG holding the fixed words;
    `legend`, SVG markup at both widths, or ""; `overview`, a quadrant at both
    widths, a free drawing once, or ""; and `notes` and `caption`, text given
    once, for the page to set - as text - under the cards.
    """
    drawing = check(spec, call)
    if drawing["shape"] == "bars":
        drawing["most"] = [max([content["values"][i].get("value", 0)
                                for content in drawing["drawn"].values()])
                           for i in range(len(drawing["measures"]))]
    out = []
    for label in drawing["options"]:
        star = " kf-star" if label == drawing["starred"] else ""
        if label not in drawing["drawn"]:
            out.append({"option": label, "svg": _nothing(label, star)})
            continue
        if drawing["shape"] == FREE:
            content = drawing["drawn"][label]
            svgs = [_free_svg(content["free"], label, "kf-card kf-free" + star)]
            for width, layout in LAYOUTS if content["facts"] else ():
                parts, end = _facts_card(content["facts"], width, PAD)
                svgs.append(_svg(width, end + PAD, label,
                                 "kf-card kf-facts %s%s" % (layout, star), parts))
            out.append({"option": label, "svg": "".join(svgs)})
            continue
        svgs = []
        for width, layout in LAYOUTS:
            body, height = _body(drawing, label, width)
            svgs.append(_svg(width, height, label,
                             "kf-card kf-%s %s%s" % (drawing["shape"], layout, star), body))
        out.append({"option": label, "svg": "".join(svgs)})
    overview = drawing["overview"]
    free = drawing["shape"] == FREE or bool(overview and overview["kind"] == FREE)
    return {"shape": drawing["given"], "cards": out, "legend": _key(drawing),
            "overview": _overview_svg(drawing), "notes": list(drawing["notes"]),
            "caption": caption(drawing["sources"], free)}
