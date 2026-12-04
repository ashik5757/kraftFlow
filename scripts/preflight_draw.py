"""kraftFlow preflight drawing - one call's options, drawn as SVG from a spec.

The page server imports this module when the person asks to see a call's
options drawn; it has no command line. The spec is the session's, written from
the call's options and the sections the call cites. The call is the round's, as
the page server holds it. A drawing persuades in a way a line of text does not,
so it may say no more than the options do:

- a spec whose lanes or columns are not exactly the call's options - each
  option's label once, and no other - is refused, never drawn;
- a spec whose sources are not among the call's cites is refused;
- a spec past a limit is refused rather than cut, and so is an empty string or
  one carrying a control character;
- every string is escaped, and the SVG carries no markup from the spec, no
  script, no style sheet, no link, no id and no colour of its own. Every stroke,
  fill and line of text is the page's own colour, `currentColor`, so the
  drawing follows the page's theme, light or dark.

Options are drawn in the call's order, whatever order the spec gives them, so a
drawing never reorders them; the recommended option keeps its label and is
marked by class `kf-star`. Every drawing ends with its caption: drawn from its
sources, the options' text authoritative.

Python 3 standard library only. Writes nothing.

Use, from the page server:
    import preflight_draw
    try:
        svg = preflight_draw.draw(spec, call)
    except preflight_draw.SpecError as refusal:
        ...  # str(refusal) names the call and what was refused
"""

import html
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

FONT = 12        # px
CHAR = 7.2       # an estimate of one character's width at FONT, generous; a
                 # wide or fullwidth character - most CJK, most emoji - counts
                 # double, so the estimate errs wide. MAX_CHARS still counts
                 # characters, not units.
PAD = 10
GAP = 24         # between lanes
BOX = 28         # a step's box, a grid row
ARROW = 22       # between two steps
LINE = 18        # a note or the caption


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


# -- drawing ------------------------------------------------------------------

def _e(text):
    return html.escape(text, quote=True)


def _n(value):
    value = round(value, 1)
    return str(int(value)) if value == int(value) else str(value)


def units(text):
    """The width of a line in CHAR units: a wide or fullwidth character counts two."""
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def _width(texts):
    return max(units(t) for t in texts) * CHAR + 2 * PAD


def _label(x, y, text, cls=None):
    attr = ' class="%s"' % cls if cls else ""
    return '<text x="%s" y="%s"%s>%s</text>' % (_n(x), _n(y), attr, _e(text))


def _box(x, y, w, h, level=None):
    if level is None:
        paint = 'fill="none" stroke="currentColor"'
    else:
        paint = ('fill="currentColor" fill-opacity="%s" stroke="currentColor"'
                 ' stroke-opacity="0.35"' % LEVEL_OPACITY[level])
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="3" %s/>' % (
        _n(x), _n(y), _n(w), _n(h), paint)


def _arrow(x, top, bottom):
    head = bottom - 6
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor"/>'
            '<path d="M%s %s L%s %s L%s %s Z" fill="currentColor"/>'
            % (_n(x), _n(top), _n(x), _n(head),
               _n(x - 4), _n(head), _n(x + 4), _n(head), _n(x), _n(bottom)))


def _lanes(drawing):
    parts, x, height = [], PAD, 0
    for label in drawing["options"]:
        steps = drawing["steps"][label]
        width = max(_width([label] + steps), 120)
        star = label == drawing["starred"]
        parts.append('<g class="kf-lane%s">' % (" kf-star" if star else ""))
        parts.append(_label(x, PAD + FONT, label, "kf-option"))
        y = PAD + FONT + PAD
        for i, step in enumerate(steps):
            if i:
                parts.append(_arrow(x + width / 2, y - ARROW, y))
            parts.append(_box(x, y, width, BOX))
            parts.append(_label(x + PAD, y + BOX / 2 + FONT / 3, step))
            y += BOX + ARROW
        parts.append("</g>")
        height = max(height, y - ARROW)
        x += width + GAP
    return parts, x - GAP + PAD, height


def _grid(drawing):
    labels, axes = drawing["options"], drawing["axes"]
    first = _width(axes)
    widths = [max(_width([label] + [t for t, _ in drawing["cells"][label]]), 80)
              for label in labels]
    parts = []
    y = PAD
    x = PAD + first
    for label, width in zip(labels, widths):
        star = label == drawing["starred"]
        parts.append(_label(x + PAD, y + BOX / 2 + FONT / 3, label,
                            "kf-option kf-star" if star else "kf-option"))
        x += width
    for row, axis in enumerate(axes):
        y = PAD + BOX * (row + 1)
        parts.append(_label(PAD, y + BOX / 2 + FONT / 3, axis, "kf-axis"))
        x = PAD + first
        for label, width in zip(labels, widths):
            text, level = drawing["cells"][label][row]
            parts.append('<g class="kf-cell kf-level-%d">' % level)
            parts.append(_box(x, y, width, BOX, level))
            parts.append(_label(x + PAD, y + BOX / 2 + FONT / 3, text))
            parts.append("</g>")
            x += width
    return parts, PAD + first + sum(widths) + PAD, PAD + BOX * (len(axes) + 1)


def caption(sources):
    """The line every drawing ends with."""
    return "drawn from %s — the options' text is authoritative" % ", ".join(sources)


def draw(spec, call):
    """The SVG of one call's options, as text, or SpecError if the spec is refused."""
    drawing = check(spec, call)
    body, width, height = (_lanes if drawing["shape"] == "lanes" else _grid)(drawing)
    lines = drawing["notes"] + [caption(drawing["sources"])]
    y = height + PAD
    for i, line in enumerate(lines):
        y += LINE
        cls = "kf-caption" if i == len(lines) - 1 else "kf-note"
        body.append(_label(PAD, y, line, cls))
    width = max([width] + [_width([line]) for line in lines])
    height = y + PAD
    text = caption(drawing["sources"])
    return "".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s"'
        ' height="%s" role="img" aria-label="%s" class="kf-drawing kf-%s"'
        ' font-size="%d" fill="currentColor">'
        % (_n(width), _n(height), _n(width), _n(height), _e(text),
           drawing["shape"], FONT),
        "<title>%s</title>" % _e(text),
    ] + body + ["</svg>"])
