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

- a spec whose lanes or columns are not exactly the call's options - each
  option's label once, and no other - is refused, never drawn;
- a spec whose sources are not among the call's cites is refused;
- a spec past a limit is refused rather than cut, and so is an empty string or
  one carrying a control character;
- every string is escaped, and the SVG carries no markup from the spec, no
  script, no style sheet, no link, no id and no colour of its own. Every stroke,
  fill and line of text is the page's own colour, `currentColor`, so the
  drawing follows the page's theme, light or dark.

A card's drawing is one option's: its lane's steps top to bottom, or its cells
on the axes every card names. It is at most MAX_WIDTH px wide, and every card
of a call is as wide as the others. A step, an axis or a cell wider than its
line is wrapped at a word and never cut; a word wider than a line is broken
across lines, every character shown. Each SVG is labelled with its option, for
a screen reader, and the recommended option's is marked by class `kf-star`.
Cards come in the call's order, whatever order the spec gives them, so a
drawing never reorders the options. The spec's notes and its caption - drawn
from its sources, the options' text authoritative - are given once, as text,
for the page to set under the cards.

Python 3 standard library only. Writes nothing.

Use, from the page server:
    import preflight_draw
    try:
        drawn = preflight_draw.cards(spec, call)
    except preflight_draw.SpecError as refusal:
        ...  # str(refusal) names the call and what was refused
    # drawn["cards"]: [{"option": label, "svg": "<svg ...>"}, ...], the call's order
    # drawn["notes"], drawn["caption"]: text, set once under the cards
"""

import html
import math
import re
import unicodedata

SHAPES = ("lanes", "grid")
MAX_STEPS = 8    # per lane
MAX_AXES = 6     # per grid
MAX_CHARS = 60   # per label, step, axis, cell or note
MAX_NOTES = 3    # per drawing
LEVELS = (0, 1, 2, 3)   # a grid cell's level: none, low, some, full

KEYS = {
    "lanes": {"call", "shape", "sources", "lanes", "notes"},
    "grid": {"call", "shape", "sources", "axes", "columns", "notes"},
}
LANE_KEYS = {"option", "steps"}
CELL_KEYS = {"text", "level"}

# A cell's fill is the page's own colour at this strength. Its text is always
# drawn over it at full strength, so the level never carries meaning alone.
LEVEL_OPACITY = {0: "0", 1: "0.12", 2: "0.24", 3: "0.4"}

CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")

MAX_WIDTH = 300  # px, a card's drawing at its widest: two cards side by side in
                 # the middle panel at a laptop's width, one at a phone's
MIN_WIDTH = 120  # px, a card's drawing at its narrowest
FONT = 12        # px
CHAR = 7.2       # an estimate of one character's width at FONT, generous; a
                 # wide or fullwidth character - most CJK, most emoji - counts
                 # double, so the estimate errs wide. MAX_CHARS still counts
                 # characters, not units.
PAD = 10         # round the drawing, and inside a box
LEADING = 16     # one line of text to the next
INSET = 6        # above the first line in a box, and below the last
ARROW = 22       # between two steps
AXIS_GAP = 4     # between an axis and its cell
ROW_GAP = 10     # between one axis's cell and the next axis


class SpecError(ValueError):
    """A spec this module refuses to draw. The message names the call and why."""


# -- checking -----------------------------------------------------------------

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


def _texts(call_id, value, what, least, most):
    if not isinstance(value, list):
        _refuse(call_id, "%s is not a list" % what)
    if not least <= len(value) <= most:
        _refuse(call_id, "%s holds %d, and must hold %d to %d"
                % (what, len(value), least, most))
    return [_text(call_id, v, "%s %d" % (what, i + 1)) for i, v in enumerate(value)]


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


def _exactly(call_id, given, labels, what):
    """The options a spec names must be the call's, each once, and no other."""
    seen = []
    for label in given:
        if label in seen:
            _refuse(call_id, "%s name option %r twice" % (what, label))
        seen.append(label)
    missing = [label for label in labels if label not in seen]
    extra = [label for label in seen if label not in labels]
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing " + ", ".join(repr(m) for m in missing))
        if extra:
            parts.append("not an option of the call: "
                         + ", ".join(repr(e) for e in extra))
        _refuse(call_id, "%s are not exactly the call's options - %s"
                % (what, "; ".join(parts)))


def check(spec, call):
    """The spec, checked against its call, with its options in the call's order.

    Returns a dict: `shape`, `sources`, `notes`, `options` (the call's labels,
    in its order), `starred` (the recommended label, or None), and either
    `steps` (label -> its steps) or `axes` and `cells` (label -> its cells, each
    a (text, level) pair). Raises SpecError on anything it would not draw.
    """
    call_id, labels, starred, cites = _options(call)
    if not isinstance(spec, dict):
        _refuse(call_id, "the spec is not an object")
    if spec.get("call") != call_id:
        _refuse(call_id, "the spec is for call %r" % (spec.get("call"),))
    shape = spec.get("shape")
    if shape not in SHAPES:
        _refuse(call_id, "shape %r is neither lanes nor grid" % (shape,))
    unknown = sorted(set(spec) - KEYS[shape])
    if unknown:
        _refuse(call_id, "a %s spec has no key %s" % (shape, ", ".join(unknown)))

    sources = _texts(call_id, spec.get("sources"), "sources", 1, len(cites) or 1)
    for source in sources:
        if source not in cites:
            _refuse(call_id, "source %r is not among the call's cites" % source)
    if len(set(sources)) != len(sources):
        _refuse(call_id, "sources name one section twice")
    notes = _texts(call_id, spec.get("notes", []), "notes", 0, MAX_NOTES)

    drawing = {"shape": shape, "sources": sources, "notes": notes,
               "options": labels, "starred": starred}
    if shape == "lanes":
        lanes = spec.get("lanes")
        if not isinstance(lanes, list):
            _refuse(call_id, "lanes is not a list")
        steps = {}
        for i, lane in enumerate(lanes):
            if not isinstance(lane, dict) or set(lane) != LANE_KEYS:
                _refuse(call_id, "lane %d is not an option and its steps" % (i + 1))
            option = _text(call_id, lane["option"], "lane %d's option" % (i + 1))
            steps.setdefault(option, [])
            steps[option].append(_texts(call_id, lane["steps"],
                                        "the steps of %r" % option, 1, MAX_STEPS))
        _exactly(call_id, [lane.get("option") for lane in lanes], labels, "lanes")
        drawing["steps"] = dict((label, steps[label][0]) for label in labels)
        return drawing

    axes = _texts(call_id, spec.get("axes"), "axes", 1, MAX_AXES)
    columns = spec.get("columns")
    if not isinstance(columns, dict):
        _refuse(call_id, "columns is not an object")
    _exactly(call_id, list(columns), labels, "columns")
    cells = {}
    for label in labels:
        column = columns[label]
        if not isinstance(column, list) or len(column) != len(axes):
            _refuse(call_id, "the column of %r does not hold one cell per axis" % label)
        cells[label] = []
        for i, cell in enumerate(column):
            what = "%r's cell %d" % (label, i + 1)
            if not isinstance(cell, dict) or set(cell) != CELL_KEYS:
                _refuse(call_id, "%s is not a text and a level" % what)
            level = cell["level"]
            if isinstance(level, bool) or level not in LEVELS:
                _refuse(call_id, "%s has level %r, and a level is 0, 1, 2 or 3"
                        % (what, level))
            cells[label].append((_text(call_id, cell["text"], what), level))
    drawing["axes"] = axes
    drawing["cells"] = cells
    return drawing


# -- drawing, a card at a time ---------------------------------------------------

def _e(text):
    return html.escape(text, quote=True)


def _n(value):
    value = round(value, 1)
    return str(int(value)) if value == int(value) else str(value)


def units(text):
    """The width of a line in CHAR units: a wide or fullwidth character counts two."""
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def _fits(width):
    """How many CHAR units fit in `width` px."""
    return int(math.floor(width / CHAR + 1e-6))


def wrap(text, most):
    """`text` as lines of at most `most` units, broken at a word and never cut.

    A word wider than a line is broken across lines at the line's width, every
    character kept; the words of a line are joined by one space.
    """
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


def _lines(x, baseline, lines, cls=None):
    """One string as one text element, a line to each tspan."""
    attr = ' class="%s"' % cls if cls else ""
    spans = "".join('<tspan x="%s" y="%s">%s</tspan>'
                    % (_n(x), _n(baseline + i * LEADING), _e(line))
                    for i, line in enumerate(lines))
    return "<text%s>%s</text>" % (attr, spans)


def _box(x, y, w, h, level=None):
    if level is None:
        paint = 'fill="none" stroke="currentColor"'
    else:
        paint = ('fill="currentColor" fill-opacity="%s" stroke="currentColor"'
                 ' stroke-opacity="0.35"' % LEVEL_OPACITY[level])
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="3" %s/>' % (
        _n(x), _n(y), _n(w), _n(h), paint)


def _boxed(y, width, lines, level=None):
    """A box holding wrapped lines, at the drawing's full width; its parts and height."""
    height = 2 * INSET + len(lines) * LEADING
    return [_box(PAD, y, width - 2 * PAD, height, level),
            _lines(2 * PAD, y + INSET + FONT, lines)], height


def _arrow(x, top, bottom):
    head = bottom - 6
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor"/>'
            '<path d="M%s %s L%s %s L%s %s Z" fill="currentColor"/>'
            % (_n(x), _n(top), _n(x), _n(head),
               _n(x - 4), _n(head), _n(x + 4), _n(head), _n(x), _n(bottom)))


def _width(drawing):
    """One width for every card of the call: its widest string on one line, at
    most MAX_WIDTH and at least MIN_WIDTH."""
    if drawing["shape"] == "lanes":
        boxed = [s for label in drawing["options"] for s in drawing["steps"][label]]
        free = []
    else:
        boxed = [t for label in drawing["options"] for t, _ in drawing["cells"][label]]
        free = drawing["axes"]
    widest = max([units(s) * CHAR + 4 * PAD for s in boxed]
                 + [units(s) * CHAR + 2 * PAD for s in free])
    return min(MAX_WIDTH, max(MIN_WIDTH, widest))


def _lane(steps, width):
    parts, y = [], PAD
    for i, step in enumerate(steps):
        if i:
            parts.append(_arrow(width / 2, y - ARROW, y))
        drawn, height = _boxed(y, width, wrap(step, _fits(width - 4 * PAD)))
        parts.append('<g class="kf-step">%s</g>' % "".join(drawn))
        y += height + ARROW
    return parts, y - ARROW + PAD


def _column(axes, cells, width):
    parts, y = [], PAD
    for axis, (text, level) in zip(axes, cells):
        named = wrap(axis, _fits(width - 2 * PAD))
        parts.append(_lines(PAD, y + FONT, named, "kf-axis"))
        y += len(named) * LEADING + AXIS_GAP
        drawn, height = _boxed(y, width, wrap(text, _fits(width - 4 * PAD)), level)
        parts.append('<g class="kf-cell kf-level-%d">%s</g>' % (level, "".join(drawn)))
        y += height + ROW_GAP
    return parts, y - ROW_GAP + PAD


def caption(sources):
    """The line set once under a drawn call's cards."""
    return "drawn from %s — the options' text is authoritative" % ", ".join(sources)


def cards(spec, call):
    """The call drawn a card at a time, or SpecError if the spec is refused.

    Returns a dict: `shape`; `cards`, one {"option": label, "svg": text} per
    option in the call's order, each SVG one option's drawing, at most
    MAX_WIDTH px wide and labelled with its option; and `notes` and `caption`,
    text given once, for the page to set - as text - under the cards.
    """
    drawing = check(spec, call)
    width = _width(drawing)
    drawn = []
    for label in drawing["options"]:
        if drawing["shape"] == "lanes":
            body, height = _lane(drawing["steps"][label], width)
        else:
            body, height = _column(drawing["axes"], drawing["cells"][label], width)
        star = " kf-star" if label == drawing["starred"] else ""
        svg = "".join([
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s"'
            ' height="%s" role="img" aria-label="%s" class="kf-drawing kf-card kf-%s%s"'
            ' font-size="%d" fill="currentColor">'
            % (_n(width), _n(height), _n(width), _n(height), _e(label),
               drawing["shape"], star, FONT),
            "<title>%s</title>" % _e(label),
        ] + body + ["</svg>"])
        drawn.append({"option": label, "svg": svg})
    return {"shape": drawing["shape"], "cards": drawn, "notes": list(drawing["notes"]),
            "caption": caption(drawing["sources"])}
