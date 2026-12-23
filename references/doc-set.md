# The numbered set

> **What this file is.** What each numbered plan file is for, when it exists, and what sections it
> carries. Load it when you are **creating or extending one of the numbered files** and need to
> know what belongs in it — and, as often, what does not.
>
> It does not carry the thesis or the source-of-truth ladder (`references/method.md`), the
> registers, anchors or box states (`references/notation.md`), or anything about task-line syntax
> (`references/tracker.md`). **Which file a thing belongs in is this file's question; how to write
> the line is not.**

---

## 1. The set, and the rules that govern it

| # | File | The one question it answers |
|---|---|---|
| 00 | `README` | How do I read this plan, and what is authoritative? |
| 01 | `OVERVIEW` | What are we building, at what scope, in whose words? |
| 02 | `ARCHITECTURE` | What are the parts and which way do dependencies flow? |
| 03 | `MODULES` | Which requirement lives in which module, and who owns each table? |
| 04 | `DATA-MODELS` | What is stored, field by field, and **why that shape**? |
| 05 | `PUBLIC-SURFACE` | What can the outside world call, and what does it get back? |
| 06 | `ASYNC-AND-INTEGRATIONS` | What happens off the request path, and what invariants hold? |
| 07 | `SECURITY-RBAC` | Who may do what, and what is audited? |
| 08 | `TRACEABILITY` | Why does this exist? |
| 09 | `OPEN-QUESTIONS` | What is undecided, and what do we do meanwhile? |
| 10 | `PROGRESS-TRACKER` | What is the build order, what is done, what is next? |
| 11 | `EXTERNAL-CONTRACTS` | What is the contract with the thing we do not control? |
| 12 | `AMENDMENTS` | How has the plan changed since it was written? |
| 13 | `DEFERRALS` | What did we knowingly not do, and what does that cost? |
| 14 | `ROLES` | Who reads this plan, and what does each need? |
| 15 | `DEPLOYMENT` | Where does this run, and how does it get there? |

**The table in `00` is the contract for what belongs where.** When a new section has no obvious
home, the answer is never "wherever it fits" — it is to find the file whose question it answers,
or to discover that it answers a question the set does not yet ask.

**The set lives in one top-level directory, and is found by search:** the directory holding
`10-PROGRESS-TRACKER.md`, every top-level directory checked and `docs/`, the default, named first.
None found is a repository not planned with kraftFlow; **two found stop every skill and script,
naming both** — the plugin's scripts take `--docs` to name one outright. **`docs/` here means
wherever the plan set lives**, and a path under it — `docs/plans/`, `docs/flows/` or
`docs/_prior/` — is relative to that directory.

### Three rules that apply to every file

- **Numbers are identity.** A number never renumbers, and a new concern takes the next free
  number, never an insertion. Breaking this breaks every citation at once — task lines, commit
  messages, prose cross-references.
- **Stub-with-reason beats absence.** A file whose trigger has not fired is not created, but its
  row in `00`'s table is, naming the trigger it waits for or the reason it does not apply:
  *"— not applicable: this project has no background work."* A row inside a file with nothing to
  say is kept the same way. **A reader must never have to wonder whether a concern was considered
  and dismissed or simply forgotten** — those look identical on the page and cost very
  differently.
- **A number with no file stays free, and is never reused.** `11` on a project with no external
  boundary, `04` on one that stores nothing: no file is created, and a new concern still takes a
  number past the end of the set, never the gap. A project that later integrates with something
  it does not control gets its `11` back, exactly where readers expect it.

### Beside the set — `docs/plans/`, `docs/flows/`, `docs/_reference/`, `docs/_prior/` and `docs/_lab/`

Up to five directories sit beside the numbered files, never among them, because **the numbered
set is bounded and what they hold is not**:

| Directory | Holds | Why it sits outside the set |
|---|---|---|
| `docs/plans/` | design docs, one per topic, named `PLAN-<TOPIC>.md` | a project writes one whenever a change needs designing, and the sixteen numbers would be buried under them |
| `docs/flows/` | one file per goal, named `FLOW-<GOAL>.md` | goals are unbounded too, and each changes on its own schedule, so its file changes alone |
| `docs/_reference/` | a project already built: its own documents still in force — a spec, a design the code still follows — copied in by bootstrap, never moved | they are the project's, not the plan's, and the copy is the version the plan follows |
| `docs/_prior/` | the same project's superseded documents — older plans, notes, another tool's tracker — copied in the same way | they are history, read for content and never cited |
| `docs/_lab/` | the lab's records — what each running copy of the project on this machine is, how it was built, and the local checks run on it, as dated entries (`references/lab.md`) | they describe one machine, not the plan: **local to one clone** through `.git/info/exclude`, **never cited by the plan**, and **holding no register id** |

**The directory is the authority boundary.** `00`–`15` stay authoritative for the life of the
project; a `PLAN-` doc expires once its phase ships and becomes history, and a flow file is a view
of one goal through the tracker — its grouping chosen, and its order regenerated rather than
maintained. **The prefix stays despite
the redundancy**, because task lines and commit messages cite docs by name:
`plans/PLAN-REFUNDS.md` is unambiguous in a commit message where `plans/refunds.md` is not.

**`_reference/` and `_prior/` exist only where something was copied into them**, and each
keeps an `INDEX.md`, one row per copy: the original's path from the repository root and the date
it was copied. Each copy keeps that path beneath its directory, so two files of one name never
collide — except a root-level `INDEX.md`, copied as `INDEX.original.md` so the index keeps its
name, with its row saying so. **`_reference/` sits on the ladder by what it holds** — a spec at rank 2, anything else
at rank 3 — and a `Read:` may point into it; **`_prior/` is superseded**, and a `Read:` into it is
a defect `doctor` reports (`references/method.md` §2, `references/bootstrap.md` §6). **`doctor`
reads each `INDEX.md` and none of the copies:** a copy keeps its original's links and ids,
written for another place and another register, so a link into one is checked for its file and
its anchor, and the copy itself never.

**`_prior/` also holds a restructure's snapshots** — `_prior/layout-<from>/` for a layout upgrade,
`_prior/restructure-<YYYY-MM-DD>/` for a target: the plan files the run was about to change, and
the list that puts them back (`references/restructure.md` §5) — so it can appear in a set bootstrap
copied nothing into. Each file has its `INDEX.md` row, which says *snapshot*. The copy of the
tracker in one is never taken for a second plan set: the search reads top-level directories alone.

**`_lab/` exists only where a lab was built, and it is the one directory here that is not the
plan's.** Its anchored line goes in `.git/info/exclude`, never `.gitignore`, which would name it to
every reader; and **no plan file links into it or names it in a `Read:`** — a link that resolves
only on the machine that wrote it passes every check there and breaks on every other clone, so
`doctor` reports either as an error, and reads nothing under `_lab/` as a plan file. The
lab reads the plan; the plan reads nothing of the lab. Its decisions and questions are dated
entries, never `D-#` or `Q-#`: a register id is a plan id, and an id space of its own would be a
sixth register.

**None of the five outranks the tracker. Where a flow file disagrees with it, the file is stale**
— it is regenerated, and the tracker is never edited to match.

---

## 2. Per-file anatomy

What follows is the part that is *not* obvious from each file's title. A file written to its
title alone is a file that answers its question shallowly.

### `00-README` — the index

1. One sentence stating that **this directory is the authoritative build plan**, and what it was
   written against.
2. A blockquote recording any **baseline change** — *"v3 supersedes v2; sections 4 and 7 were
   written against v2."* A reader must never discover halfway down a file that they are reading
   against a dead baseline.
3. A line naming what in the repository is explicitly **not** authoritative.
4. The **glyph legends** — one declaration block, read by both the human and the parser. **The
   same block declares the plan set's layout**, `layout: 1.2`, a top-level key beside `glyphs:`:
   the shape the whole set is written in, numbered by the kraftFlow release that defined it — so
   a release that changes no layout leaves the line alone. A set with no such line reads as
   `1.0`, and stays valid; `references/restructure.md` §3 holds each layout and how a set moves up.
5. **"How to read this plan"** — the table above, with a fourth column saying whether each file
   is here and, where it is not, why (§3). Every number is listed, created or not.
6. **Guiding principles — 8 to 12 one-sentence hard rules**, phrased as rules, not descriptions.
   *"Services own all writes"* is a rule. *"Writes are generally handled in the service layer"* is
   a description, and nobody has ever been stopped by one.
7. A status line: where build order lives, where provisional decisions live.
8. **The authority register — on an adopted system only.** See below.

#### The authority register — `00`'s only conditional section

A project adopted against a system **already deployed and running** cannot declare on day one
that the docs are the authority; the running product is ground truth and the plan is catching up.
So `00` carries a register that **overrides its own ladder until every row has crossed**, one row
per area:

| Column | Holds | Why it is a column and not prose |
|---|---|---|
| **Area** | the unit authority is granted over — a module, a surface, a job | Authority is per area. A single global flag is the thing this register exists to replace. |
| **State** | `observed` · `mapped` · `planned` | Three states, because *written up* and *verified* are different claims and only the second moves authority. |
| **Crossed** | the date it reached its current state | A row that has not moved in five months is a finding, and only a date makes that visible. |
| **Verified by** | the task id that checked it, and **what it checked** | **An area becomes `planned` only when something checked it**, never because enough words were written about it. A date with nothing beside it is the exact failure this column exists to catch. |

**Every other project deletes this section rather than stubbing it.** *Stub-with-reason* protects
a reader from wondering whether a concern was forgotten — and here the ladder four lines above
has already answered the question outright. A register reading *"not applicable"* on every
greenfield plan is noise that trains readers to skip the one table that would have mattered on a
live system.

### `01-OVERVIEW` — what, scope, vocabulary, stack, targets

In order: what we are building, with a diagram of the end-to-end chain · milestones as
`milestone | scope | acceptance` · scope adjustments as `Area | Was | Now` · terminology · **the
vocabulary lock** · the stack as `Layer | Technology` · non-functional requirements as
`ID | Requirement | Where enforced` · design targets with real numbers.

**The vocabulary lock is the highest-value device in the set.** Five to nine nouns, three columns:

| Term | Locked meaning | What it is **not** |
|---|---|---|

> **The third column is the one that earns its keep.** It names the *retired* meaning and the
> task id that retires it. Without it a lock is a glossary, and a glossary never stopped a word
> from drifting — because the drift is always back toward the older, more comfortable sense that
> nobody wrote down as wrong. **Words moving meaning under a team is the cheapest large bug there
> is.**

Below the table, a paragraph resolving any remaining collisions between similarly named things.
The `Where enforced` column in the requirements table is the same instinct applied to obligations:
a requirement with no named enforcement point is a wish.

### `02-ARCHITECTURE` — tiers, parts, direction, hot paths

The tier diagram with **latency budgets drawn on the arrows**, plus a one-line golden rule ·
the module inventory grouped by layer · **dependency direction** as a stack diagram *and* a prose
sentence naming who may import whom · the fixed per-module file list · the hot path · the inverse
path · one short section per remaining concern · the deployment shape.

Two techniques that carry most of this file's value:

- **Pseudo-code the hot path as numbered steps in a fenced block, then state which steps are
  inside the budget** and which are deferred past it. A latency budget with no step boundary is a
  number nobody can act on.
- **When an entry point changes but the pipeline does not, say so explicitly** — *"every rule
  below is unchanged; only the entry point differs."* Readers assume a new entry point means new
  rules, and will re-derive all of them unless told not to.

### `03-MODULES` — requirement to module

One subsection per module, keyed by the requirement document's own module code where there is
one. Each carries: a one-line purpose · **Responsibilities** · **Services** — the actual function
names, not a description of them · **Enforces** — the requirement ids, and what each means
concretely here · the scope tag.

Ends with the **ownership matrix**: `Model | Owner | Written by | Read by`, one row per stored
entity.

> **That matrix is the thing that stops two modules writing one table.** It is also the cheapest
> review artifact in the set: a second name appearing in `Written by` is visible at a glance, and
> is nearly always either a design error or an undocumented decision.

### `04-DATA-MODELS` — usually the largest file, and the most opinionated

Opens with a **Conventions block**, which is what keeps the per-entity tables short: the base
model · the delete policy *across* a boundary versus *within* an aggregate · the rule against
deep cross-module traversal · the identity key · the dedup key · time semantics · the key legend.
Then per-entity field tables.

**Its real value is the rationale blockquotes**, which are long by design. The recurring kinds:

- **Why this shape and not the obvious one.** The obvious shape is what a reader will otherwise
  assume was overlooked.
- **Who is allowed to write this field, and what breaks if a second writer appears.**
- **What `NULL` means here** — the unattributed bucket, or all-of-that-dimension, or not-yet. Never
  left to inference.
- **What was removed, and why removing beats nulling.** Keeping a column as a cache leaves two
  things answering one question, with the wrong one easier to read.
- **A latent defect found while writing the doc**, marked as latent, with its fix scheduled as a
  task. Finding these is the normal result of writing this file carefully, and losing them is the
  normal result of not recording them immediately.

### `05-PUBLIC-SURFACE` — what the outside can call

A **Conventions table first**, and it is longer than people expect: base path and versioning ·
auth · format **and the timestamp unit** · the pagination envelope · filtering · idempotency ·
**the error envelope and its status codes** · realtime semantics · async command semantics.

Then per-module tables of the surface itself, whose Notes cell carries **the task id that changed
it** — which is what makes a surface's history traceable without reading the changelog end to
end. Ends with a coverage checklist against `03`: every module's surface accounted for, or
explicitly marked as having none.

> **The error envelope belongs in the conventions table, not in each row.** A consumer integrates
> against the envelope once; repeating it per surface guarantees the copies drift, and the
> drifted one is what somebody codes against.

### `06-ASYNC-AND-INTEGRATIONS` — everything off the request path

Transports · the job catalogue, split **event-driven versus scheduled**, as
`job | trigger | what it does | idempotency` · third-party integration · data lifecycle · and the
section to copy hardest:

**A numbered list of around ten one-line correctness invariants that are directly assertable by
tests.** Not prose about correctness — assertions. *"An event's origin time is preserved; arrival
time is recorded separately."*

> **This list is load-bearing beyond its own file.** Deferral compounding — two separately
> acceptable gaps that together break one guarantee — is detected by checking which invariant each
> deferral touches. **Without a named invariant set, compounding cannot be detected mechanically
> at all**, only noticed by someone who happens to hold both gaps in mind at once.

Ends with observability: the exact signals to surface, and what to alert on.

### `07-SECURITY-RBAC` — who may do what

Human authentication and machine authentication stated as **explicitly not the same system** —
conflating them is the most common structural security error in this layer, and the file should
say so rather than leaving the separation implicit · roles · the **permission matrix**, actors ×
resources, with a blockquote per column explaining why that column exists and what object-level
scoping narrows it · append-only audit, and what it covers · a `Threat | Mitigation` table.

**The matrix is a single role-to-permission map, asserted by tests so drift is caught.** A matrix
that lives only in a document describes the permissions somebody intended.

### `08-TRACEABILITY` — why does this exist

Four axes, declared at the top: the previous-version to current delta as
`Topic | Was | Now | Effect` · requirement to module, entity and surface · **the decision
register** · the milestone map.

> **This file is what makes *"why does this exist?"* answerable in one hop.** Every other file
> answers *what*. Without this one the answer to *why* is reconstructed from commit archaeology by
> whoever is least equipped to do it — the newest person on the project.

### `09-OPEN-QUESTIONS` — what is undecided

Questions, each carrying its **⭐ recommended default** so that nothing is ever blocked waiting
for an answer. Then — and this is the part people omit — it **ends with three closing sections**:

| Section | Holds | Why it exists |
|---|---|---|
| **Resolved** | questions now answered, text struck through, answer and date appended | the history of *how* it was settled is as useful as the settlement |
| **Out of scope** | things decided to be somebody else's problem | otherwise they are re-raised as oversights |
| **Locked** | settled and **not open to re-litigation** | the one people skip, and the one that saves the most argument |

### `10-PROGRESS-TRACKER` — the tracker

The file every session opens first, and the one with the most structure. **Its internals belong
to `references/tracker.md`** — the task line, phases, build order, the definition-of-done block,
the changelog format and the generated blocks. Read that file before creating or editing one.

What belongs here is only the placement rule: **the tracker is `10`, always**, including when
`08`, `09` and `12` are folded into it as sections (§3).

### `11-EXTERNAL-CONTRACTS` — the boundary you do not control

The general rule: **when your system integrates with something you do not own, distil its
contract into one file** rather than linking the vendor's documentation and hoping.

Identity and addressing · the route or topic tree · the message envelope · the full inbound
catalogue · enums and flags · **the time model** · the outbound command catalogue · security ·
availability behaviour · **a recap of the non-negotiable rules for consuming it** · a
`their field → our model` map · and a pointer to the vendored ground truth to read when bytes
matter.

> **Why distil rather than link.** Vendor documentation answers *"what can this thing do?"*. You
> need the answer to *"what do we rely on, and what breaks if it changes?"* — which is a much
> smaller document, and one no vendor will ever write for you.

### `12`, `13`, `15` — formats owned elsewhere

| File | Holds | Format owned by |
|---|---|---|
| `12-AMENDMENTS` | the `A-#` records: what changed, how it merged, what it cost | `references/amend.md` |
| `13-DEFERRALS` | the `DEF-#` register: what was skipped, its class, its blast radius, its expiry | `references/deferrals.md` |
| `15-DEPLOYMENT` | eight sections, in order: the run path · the git ladder · the deploy targets and their gating · the publication surface, deleted on a repository that will never be public · rollback · CI/CD · the deploy record · what each environment runs, the drift map `doctor` compares with the default branch | `references/operations.md` |

Each is a real file with a real question; none of their entry formats belong here. Duplicating a
record format beside the reference that owns it is how the two drift.

### `14-ROLES` — who reads this plan

A **reader-role** is a reader of the plan — never an *actor*, which is a user of the running
system in `07`'s matrix. Six fields define one:

| Field | Holds |
|---|---|
| **Owns** | the surface this reader is responsible for |
| **Consumes** | the parts of the system they depend on but do not own |
| **Reads, in order** | the actual reading path, with the question each file answers for them |
| **Never needs** | what they can skip entirely |
| **Vocabulary** | where their words differ from the locked term, with the locked term named once |
| **Cares about** | the specific properties they judge a design by |

> **`Never needs` is the field that earns its keep.** It is the same device as the vocabulary
> lock's third column, and it is what makes a role explanation *short*. **An explanation that
> includes everything is not a perspective; it is the system doc with a label on it.**

The role table lives in `00` while it is small, and graduates to `14` past about four
reader-roles. A project whose answer to *who reads this plan* is already past that bound starts
with `14` and moves nothing; **one that passes it later moves a table that every `Read:` into it
points at, and that move is an amendment** (§3).

---

## 3. Which files exist, and where the registers live

**A methodology that demands sixteen files of a three-week project will not be used, and an
unused methodology protects nothing.** So five files exist in every project, three registers
exist in every project wherever they are placed, and **each of the other eight files exists
because its own trigger fired.** Every trigger is read from an answer bootstrap already collects
— where the project starts, what it integrates with, who reads the plan — and none is asked only
to decide the set.

| # | File | Exists when | Read from |
|---|---|---|---|
| 00 | `README` | always | — |
| 01 | `OVERVIEW` | always | — |
| 02–07 | `ARCHITECTURE` to `SECURITY-RBAC` | **the starting point already describes what that file holds** — created at bootstrap; otherwise on first need, by the first task that needs it | the starting point: a spec, a prototype or a live system describes them, and a conversation does not |
| 08 · 09 · 12 | `TRACEABILITY` · `OPEN-QUESTIONS` · `AMENDMENTS` | always, as registers — **as files or as sections of `10`, by the placement choice below** | no trigger; placement is a choice |
| 10 | `PROGRESS-TRACKER` | always | — |
| 11 | `EXTERNAL-CONTRACTS` | **the project has a boundary with something it does not control** — a vendor's API, a device, another team's service | the external boundary |
| 13 | `DEFERRALS` | always, and **never folded** | — |
| 14 | `ROLES` | **more than about four reader-roles** — until then the role table is a section of `00` | who reads this plan |
| 15 | `DEPLOYMENT` | always — the run path is declared before the first service exists | — |

**`02`–`07` are judged one file at a time.** A spec that lists every endpoint and never mentions
background work creates `05` at bootstrap and leaves `06` waiting; a prototype's code describes
its `02` and `04` whatever else it lacks; a conversation describes none of them yet, so all six
wait for the first task that needs one. A file whose concern the project will never have is
marked not applicable, with its reason, rather than left waiting.

`11` reads the external boundary — whether anything the project relies on is owned by somebody
else — and **never the signed scope boundary**, which sets one scope tag or two and creates no
file. The two share a word and nothing else.

> **Why per file, and not a preset sized to the team.** Presets by headcount — one for a pair,
> one for a team, one for several — are the obvious design, and they lose on what they measure.
> This method is built for one person or a team of two to four, working over months, so team size
> barely varies across the people using it — while where a project starts and what it touches
> vary a great deal. **A preset is a proxy for the answers in this table, and a proxy can disagree
> with the thing it stands for:** a two-person project behind a payment provider needs `11` on
> day one, whatever its size says.

### How `00` records a file that does not exist

**Every number in the set has a row in `00`'s table, created or not** — that row is where
stub-with-reason (§1) lives for a whole file.

| Mark | Means | The row also carries |
|---|---|---|
| ● | created | a link to the file |
| ○ | not yet — created when its trigger fires | **the trigger it waits for**: *"on first need"*, *"past about four reader-roles"* |
| ▸ | folded into `10` by choice | a link to the section |
| — | not applicable | **why**: *"this project stores nothing"*; for `11`, that the number stays free |

A `—` whose reason stops being true is a trigger firing: the file is created, and its row turns ●.

### Where `08`, `09` and `12` live — a choice of its own

**Placement is its own choice — ⭐ separate files, or folded into `10` — and never a consequence
of team size.** Folded, the decision register, the open questions and the amendment records
become headed sections of the tracker rather than files. The *registers are unchanged* by
placement; only their address moves, and an id keeps its number whichever file holds it.

> **Why separate is the default.** Changing placement later moves every anchor that points in
> (below), and **for a project that runs for months, separate from day one means that move never
> happens.** Folded is still a valid answer in its own right: a project measured in weeks gains
> from having one file to open, and a set already folded, with a history of links into it, stays
> valid exactly as it stands.

**`13` is never folded, whatever the placement** — the choice covers `08`, `09` and `12` and
nothing else.

> **It is the one register that would be folded on size alone, and the one that must not be.**
> The deferral register is the only thing standing between a knowingly skipped item and a
> forgotten one. Burying it in a thousand-line tracker is how it stops being read, and **a
> deferral register nobody reads is strictly worse than none**, because it buys the feeling of
> having tracked something.

### Creating a file is work; moving an anchor is an amendment

**Creating a file because its trigger fired is ordinary work under a task**, and the same change
turns the file's row in `00` to ●. Nothing that already has an anchor moves, so there is nothing
to blend — the file is new, and so is every link to it.

**Moving something that already has an anchor is an amendment** — changing the placement in
either direction, or promoting `00`'s role table into `14`. It is recorded as an `A-#` like any
other change to the plan, with what moved, what is now authoritative where, and which `Read:`
lists need updating.

> **Why ceremony for something that only adds a file.** A folded register and a filed register
> have the same ids but different addresses, so every `Read:` pointing at `10 §Decisions` breaks
> the moment `08` exists. Splitting a register out is a rename of a dozen anchors wearing a
> growth's clothes — which is exactly the class of change the amendment procedure exists to
> execute safely.

**One exception: a section a restructure moves out of a numbered file it is reshaping** writes no
`A-#` (`references/restructure.md` §6). The file it left ends with a short *Moved* section, one line
per anchor — the old `{#id}` and a link to the section's new place — so every old address still
resolves and no `Read:` list needs updating; and the *Restructured* changelog entry names each
section moved and where it went. **It reaches no further:** where `08`, `09` and `12` live, and the
role table's move into `14`, are amendments still.

Folding back down is the same amendment run the other way, and rarely worth it: **it moves the
same anchors a second time**, and a project that needed separate files seldom stops needing them.

---

## 4. Stack adaptation — the number is fixed, the title is not

**This is what makes "anyone can use it" true rather than aspirational.** `04`–`07` are the
backend-shaped files. Each answers a question every project type has, under a different name:

| # | Backend service | Frontend app | CLI tool | Library / SDK | Data pipeline |
|---|---|---|---|---|---|
| 04 | `DATA-MODELS` | `STATE-AND-TYPES` | `CONFIG-AND-STATE` | `TYPES-AND-CONTRACTS` | `SCHEMAS-AND-LINEAGE` |
| 05 | `API-ENDPOINTS` | `ROUTES-AND-SCREENS` | `COMMANDS-AND-FLAGS` | `PUBLIC-API` | `SOURCES-AND-SINKS` |
| 06 | `ASYNC-AND-INTEGRATIONS` | `DATA-FETCHING` | `SUBPROCESSES-AND-IO` | `SIDE-EFFECTS` | `ORCHESTRATION` |
| 07 | `SECURITY-RBAC` | `AUTH-AND-PERMISSIONS` | `PERMISSIONS-AND-SAFETY` | `TRUST-BOUNDARIES` | `ACCESS-AND-PII` |

**The bootstrap interview picks one column, and the whole column, for the life of the project.**
`00`–`03` and `08`–`15` keep their names everywhere: *"what are the parts"* and *"why does this
exist"* do not change shape with the stack.

> **The number is what everything cites, which is why only the title moves.** A task line reading
> `Read: [05](05-ROUTES-AND-SCREENS.md#checkout)` works identically to its backend equivalent,
> and `verify --gate contract` means the same thing in both. **Retitling is a display concern;
> renumbering would be a breaking change.**

### Section skeletons per cell

The backend column is written out in §2. What follows is what each other column carries in the
same slot — the sections, not the prose.

**`04` — what is stored, and why that shape**

| Column | Carries |
|---|---|
| **Frontend** | Where each piece of state lives — server cache, client store, URL, form — and the rule that decides · what is **derived versus stored**, since a derived value kept in a store is the frontend's version of a stale cache · normalisation and identity · the shape contracts consumed from `05` · what persists across a reload and what must not |
| **CLI** | The configuration schema · **precedence, stated as an order**: flags over environment over file over defaults · where state persists between runs, and whether it is safe to delete · what is read at start versus per command |
| **Library** | The exported type surface · **what is public versus internal**, which is the whole file's point · what a version bump may change and what it may not · invariants a caller may rely on |
| **Data pipeline** | The schema at each stage · **lineage — which field came from where** · partitioning and retention · how late and replayed data are handled, which is the question this file exists to answer |

**`05` — what the outside can call**

| Column | Carries |
|---|---|
| **Frontend** | The route table and the screen each renders · what data each screen requires before it can paint · navigation and guard rules · **loading, empty and error states as first-class rows**, not as an afterthought |
| **CLI** | Every command, its flags, its exit codes · **the exit-code table is the contract** — scripts depend on it far more than on the output format · stdout versus stderr discipline · machine-readable output modes |
| **Library** | Every exported function and type, with its stability · deprecation policy · **what is explicitly not part of the public surface**, which is what makes the rest safe to change |
| **Data pipeline** | Every source and every sink · the schedule or trigger for each · delivery guarantees per edge · backfill behaviour |

**`06` — what happens off the main path**

| Column | Carries |
|---|---|
| **Frontend** | Fetching strategy, caching and invalidation · optimistic updates and **how a rejected one is reconciled** · realtime subscriptions · retry and offline behaviour |
| **CLI** | Subprocesses spawned and what happens when one fails · file and stream I/O · **signal handling and what a partial run leaves behind**, which is the invariant list for this column |
| **Library** | Every side effect the library may perform — I/O, globals, the clock, the filesystem · concurrency and reentrancy guarantees · what is pure and may be relied on as such |
| **Data pipeline** | Stage orchestration and the dependency graph · idempotency and replay · **watermarks and lateness** · failure and partial-run semantics |

**Every column ends with the same thing: a numbered list of around ten one-line correctness
invariants that are directly assertable by tests.** The invariants differ; the obligation does
not, and the deferral-compounding analysis depends on it existing in every project.

**`07` — who may do what**

| Column | Carries |
|---|---|
| **Frontend** | The sign-in sequence and token lifecycle · **what the client enforces versus what it merely hides** — the most dangerous confusion in this column, and worth a blockquote in every project · per-route guards · what is safe to hold client-side |
| **CLI** | What the tool may touch on the machine · **destructive operations and which require confirmation** · credential handling and what is never echoed · privilege expectations |
| **Library** | Trust boundaries — what the library assumes about its caller's input · what it validates versus what it trusts · **what a malicious input can and cannot cause** · dependency and supply-chain surface |
| **Data pipeline** | Who may read which dataset · **PII classification per field, and where it is masked or dropped** · retention obligations · audit of access, not just of mutation |

### Neither the number nor the question moves

A project whose shape fits none of the five columns names its own titles under the same numbers,
and `00`'s table records what each means locally. **The constraint is the question, not the
word:** if a project cannot say what its `07` answers, the gap is in the project, not in the set.
