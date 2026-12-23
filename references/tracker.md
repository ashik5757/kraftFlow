# The tracker

> **What this file is.** The formal grammar of `10-PROGRESS-TRACKER.md` — the task line, the
> as-built note, phases, build order, the definition-of-done block, the generated blocks and the
> changelog. Load it **before writing to a tracker or parsing one.**
>
> **This file is the contract between the writer and the parser.** Every skill that edits a
> tracker and every script that reads one cites this grammar. Where they disagree, one of them is
> wrong — and that is the class of silent failure the whole methodology exists to prevent, so
> **nothing here may be restated elsewhere.**
>
> It does not define what the box states *mean*, what the registers are, or what a glyph theme is
> — those belong to `references/notation.md`. It defines where they sit in a line.

---

## 1. The task line

The single most reusable artifact in the methodology. Before the work:

```markdown
- [ ] **3.2** billing: refund service + the endpoint that calls it.
  - **Deps:** 3.1 · **Read:** [05](05-PUBLIC-SURFACE.md#billing) (the refund envelope)
```

After the work, the as-built note is appended in italic-parens and the box flips:

```markdown
- [x] **3.2** billing: refund service + the endpoint that calls it. _(`refund_service.py`;
  migration `0007`; partial refunds rejected at the service boundary, not the surface; 14 tests.
  **Idempotency key deferred → DEF-9.**)_
  - **Deps:** 3.1 · **Read:** [05](05-PUBLIC-SURFACE.md#billing) (the refund envelope)
```

### What a task is not

**A task changes what the repository holds** — code, configuration, tests, docs, the plan, a
release. **A check run on one machine is not a task**, however much it feels like work: a stack
started on a laptop, a flow clicked through, a smoke run.

| A check run on one machine | Is | Its record |
|---|---|---|
| **that decides a box** | **a gate of that box** — `runs: user` where a person runs it (`references/validation.md` §2) | the box's as-built note |
| **that decides nothing** | **a local check** | the lab's records, with its date — `_lab/` beside the plan set (`references/doc-set.md` §1) |

**A task that mixes the two stays a task, and its check is its gate.**

> **A local check written as a task is a box no commit can close.** *Check the stack starts on my
> laptop* is closed by a state of one machine: its evidence cannot be committed, its gate is the
> person's word, and **it counts in the burn-up's scope and blocks every task whose `Deps:` names
> it** — the plan reports progress, or a stall, on something that is not the product. The line is
> well-formed and `lint` passes it, so nothing raises.

**Which lines are local checks is intent, and intent is not a lint — deliberately.** Like
`Blast:` (§9), a check that guessed would miss them or flag every task whose title says *check*,
until somebody turned it off. **The rule is caught by the author of a new line**, with this
section in front of them. A tracker that already holds such lines stays valid — `lint` fails none
— and **a closed line keeps its place**: a done box is a claim with its evidence, and it is never
edited (§2). The open ones leave through `/kf:bootstrap --restructure`, on the person's consent
(`references/restructure.md` §4).

### Formal grammar

Two lines: a **task line**, then one indented **annotation line**. The annotation line is
required; a task line without one is a lint failure.

```
task-line        := indent "- [" glyph "] **" id "** " title [ " " note-block ] EOL
annotation-line  := indent "  - " annotation { " · " annotation } EOL

glyph            := one member of the project's declared glyph set
id               := phase "." n              ; phase, n : integers, no leading zeros
title            := text, imperative, naming concrete artifacts
note-block       := "_(" { amendment-mark } [ as-built ] ")_"
amendment-mark   := "**Amended " ref ":** " bounded-text
ref              := register-id | "[" register-id "](" anchor ")"
as-built         := text                     ; only on a `done` or `unverified` box
bounded-text     := text terminated by SENTENCE-END  ; see below
annotation       := "**" key ":** " value
key              := "Deps" | "Read" | "Gates" | "Writes" | "Blast" | "Rollback"
```

**A task an amendment added carries that amendment after its id**, as the title's first words —
`- [ ] **<id>** ([A-n](#a-n)) <title>` — so a reader sees where it came from, and a proposed
grouping of a goal's flows can gather the tasks one amendment added. Where a line carries no
such tag, the amendment record's blend table stands in: its *Added* column names the tasks it
added.

### Where a value ends — SENTENCE-END {#sentence-end}

**A bounded value runs to the first `.` followed by whitespace or the end of the note block.** A
period with a digit or letter after it is *inside* the value, not the end of it.

```
SENTENCE-END  :=  "." ( whitespace | end-of-block )
```

Two values in the grammar are bounded this way, and **both share one rule on purpose**: an
amendment mark's `bounded-text`, and the `<names> — <reason>` of a gate record (§2).

> **This clause was originally missing, and its absence produced two different bugs rather
> than one.** `amendment-mark` said `text` with no terminator and the paragraph below said
> *"whatever remains is the as-built note"* — **two clauses that cannot both hold**, because an
> unbounded text leaves nothing to remain. Faced with a rule the specification did not state, the
> parser guessed: one sentence for the mark, and *strip the inline code spans* for the gate
> record. **The first ended a mark inside a task id** — `+ a dependency on 6.1.` stopped after
> `6`, and the leftover `1.` was prepended to the as-built note, so a `todo` task acquired a note
> and failed `premature-note`. The second deleted the gate names, because gate names are written
> in backticks everywhere else in this methodology.
>
> **A boundary a specification leaves unstated does not produce one bug. It produces one per
> reader**, and they do not resemble each other enough for anyone to connect them.

> **The `_( … )_` slot is a note block, not an as-built note, and conflating the two is a real
> parser bug.** It holds an as-built note, one or more amendment marks, or both — an amended task
> that later ships carries its amendment history *and* its as-built record in the same
> parentheses. A parser that assumes the slot means "done" reports not-started tasks as complete.
> **Classify by content, not by the delimiter:** an amendment mark is identified by its
> `**Amended <id>:**` prefix and **ends at
> [SENTENCE-END](#where-a-value-ends--sentence-end-sentence-end)**; whatever remains is the
> as-built note.
>
> This was found by running the grammar above against a real tracker, where five not-started
> tasks carried amendment marks. **A grammar that has never been run against a real file is a
> proposal**, and the distance between the two is exactly one defect per hour of writing.

> **Any register id appearing in prose may be written bare or as a link** — `A-4` and
> `[A-4](#a-4)` are the same reference, and a tracker that cross-links its registers for readers
> will use the second form throughout. **Every pattern that matches an id must accept both**, or
> it will work perfectly on the examples in this file and find nothing in a real document. That
> is the second defect the same test run exposed.

As a regular expression, with the glyph class **generated from the theme declaration in `00`,
never hardcoded**:

```python
GLYPHS = "".join(re.escape(g) for g in declared_glyphs)      # e.g. " x~?-"

TASK = re.compile(
    r"^(?P<indent>[ \t]*)- \[(?P<glyph>[" + GLYPHS + r"])\] "
    r"\*\*(?P<id>\d+\.\d+)\*\* "
    r"(?P<title>.*?)"
    r"(?:\s*_\((?P<asbuilt>.*)\)_)?$"
)

ANNOTATION_LINE = re.compile(r"^[ \t]+- (?P<body>\*\*\w+:\*\*.*)$")
ANNOTATION      = re.compile(r"\*\*(?P<key>\w+):\*\* (?P<value>[^·]*)")
```

> **The glyph is a character class, never a literal.** A parser with `[ x~?-]` baked in silently
> misreads every tracker on a different theme — it does not fail, it reports fewer tasks, which
> is the worst possible failure for a tool whose whole job is counting. Build the class from the
> same declaration block the writer reads, and **a theme nobody anticipated still parses.**

> **Annotations are parsed as a list, not as fixed fields.** Splitting the line on ` · ` and
> matching `**Key:** value` means a new annotation key needs no grammar change. This is not
> hypothetical tidiness: `Gates:`, `Writes:`, `Blast:` and `Rollback:` were all added after this
> grammar was designed, and **not one of them required the parser to change shape.** An unknown
> key is reported, never dropped.
>
> **The same sentence constrains what a value may contain: never ` · `.** The separator that
> makes the list extensible is the one character a value may not carry — which is why §9 needs
> two keys where one compound key would read more naturally. **An extensible grammar buys its
> flexibility somewhere, and this is where.**

### The annotations

| Key | Required | Holds | Read by |
|---|---|---|---|
| **`Deps`** | **yes** | Task ids that must close first, or an unresolved question id, or `—` for none | the whole derived layer — blocked, layers, critical path, wave |
| **`Read`** | **yes** | The doc sections to read to implement *this* task, each a link with its topic in parentheses | the agent picking the task up |
| **`Gates`** | no | Opt-in validation gates beyond the defaults, as `+name` | the execution and verification skills |
| **`Writes`** | no | The write scope, as paths or doc sections | the conductor, when dispatching in parallel |
| **`Blast`** | live systems only | What is affected if this task is wrong (§9) | whoever dispatches it, before they do |
| **`Rollback`** | wherever `Blast` appears | How to undo it, or `irreversible` (§9) | the same reader, at the worst possible moment |

**`Deps:` may name a question id.** A task gated on an unanswered question is *visibly* blocked
rather than quietly guessed at, and the blocked set names what it is waiting for.

**`Read:` is the payload.** It is what lets a fresh agent implement a task having read four
sections rather than a whole plan set — the property the entire method exists to produce. Keep it
to three or four entries by leaning on the *assumed for every task* block (§5); a `Read:` list of
ten entries means the shared assumptions are not being carried.

**An open task — `todo` or `active` — without a `Read:` list is a `lint` warning; a closed one
is not reported.** A closed line is never edited, so a reading list added to finished work would
claim a reading that work never had, and a warning there would name a fix nobody may make. A
line closed without one keeps none.

**`Writes:` only matters when concurrency is on.** In sequential mode it is optional and ignored,
which keeps it from being a tax on teams that never turn parallelism on. **An undeclared scope is
never parallelised** — the safe default, so switching concurrency on never silently reinterprets
an existing tracker.

---

## 2. The as-built note

Appended to the task line after the work, in `_( … )_`. **It is not optional, and a flipped box
without one is a lint failure** — a box is a claim, and the note is its evidence.

Three things must be in every note:

| Part | Means | Failure if omitted |
|---|---|---|
| **What was created** | Concretely — file names, function names, migration ids, counts. Not "implemented the service". | The work cannot be located later without reading the diff. |
| **The test count** | A number. If the task genuinely could not be tested, **say so with the reason.** | "Tested" is unfalsifiable; `14 tests` is not. |
| **What was deliberately left out** | **In bold, citing its `DEF-#`.** | This is the one people skip and the one that pays. A gap recorded nowhere is a gap nobody is exposed to on paper and everybody is exposed to in fact. |

Behavioural decisions taken during the work belong here too — the ones that were not worth a
`D-#` but would surprise the next reader.

### The gate record is a marked clause, not prose

Where gates were skipped, the note carries them in **exactly this form**, and nowhere else:

```markdown
**Gates skipped:** e2e, perf — the test hardware arrives Thursday.
```

**The gate names are bare** — `e2e, perf`, never `` `e2e`, `perf` `` — even though every other
mention of a gate in this methodology is in backticks. The clause is a *record a parser reads*,
not prose about gates, and **the parser locates it with code spans hidden** so that a document
quoting the form is not mistaken for an instance of it. Backticked names are therefore
hidden from the thing that has to read them. The reason that follows runs to
[SENTENCE-END](#where-a-value-ends--sentence-end-sentence-end).

**The gate record is the as-built note; there is no record file** (`references/notation.md` §4).
That only works if the record is *findable* — so the skipped set is a marked clause a parser can
locate, never a sentence to be interpreted.

> **This was learned by building the check and watching it misfire.** An earlier version looked
> for phrases like `--no-verify` and flagged two tasks whose notes merely *described* the flag.
> **A record a parser has to interpret is a record that reports work as skipped because somebody
> wrote about skipping** — and the box-versus-record lint, which exists to catch a skip counted
> as a pass, becomes the thing producing false alarms until people stop reading it.

### Correction tasks

**A past task is never fixed by editing its line.** The change ships as a new task, and which of
the two forms it takes is a real distinction:

```markdown
- [ ] **3.8** **Fix (corrects 3.4): refund webhook sent an argument the receiver ignores.**
  <what the contract actually requires> → <the concrete failure, and whether it was silent>.
  - **Deps:** 3.4 · **Read:** …
```

| Form | Asserts | Consequence |
|---|---|---|
| **`Fix (corrects N.M)`** | It was **wrong when written**. | Belongs in a post-mortem. May imply bad data was written. Should make someone ask *"for how long?"* |
| **`Revise (supersedes N.M)`** | It was right then; **the world moved**. | An ordinary change. No defect is implied and none should be inferred. |

> **Conflating these is not a small thing.** If every requirement change reads as an engineering
> failure, people stop reading the fix tasks — and the real defects are in there.

**This file owns the form; `references/amend.md` owns the choice.** Which of the two a change
produces is decided during a blend, against the state of the task it corrects — and that is
where the judgement lives, not here.

When the correction's as-built note records a choice among alternatives, open it with
**`Chosen:`** naming the option taken, so the rejected ones stay visible.

---

## 3. Identity is not sequence

This must be stated in the tracker's own header, or readers will assume numeric order is
chronological and implement a superseded task.

| | Identity | Sequence |
|---|---|---|
| Carried by | the task id `<phase>.<n>` | the `## Build order` section |
| Mutable? | **never** — append-only, never reused, never renumbered | **freely** — re-sorted on every amendment |
| Derived? | no | yes, by topological sort of `Deps:`, overridable by hand with a stated reason |

**The `## Build order` section** is four lines and carries execution order as phase groups:

```markdown
## Build order
0 → 1 ∥ 2 → 3 → 4 ∥ 5 ∥ 6 → 8 ∥ 9 → 7
```

`→` is *then*; `∥` is *may run alongside*. Where execution order diverges from numeric order,
**say why in one sentence underneath.** By default build order equals phase order; it diverges
only after amendments, and the divergence is visible in one place rather than being inferred from
forty `Deps:` lines.

> A new task that logically belongs between `3.1` and `3.2` is numbered `3.9` and placed by its
> `Deps:`. **There is no `3.1.5`, and there is no `Phase 3.5`.** Insertion is the mutation that
> breaks every external reference — code comments, commit messages, changelog entries, the other
> docs — and it buys only cosmetic tidiness.

### How build order is derived

Sequence is **computed from `Deps:` and nothing else**. The procedure, which a person can run by
hand on a small tracker and `tracker.py graph` runs on any size:

1. **Assign every task a layer.** A task with `Deps: —` is layer 1; any other task is one layer
   deeper than its deepest dependency. A task's layer is *how many steps of work must precede
   it*, not how important it is.
2. **Group by phase.** A phase's position is its earliest member's layer; a phase spanning many
   layers is one that will not run as a block, and seeing that is the point.
3. **Mark the parallel sets.** Two phases whose task sets share no dependency path may run
   alongside each other — written `∥`.
4. **Emit one line.** `→` is *then*; `∥` is *may run alongside*.

Three views fall out of the same computation and are **never hand-maintained**:

| View | Is | Answers |
|---|---|---|
| **startable** | every open task whose dependencies are all closed | *what can begin right now* |
| **blocked** | every open task with an open dependency, **with its blockers named** | *what is waiting, and on what* |
| **longest chain** | the deepest path through the graph | *what sets the floor on the schedule* |

A fourth view is **standing rather than derived from `Deps:`** — it is read from the box states
and the gate records, and it is reported every time the other three are:

| View | Is | Answers |
|---|---|---|
| **awaiting verification** | every `unverified` task, **with the gates it is waiting on and how long it has been waiting** | *what is finished but unproven* |

> **It is reported unasked for the same reason it exists at all.** An unverified task is the one
> state that looks like progress from a distance and is not — and a skipped gate nobody is shown
> again is a skipped gate that becomes permanent. **The age column is what turns the list into
> pressure**; without it, three weeks and three minutes look identical.

> **Beware the singular.** A graph routinely has several chains of equal maximum depth. *"The
> critical path"* invites a reader to believe one sequence is the constraint when four are —
> so report the count, and remember that shortening one changes nothing until the others move too.

### Overriding the derived order

The computed order may be overridden by hand, and the override is **a statement that is recorded,
never a silent edit**:

```markdown
## Build order
0 → 1 ∥ 2 → 3 → 4 ∥ 5 ∥ 6 → 8 ∥ 9 → 7

> **8 and 9 run before 7, though they are numbered after it.** The worked example in 7.2 must
> demonstrate both, and the release in 7.6 depends on the generator built in 9.8.
```

**A divergence with no stated reason is a lint failure**, because the next reader's only
alternatives are to trust it blindly or to re-derive the whole graph to check it.

### Re-sorting on amendment

Build order is **re-derived on every amendment**, as the last step of the apply procedure, after
cancellations and additions have landed. The amendment's record carries the delta — longest chain
before and after, startable count before and after — so **the schedule cost of a change is
visible at the moment it is accepted** rather than discovered a fortnight later.

> **This is the whole reason identity and sequence are separated.** If ids carried order, every
> amendment would renumber, and renumbering is the mutation that breaks everything pointing in
> from outside. Separating them means **an amendment re-sorts a four-line section and touches
> nothing else.**

---

## 4. Phases

```markdown
## Phase 4 — <milestone>: <theme>
```

A phase carrying a design shift opens with a **blockquote brief**: what inverts, which design doc
specifies it, what it supersedes, and a numbered *"N things bound this whole phase"* naming the
gating rules. A phase may also declare a deliberate deviation from its design doc's ordering,
**with the reason** — an undeclared deviation reads as an error to every later reader.

A large phase — around thirty tasks — carries a **context-mapping table**:

```markdown
| Design § | Task | Decisions / locked artefacts |
```

One row per design-doc section. **This is how a thirty-task phase stays traceable** without
rereading the design doc from the top each session.

---

## 5. Assumed for every task

The tracker states once what every task inherits, so no task line repeats it:

```markdown
> **Assumed for every task, not repeated:** read `00` and `01` once for context; read `03` for
> the target module's responsibilities; follow the definition of done at the bottom of this file.
```

> **This is the cheapest device in the whole tracker.** It is what keeps `Read:` lists to three
> or four entries instead of ten — and a `Read:` list long enough to feel like homework is a
> `Read:` list that gets skipped, which costs the method its one distinguishing property.

---

## 6. The definition-of-done block

Lives at the bottom of the tracker. Two parts:

1. **The per-task bar** — what must be true before any box reaches `done`.
2. **The gate table** — the project's named, runnable checks.

The gate table's columns, scopes and runner rules belong to `references/validation.md`; the
tracker is where the filled-in table *lives*, not where its format is defined. **The chunk loop
itself — how a task is executed, and the four-part handoff — belongs to
`references/execute.md`.** This file defines the block's placement and the rule that **a box may
not reach `done` while a required gate in that table is unrun.**

---

## 7. Generated blocks

Some parts of the tracker are derived and must be **regenerated, never hand-edited**. Each is
wrapped in markers carrying the tool and an absolute timestamp, **so a stale block is visibly
stale rather than quietly wrong**:

```markdown
<!-- kf:generated:critical-path · tracker.py · 2026-11-16 -->
0.1 → 0.3 → 0.4 → 2.1 → 3.1 → 3.5 → 3.6 → 3.7 → 3.8 → 3.9 → 9.6 → 9.7 → 9.8 → 7.6
<!-- /kf:generated:critical-path -->
```

| Block | Holds | Regenerated by |
|---|---|---|
| `critical-path` | the longest chain, the startable set, the blocked set with blockers named | `tracker.py graph` |
| `chart` | the burn-up over time: done, implemented (done plus unverified), and scope — **the tasks not cancelled, as they stood at each point** | `tracker.py chart` |
| `flows` | a goal's flows — each one's waves and chunks, the arrows, what must be resolved first, and how they were computed — **in the goal's flow file under `docs/flows/`, not in the tracker**; every member laid out, done ones marked, so only a change of structure makes it stale | `tracker.py flow` |

**`flows` is the one block kept outside the tracker**, because a goal is not a task and changes on
its own schedule; its rules are `references/orchestration.md` §7. **`docs/` here means wherever
the plan set lives** — the top-level directory holding `10-PROGRESS-TRACKER.md` — and
`docs/flows/` is relative to that directory.

**Scope is the total as it stood, never the total today drawn at every point.** Drawn that way
the line is flat across the whole history, and the failure is silent: a flat line reads as a plan
that never changed. The changelog says *when* the plan grew, and the line steps at two kinds of
entry. At an applied amendment — an entry headed `**A-<n> applied**`, or a bullet opening
`**A-<n> applied:**` inside the entry that applied it — the amendment's blend record says *what*
it did, and the line steps by the ids in `Added` less those in `Cancelled`. At a planned phase —
an entry headed `**Phase <N> planned**` (§8) — it steps by phase N's tasks, less any an applied
amendment adds, which stay dated by that amendment. A task added by neither was in the plan before
the changelog began. Each such entry is a point on the x-axis, a net-zero one included,
and the block lists every step beneath the chart, so a flat step reads as *measured, nothing
moved* rather than as a missing entry. A record that cannot be read, or a planned phase with no
task line, draws no step, and the block says so.

**Where `chart` reads a date.** A point is a changelog entry, dated by its heading, and a `done`
task is counted from the entry that closes it — **unless a commit cites the task** in a `Tasks:`
trailer (`references/operations.md` §2). Then, where git is readable and the directory holding
the plan set is the top level of its own repository, the task is dated by **the last commit
citing it**, by its committer date, and counted from the first entry dated on or after that day:
a commit date is a fact where a heading is a convention. **A commit newer than every entry adds
one point at the end of the axis**, labelled with the newest such commit's date, so work finished
after the last entry is drawn rather than dropped. A task no commit cites keeps its heading's
point exactly, and the scope line steps where it always did.

**A hand-written derived block is a lie with a timestamp on it.** Where one exists before its
generator does, it carries an inline deferral annotation at the point of the claim — never a
quiet assertion of precision the data does not support.

---

## 8. The changelog

Newest at top, one entry per chunk, at the bottom of the tracker.

```markdown
### <YYYY-MM-DD> — **<ids>** done: <the headline, as "what is now true">
- **<id> — <the claim>.** <why it was previously safe> <the failure mode, and whether it was silent>
- **<the design choice> is <X>, not <Y>.** <why the alternative fails>
- **Checks:** <gate> **<N> passed** (<M> new); <gate> clean; <gate> clean.
```

| Rule | Why it is enforced |
|---|---|
| **The date is absolute** (`YYYY-MM-DD`), **on every entry's heading** | The burn-up chart reconstructs its series from these headings. A relative date cannot be parsed, and an unparseable heading silently drops a step from the chart. A missing or empty date is no better: every entry is found by its heading, whatever it records, so `lint` reads each heading's date within its own line. |
| **The ids resolve** to real tasks | Same reason, and it catches a typo that would otherwise orphan the entry. |
| **Every entry ends in a `Checks:` line with real numbers** | "All green" is unfalsifiable. `1281 passed (17 new)` is a claim that can be wrong. |
| **Bullets are claims with reasons**, not a diff summary | The diff is already in the repository. The changelog's job is the *why*, and the ripple nobody would have predicted. |

Title suffixes carry status: `— done` · `— **phase 4 complete**` · `— _docs only, no code_` ·
`— handed to <team>`. **Docs-only and planning-only work is a legitimate, labelled outcome**, not
something to apologise for or disguise as implementation.

A phase `plan` appends gets an entry of its own, one phase per entry, headed:

```markdown
### <YYYY-MM-DD> — **Phase <N> planned**: <the headline>
```

`plan` writes no amendment, so no blend record says when the phase arrived. This heading is the
only place that date is written down, and `chart` reads it: at this entry the scope steps by phase
N's tasks (§7). **A phase planned without it is drawn as present from before the changelog
began** — the scope line runs high by the size of the phase at every earlier point, nothing
raises, and the chart reads as a plan that always held work it gained late.

A refresh — `/kf:bootstrap --refresh`, the plan catching up with work done outside it — gets an
entry of its own too, headed with the last commit it read, as the short sha that
`tracker.py unplanned` printed:

```markdown
### <YYYY-MM-DD> — **Refreshed** through `<sha>`: <the headline>
```

**This heading is the only record of where a refresh stopped**, and `tracker.py unplanned` reads
it: the next refresh starts after the commit the newest one names, so the start point is derived
from the changelog and stored nowhere else. The sha sits in backticks right after *through*, and
nothing else in the heading names a commit. A refresh whose reconcile tasks form a new phase
writes that phase's *Phase N planned* entry beside this one; a refresh that found nothing writes
neither.

A restructure — `/kf:bootstrap --restructure`, the plan set brought into a newer layout, or
documents written outside the plan brought into it — gets an entry of its own, headed one of two
ways:

```markdown
### <YYYY-MM-DD> — **Restructured** to layout `<x>`: <the headline>
### <YYYY-MM-DD> — **Restructured** `<target>`: <the headline>
```

**Either one's body names the snapshot directory the run took**, as a path and never a link.

- **To a layout**, it carries a bullet opening `- **A-<n> applied:**` where the run moved a task out
  of the tracker, which is what steps the scope line (§7). The heading is not what says the run
  finished: the layout line in `00` is written after it, and is (`references/restructure.md` §4).
- **Of a target, the entry is the finish.** It is the run's last write, and the next run reads it:
  a target's snapshot that no entry names is one whose run never ended (`references/restructure.md`
  §5). Where the target held open work, the new phase's *Phase N planned* entry stands beside it,
  and **the scope line steps there, once** — this heading steps nothing.

---

## 9. Live-system tasks

**Only on a project with a running system** — a plan adopted against a deployed product, or any
project past its first release. On a greenfield tracker these annotations are absent entirely,
and their absence is not a failure: there is nothing to roll back yet.

> **In greenfield the cost of a wrong task is rework. Here it is an outage, and the task line
> should say which.** A rollback written when the task is picked up is a different document from
> one written at 2am with the thing already on fire, and only the first one ever gets read
> calmly.

### Two keys, and two because the grammar says so

| Key | Required | Holds |
|---|---|---|
| **`Blast`** | on any task touching running behaviour | what is affected if this task is wrong — the surface, its consumers, the data |
| **`Rollback`** | wherever `Blast` appears | how to undo it, concretely — or **`irreversible`**, stated as such |

```markdown
- [ ] **3.4** billing: move the refund consumer onto the new field name.
  - **Deps:** 3.3 · **Read:** [05](05-PUBLIC-SURFACE.md#billing) (the refund envelope) · **Blast:** every client reading the old field · **Rollback:** revert the consumer — both names stay live until 3.5
```

**They are two keys rather than one `Blast: <radius>, rollback <how>` because an annotation value
may not contain ` · `** — that separator is what splits the annotation list, so a compound value
is not merely untidy, it is unparseable. The grammar settled this, which is the whole point of
having written the grammar down first.

**`irreversible` is a legitimate value, and the most valuable one in the set.** A task that
cannot be undone should be visibly so *before* it is dispatched, not discovered afterwards by the
person who dispatched it.

### Expand → migrate → contract

*Terminology before behaviour* (`references/method.md`) does a rename in one ordered pass. **On a
live contract that is impossible: you cannot rename a field a running client is still reading.**
The rename becomes three tasks:

| | The task | Live during it |
|---|---|---|
| **Expand** | add the new name alongside the old; both written, both readable | both names |
| **Migrate** | move every consumer — inside this repository and outside it — onto the new name | both names |
| **Contract** | remove the old name | the new name only |

**Three tasks, never one task with three bullet points.** A box cannot be half-flipped, so a
rename recorded as a single task either sits `active` for a fortnight or claims a state the
system is not in. Ordinary ids, ordered by `Deps:` like any other chain.

> **Contract is the task that gets stranded.** Expand ships because it unblocks work, migrate
> ships because it is the point — and contract delivers nothing visible, so it slips. Two live
> names forever is precisely the state *terminology before behaviour* exists to prevent, so
> **where contract cannot be scheduled it is a deferral with an expiry, not an intention.**

### Why the obligation is not a lint, though half of it is

*"Does this task touch running behaviour?"* is a reading of intent, and intent is not
pattern-matchable. A check that guessed would either miss the dangerous tasks or demand a
rollback note on documentation work until somebody turned it off — **and a check people turn off
is worse than no check, because the tracker still looks supervised.**

**The half that *is* mechanical is linted: a `Blast:` with no `Rollback:` fails** (§10). Once a
task has declared that it can break something, *"and here is the way back"* is no longer a
judgement call — and that is the whole trick with rules of this shape. **Lint the part that
became decidable the moment the author made a claim**, and leave the claim itself to review.

The durable version is a **phase rule**: a phase of live work declares *"every task in this phase
carries `Blast:` and `Rollback:`"* in its opening brief, scoped to the phase that needs it and
retired with it. The mechanism is in `references/guardrails.md`.

---

## 10. What `lint` enforces

Every mechanical rule above is checkable, and these are the failures:

| Failure | Catches |
|---|---|
| A `Deps:` id that does not exist | a typo that silently un-blocks a task |
| A dependency cycle | a phase that can never start |
| A duplicate task id | two pieces of work sharing one history |
| A `done` task whose dependency is still open | out-of-order work — allowed only with an explicit `⚠ out-of-order:` justification on the line |
| A flipped box whose note block carries no as-built note | a claim with no evidence |
| A `todo` box whose note block carries anything but amendment marks | an as-built note on work that has not happened |
| A `Read:` link whose anchor does not exist — inside the plan set an explicit `{#id}` or a heading; in a file outside it, which ships, only the slug GitHub renders for a heading, where a reader's click lands | a task that cannot be picked up as written |
| A glyph outside the declared set, or one glyph meaning two states | a tracker the parser silently misreads |
| **Two themes present in one tracker** | a half-converted file — the most dangerous state, because most of it parses |
| A changelog heading whose date is missing, empty or not an absolute `YYYY-MM-DD` — any entry's, read within its own line — or a closing heading naming an id that does not resolve | a chart that silently omits a step, and an entry nothing can date |
| An `A-<n> applied` naming no amendment record, or a record without a blend table with at least one row | a scope step the chart cannot draw — the application is there and nothing says what it moved |
| An amendment applied in two entries | a scope step drawn at the first and expected at the second |
| A `done` box whose gate record shows a required gate unrun | a vacuous pass |
| A `Blast:` with no `Rollback:` | a task that has declared it can break something and not how to undo it |

> **Every one of these is a failure that is invisible to a human reader and obvious to a parser.**
> That asymmetry is the entire argument for having a formal grammar rather than a convention —
> and it is why this file, not any skill's prose, is the thing both the writers and the parser
> cite.
