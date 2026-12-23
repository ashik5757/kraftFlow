# Notation

> **What this file is.** Every mark the methodology uses — the five registers, task ids, anchors,
> box states and the glyph themes, question statuses and scope tags — with the rules that keep
> each one honest. Load it when you need to know *what a mark means or which id to allocate*.
>
> **It defines the marks, not the lines they sit in.** The task-line grammar belongs to
> `references/tracker.md`; the thesis and the invariants to `references/method.md`. This file
> says a box holds one of five states; `tracker.md` says where the box sits in the line.

---

## 1. The five registers

| Register | Lives in | Answers | Id |
|---|---|---|---|
| **`D-#`** Decisions | `08 §3` | Why is it this way? | permanent |
| **`Q-#`** / **`QS-#`** Open questions | `09` | What is undecided, and what do we do meanwhile? | permanent |
| **`DEF-#`** Deferrals | `13` | What did we knowingly skip, and what does it cost? | permanent |
| **`A-#`** Amendments | `12` | How did the plan change, and how did it merge? | permanent |
| **`R-#`** Agent rules | `CLAUDE.md` | What may the agent do without asking? | permanent |
| *(task ids)* `<phase>.<n>` | `10` | What work exists? | permanent, append-only, never reused |

`08`, `09` and `12` may instead be folded into sections of `10` — where they live is a choice of
its own, ⭐ separate files (`references/doc-set.md` §3), and `13` is never folded. **The register
does not change — only where it is written.** An id keeps its number when its register moves.

### Five is the ceiling

> Register proliferation is the standard failure mode of documentation systems. A sixth register
> means a sixth place to look, a sixth thing to keep current, and a set that is no longer
> navigable. **The ceiling is not a preference; it is the thing that keeps the set usable.**

Two candidates have been refused, and both refusals are on the record because *an unrecorded
refusal gets re-proposed every quarter*:

- **A risk register.** Risk is already expressed three ways: as an open question (unknown), a
  deferral (known and accepted), or a threat row in `07` (adversarial). **Anything that fits none
  of those three is not a risk, it is a feeling.**
- **A rejected-alternatives register.** A rejected alternative is not a thing in its own right —
  it is part of the decision it lost to, and it lives as a subsection of that `D-#`. **If you
  cannot find it by reading the decision it argues against, it is filed wrong.**

Before proposing a seventh mark of any kind, check whether it is a *register* (a per-project id
space people add to) or *fixed content* (identical in every project). Fixed content is numbered
the way sections are numbered and is not a register — the twelve hard invariants are the standing
example.

### Allocating an id

**Never guess an id, and never reuse one.** Take the next free number in that register, including
over ids that were cancelled, retired or struck through — **a burned number stays burned.** When
the plugin's `scripts/tracker.py` is available, `tracker.py id <phase>` answers for task ids.

Under parallel execution only the conductor allocates ids. Two workers each minting "`DEF-7`"
corrupts a register in a way nothing downstream can detect.

### Retiring, not deleting

An entry is never deleted. It is struck through in place with its date and reason —
`**Retired 2026-11-15 (A-4):** <why>` — exactly as an answered question keeps its original text.
*"Why did we stop doing X?"* is as valuable as *"why do we do X?"*, and **a deleted rule gets
reinvented within the quarter.**

A decision may be **partially retired**, and that is recorded explicitly: which clause dies, and
which survives unchanged. A half-retired decision recorded as fully retired destroys the half
still carrying weight.

---

## 2. Task ids

Form: `<phase>.<n>` — `0.1`, `3.4`, `10.27`.

| Rule | Consequence of breaking it |
|---|---|
| **Never renumber.** | Every external reference breaks at once — commit messages, code comments, changelog entries, other docs. |
| **Never reuse**, including a cancelled task's number. | Two different pieces of work share a history, and neither can be reconstructed. |
| **Never insert.** A task belonging between `3.1` and `3.2` is numbered `3.9`. | There is no `3.1.5` and no `Phase 3.5`. Ordering is expressed by `Deps:` and the `## Build order` section, which cost four lines and do not lie about history. |

Task ids are quoted everywhere — in doc prose (*"changed in task 10.9"*), in commit messages, in
migration names, in the changelog. That is what makes them worth their permanence.

### What ships cites none of its own ids

**A file written to be read inside other projects cites no task id, register entry or requirement
id of the project that wrote it** — and that is every reference, template and skill this
methodology ships. In an adopter's repository such an id means nothing, or resolves to the
adopter's own entry of that number and points confidently at the wrong work. Where the file needs
to point, it names the thing itself: the file, the section, the mechanism.

**An illustrative id is not a citation.** A task id in a worked example, or an `R-#` inside a
✗/✓ pair, is visibly about the reader's own tracker and stays. No pattern tells the two apart, so
the rule is held by review, not by `doctor`.

---

## 3. Anchors

Every referenceable thing carries an explicit anchor: `{#d-22}`, `{#def-7}`, `{#q4}`,
`{#hot-path}`, `{#vocabulary-lock}`.

**Anchors are what let a task line say "read exactly this" instead of "read the data models
doc".** They are the mechanism behind the whole method's headline property — without them a
`Read:` list points at a file and the reader is back to reading everything.

| Rule | Why |
|---|---|
| Anchor every register entry and every section a `Read:` list may target. | An unanchored section cannot be cited precisely, so it will be cited vaguely. |
| Write anchors explicitly rather than relying on generated heading slugs. | A heading reworded for clarity silently breaks every inbound link; an explicit anchor survives the edit. |
| Lowercase, hyphenated, matching the register id where there is one. | `D-22` anchors as `{#d-22}`, predictably, so a link can be written without looking it up. |
| A link whose anchor does not exist is a lint failure. | A broken `Read:` target is a task that cannot be picked up as written. |

---

## 4. Box states

**Five states, and the names never change.** They are the vocabulary every tool reasons about —
`lint`, `next`, `chart`, `wave` and the conductor all consume state names, never glyphs.

| State | `ascii` *(default)* | `emoji` | Means |
|---|:---:|:---:|---|
| `todo` | `[ ]` | `[⬜]` | not started |
| `active` | `[~]` | `[🔄]` | in progress |
| `unverified` | `[?]` | `[🧪]` | implemented; one or more gates outstanding |
| `done` | `[x]` | `[✅]` | verified complete |
| `cancelled` | `[-]` | `[🚫]` | withdrawn; **the number stays burned** |

### There is deliberately no blocked state

Blocked is **computed** — a task is blocked when a dependency is open, or when its `Deps:` names
an unresolved `Q-#`/`QS-#`. Deriving it means it can never be stale; **a hand-maintained blocked
flag always is.**

### `unverified` is a projection, not a second truth

It is the one considered exception to deriving, and it earns the exception because *"implemented
but unverified"* is not derivable from dependencies — it is a fact about what happened. It is
also genuinely different from `active`: **`active` needs more code; `unverified` needs only a
gate run.** Separating them gives `verify` a precise work queue and answers *"what is waiting
only on a test run?"* at a glance.

#### The gate record is the as-built note

**There is no gate-record file, and there will not be one.** The record is the as-built note on
the task line, plus the `Checks:` line of the changelog entry that closed it — both of which are
mandatory already, and both of which a reader is already looking at. A sidecar would be a second
source of truth about the same fact, which is the failure this whole method exists to prevent.

So the box is a *rendering* of the note, and `lint` compares the two in both directions:

| Disagreement | What it means |
|---|---|
| A `done` box whose note names a **required** gate as skipped | A skip counted as a pass — the exact confusion the `unverified` state exists to prevent |
| An `unverified` box whose note names **no** skipped gate | Either the note is incomplete or the box is wrong; both are defects, and neither is guessable later |

**The record stays the truth and the box stays its rendering** — the same relationship the
generated critical-path block has to `Deps:`.

### The state is locked; the glyph is not

A project declares its glyphs in **one block in `00-README`, which is simultaneously the human
legend and the parser's configuration.** There is no second place a glyph is defined, and that is
the only thing that makes a configurable glyph safe at all: *the parser must be driven by the
same declaration as the writer.*

```yaml
glyphs:
  theme: ascii          # ascii (default) | emoji — box states only
  states:
    todo:       "[ ]"
    active:     "[~]"
    unverified: "[?]"
    done:       "[x]"
    cancelled:  "[-]"
  questions:            # declared, not themed
    default:    "⭐"
    confirm:    "⏳"
    deferred:   "⏸"
    external:   "🔶"
    resolved:   "✅"
    gate:       "⚠"
    dormant:    "💤"
  scopes: [MVP, Full]   # the project's own tag names
layout: 1.2             # the shape the plan set is written in — never a mark
```

**One block, three sets, one rule: every mark a reader or a parser must recognise is declared
here and nowhere else.** A project declares only the marks it uses — an entry that is not in the
block is not a mark of this project, it is prose. `layout:` sits in the same block and beside the
marks, not among them: it says which shape the whole plan set is written in
(`references/doc-set.md` §2), `doctor` reads it, and no theme touches it.

Three rules keep theming from becoming a hazard:

1. **Both themes share one line shape** — one regex with a variable character class. An emoji
   theme that dropped the brackets would read better and **would fork the grammar**; the grammar
   wins.
2. **Any individual glyph may be overridden**, and a project may mix. The only constraint is that
   **glyphs are unique across states**, which `lint` enforces — a glyph meaning two things is a
   file the parser silently misreads.
3. **Switching themes is a mechanical rewrite, never a hand edit.** `tracker.py theme --set`
   rewrites every task line in one pass; `lint` fails on an unknown glyph and on a tracker
   carrying two themes at once.

### The conversion — what `theme --set` touches, and what it refuses to guess

**It rewrites two files or it rewrites neither:** the declaration block in `00` *and* every task
line in the tracker. A converted tracker sitting under a declaration that still names the old
theme is **exactly the half-converted state the lint exists to catch, manufactured by the tool
that was asked to prevent it.** The legend table beside the block is rewritten in the same pass
for the same reason — the block is the source and the table is its rendering, so a conversion
that left the table alone would create the drift described above while reporting success.

**Four rules the conversion follows:**

| Rule | Why |
|---|---|
| **The preview is the default; applying is opted into** | This is the only thing in the toolchain that writes the plan. *Defaults are safe, not convenient* |
| **A declared value equal to the current theme's is not an override** | A block that spells out all five of its own theme's glyphs is the commonest shape there is. Reading those as overrides makes the command a **no-op on most real files** |
| **A declared value that differs is kept, and reported by name** | It is somebody's deliberate choice. Silently discarding it would be the only way this command could lose information |
| **A glyph in no known set is left alone and reported** | **A converter that guesses is a converter that corrupts.** `lint` already names the finding; the converter does not need to invent a second opinion |

**The converter knows both shipped themes, not only the declared one** — because the file that
most needs converting is the half-converted one, and a converter that only recognised the
declared set would refuse the single case it exists for.

### How the declaration resolves

Read the same way by a person and by a parser:

1. **No block at all → `ascii`, and the tracker still parses.** That is what makes the whole
   feature additive rather than something every existing file has to be migrated through.
2. **`theme:` picks the base set** for all five states.
3. **Any key present under `states:` overrides that one state**; the rest of the theme stands. A
   partial declaration is legitimate, and it is the expected shape of a mixed tracker — `[ ]` for
   todo because GitHub renders it as a real checkbox, `[✅]` for done because it is findable.
4. **The five resolved values are the glyph set**, and the task-line character class is built
   from them. Never from a literal.

**The block is the source; the legend table beside it is its rendering.** Where they disagree the
block wins and the table is a defect, fixed in the same change. **A legend that has drifted from
the declaration is worse than no legend at all**, because the reader believes the table, the tool
believes the block, and the two of them then act on the same file with different ideas of what is
done.

### Why `theme:` governs the states and nothing else

**A box state's glyph is inside the grammar — a parser matches it positionally.** It has to
survive `grep`, `diff`, a terminal with no emoji font and GitHub's checkbox rendering, which is a
real trade with two defensible answers, which is why it is a switch.

**A question status and a scope tag are read, never matched.** Nothing parses them by position,
so there is no second rendering to choose between — and binding all three to one keyword would
mean a project that picks `ascii` for its checkboxes, to get clickable boxes on GitHub, also
surrenders ⭐ on every open question. **Two unrelated trades, one switch.**

What they *do* share is the declaration mechanism itself, and it applies to all three
equally: **one declaration, per-key override, marks unique within their set.**

> **Why `ascii` is the default rather than merely first.** `- [ ]` and `- [x]` render as real,
> clickable checkboxes on GitHub and survive `grep`, `diff` and a terminal with no emoji font.
> `emoji` buys genuine scanning speed — `[~]`, `[?]` and `[x]` are three similar-looking
> characters in a 1500-line file where `🔄`, `🧪` and `✅` are not — and a file people open every
> morning is allowed to be pleasant. That is a real trade, which is why it is a choice rather
> than a decision made for everyone.

---

## 5. Question statuses

Declared under `questions:` in the same block as the box glyphs (§4), and rendered as a legend
wherever questions live — `09`, or its section of `10` when the registers are folded:

| Key | Mark | Means |
|---|:---:|---|
| `default` | ⭐ | the recommended default — **every open question carries one** |
| `confirm` | ⏳ | open, awaiting confirmation |
| `deferred` | ⏸ | deferred deliberately, with the milestone it returns at |
| `external` | 🔶 | blocked on something physical or procured |
| `resolved` | ✅ | resolved — the original text is struck through, the answer and date appended |
| `gate` | ⚠ | a gate: something must not proceed past this |
| `dormant` | 💤 | no longer blocks anything |

**The key is the vocabulary; the mark is the preference** — the same split the box states run on.
Any one is overridable, the marks must be unique within the set, and **a project declares only
the statuses it uses.** There is no theme switch here: these marks are read rather than matched,
so there is no second rendering to pick between (§4).

**`Q-#` is ours; `QS-#` is owed by someone outside the project.** `QS-#` entries are tabulated
with `# | Question | Blocks | ⭐ Recommendation to put to them`, and **the blocked task names the
question in its `Deps:`** — so a task waiting on a third party is *visibly* blocked rather than
quietly guessed at.

> **The ⭐ default is the load-bearing convention in this register.** It is what lets a plan be
> full of open questions and still be startable the same day. A question without a default is not
> an open question, it is a stop-work order.

---

## 6. Scope tags

A project with a signed scope boundary declares **two tags and one spec** — never a second
document and never a branch. **The tag names are the project's own and are declared under
`scopes:` in the same block as every other mark** (§4), which is what makes a tag distinguishable
from a word that merely looks like one:

| Tag | Means |
|---|---|
| *(MVP tag)* | Required for a signed milestone, at MVP depth. Cites the milestone. |
| *(Full tag)* | The complete product; real work beyond the MVP. |
| *(both)* | The MVP needs a thin slice; full depth is Product work. |

These are words a project picks, not glyphs — so like the question statuses they are declared and
not themed. **A tag used but never declared is not a scope tag; it is prose that resembles one**,
and nothing downstream can tell the difference until somebody filters on it and silently gets
fewer rows than they asked for.

Tags go on module headings, surface groups and task lines. **The rule is "one spec, no fork":**
the boundary is a tag, never a branch or a second plan. A project with no signed boundary
declares one tag and says so plainly in `01 §2` — an undeclared boundary is the one that gets
argued about in week nine.

Where every task in a phase set carries the same tag, **state it once** at the top rather than on
every line. Repetition that carries no information trains readers to skip the annotation that
does.

---

## 7. Inline annotations

Marks that appear in prose rather than in a register:

| Mark | Means | Rule |
|---|---|---|
| `⭐` | the recommended default, inline | Never appears without a reason following it. |
| `> ⚠ **Deferred (DEF-7):**` | **this section describes the target, not the build** | Required at the point of the lie for every `doc-drift` deferral. A register nobody opens does not protect the reader of the section that is wrong. |
| `⚠ **Latent:**` | a defect found while writing the doc, not yet fixed | Carries the task scheduled to fix it, or it is not an annotation, it is a shrug. |
| `_( … )_` | the as-built note appended to a task line after the work | Never optional. Its three mandatory parts belong to `references/tracker.md`. |
| `**Amended A-4:**` | this line was changed by an amendment | Appended in place; the original intent is never overwritten. |
| `~~struck through~~` | retired or resolved, kept visible | Deletion is never the mechanism. |
