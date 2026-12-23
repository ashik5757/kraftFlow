# Restructure

> **What this file is.** How a plan set already in use takes in what it does not yet hold in its
> shape — `/kf:bootstrap --restructure`: a newer layout (§4), or documents written outside the plan
> (§6) — and how a run that stops half-way is undone (§5). Load it when the person asks for a
> restructure, or when a new layout needs its section here.
>
> It owns the *procedure*. How bootstrap mines a project's own documents belongs to
> `references/bootstrap.md` §6; what each numbered file holds to `references/doc-set.md` §2; what a
> task is, and what a local check is instead, to `references/tracker.md` §1; the `A-#` record and
> the schedule delta to `references/amend.md`; the lab's records to `references/lab.md`; how a
> question is asked to `references/asking.md`. **Restating any of them here is how a procedure
> drifts from the thing it is procedure for.**

---

## 1. When it runs, and when it stops

**`/kf:bootstrap --restructure` runs only when the person asks**, on a plan set that exists.
Bootstrap is never invoked by the model, so a restructure never runs on an inference — `doctor`
names the command, and never runs it. **None of bootstrap's spine runs.**

Checked in this order, before anything is asked. The first that holds stops the run, and **a run
that stops here has written nothing**:

| Found | The run |
|---|---|
| **No plan set** | says that plain `/kf:bootstrap` already takes a project's documents in — Paths B and D copy them into `_prior/` and `_reference/`, and Path A reads a spec — and stops |
| **Two plan sets** | names both and stops, as bootstrap does |
| **`00` declares a layout newer than the newest in §3** | says a newer kraftFlow wrote the set, and to update the plugin |
| **`00` declares a value that names no layout** | names the line to correct |
| **A snapshot without its finish** (§5) | names the snapshot and hands over its restore list |

**The two layout stops hold for every call, bare or with a target.** A set written by a newer
kraftFlow has a shape this version has never read, and a change made under the old one could undo
what the newer layout did — with every file still well-formed.

**One restructure per run.** A run does the upgrade or takes one target, never both: one consent
would cover two changes, and one snapshot would hold the before-state of two. **A target named
while `00` declares an older layout is restructured alone**, and the preview and the finish both
name the upgrade as pending.

---

## 2. Called bare, it asks

**A bare `--restructure` asks what to restructure, and never acts unasked.** The question offers,
in this order:

1. **the layout upgrade, as ⭐, only where `00` declares an older layout** — no line reads as `1.0`;
2. **each document a scan finds**, a row each;
3. **a target of the person's own**, a free answer.

**At the current layout with nothing found, it says so** and asks for a target. Nothing is written
before a target is named and its preview consented, and no answer leaves everything as it was.

### What the scan reads

**Where bootstrap gathers at adoption** (`references/bootstrap.md` §6): files in the plan directory
outside its shape — not a numbered file, a `PLAN-` or `FLOW-` file, or anything in a directory
whose name opens with an underscore (`references/doc-set.md` §1) — top-level markdown other than
the front-page files, and other tools' folders. Four kinds are left out:

| Left out | Said in the question |
|---|---|
| a front-page file — bootstrap's own list | no: it is nobody's plan input |
| the `CLAUDE.md` that holds the plan's `R-#` rules, wherever it sits | no: it is the plan's own |
| a file any task line in the tracker names | **yes** — the plan already owns it |
| a document an `INDEX.md` already names — a *snapshot* row never counts (§5) | **yes** — already brought in; **one changed since it was copied is named as `/kf:amend`'s**, `--rebaseline` where it is the spec |

**What was left out is said in one line, in the question itself**, since the dialog may be all the
person sees. Without that line a document the person is looking for reads as one the scan missed;
without the leaving out, the same rows come back declined on every call. **The table binds the scan
alone:** a file it leaves out may still be named, and §6 says what happens to it.

### How the question is put

`references/asking.md` §3 decides it. **Through the picker where the upgrade is offered and the
rows number two to four**, the free answer its *Other* row. **In plain text, numbered, otherwise:**
one row or five are not a picker's question, and with no upgrade there is no ⭐. Several documents
may be named together, and are one target; the upgrade is taken alone.

---

## 3. The layouts

**A layout is what a plan set holds and where, numbered by the kraftFlow release that defined
it**, and declared in `00`'s declaration block (`references/doc-set.md` §2). It is not the
plugin's version — a release that changes no layout adds nothing here — and not the glyph theme.
**`doctor` knows the layouts below and no others**, oldest first. A release that changes the
layout adds its section, and an upgrade across several runs each conversion between, oldest first,
in one run.

### Layout `1.0`

- **What it changed.** Nothing: it is the set as kraftFlow first wrote it — the numbered files,
  `plans/`, `flows/`, `_reference/` and `_prior/`.
- **How a set is found to be in it.** `00` has no `layout:` line, or one reading `1.0`. **No shape
  on disk says it:** a `1.0` set with nothing to move looks the same as a `1.2` one, and which
  lines are local checks is intent, which no scan can read.
- **What moves into it.** Nothing. It is where an older set starts from, and it stays valid.

### Layout `1.2`

- **What it changed.** A task changes what the repository holds, so **a check run on one machine
  that decides nothing is a local check, and lives in `_lab/`** beside the numbered files rather
  than in the tracker. `00` declares the layout.
- **How a set is found to be in it.** `00` declares `layout: 1.2`.
- **What moves, from `1.0`.** An open task line — `todo` or `active` — that is a local check: it
  becomes an entry in `_lab/STATE.md`, and its line is cancelled in place, its number burned. The
  tasks whose `Deps:` name it lose that dependency, and the build order is re-sorted.
- **What never moves.** A line that is `done`, `unverified` or `cancelled` — a closed box is a
  claim with its evidence, and its number is identity (`references/amend.md` §3). A task mixing a
  check with a change, which stays a task. Any id, any numbered file, any heading, any register
  entry.

---

## 4. The layout upgrade

| # | Step | Asked as |
|---|---|---|
| 1 | **Read the layout** and the conversions between it and the newest (§3) | — |
| 2 | **The pass over the open tasks** | a correction pass |
| 3 | **The preview** | — ends in the consent's prompt |
| 4 | **The consent** | typed, naming the layout |
| 5 | **The apply**, in its fixed order | — |
| 6 | **`doctor`, then the finish** | — |

### The pass over the open tasks

**Every open task is listed with one of two readings, local check or task, and the words on its
line that say so.** Tasks that plainly change the repository may share a row, by id. The person
corrects it either way, and nothing is previewed before the reply.

- **A task that mixes a check with a change is left a task.** The pass names its check as its gate,
  and nothing is written into its line.
- **An `active` line that has already shipped something is a mix**, whatever it was meant to be.
- **An open task that waits on a moved check is shown beside it.** A check somebody waits on may
  decide something after all, and that dependency is the last place the plan says so.

### The preview

**One preview, and it is the record.** It carries:

- **what the snapshot will copy** — `00`, the tracker, and the amendment records' file where they
  have one of their own and a task moves — and **the restore list** (§5);
- **the layout line**, as it is and as it will be — a top-level key of `00`'s declaration block,
  beside `glyphs:`, or in a block of its own where `00` declares none;
- **where anything moves:** `_lab/`, created where there is none, with its line in
  `.git/info/exclude` (`references/lab.md` §2); each check's entry, as it will be written; and
  **one `A-#` record, however many tasks move**, in `references/amend.md` §6's form — the moved
  tasks under `Cancelled`, each named with the title of the entry it became, and every task whose
  `Deps:` loses one under `Amended`;
- **the build order's delta**, measured as `references/amend.md` §4 measures it;
- **each goal's flow file that takes a moved task**, by its id or by its phase. `doctor` reports an
  error on it until `/kf:plan --goal` regroups it: a restructure never writes a flow file.

**Where nothing moves, there is no `A-#`**, no `_lab/`, and nothing to re-sort: the run writes the
snapshot, one changelog entry and the layout line.

### The consent

**Nothing is written before a typed consent** (`references/asking.md` §5), given against the
preview as it stands:

> *I consent to the restructure to layout `1.2`*

ending ***as A-`<n>`*** where the preview proposes one. A correction made after it is a new
preview and a new ask.

### The apply order

**A destination is written before its source is cancelled, and the finish is the last write:**

1. **The snapshot**, whole (§5).
2. **`_lab/`**, where anything moves and there is none: the exclude line first, then the seven
   files from `templates/lab/`, no lab in them and the lab root left as *not named yet* —
   `/kf:lab` asks for it on its first run.
3. **Each check's entry in `_lab/STATE.md`**, reading *not yet run* (`references/lab.md` §8). It
   carries no plan id: the `A-#` record is what maps the task to it.
4. **The `A-#` record, then each moved task cancelled**, its note gaining `**Amended A-<n>:**` and
   where the check went — in words, never as a link, because the plan cites nothing in the lab.
5. **The dependents' `Deps:`**, each marked the same way; one left with none reads `—`.
6. **The build order re-sorted**, and the generated critical-path block with it.
7. **The changelog entry**, headed **Restructured** to layout `1.2` (`references/tracker.md` §8),
   naming the snapshot and carrying a bullet opening `- **A-<n> applied:**` where a task moved,
   which is what steps the burn-up — its generated block regenerated after it. The entry's
   `Checks:` line gives `lint` and `doctor` as they stood just before it, the layout warning among
   them, which the next write clears.
8. **The layout line. Last, because it is the finish.**

> **The layout line second, straight after the snapshot, is the order that reads as natural, and
> it fails silently.** A run interrupted after it finds `1.2` on its next call, says there is
> nothing to do, and leaves a half-moved tracker behind a line claiming it is whole. Written last,
> the line cannot be true before the rest is.

**Apply exactly what was previewed.** If applying shows something the preview missed, stop: the
snapshot is there, the finish is not, and the restore list undoes what was written.

### The finish

Run `lint` and `doctor`. Then name **the snapshot and how to go back**; each task moved and the
entry it became; the `A-#`; what the change did to the startable set and the longest chain; each
flow file left for `/kf:plan --goal`; and `doctor`'s counts, the layout warning gone.

---

## 5. The snapshot — safe by order, not by care

A restructure stopped half-way leaves a task cancelled in the tracker and never written into
`_lab/`, or written there and still open: **gone, or in two places, each looking valid.** Nothing
raises either way. So every run copies what it is about to change before it changes any of it, and
says how to put it back.

**The snapshot holds each plan file the run will change, whole, at its path beneath the plan
directory** — and `RESTORE.md`, written from the preview after the copies and before any other
write. A directory with no `RESTORE.md` is a run that stopped before it changed anything.

| Run | Its directory | Its finish |
|---|---|---|
| the layout upgrade | `_prior/layout-<from>/` | the layout line in `00` |
| a target | `_prior/restructure-<YYYY-MM-DD>/` — where that name is taken, the first free of `restructure-<YYYY-MM-DD>-2/`, `-3/`, … | the *Restructured* `<target>` changelog entry, which names the directory in its body |

- **Each copy has a row in `_prior/INDEX.md`**, as every copy there has: the original's path from
  the repository root and the date — **and the word *snapshot***, which tells it from a superseded
  document. A snapshot's row never means *this document was already brought in*.
- **`INDEX.md` itself is not copied.** The run only adds rows to it, and the restore list takes
  them out.
- **`_lab/` is never copied.** `_prior/` is committed with the plan, and the lab's records are one
  machine's. Where `_lab/` already stands the run only adds entries to it, and the restore list
  names each one, by its title and date, to take out.

### The restore list — `RESTORE.md`

```markdown
# Restore — the restructure to layout `1.2`, <YYYY-MM-DD>

Undoes the restructure, in order. A file below that was changed since is yours to compare first.

1. **Copy back**, over what stands:
   - `00-README.md` → `docs/00-README.md`
   - `10-PROGRESS-TRACKER.md` → `docs/10-PROGRESS-TRACKER.md`
2. **Put back**, which the run removes: nothing
3. **Delete**, which the run creates:
   - `docs/_lab/` — its seven files, unless a lab was built since; and `/docs/_lab/` in
     `.git/info/exclude`
4. **Last: delete this directory**, and its rows in `docs/_prior/INDEX.md`. Until then no
   restructure starts.
```

**It lists what the run will change, remove and create, and the preview is the only moment all
three are known.** The changed files alone would leave a person hunting for what an interrupted run
created, and a plan set git does not track gives them no second way to find it.

**Put back before delete, always.** A target's run copies an original and then removes it, so the
copy it created is the only one left: the list names where each sits — `docs/notes.md`, *from
`docs/_prior/docs/notes.md`* — and deleting what the run created first would delete the document.

### A run that never finished

**A snapshot directory is never overwritten.** An upgrade's is unfinished while `00` still declares
the layout it was taken from: `_prior/layout-1.0/` beside a set that reads as `1.0`. A target's is
unfinished while no *Restructured* entry names it. **A run finding one names the snapshot, hands
over its `RESTORE.md`, and writes nothing** — for every call, whatever it asked for. One with no
`RESTORE.md` changed nothing, so the way back is the last step alone: delete the directory, and
its rows.

> **It never resumes where the last run stopped.** Each step would need its own test for *already
> done*, and one wrong test cancels a task whose check was never written. Going back takes minutes,
> and starts from a state somebody has seen.

---

## 6. A target — documents brought into the set

**A target is a directory, files, or a numbered file of the set**, named by the person after the
flag or in answer to §2's question. One that is not there is named, and asked again.

| Named | The run |
|---|---|
| the `CLAUDE.md` that holds the plan's `R-#` rules — at the root or in `.claude/` | **stops, writes nothing, and names `/kf:rules`**: absorbing the rule set into itself would end with it deleted |
| a document an `INDEX.md` already names, unchanged — the original read against its copy | says so, and leaves it alone |
| the same, changed since | hands it to `/kf:amend` — `--rebaseline` where it is the spec. Mined as new, it would leave two versions of one document in the plan with no rank between them |
| a numbered file | reshapes it to its anatomy — below. **Only where the file itself is named:** a directory's numbered files are the plan already |
| anything else — a file the scan leaves out among them | mines it |

**A snapshot's `INDEX.md` row never answers for its file** (§5). Read as *already brought in*, it
would refuse every plan file a restructure had copied once.

### Its content is mined, not filed

**Moved whole, a document keeps its decisions in no register and its open work in no tracker.** So
a target is read as bootstrap reads a project's documents at adoption (`references/bootstrap.md`
§6), and **each finding is one of refresh's three rows** (§8 there, *What it proposes*):

| Found | Proposed as |
|---|---|
| what **only adds** to the plan | **a doc update**, in its section of `01`–`07` or in a `PLAN-` doc under `plans/` — a file its content is the trigger for is created, its row in `00` turning ● |
| a **decision still load-bearing** | **a `D-#`** — and only those, by the archaeology rule |
| **open work** | **a task of a new phase**, at the next free number, with its *Phase N planned* entry |
| what **contradicts** the plan | **a reconcile task** in that phase: which side moves is the task's to settle |
| what makes an **open task** wrong | **handed to `/kf:amend`**, named and never patched |
| **another methodology's ids** | **mapped to the new ones, never reused** — bootstrap's *Mapping the old ids* |
| an **agent rule file** | **its rules absorbed into the `R-#` set, or dropped, and the file deleted** — below |

What the plan already says is dropped, and the pass says so.

### A numbered file is reshaped, and every address it had still resolves

The file is rewritten into the sections `references/doc-set.md` §2 gives it, its content mined as
any target's. **No task line, no register entry and no id changes**, and where `08`, `09`, `12` and
the role table live is not a restructure's to move: that stays an amendment.

- **A heading that goes keeps its anchor**, as an explicit `{#id}` on the section its content moved
  to — a generated slug as much as an explicit one.
- **Content that belongs in another numbered file moves there, and its old address is forwarded.**
  The file it left ends with a short *Moved* section, one line per anchor — the old `{#id}`, and a
  link to where the section is now: `- {#storage} — now [04, Storage](04-DATA-MODELS.md#storage)`.
- **No `A-#` is written.** Moving an anchor is an amendment everywhere else, because its readers are
  left behind; here every old address still resolves, and the *Restructured* entry names each
  section moved and where it went (`references/doc-set.md` §3).

> **`doctor` finds a dead link inside the plan and nothing outside it.** Commit messages, issues
> and the tracker's own history go on citing the old anchors, and no check reads them — so an
> anchor lost here is silent exactly where nobody will look.

### What happens to the original

| The original | Is |
|---|---|
| **inside the plan directory**, outside its shape | copied, then **removed** — last but one, after everything it became is written |
| **outside the plan directory** | copied, and **left in place**, as at adoption |
| **cited by anything outside the plan** — a README, a code comment, a documentation site — or a documentation site's own source | copied, and **left where it is**, wherever that is; the preview names what cites it |
| **a front-page file** — bootstrap's own list, a `SECURITY` or a `CODE_OF_CONDUCT` among them | copied, and **left where it is**, in the plan directory too: a code host finds it by its place, and nothing has to cite it |
| **an agent rule file** — an `AGENTS.md`, a `.cursorrules` | **deleted, wherever it sits**, and copied into the snapshot alone |
| **a numbered file** | the file itself, reshaped; the snapshot holds it as it stood |

- **Each copy goes where bootstrap would put it** — `_reference/` where the document is still in
  force, `_prior/` where it is superseded or nobody can tell — at its path from the repository root,
  with its `INDEX.md` row. **One left in place is still copied:** the plan follows the copy, and the
  row is what tells a later run it was already brought in.
- **A link from a plan file into a removed original is rewritten** to the section its content went
  into, on a closed line too: the address moves, and nothing the line claims does.
- **Search the repository for each original's path and name before proposing to remove it.** A link
  from outside the plan breaks for its readers, and nothing reports it.

### An agent rule file

**Two rule files side by side is the state bootstrap refuses**, so this is the one original outside
the plan directory that does not stay. The snapshot also holds **the file and `CLAUDE.md`, under
names no tool loads as rules** — `AGENTS.md.snapshot`, `CLAUDE.md.snapshot` — since neither is a
plan file. Each surviving rule becomes a new `R-#` as at adoption; one that contradicts a standing
rule goes through the refusal (`references/guardrails.md` §4). Where something cites the file, the
preview names what, and it is deleted all the same.

**It writes `R-#` rules and no deny pattern.** `.claude/settings.json` is never touched: a
permissions file changed under a consent that names only a document is a change nobody agreed to.
Until the person runs `/kf:rules`, each rule that could be a pattern is asked of the agent and
enforced by nothing, as it was in the old file — so the finish names every one.

### The preview, and the consent

**One preview, and it is a correction pass** (`references/asking.md` §6): the person moves a row,
drops one, or names a section it missed. It carries:

- each finding with where it lands, and each task the run hands to `/kf:amend`;
- each original with what happens to it — and for one left in place, why: what cites it, or that it
  is a front-page file;
- for a reshape, each anchor and where it resolves afterwards, and each section moved to another
  file; for a rule file, each rule with the `R-#` it becomes, or dropped;
- the plan files the snapshot will copy, its directory, and the restore list (§5);
- the new phase, and the delta it makes (`references/amend.md` §4);
- **the layout upgrade, as pending**, where `00` declares an older layout.

**Nothing is written before a typed consent naming the target**, given against the preview as
corrected:

> *I consent to the restructure of `<target>`*

Several files are one target, named as the preview names it. A correction made after the consent is
a new preview and a new ask.

### The apply order

1. **The snapshot** of every plan file the run will change, whole (§5).
2. **The copies**, and their `INDEX.md` rows.
3. **The mined sections**, a numbered file's reshape and its *Moved* lines among them, and the
   `R-#` rules.
4. **The `D-#` entries**, then **the new phase** with its *Phase N planned* entry — which is where
   the burn-up steps.
5. **The links into a removed original**, rewritten.
6. **The originals removed.**
7. **The changelog entry. Last, because it is the finish** — headed **Restructured** `<target>`
   (`references/tracker.md` §8). Its body names the snapshot directory, each original and what
   happened to it, and each section moved to another numbered file; its `Checks:` line gives `lint`
   and `doctor` as they stood just before it.

**The snapshot and every copy in `_prior/` are named as paths, never linked.** `doctor` reports a
link into `_prior/` as an error.

**Apply exactly what was previewed**, as for an upgrade (§4).

### The finish

Run `lint` and `doctor`. Then name **the snapshot and how to go back**; what happened to each
original; every id allocated — `D-#`, `R-#`, the phase and its tasks; each open task left for
`/kf:amend`, and what makes it wrong; **each absorbed rule that could be a deny pattern, with
`/kf:rules` as the command that adds it**; and the layout upgrade, where it is pending.

---

## 7. What a restructure never does

| Never | Because |
|---|---|
| write before its typed consent, or past what the preview showed | the consent is for that preview, not for a direction of travel |
| move a `done`, `unverified` or `cancelled` line | it is a record of what happened, and its number is cited from outside the plan |
| write its finish before its last change, or over an earlier snapshot | either one leaves a half-changed plan set that reads as a whole one |
| repair what it finds on the way | a wrong task is `/kf:amend`'s; a doc behind the code is `/kf:bootstrap --refresh`'s |
| remove an original that something outside the plan cites — a rule file aside | the link breaks for its readers, and nothing reports it |
| remove a front-page file | a live policy goes from where its readers look for it, and nothing reports that either |
| write a deny pattern, or any settings file | the deny list is `/kf:rules`', on a consent of its own |
| write code | it changes the plan set, and nothing the plan describes |

---

## 8. What this file does not cover

| For | Read |
|---|---|
| Installing a plan set, how a project's own documents are mined and mapped, and catching a set up with commits made outside it | [`references/bootstrap.md`](bootstrap.md) §6, §8 |
| What each numbered file holds, and what sits beside the set | [`references/doc-set.md`](doc-set.md) |
| The `A-#` record, the box-state rules and the schedule delta | [`references/amend.md`](amend.md) |
| What a task is, and the changelog's headings | [`references/tracker.md`](tracker.md) §1, §8 |
| The lab's records, and how a local check is run | [`references/lab.md`](lab.md) §8, §12 |
| Who writes a rule or a deny pattern, and the refusal | [`references/guardrails.md`](guardrails.md) |
| How each question is asked, and what counts as an answer | [`references/asking.md`](asking.md) |
