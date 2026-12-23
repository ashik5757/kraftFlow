# Bootstrap

> **What this file is.** How a project acquires a plan set — the ingest paths, the interview
> scripts behind each, and the spine every path shares — and, in §8, how a plan set catches up
> with work done outside it, and in §9, how one takes in a newer layout or documents written
> beside it. Load it when **installing the methodology into a project**, whatever that project's
> starting point, or when the person asks for a refresh.
>
> **Path D — adopting a system already deployed and running — inverts enough of this to be a
> section of its own (§6), and it is never approximated by one of the others.** Path B assumes a
> prototype with no users and no real data, and *that assumption is what authorises destructive
> work*. A live system takes Path D or it takes nothing.

---

## 1. The paths

| Path | Input | Distinctive output |
|---|---|---|
| **A — from a spec** | A requirements document, a brief, a pile of meeting notes | `08`, or its folded section, maps **every** clause to a module or to an explicit out-of-scope row |
| **B — from a prototype** | An existing codebase, working or not, with no users | A `Was / Now / Effect` delta, a **reverse map** from code to plan, and a phase 0 of reconcile tasks |
| **C — from nothing** | A conversation | `01` *becomes* the spec of record. `09` is heavy by design — and every question still ships a ⭐ default |
| **D — from a live system** | A deployed product with users and real data | **`PROJECT_PHASE = production` from task 0.1**, and an **authority register** in `00` recording which areas the docs govern yet and which the running system still does |

All paths converge on the same shape — the five files every project has, the three registers, and
a row in `00` for every number whether its file exists or not. **They differ in where the content
comes from, which of `02`–`07` exist on day one, how much of `09` is populated, and what phase 0
contains.**

---

## 2. The spine — what every path does

Run in this order. Each step feeds the next, and skipping one makes a later one guesswork. Every
question the spine asks is put as `references/asking.md` says — which are choices, which are free
answers, and why a correction pass is not a question.

| # | Step | Resolves |
|---|---|---|
| 1 | **Detect the project type** | which column of the retitling table `04`–`07` take |
| 2 | **Lock the vocabulary** | 5–9 nouns, each with what it is **not** |
| 3 | **Settle the scope boundary** | one tag or two; one spec, never a fork |
| 4 | **Ask who reads this plan** | the reader-role table — in `00`, or in `14` past about four roles |
| 5 | **Derive the doc set** | which files exist, from the path, the external boundary and the reader-roles — and the one choice left: where `08`, `09` and `12` live, ⭐ separate |
| 6 | **Declare the run path** | exactly one, before the first service exists |
| 7 | **Run the guardrails interview** | the `R-#` set and the deny list |
| 8 | **Build the gate table** | the named checks, with commands proposed from the detected stack — the presets and the detection rules are in `references/validation.md` §7 |
| 9 | **Emit phase 0** | the first tasks, startable the same day |

### The vocabulary lock is written on day one, in every path

Five to nine nouns, as `Term | Locked meaning | What it is not`. **The third column is the one
that earns its keep** — it names the *retired* meaning and, once the project is running, the task
id that retires it. Words moving meaning under a team is the cheapest large bug there is.

The interview **refuses to proceed past twelve nouns**: a lock nobody can hold in their head is
not a lock.

### The one question that decides everything downstream

> **"Is there a signed scope boundary?"**

**Yes** → two scope tags and **one spec, no fork**. The boundary is a tag on a row, never a
branch and never a second document.
**No** → one tag, and `01 §2` **says so plainly**. An undeclared boundary is the one that gets
argued about in week nine.

### Who reads this plan

Ask it, and write the answer into `00`'s role table — or into `14`, when the answer is already
past about four roles (step 5). Propose the subset that fits the detected project type and let
the user cut it — **a role nobody reads for is a role that produces explanations nobody
wanted.**

Each role is six fields: **Owns · Consumes · Reads, in order · Never needs · Vocabulary · Cares
about.** Do not try to fill all six in the opening interview; **`Owns` and `Never needs` are
enough to start**, and the rest fill in at first use.

> **⚠ Collision to resolve out loud.** A *reader-role* is a reader of the plan. An *actor* is a
> user of the running system, in `07`'s matrix. Different things, same word — so the vocabulary
> lock carries both as separate entries. A project whose team roles and system actors genuinely
> coincide may say so; **it may not leave it ambiguous.**

### Which files exist — derived, then one choice

Past the five files every project has, a file exists because its own trigger fired — and by this
step, every trigger has its answer. **The doc set is derived, never picked.** The triggers belong
to `references/doc-set.md` §3; what belongs here is where each answer comes from:

| Files | The trigger reads | Where bootstrap gets it |
|---|---|---|
| `02`–`07` | the starting point | the path's own ingest — Path A's extraction, the inventory on Paths B and D. A conversation describes none of them, so on Path C all six start ○ *on first need*, or — where the project will never have the concern |
| `11` | the external boundary | **inferred from the path's evidence, never asked on its own** — below |
| `14` | who reads this plan | step 4's count: past about four reader-roles, the table starts in `14` |
| `08` · `09` · `12` | — no trigger | the placement question — below |

**The external boundary is anything the project relies on and does not control** — a vendor's
API, a device, another team's service. Each path already holds the evidence for it:

- **Path A** — the integrations the spec names.
- **Paths B and D** — the inventory: outbound calls to services the project does not run, vendor
  SDKs, device protocols, credentials naming another party. A library the project imports is not
  a boundary in this sense; its contract changes only when the project moves a version pin.
- **Path C** — the stack answer, which names what the project leans on (§5, question 7).

It is **not** the scope boundary step 3 settled. That one sets one tag or two and creates no
file; this one creates `11` and sets nothing else. The two share a word and nothing else.

**Present the derived set for correction — all sixteen rows at once**, each mark with the trigger
it waits for or the reason it does not apply, as `00` will carry it. *"The spec names a payment
provider, so `11` exists; nothing describes background work yet, so `06` waits for first need —
correct me"* finishes in one reply. It is §6's rule applied to the whole set: never ask an open
question you could have answered. A correction changes an answer and the mark follows it — a
user who says *"we also read the courier's tracking feed"* has corrected the boundary, not
overridden a rule.

Then, once the reply to the pass is in, the placement question — **never in the same turn as the
pass**, because the picker may hide everything before it, and a pass nobody saw has corrected
nothing while reading as checked:

> **"Where do the decision register, the open questions and the amendment records live?
> ⭐ Separate files — or folded into `10` as sections."**

**Separate** → `08`, `09` and `12` are files, each ● in `00`.
**Folded** → three sections of `10`, between the definition of done and the changelog, at
`#decision-register`, `#open-questions` and `#amendments` — the tracker template's guide comment
carries the layout — and each row in `00` is ▸, linking its section.

One answer covers all three, and **team size never decides it.** `13` is never folded, whatever
the answer. Why separate is the default is argued in `references/doc-set.md` §3, not here.

> **This step asks exactly one question.** The external boundary is inferred on Paths A, B and D
> and carried by the stack question Path C already asks; `14` reads the count step 4 already took;
> `02`–`07` read what the path already supplied. It sits at step 5 rather than first because the
> reader-roles do not exist before step 4 — a set derived earlier is a set guessed, then
> corrected.

### What bootstrap writes — and what it never writes

| Writes | Never writes |
|---|---|
| the derived set in `docs/`, and a `00` row for every number it does not create — on a project already built, with copies of its own documents in `docs/_prior/` and `docs/_reference/` (§6) | **any code, ever** |
| `CLAUDE.md`, naming the directory the set went into | tests |
| `.claude/settings.json` | configuration beyond its own three outputs |

**`docs/` here means wherever the plan set lives** — the top-level directory holding
`10-PROGRESS-TRACKER.md` — and a path under it, `docs/_prior/` among them, is relative to that
directory.

**`00`'s declaration block says which layout the set is written in** — `layout: 1.2`, as the
template carries it, on every path. Bootstrap writes the line and asks nothing about it: the
layout is the shape this version of kraftFlow installs, never a choice the person makes.
`doctor` compares it with the newest layout it knows — an older one, or none, which reads as
`1.0`, is a warning naming `/kf:bootstrap --restructure`; a newer one a warning that a newer
kraftFlow wrote the set; and a value naming no layout an error. What each layout changed is
`references/restructure.md` §3.

**Where the set goes is settled first — before anything is written, and before the interview.**
Once no plan set has been found, bootstrap looks at `docs/`:

| `docs/` | What happens |
|---|---|
| absent, or holding only dot-files — a `.gitkeep`, an operating-system file — and the lab's records, `_lab/` | used without asking |
| holding anything else | **one question:** where does the plan set go? |

With both offered names free, it reads:

> **"`docs/` already holds files of its own. Where does the plan set go?"** —
> `docs-kf/ (Recommended)`: *a new top-level directory bootstrap creates; `docs/` stays exactly
> as it is* · `dev-docs/`: *a new top-level directory, under the other name* · `docs/, beside
> them`: *the same `docs/`, once every name the set writes is checked free*

It is a choice, asked as `references/asking.md` §3 says. **A name of the person's own is a free
answer** (§4), given in the picker's **Other** row, and it names a top-level directory — the
only place the set is searched for.

- **On a new directory: it must be new, and only a free name is offered.** `docs-kf/` or
  `dev-docs/` already holding anything but dot-files is left out of the question, and the next
  moves up to ⭐ — `dev-docs/ (Recommended)` when `docs-kf/` is taken. **With both taken, the
  picker offers the first free of `docs-kf-2/`, `docs-kf-3/`, … as `(Recommended)`**, beside the
  same `docs/`, beside what is there — two options, a name of the person's own through **Other**
  as always, still before the interview — so every case keeps a ⭐. Free means absent, or holding
  nothing but dot-files. A name the person types that already holds anything but dot-files is
  refused — named, and another name asked — so nothing bootstrap writes there lands on something
  that was there before.
- **On the same `docs/`: every name the set could write is checked at once** — each numbered
  file, matched by its two digits as `NN-*.md` for `00` to `15`, since its title moves with the
  stack (`references/doc-set.md` §4), and `plans/`, `flows/`, `_prior/` and `_reference/`. **A
  clash names each taken file and directory and puts the directory question back**, the new
  directory still offered and still ⭐. Checked up front, because a clash found after the
  interview wastes every answer in it.
- **`_lab/` is the set's own name, never a clash.** It is the lab's records, written in `docs/`
  when a lab ran before any plan set existed (`references/lab.md` §2), and it is where the set
  keeps them — so a `docs/` holding nothing else is used without asking, and on the same `docs/`
  it is left exactly where it is. A set placed in a new directory leaves it too: the lab moves
  its records in on its next run, and says so.

**Nothing is overwritten, on either answer.** A person one answer from a plan set is never
stopped for a name that is taken; they are asked again.

**`CLAUDE.md` names the directory chosen.** Its opening sentence — *this project is planned in
`docs/`* — the tracker link after it, and the run-path rule's link to `15` are written with the
directory the question settled, `docs/` or the new one, so every session reads where the plan
set lives. **The line is a hint, never the authority:** the skills and the plugin's scripts
still find the plan set by search, and a line that names another directory misleads a reader,
never a script — `doctor` warns where it does.

> **The project skeleton is task 0.1 of the tracker it just generated, and it goes through the
> ordinary execution loop like everything else.** Letting the planner also build means the first
> code in the repository has no task id and no as-built note — which is precisely the precedent
> this methodology exists to prevent, set on day one by the tool that is supposed to prevent it.

---

## 3. Path A — from a spec

**Procedure**

1. **Extract the modules** → `03`, keyed by the spec's own module codes where it has them. As a
   shape settles, load `references/patterns.md` — the failure each choice prevents, and the
   numbered file that records it.
2. **Extract every requirement id** → `01 §6` and the traceability table in `08` or its folded
   section.
3. **Every ambiguity found becomes a `Q-#`** with a ⭐ default. Every gap owned by a third party
   becomes a `QS-#`, tabulated with what it blocks.
4. **Milestones** → `01 §2`, each with an acceptance condition rather than a date.
5. **Map every clause.** A clause that maps to nothing is **a bug in the plan**, not an omission
   in the table — resolve it to a module or to an explicit out-of-scope row with a reason.

**Interview — only what the document cannot answer**

- Which requirements are MVP and which are full product?
- Which milestone is the one with a signature behind it?
- Where the spec contradicts itself: which reading is correct?
- What does the spec assume that is not written down?

> **The fourth question is the one that pays.** Every specification has load-bearing assumptions
> its authors found too obvious to state, and they surface as defects in month three.

---

## 4. Path B — from a prototype

**The prototype is explicitly not authoritative**, and `00`'s ladder must say so in writing.
Without that rank, the plan degrades into a description of whatever was already built and loses
its ability to say *"this is wrong."*

**Procedure**

1. **Inventory the code** → an as-is `02` and `04`, every module at module level. **Gather the
   documents beside it** — a spec, older plans, notes, another tool's scaffold — copied, never
   moved, into `_prior/` or `_reference/` in one correction pass (§6, *What the project already
   has*). **Then ask what the first tracker covers** (§6, *The mapping interview*).
2. **Write the target state** — what it *should* be, independent of what it is. As a shape
   settles, load `references/patterns.md` — the failure each choice prevents, and the numbered
   file that records it.
3. **Write the delta** into `08 §1`, or its folded section, as `Topic | Was | Now | Effect`.
4. **Build the reverse map**: code artifact → plan section. Anything with no plan section is in
   the next step.
5. **List the code the plan does not want.** Each becomes a cancel-or-delete task — **never a
   silent survival.**
6. **Phase 0 becomes a reconcile phase**: one task per divergence, in both directions — **the
   chosen focus first.**

> **Step 5 is the one teams skip, and it is the one that compounds.** Code the plan does not
> account for does not stop existing; it keeps being imported, maintained and reasoned about.
> Deciding deliberately to keep it is fine. **Not deciding is what is expensive.**

**The first tracker's focus decides what the reconcile phase covers.** Its divergences become
tasks; outside it, each row of the reverse map reads ***not yet reconciled*** and gets no task
until the person turns to that area and `/kf:plan` adds a phase. That is not step 5's silent
survival — the row says it waits, where anyone reading the map can see it.

**Interview**

- What in here is load-bearing, and what was a spike nobody deleted?
- What would you rewrite if it were free?
- Does anything depend on this that we cannot see from here?
- Is there real data in any environment? **If yes, this is Path D (§6), not Path B — stop and switch.**

---

## 5. Path C — from nothing

A structured interview manufactures the spec, and `01-OVERVIEW` *becomes* the spec of record.

**The script, in order**

1. **In one sentence, what is this?** Push until it is one sentence.
2. **Who uses it, and what do they do with it?**
3. **The five to nine core nouns**, and what each is *not*.
4. **The first three milestones**, each with an acceptance condition.
5. **What must be true that is hard?** — the constraints that shape the design. Where one
   settles a module's shape, load `references/patterns.md` — the failure each choice prevents,
   and the numbered file that records it.
6. **What is explicitly out of scope?** Written down now, while it is cheap.
7. **The stack, and what it leans on that the project does not control** — a vendor's API, a
   device, another team's service — and what is already decided versus still open. What it leans
   on is the external boundary `11` reads (§2, *Which files exist*).

**`09` is heavy by design, and that is correct.** A greenfield project's honest state is *mostly
undecided, with defaults chosen*. **Every `Q-#` still ships a ⭐ default, so phase 0 is startable
the same day** — the register records uncertainty without letting it block anything.

> **Resist writing a thin plan because the answers were thin.** The interview's job is not to
> extract certainty that does not exist; it is to **record the uncertainty precisely enough that
> work can proceed anyway.** A question with a default is a decision taken provisionally, and a
> provisional decision written down beats a confident one that was never examined.

---

## 6. Path D — from a live system

**A deployed product with users and real data inverts every assumption the other three paths
make.** The first inversion is not in the procedure, it is in the standing assumptions:

> **`PROJECT_PHASE = production`, from task 0.1.** All four development allowances are withdrawn
> before the first task is written, rather than withdrawn three weeks later by somebody's memory.
> A plan that starts at `development` and gets corrected in week three has already spent three
> weeks authorising destructive proposals against something real.

### Authority is earned per area, never declared

Every other path can say on day one that the docs are the authority and the code is their output.
**Path D cannot, and pretending otherwise is how this methodology fails on brownfield.** The
running product is ground truth; the plan is the thing catching up.

The three-state handover — `observed` → `mapped` → `planned` — and the ladder it sits on belong
to `references/method.md §2`. What belongs *here* is when the register is written and by whom it
moves: **it is written at adoption with every area `observed`**, and a row moves only when a task
verified it, naming what was checked. Its columns and its crossing rule live with the rest of
`00`'s anatomy in `references/doc-set.md`.

> **This is what makes adoption incremental, which is the only way it ever actually happens.** A
> team adopting a methodology against a four-year-old system does not stop for three months to
> document it first. They take one area, map it, verify it — and **that area starts obeying the
> plan while the rest keeps obeying the code.** The register is where that boundary is written
> down, and the tracker is where it is visibly moving.

### The inventory

1. **Inventory the repository** → an as-is `02` and `04`, as Path B does. Load
   `references/patterns.md` while writing them — the failure each choice prevents, and the
   numbered file that records it.
2. **Inventory each environment separately** — the deployed commit, the applied schema, the live
   configuration, per environment. **The repo is not the system**, and the difference is the
   first thing this path exists to find. *(The result is the drift map, written as one row per
   environment into `15`'s last section, *what each environment runs* — and a map taken once is a
   snapshot: an environment that matched at adoption drifts again at its first hotfix, which is
   why `doctor` compares it with the default branch on every run rather than once.)*
3. **Derive the vocabulary lock from the nouns the code actually uses**, not the ones it should
   use. A lock written aspirationally against a running system disagrees with every file name on
   day one, and a team that sees the plan contradicting the code twice stops reading the plan.
   Where a word must change, the third column names the *current* meaning as the retired one and
   the task that retires it — and against a live contract that is three tasks, not one
   (`references/tracker.md` §9, *expand → migrate → contract*).
4. **Build the gate table from the tests that exist.** Every gate the project does not have is
   recorded `— n/a: not built` **and gets a task to build it.** An `n/a` with nothing behind it
   is a gate nobody will ever build, written in the one place that makes it look considered.
5. **Register what is already known-bad as inherited deferrals**, so it is counted rather than
   carried silently. The form is `references/deferrals.md §5` — `opened by: inherited`, no
   originating task, every other field filled in as usual.
6. **Gather what the project already has** — its own documents copied into `_prior/` or
   `_reference/`, never moved; a prior agent rule file absorbed into the `R-#` set — read for
   content, and never ranked above the plan (*What the project already has*, below).
7. **Ask only the residue.** Code answers *what*; it never answers *why* or *what next* — and
   among the residue is what the first tracker covers (*The mapping interview*, below).
8. **Emit phase 0 as the map, then the system-wide findings, and phase 1 from the focus's own**
   — the person's roadmap becomes the phases after it (*The forward plan*, below).

**Steps 1–2 are one step in every other path and two here, deliberately.** Collapsing them is how
a plan ends up describing a default branch that has not been deployed for five weeks.

### Archaeology discipline — document forward, not backward

A built system embodies hundreds of decisions nobody wrote down. **The instinct to retroactively
mint a `D-#` for each is the single most reliable way to abandon this method in week two** — it
is unbounded work, it produces a register of reconstructions rather than decisions, and none of
it moves a single area to `planned`.

| Found | Recorded as |
|---|---|
| A decision that is **load-bearing for work you are about to do**, or is **actively contested** | a full `D-#`, written now |
| Everything else the system embodies | **one line in `08`: *as-built, unexamined*** |
| Something already known to be wrong | an **inherited `DEF-#`** — `opened by: inherited`, with a class and an expiry like any other (`references/deferrals.md §5`) |
| What the system did before you arrived | **nothing.** The changelog starts the day you adopt, and is never retro-fitted |

> **"As-built, unexamined" is doing real work in that table.** It is the difference between *we
> looked and chose not to dig* and *nobody has ever looked* — which read identically in an empty
> register and cost very differently when the area turns out to matter. It is also cheap enough
> to write for fifty of them in an afternoon, which a `D-#` is not.

### What the project already has — copied, then ranked

A system built under no methodology still has documents; one built under a different methodology
has more. **This holds on Path B as here** — any project already built meets it. **All of them
are read for content, and none of them outranks the plan**: each is **copied, never moved**, into
two directories of the plan set — **`_prior/` for what is superseded, `_reference/` for what is
still in force** — and the ladder in `00` says where each stands. Two authorities with no rank
between them is the exact condition this whole pattern exists to prevent.

**What is gathered.** Bootstrap proposes the plan-like documents it finds, in three places:

- **the project's own `docs/`** — with a documentation site's sources proposed as **left in
  place**: they are the product's docs, not the plan's inputs;
- **top-level markdown**, other than the repository's front-page files — below;
- **other tools' known folders** — another methodology's plans, a scaffold, a tracker.

**The front-page files stay where they are, read for content and never copied or offered:**
`README`, `LICENSE`, `CHANGELOG` and `CONTRIBUTING`; the community files `SECURITY`,
`CODE_OF_CONDUCT`, `SUPPORT` and `GOVERNANCE`; the changelog's other names `CHANGES`, `HISTORY` and
`NEWS`; and the credits `AUTHORS`, `CONTRIBUTORS` and `NOTICE`. **Each is matched by name, in any
case, with or without an extension, at the top level and in the plan directory.** One list: the
bootstrap skill and a restructure's scan (`references/restructure.md` §2) read this one. **One the
person names as a restructure's target is mined and copied, and still never moved** (§6 there).

> **A repository's own policy is not a plan input, and taking it for one is silent.** A security
> policy copied to `_reference/` is a copy the plan follows while the policy moves on; copied to
> `_prior/`, a live policy reads as superseded. Each is one correction away in the pass below, and
> one row nobody read becomes the version the plan is built on.

**They are presented as one correction pass, and nothing is copied before the reply**
(`references/asking.md` §6): each document with the place proposed for it — `_reference/`,
`_prior/`, or left in place. **Where bootstrap cannot tell whether a document is superseded or
still in force, it proposes `_prior/`**: a superseded copy can neither outrank the plan nor be
built on quietly, and promoting it is one correction.

| Found | Becomes |
|---|---|
| A spec still in force | a copy in `_reference/` — **rank 2 on the ladder**, whose upstream-spec line points at the copy |
| Any other document still in force — a design the code still follows, a contract still honoured | content mined into `01`–`07`; a copy in `_reference/`, **rank 3**, beside inbound docs |
| Older plans, a wiki's pages, scattered design notes | content mined into `01`–`07`; a copy in `_prior/` |
| Design records, RFCs, architecture notes | candidate `D-#` entries — **only those still load-bearing**, per the archaeology rule above. Each is copied into `_prior/` as read-only history |
| Another methodology's plan or tracker | mined for intent and for open work; **its task ids are mapped to new ids, never reused**; a copy in `_prior/` |
| An issue tracker or backlog | raw material for the forward plan; ids cross-referenced, never imported |
| A prior agent rule file | **absorbed into the `R-#` set or deleted — never left alongside, and never copied** |

**Each directory keeps an `INDEX.md`, one row per copy: the original's path from the repository
root, and the date it was copied.** Each copy keeps that path beneath the directory —
`notes/design.md` is copied to `_prior/notes/design.md` — so two files of one name never collide.
**The index keeps its name:** a root-level `INDEX.md`, which would land on it, is copied as
`INDEX.original.md` beside it, and its row in the index says so.

**The copy is the version the plan follows.** Bootstrap leaves the project's own documents where
it found them, and the cost is two copies of each; following the copy is what keeps that from
becoming two authorities. **An original that changes after it was copied — a new version of the
spec — is a re-baseline**, through `/kf:amend --rebaseline <spec>` (`references/amend.md` §7).
Following the original instead would leave the copy going stale with nothing to say so.

### `docs/_prior/` and `docs/_reference/` — your own past, and what still holds

Both follow the underscore convention — *kept beside the plan, never part of it* — and they
differ in the one way that matters. **`_reference/` holds what is still in force**, and sits on
the ladder by what it holds: a spec copied there is rank 2, any other document rank 3. **A
`Read:` may point into it** — *still in force* means a task may read it.

**`_prior/` is your own past, which is the dangerous kind.** `_<OtherTeam>/` is somebody else's
and reads as somebody else's, while `_prior/` is yours. A team trusts its own old documents by
reflex, and nothing about the directory name interrupts that. So the ladder in `00` names it as
**superseded**, not merely inbound, and a `Read:` pointing into it is a defect rather than a
shortcut — `doctor` reports it as `forbidden-read`, in the bare-path form as well as the linked
one.

### Mapping the old ids

Old task ids are recorded against their replacements — `<old id> → <new id>`, in `08` or its
folded section — and **never reused as new ids.** The mapping is not bookkeeping: a commit
message, a code comment or a half-finished branch citing the old id has to keep resolving to
something, and the id space it resolves into is now yours. **Reusing one makes two unrelated
pieces of work share a history**, which is the same failure the never-reuse rule prevents inside
a single project, arriving from outside it.

### The rule file is absorbed in one pass, not merged over time

Every surviving rule enters the register as a **new `R-#` at the next free number**, carrying the
scope and the enforcement bucket the lifecycle requires (`references/guardrails.md`) — and **the
old file is deleted in the same change.**

> **Two rule files giving an agent different instructions is the exact state the guardrails
> interview refuses**, and inheriting it is no more acceptable than creating it. "We'll fold the
> rest in later" leaves both live in the meantime, which is the condition being avoided, holding
> for however long later turns out to be.

A prior rule that **contradicts** one already standing goes through the refusal, not the merge:
name the conflict, offer supersede · rewrite · withdraw, and let the user pick.

### The mapping interview — infer first, ask only the residue

**Code answers *what*. It never answers *why* or *what next*.** That split is the entire design
of this interview, and it is what keeps it short enough to finish:

| Inferred — never asked | Asked — code cannot know |
|---|---|
| modules, dependencies, data models, public surface, jobs | what this is for, in one sentence — and who actually uses it |
| the stack, the run path, and the tests that exist → the gate table | **what is next.** The real roadmap — the question that turns a map into a plan |
| the vocabulary the code actually uses | which inherited deferrals are *accepted* — a consent the person gives by naming each entry, never ticked from a list — and which are *intolerable* |
| deployed commit, schema and config drift per environment | whether a signed scope boundary exists — same question, same consequences, as every other path |
| churn hotspots and ownership, from the repository's own history | milestones and their acceptance conditions |
| everything it calls and does not own — vendor APIs, devices, other teams' services → the external boundary, and `11` | the reader roles, where `08`, `09` and `12` live, the git rung and the deploy targets |
| the parts of the system the next work touches, once the person has said what it is | **what the first tracker covers** — below |

Two rules make it survivable:

- **Present inferences for correction; never ask an open question you could have answered.**
  *"I found fourteen modules — here is what I believe each one does; correct me"* finishes.
  *"What are your modules?"* does not, and **it insults the person who wrote them.** Correction is
  also a better instrument than recall: people reliably spot a wrong sentence about their own
  system and reliably fail to enumerate it from memory.
- **Ask lazily, per area.** Nothing is asked about an area until that area is being mapped —
  which follows directly from authority being earned per area rather than granted globally. **A
  sixty-question opening interview is abandoned on question nine**, and what it leaves behind is
  a half-filled plan that looks like somebody tried. **The first tracker's focus says which area
  comes first.**

**What the first tracker covers is asked once the system is inferred — on Path B as here — as a
choice** (`references/asking.md` §3): ⭐ **the work the person means to do next, and the parts of
the system it touches**; the whole system; or one area they name. On the ⭐, the person says what
the work is and bootstrap proposes the parts it touches, for correction — the inventory is what
lets it. **The whole system first is the opening a team abandons in week two**; the next piece of
work is where the plan pays soonest.

**What the answer leaves out is still inventoried at module level, and its rows say it waits** —
`observed` in the authority register, ***not yet reconciled*** in Path B's reverse map — **and it
gets no tasks.** The tracker's counts measure work somebody chose, and the waiting is already
visible where the inventory keeps it; `/kf:plan` adds a phase when the person turns to an area.

> **The residue is small, and that is the measurable claim.** If the interview is long, the
> inference pass was lazy — the questions being asked are ones the repository would have answered
> for free, and every one of them spends the user's patience on something a tool should have
> read.

### The forward plan — what the system owes, then what the focus owes

**A mapped system already says most of what has to happen next, and none of it waits for a
spec.** Once the map is written, **each finding becomes one task** — and where it lands depends
on whether it belongs to the whole system or to one area:

| Finding in the map | Becomes | Lands in |
|---|---|---|
| an environment the drift map shows drifted — on a commit the default branch does not have, or on a schema or configuration the repository would not give it | a task to **reconcile** that environment | **phase 0**, after the map |
| a gate recorded `— n/a: not built` (step 4) | a task to **build** it | **phase 0**, after the map |
| an inherited deferral the person triaged as ***intolerable*** | a task that **carries** it, named in the entry's `Carrier:` | **phase 0**, after the map |
| a module the inventory found no owner for | a task to **give it one** | **phase 1**, where the first tracker's focus reaches it |

**The first three belong to no single area, and they never wait for the focus.** A drifted
production environment does not wait because the next feature lives elsewhere — so **phase 0 is
the map, then the system-wide findings, whatever the focus.** **Phase 1 holds only the focus's
area-bound findings**, such as a module with no owner; one outside the focus is no task yet — its
area's row still reads `observed`, and it waits with the rest of that area.

**An inherited deferral the person *accepts* is a consent, never a task** — it takes the
`accepted` status and the `D-#` that records the decision (`references/deferrals.md` §5). An
environment merely behind the default branch is normal between deploys, and no task either.

Each is an ordinary task — an id, `Deps:`, and a `Read:` list naming where its finding is
written: the drift map's row, the gate table, the `DEF-#`, the module. **Both phases are
presented for correction with the rest of the map, before anything is written**, as every
inference here is. **The person supplies only the roadmap** — the interview's *what is next* —
and it becomes the phases after phase 1.

> **This is what makes the first phases startable on the day of adoption, with no spec at all.**
> The findings are work the system already owes — the system-wide ones whatever comes next, the
> focus's before the next work lands on it — and doing it is how areas move from `observed`
> toward `planned`; the roadmap is the work the person wants, and it lands on a plan that can see
> what it is standing on.

---

## 7. Phase 0, by path

| Path | Phase 0 is |
|---|---|
| **A** | project skeleton, the run path, and the first module the spec's dependency order allows |
| **B** | **the reconcile phase** — one task per divergence the reverse map finds (§4, step 4), in both directions, **within the first tracker's focus**; outside it, the map's rows read *not yet reconciled* and wait |
| **C** | project skeleton, the run path, and the thinnest end-to-end slice that proves the shape |
| **D** | **the map** — the inventory, the authority register with every area `observed`, and the drift map in `15` — **then the system-wide findings, whatever the focus**: a task to reconcile each drifted environment, one per gate that does not exist yet, one per inherited deferral triaged *intolerable*. **Phase 1 holds only the focus's area-bound findings** (§6, *The forward plan*) |

**Every path's phase 0 contains the declared run path, as task 0.1 or near it.** A project that
builds its first service before it can run anything has already lost the ability to verify
anything it builds. On Path D the run path is *recorded* rather than designed — it already
exists, and writing down the one that is actually used is how a team discovers there are two.

> **Phase 0 of an adopted project is the map and what the whole system owes, phase 1 is what the
> focus owes, and only then the roadmap.** A team that adopts this and immediately starts
> building features on an unmapped system gets the ceremony of the method with none of its
> protection — and **every unmapped area is a row still reading `observed`**, which is what makes
> that cost visible instead of merely felt.

---

## 8. Refresh — the work done outside the plan

**`/kf:bootstrap --refresh` is the one route by which a plan set absorbs commits made outside it**
— those that cite no task — **and it runs only when the person asks.** Bootstrap is never invoked
by the model, so a refresh never runs on an inference, and **nothing else updates the docs for
such work unasked** (`references/method.md` §3, the first invariant). It is one of the two
exceptions to bootstrap's stop on a plan set found — a restructure (§9) is the other — and it
needs exactly one: with none there is nothing to refresh, and with two it stops naming both, as
it would without the flag. **None of the spine runs.**

### What it reads

`tracker.py unplanned` — the plugin's script — lists every commit since its start point that
cites no task, each with its short sha, date, subject and the files it touched. **The start point
is derived on every run and stored nowhere:**

| The plan set has | The reading starts |
|---|---|
| a refresh entry in its changelog | after the commit the newest one names (`references/tracker.md` §8) |
| no refresh entry, and a commit citing a task | at the first commit to cite one — where `doctor`'s cross-check begins (`references/operations.md` §2) |
| neither | after the commit that first added the tracker — everything since the plan existed was made beside it |

**Three kinds of commit are not counted:** a merge, since what it brings is in its parents, which
are read on their own; a commit citing a task in its `Tasks:` trailer, which is planned work;
and a commit whose changes all lie inside the plan directory — the plan changing itself, already
in its own changelog. A commit touching the plan set and anything else is counted, every file
named.

**It reads git at any rung and never writes**, as `doctor`'s cross-check does. **A non-zero exit
ends the refresh, its sentence said to the person** — git could not be read, the plan set has no
history of its own, or no start point can be found — because an empty reading would pass for
*nothing done outside the plan*. *None since `<sha>`* is an answer: the refresh says so and writes
nothing.

### What it proposes

**Then it reruns the inventory** (§6, *The inventory*) **over those commits' changes alone** —
what they add to or change in the modules, the data, the public surface, the jobs, the external
boundary, the vocabulary and the gates — never over the whole repository again. Code answers
*what* here as it does at adoption, so the result is inferred and shown, never asked.

**One preview, a row per doc section or module the outside work touched, listing the commits
behind it** — grouped by what the plan would change, because the person reviews the plan's edits,
not git's history, and a row per commit would show one module five times. Each row is one of
three:

| The change | Proposed as |
|---|---|
| **adds** only what the plan did not describe — a module, an endpoint, a job, a term | **a doc update** — the section's new text |
| **contradicts** the plan — a decision, a module's owner, the target shape | **a reconcile task** — absorbing it would quietly overwrite a decision, so the task settles which side moves |
| makes an **open task** wrong | **handed to `/kf:amend`**, named in the row and never patched in place |

**The preview is a correction pass** (`references/asking.md` §6), and the person corrects either
way: moves a row from update to task or back, drops one, or names a section it missed. The
preview as corrected is the one the consent is given against.

### How it lands

**Reconcile tasks form a new phase**, at the next free number, written with its *Phase N
planned* entry (`references/tracker.md` §8) — the method's route for a pure addition, which the
burn-up already dates; appended to the open phase, a reconcile task would take a number in a
phase it has nothing to do with. **Beside it, the refresh's own entry names the last commit
read** — headed **Refreshed** through `<sha>`, the commit the next refresh starts after. A
refresh proposing no task writes only its own entry.

**Nothing is written without a typed consent naming that commit** — *"I consent to the refresh
through `<sha>`"* (`references/asking.md` §5). The sha is unique, checkable against the preview,
and the one the next refresh starts after; a date would collide twice in a day. A correction
made after the consent is a new preview and a new ask.

| Writes, on consent | Never writes |
|---|---|
| each doc update, in its section | **any code** |
| the reconcile phase, and its *Phase N planned* entry | **a decision rewritten to match the code** — a contradiction is a task |
| the refresh's own entry | **an open task's line** — that is `/kf:amend`'s, through its own preview and consent |

---

## 9. Restructure — what the plan set does not yet hold in its shape

**`/kf:bootstrap --restructure [<target>]` brings into a plan set what it does not yet hold in its
shape:** a target the person names — a directory, files, or a numbered file of the set — or the
layout this version installs (§2, *What bootstrap writes*), where `00` declares an older one. It is
the second exception to bootstrap's stop on a plan set found, and like the refresh it runs only
when the person asks, on exactly one plan set, with none of the spine. **Called bare, it asks what
to restructure and never acts unasked.**

**It is adoption's gather, for a project that already has a plan.** §6 takes a project's documents
in once, before the plan exists; a document written beside the plan afterwards has no other route.
Its content is mined as §6 mines it, and each finding is one of §8's three rows. With no plan set
there is nothing to restructure: plain `/kf:bootstrap` takes the documents in.

**The rest of the procedure is `references/restructure.md`'s, and none of it is restated here:** the
question and its scan, the layouts, what happens to an original, the snapshot and its restore list,
the apply order, and what a run that never finished leaves behind. What belongs here is which of
the three modes that catch a plan set up is which:

| Mode | Brings the plan set up to | Consent names |
|---|---|---|
| `/kf:bootstrap --refresh` (§8) | the code — commits that cite no task | the last commit read |
| `/kf:amend --rebaseline <spec>` (`references/amend.md` §7) | a new version of the spec it was written against | the `A-#` |
| `/kf:bootstrap --restructure` | its own shape — documents written outside it, or a newer layout | the target, or the layout |

> **Only the last changes the plan set's shape, and it never changes what an open task means.** A
> task the target makes wrong is `/kf:amend`'s, named in the preview and left as it stands.
