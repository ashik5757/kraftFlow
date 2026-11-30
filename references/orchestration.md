# Orchestration

> **What this file is.** How one session runs a whole phase, or a goal's flows, by dispatching
> workers — the conductor/worker split, the two invariants that make it safe, the `Writes:` scope
> that makes parallel writes safe, and what happens when a worker fails. Load it only for a run of
> more than one chunk.
>
> **Sequential is the default, and it is still one at a time.** A project that never turns
> concurrency on runs one chunk after another, and `Writes:`, the modes and worktrees are never a
> tax on it. The chunk loop itself belongs to `references/execute.md`; the gate scopes to
> `references/validation.md`.

---

## 1. One conductor, many workers

The tracker has always known which tasks could run at once — `Deps:` makes it a directed acyclic
graph, and the startable set is already computed. **This is the piece that acts on it.**

**A run of more than one chunk — `--phase` today — dispatches each chunk to a worker by default,
one at a time, and the session that started it only conducts**: it reads the tracker,
dispatches, flips boxes, allocates ids and talks to the person, and **never runs a task itself.**
What a chunk is, and how one is cut, is §4.

**A worker is not a new execution model:** it runs the ordinary chunk loop on its chunk's ids,
with the same resolved `Read:` lists, the same rules in force, the same gates, and returns a
result per member task. Everything that makes a chunk trustworthy is unchanged — what changes is
where it runs, and, under a mode that allows it, how many run at once.

**Why the conducting session runs no task.** Its context stays the conductor's — the tracker,
the dispatch list, the boxes — and never fills with a task's reading, so a long run does not
exhaust it. And every chunk starts from what is written rather than from what the session
happens to remember, which tests on each chunk that the plan is enough for a fresh agent.

| Run | Where its chunks run |
|---|---|
| **a run the conductor computes** — `--phase` | each chunk in its own worker, by default |
| **a project whose standing preference keeps chunks in the session** | the session runs each chunk itself, one at a time, under the same invariants (§2) — so only `sequential` applies |
| **a bare `/kf:chunk <ids>`** | **the session, however many ids it names**, once the person has confirmed past three — the ids were chosen by hand, and that is the one-chunk path the skill has always had |

The preference is asked in the guardrails interview (`references/guardrails.md` §1), ⭐ **each
chunk in its own worker.**

---

## 2. The two invariants

| Invariant | Why |
|---|---|
| **Only the conductor writes the tracker.** Workers return a structured result; the conductor flips the box, writes the as-built note, appends the changelog. | Several agents appending to one 1500-line markdown file produces lost writes and merge garbage. **The tracker is the one artifact that must never be concurrently edited** — it is the thing everything else is reconstructed from. |
| **Only the conductor allocates ids.** A worker *proposes* a `DEF-#`, `D-#` or `Q-#`; the conductor assigns the number. | Two workers each opening "`DEF-7`" corrupts a register **in a way nothing downstream can detect** — both entries look valid, and the collision is only visible to someone who reads the whole file. |

> **Everything else about parallelism is tuning. These two are the correctness core**, and a
> conductor that delegates either one has stopped being a conductor. They are also the reason
> this folds into the execution skill rather than becoming a skill of its own: no safety property
> is violated by the thing that executes tasks also scheduling them.

---

## 3. `Writes:` — what makes parallel writes safe

**`Deps:` proves ordering safety and says nothing about two independent tasks editing one file.**
So the task line carries an optional write scope:

```markdown
- [ ] **4.3** billing: refund service + the endpoint that calls it.
  - **Deps:** 4.1 · **Read:** [05](05-PUBLIC-SURFACE.md#billing) · **Writes:** `src/billing/**`, `05 §4`
```

It holds **paths and doc sections** — a doc section is a write scope exactly as a directory is,
and two tasks rewriting one table conflict as badly as two tasks rewriting one module.

### Where the scope comes from

1. **Inferred from the task's module** where that is unambiguous — a task whose title names one
   module writes that module.
2. **Declared by hand where it is not.** A task touching a shared surface, a migration, or the
   plan set itself is ambiguous by nature, and inference will be confidently wrong.
3. **Absent** — which is a decision, not an oversight. See below.

### Undeclared means never parallelised

**A task with no `Writes:` annotation is never dispatched alongside anything.** It runs alone.

> **This is the safe default, and it is what lets concurrency be adopted at all.** The
> alternative — treating an undeclared scope as *writes nothing* — means switching parallelism
> on silently reinterprets every task line already in the tracker, and a tracker written before
> anyone thought about concurrency would suddenly authorise exactly the dispatches nobody
> considered. **Opting in per task is slower and cannot surprise you.**

**In sequential mode `Writes:` is optional.** A project that never parallelises should never pay
for the annotation; where one is declared, it only puts tasks that write one place into one
chunk (§4).

---

## 4. Scheduling

```
chunks = one to three open tasks that share context, each startable as a whole
loop: dispatch chunks under the mode → barrier → conductor flips boxes → recompute → repeat
```

**Every run of more than one chunk follows this loop, whatever it runs over** — a phase, or a
goal's flows (§7). Each chunk goes to its own worker by default, one at a time under
`sequential`, and the session that started the run conducts and runs no task itself (§1).

### Before the first dispatch — the run's preflight

**A run of several chunks is where a call met mid-run costs most**: the worker that meets one
returns it unasked, its chunk stops, and the run waits on the person. A preflight settles those
calls before the run starts (`references/preflight.md`), so before it dispatches anything the
conductor reads the changelog for the run's own:

| The changelog shows | The conductor asks, once |
|---|---|
| no *Preflight* entry for this run newer than its last change | ⭐ *preflight first* · *run now* |
| a current preflight with no clean *Validation* entry after it | ⭐ *validate first* · *run now* |
| a current preflight, then a clean validation | nothing — it dispatches |

**This run's preflight** is an entry headed *Preflight* for this run, or for a run holding every
open task of it — a goal's preflight, for one of its flows. **Its last change is a change to its
tasks**, never progress through them:

- **an amendment applied** — an `A-#` entry, or bullet, above the preflight's — whose blend record
  adds, amends, cancels or supersedes any of the run's tasks;
- **for a flow, a revision-log line in its flow file** dated after the preflight's entry. A line
  of the same day reads as before it — `plan --goal`, then the preflight, is the order a goal is
  prepared in.

**A box the run flipped is not a change.** Progress opens no call, so a run resumed after it was
cut short is not advised again — the preflight that settled its calls still holds.

**Advice, never a refusal.** *Preflight first* — or *validate first* — dispatches nothing and ends
with the next-session prompt (`references/execute.md` §8) naming `/kf:preflight <run>`, or
`/kf:preflight --validate <run>`, and then the run. *Run now* dispatches as the run always has. It
is a question before an act, so silence and a dismissed dialog leave the act waiting: nothing is
dispatched, and the turn ends naming the question open (`references/asking.md` §3). **It is asked
before every run that lacks one**, at the cost of one keystroke, because the person sees the
advice before any worker starts rather than after the first one has.

### The barrier is not an optimisation to remove

**The conductor recomputes only after every worker in the wave has returned.** It is tempting to
dispatch a replacement the moment one finishes, and it is wrong for a reason that has nothing to
do with speed: **the next wave is computed from box states, and a box state is only true after
the conductor has written it.** Recomputing mid-wave means scheduling against a tracker that is
half updated — which is the same class of error as reading a file somebody is still writing.

### What a worker returns, and what it must not do

A worker returns **a structured result per member task, never an edit**: the task id, what was
created concretely, the test count, every gate it ran with the real numbers, anything it
deliberately left out, any correction the user made, and — on failure — the actual output rather
than a summary of it.

**Ids are requested, never taken.** A worker that needs a `DEF-#`, `D-#` or `Q-#` returns the
*entry*, unnumbered. The conductor allocates. This is the second invariant doing its only job,
and it is invisible until the day two workers each open the same number.

> **A worker's handoff is input, not output.** It is written for the conductor to aggregate, not
> for the user to read — because the moment N handoffs reach a person, **the reconciliation the
> conductor exists to do has been delegated to the one participant with the least context.**

### The three modes

| Mode | Behaviour | Pick it when |
|---|---|---|
| **`sequential`** *(default)* | **one chunk at a time, each in its own worker**, in the order `tracker.py wave` lists them | always, until you have a reason |
| `parallel N` | **at most N chunks at once**, from the together set, each in its own worker | you know what N your machine and your patience support |
| `wave` | the whole together set at once, barrier, recompute | you have measured, and the together set is small |

**`N` is mandatory in `parallel N` and the mode is refused without it.** A cap that defaults to
something is a cap nobody chose.

> **`wave` is the uncapped mode, and it is the one that surprises people.** On a wide phase the
> together set can be fifteen chunks, and fifteen concurrent agents is a real cost that nobody
> authorised by typing one word. `parallel N` is the honest default for anybody who wants
> concurrency; `wave` is what you pick after watching a phase run.

**Both preferences are standing project settings, not per-run guesses** — the mode, and whether
chunks go to workers at all. They come out of the guardrails interview and live with the other
agent rules, so a project that chose `sequential` keeps it across sessions and whoever changes it
changes it on the record. **A project that keeps chunks in the session runs `sequential`
whatever else it chose**: one session runs one chunk at a time.

**Sequential is the default for the same reason git starts at `none` and no deploy target is
enabled: the expensive, surprising option is the one you opt into.** A dozen concurrent agents is
a real cost, and **a thirty-task phase must not become thirty agents at once because nobody set a
cap.** A worker is not that option: one at a time, it changes where a chunk runs, not how many
run.

### Computing the wave

```
python "<the plugin's folder>/scripts/tracker.py" wave [--phase N]
python "<the plugin's folder>/scripts/tracker.py" wave --flow <flow file or goal> [<flow>]
```

**It prints every startable chunk** — its members in the order they run, the reason it was cut,
and whether it may run **together** with the chunks listed before it or **alone**. With
`--phase N`, only that phase's open tasks are cut; with `--flow`, only one flow's (§7, *Running
a flow*).

**A chunk is one to three open tasks that share context, run by one worker in dependency order.
It is cut from the tracker, never authored, and it is startable only when every open dependency
of its members lies inside it** — so no worker ever waits on another mid-chunk. Every startable
task seeds one. A chunk grows by a task that shares context with a member, bringing the open
dependencies that task still lacks, and only while it stays at three tasks or fewer and
startable.

| What joins two tasks | Ranked there because |
|---|---|
| **a dependency, in either direction** — a chain, a fan-out, a fan-in | it is the only relation that saves a wait: the next task could not start without it |
| **intersecting `Writes:`** (§3) | those run in sequence anyway; an undeclared scope never joins |
| **the same `Read:` entry** — one link, label and target, or one backticked path | it saves only reading |

**Where a task could join more than one chunk, the higher row wins, and a tie goes to the lower
task id — so one tracker always cuts the same chunks.** A chain longer than three is cut from its
startable end: `a → b → c → d` gives `{a, b, c}` now and `d` in a later wave.

**A register as a whole never joins.** A link to the decision or question register —
`#decision-register`, `#open-questions` — or to `08`, `09` or `13` with no anchor is a look-up
of different ids: two tasks citing the decision register cite different decisions. A link to one
record in it — `#d-22`, `#def-7` — is that record's context, and joins like any other entry. A
path named inside an entry's parenthesis is said in passing, not read, and never joins.

Each chunk prints its reason in words — *a chain: a → b → c*, *one write scope: `src/x`*, *one
Read: section: orchestration.md §4* — and a task cut on its own names what it shares context
with, if anything. *A list of what can go is half an answer; the other half is why it was cut
that way.*

**A chunk runs together only when every member declares `Writes:` and its scopes are disjoint
from every together chunk listed before it.** Otherwise it runs alone, and the line says why —
the members with no `Writes:`, or the earlier chunk its scope collides with. `sequential` takes
the chunks in the order listed; `parallel N` and `wave` take the together set, and run each
alone chunk by itself.

**The disjointness test is deliberately conservative: where it is unsure it reports a conflict,
never a clearance.** Two rules carry that:

- **One scope path being a prefix of another is a conflict, equality included.** `src/billing`
  contains `src/billing/refund.py`; `05` contains `05 §4`. A doc and one of its sections are not
  two scopes.
- **A glob truncates at its first wildcard**, which makes the scope *broader* than written.

> **The asymmetry is the whole argument.** A false conflict costs one task running sequentially
> that could have run beside another — visible, cheap, and obvious in the output. A false
> clearance costs a lost write, **discovered after the work rather than before it**, in a file
> two agents both believed they owned. These are not comparable, so the test is not balanced.

**A tracker where no task declares a scope lists every chunk, each alone, and the command says
why** — *that is a tracker state, not a bug.* Every chunk is still listed, because even a
sequential run sends each one to a worker; what is missing is only the permission to run two at
once. Printing a bare *"nothing"* would read as *nothing can start*, which is the opposite of
true.

### Worktree isolation — a preference, not a default

Where the harness supports it, each worker can run in its own checkout, merged by the conductor.
**That trades scope declaration for merge conflicts** — better for tasks that genuinely must
touch shared files, worse for everything else, because a merge conflict is discovered after the
work rather than before it.

---

## 5. Failure, gates and the handoff

- **On a worker failure: the failed chunk stops; finish what is in flight, dispatch nothing new,
  report.** The failed task stays `active` with the failure recorded — never `done`, never
  silently retried. **A half-finished parallel phase with an honest tracker is recoverable; an
  optimistic one is not**, because nobody can tell which of the thirty boxes to trust.
- **Task-scoped gates run per worker. Phase-scoped gates run once, by the conductor, after the
  last wave** — which is what the scope column was always describing, now with something that
  enforces it.
- **One handoff for the phase, not N.** It aggregates what each task shipped, the cumulative test
  count, everything left `unverified`, and every failure — in the ordinary four-part format.
  **The conductor is the only thing that ever talks to the user**, for the same reason it is the
  only thing that writes the tracker: one voice, one record, no reconciliation.

### A failure inside a chunk stops the chunk

**A worker whose task goes red stops there.** Members before it keep the boxes their own gates
earned; the failed one stays `active` with its output recorded; and **members after it are not
started — even one that does not depend on it.** The worker returns them as not started, the
handoff names them under *Not completed*, and the run dispatches nothing new.

This is the phase's own policy applied inside a worker: nothing new starts after a red, and every
box stays the one its own gates earned. Finishing the independent members would get more done
per failure — and keep a worker going after a red the conductor has not yet seen. It is also
what *a failure takes the whole chunk down with it* (`references/execute.md` §2) means once a
chunk runs in a worker.

### *Finish in flight* means finish, not cancel

**Other workers already dispatched run their chunks to completion, and their results are
recorded normally.** The
instinct on a failure is to stop everything, and it costs more than it saves: **a cancelled
worker leaves a half-written file with no record of what it got to**, which is strictly worse
than the failure that prompted the cancellation. What stops is *new dispatch*.

The failed task stays `active` with the failure recorded — **never `done`, never `unverified`,
never silently retried.** `unverified` would be a lie of a specific and expensive kind: it means
a gate did not run, and here one ran and failed.

### A red phase gate does not reach back into the tasks

Phase-scoped gates run **once, by the conductor, after the last wave** — which is
`verify --phase N`, the same command and the same table a person would run by hand.

**If a phase gate is red the phase does not close, and every task keeps the box its own gates
earned.** A task whose task-scoped gates all passed is `done`, and it stays `done`. The phase
gate failing is a finding about the phase, and demoting eight honest boxes to express it would
destroy eight accurate records to carry one piece of news that belongs in the handoff.

---

## 6. The aggregated handoff

One handoff, in the ordinary four parts, and **every number in it is a sum rather than a
sample**:

| Part | Carries |
|---|---|
| **What I did** | each task id and what it shipped, in one line each |
| **Commands to verify** | the exact commands, including every `runs: user` gate nobody ran |
| **Anything to check** | assumptions first, then every `DEF-#` opened and every id allocated |
| **Not completed** | failures with their **actual output**, tasks left `unverified`, and tasks never dispatched because the wave never cleared |

**Report the count and the ids, never the fraction alone.** *"7 of 9"* is a number somebody has
to turn back into work; *"7 done; 4.6 failed on `unit`; 4.8 never dispatched — its scope
intersects 4.6"* is the work itself.

**A run cut short ends with the next-session prompt, after its handoff** — a run stopped on a
red, at a blocker or a stale flow block, or by the person (`references/execute.md` §8). It names
the run again and, where a stop needs something first, the command that clears it —
`/kf:plan --goal <goal>` for a stale block. **The tracker says where the run stopped, so the
prompt never does**: the next conductor reads the boxes and recomputes from them.

> **A half-finished parallel phase with an honest tracker is recoverable; an optimistic one is
> not** — because nobody can tell which of the thirty boxes to trust, and checking them all by
> hand costs more than the phase did.

---

## 7. Flows — a route toward a goal

**A phase is where a task's number lives; a goal is what somebody wants reached, and the tasks it
needs rarely sit in one phase.** A flow is the unit that runs them, under every rule above — the
two invariants, the `Writes:` test, the barrier, the failure policy and one handoff.

### A goal, and its target set

**A goal is stored as its target tasks** — the tasks whose completion means it is reached —
beside the goal in the person's own words, and the design docs it was resolved from where there
were any. **Its target set is the targets plus every open task they depend on, transitively**;
done tasks drop out, because nothing is left to run. However the goal arrived, its targets go back
as a correction pass before anything is written (`references/asking.md` §6) — so an unclear goal
is confirmed, never guessed.

### A flow is a route, not a phase

**A flow takes tasks from any phases — single tasks from several, one whole phase, or several
whole phases — and runs them as one unit.** What each flow takes is authored, because the
grouping is a choice, as a phase's is. **Its order is generated from `Deps:` and `Writes:`**,
because an order written by hand is a second source of truth, and it rots silently.

| A flow is not | Because |
|---|---|
| **a phase** | A phase is where a task's number lives, and it never changes. A flow is chosen for a goal, crosses or contains phases freely, and changes when the goal does. |
| **the build order** | The build order orders the whole plan and stays the one order of record. A flow is a route through part of it. |
| **a wave** | A wave is one dispatchable set inside a flow; a flow runs wave after wave. |

### Proposing a grouping

Where no grouping is authored yet, `/kf:plan --goal` proposes one **from the tracker alone**, and
the person corrects it in one correction pass (*Planning a goal*, below).
`tracker.py flow --targets <ids>` prints the same proposal — as the authored table to correct,
then the block computed from it:

- **Tasks that cite the same design doc in `Read:`, or that the same amendment added, are
  proposed as one flow** — the unit somebody would review together. **Where a task fits both,
  its design doc wins**: it is what a reviewer reads to judge the work, where the amendment is
  history about when the task arrived. Where it fits two of a kind, it goes to the group whose
  ids run lower; a task sharing neither is a flow of its own.
- **A phase the goal needs whole is proposed whole** — every task it holds that is not
  cancelled is a target or something a target depends on, and one is still open.
- **The flows are listed so each one's open dependencies sit in an earlier flow or are done** —
  which the generator checks rather than trusts.

The same tracker always proposes the same grouping.

A shared reference is not a rule — nearly every task cites one, so it would join everything — but
the person may still group by one in the correction pass.

### Planning a goal — `/kf:plan --goal`

**`/kf:plan --goal <the goal>` writes a goal's file and changes no task**, so `plan`'s seam, its
design doc and its phase do not run. Everything after `--goal` is the goal as the person says it —
one design doc, several, or words alone — with no other flag and no path.

**The targets are resolved first.** A design doc resolves to the open tasks of the phase whose
brief names it and every open task whose `Read:` cites it; words resolve to the tasks they name, a
milestone or a scope tag expanded to its tasks. A goal named by its file — a path, a bare name, or
a name derived from the words that matches one in `docs/flows/` — is that goal, updated: its
targets are read again from the design docs its *From* line names, and kept where it came from
words alone, unless the request gives new ones. Two findings stop the run there:

- **Work no task covers.** Nothing is written. The work is named, and handed to `plan`'s ordinary
  mode — or to `amend`, where that seam finds a live task affected — and the goal is planned again
  once the tasks exist. One run never holds a design pass, a grouping pass and an amendment's
  consent, and no grouping is computed over tasks the person has only just seen.
- **A goal already reached** — every target done. It is said so, and a new goal is never filed. An
  existing file's one change is its status, `Reached <date>`, with its revision-log line — shown
  in the pass and written on the reply.

**Then one correction pass**, as text that ends the turn (`references/asking.md` §6): the goal in
the person's words, what it was resolved from, its targets, the file's name, its event, and the
flows — with the block computed from them. **Nothing is written before the reply.**

| In the pass | Proposed from |
|---|---|
| the file's name | the goal — a design doc's topic where it is one doc, else a short form of the words, as `FLOW-RELEASE.md`. It is also the bare name `tracker.py flow` reads |
| the event | an open deferral whose expiry matches the goal — its words, or a target that is the event, as a release task is. Matching none, the line is left out |
| the flows and their block | `tracker.py flow --targets <ids> --event <event> --date <date>`, for a goal with no file — `--event` where the row above proposes one, so the block's *Resolve first* lists the deferrals expiring at it; for one with a file, `tracker.py flow <file> --targets <ids> --date <date>`, below — the file's own *Event* line is its event |

**A reply that changes the targets brings the recomputed grouping back once more**: nobody has
seen it, and writing it would put the person's name under a grouping they never read. A reply that
corrects only the grouping is written as corrected.

**A goal with a file keeps its authored rows.** `tracker.py flow <file> --targets <ids>` brings
them to the new targets and prints the table as it would change — a line for each row struck,
dropped or placed above a kept one — then its block, and writes nothing. Tasks that left the
target set are struck from their rows, and a row they empty is dropped. **Tasks that joined are
grouped among themselves by the proposal's rule and placed: each new row goes before the first
flow that waits on one of its members, after every flow they wait on, and last only where nothing
waits** — never appended after a flow that needs it, which would be a flow waiting on a later
one. A group whose members need different places splits, each part where it fits. No row the
person made is renamed, reordered or grown unasked.

- **A new row placed above a kept one takes the next letter no row of the file has used**, and
  the pass asks: ⭐ *keep the letters* — flows run in row order, so the table now reads out of
  letter order — or *re-letter in row order*, which renames kept flows, so a prompt or a handoff
  naming a flow by its letter would mean another. The command prints both, the renaming spelled
  out.
- **Where no place holds without changing a row the person made** — a kept flow waits on a joined
  task, and the joined task waits on a task in a later kept flow — the command names the two
  flows and the task, prints each change that would hold, ⭐ first — the later flow moved above
  the earlier, or the earlier below the later; where the joined task waits on the very flow that
  waits on it, the task taken into that flow — and exits 1. **The pass stops there:** nothing is
  written until the person picks a change, or reorders the rows themselves.

**Writing** puts the authored half in the template's shape, then, between the markers, the block
`tracker.py flow <file> --date <date>` prints. **A ⚠ it prints is said at once**, to fix in the
authored half. Every write appends a revision-log line to the file **and nothing else — no task
line and no changelog entry**: no task changed, and a goal changes on its own schedule.

### Order between flows is the row order

**Flows run in the order the authored table lists them, and that row order is the only order
between flows anybody writes.** No column says what a flow runs after — it would be a second
hand-kept order, free to disagree with `Deps:`. Instead the generated block prints, for each flow,
**which earlier flows it waits on and the task that makes it wait**.

### A whole phase is taken as it stands

**A flow that takes a whole phase takes every task that phase holds that is not cancelled, as it
stands at each regeneration, and runs every open one** — a done task is marked done and never run,
so a box flipping changes no member. A task added to the phase later joins at the next
regeneration; until then the block reads stale. **A task the targets do not need is listed as
*beyond the targets* — run, never dropped silently**: taking a phase whole is a choice to run it,
and a flow that quietly ran less would make *the whole phase* shorthand rather than a promise.

### Inside a flow — waves, then chunks

A flow's tasks are laid out **in waves by layer, over every member as though none were done** —
done ones marked, never dropped — so a box flipping changes a mark and never the layout. A task
sits in the wave after the latest one that holds a task it depends on, and a task whose
dependencies all lie outside the flow — done, or in an earlier flow — sits in the first. **Each
wave goes out as chunks** — one to three tasks that share context, run by one worker: a
dependency chain, tasks whose `Writes:` intersect and so must run in sequence anyway, or tasks
sharing a `Read:` section. Chunks are generated, never authored, cut by the one function
`tracker.py wave` uses, and each is printed with the reason it was cut. **A chunk carries a task
into the wave of the dependency it is cut with**, since one worker runs both in order; each wave
is what can start once the waves before it are done. The block is the plan, not the schedule:
what a run dispatches is still `wave`'s — `wave --flow`'s — over the tasks open when it runs.

- **A chunk is startable only when every open dependency of its members lies inside it**, so no
  worker ever waits on another mid-chunk.
- **Two chunks run together only where their `Writes:` are declared and disjoint** (§3), and only
  under a mode that allows it (§4). An undeclared scope runs alone, inside a flow as everywhere.
- **A chunk runs its own tasks in sequence**, so it may hold two tasks that write one file: they
  never reach two workers at once.

The arrows say the same in one line — `a → b → { c ∥ d }`, where `→` is *in sequence* and `∥` is
*together*, drawn only where `Writes:` allow it.

### Each chunk to a worker; the starting session only conducts

A flow runs under `/kf:chunk --flow` — §4's loop, over a flow instead of a phase (*Running a
flow*, below) — and under the rule §4 states for every run of more than one chunk: **each chunk
to a worker by default, one at a time, and the session that started the run only conducts — it
never runs a task itself** (§1).

### The two membership errors

| Error | Why it cannot stand |
|---|---|
| **A flow waiting on an open task in a later flow** | The row order cannot be run as written: the flow would reach the task and wait on work scheduled after it. |
| **An open task the targets need that no flow takes** | Every flow would finish and the goal would still not be reached. |

**Both are reported by the generator, loudly, and both are fixed in the authored half** — a task
or a row moved — never by editing the generated one. Each prints with its ⚠ line and the command
exits 1, so neither a conductor nor a pipeline parses text to learn a grouping cannot run; a task
a flow or the goal names that does not exist, or is cancelled, is reported the same way.

**A task beyond the targets that waits on an open task no flow takes is a warning, not a third
error**: the goal can still be reached, but the flow will not finish what it took. It prints with
its ⚠ line and leaves the exit at 0; the fix is the same — take the task, or drop the member.

### Resolve first — and where each is recorded

**Some things stop a flow before its tasks can be done well**, and the flow file lists each under
*Resolve first*, linked to the one place it is recorded:

| Blocker | Recorded in |
|---|---|
| an open question an open task names in its `Deps:` | the open-questions register — `09`, or its section of the tracker where that is folded |
| an open deferral expiring at the event the flow file names — neither closed nor accepted | its entry in `13` |
| a gate the person runs — `runs: user` — scoped to a task, which blocks every open task; or scoped to a phase, where a flow takes that phase whole and it is still open. **Never a milestone's**: those are the release's | the gate table |
| a gate the person runs that a task opts into with its own `Gates: +<name>`, whatever the table scopes it to — it blocks that task | the gate table |
| an open task with no `Read:` | its own task line |

**The event is optional, and a flow file naming none lists no deferral.** It is written as a
deferral's expiry is — `v1 release`, `first real data` — and read as the expiry gate reads it
(`references/deferrals.md` §8), so the flow that should clear a deferral meets it before the
event rather than at it.

### The generated half is dated, and never hand-edited

**Everything derived in a flow file is one generated block**, between markers carrying the tool
and a date, as every generated block is (`references/tracker.md` §7): the waves and chunks, the
arrows, what each flow waits on, *Resolve first*, and how the flows were computed. It is
regenerated by `tracker.py flow`, never by hand, so a hand edit there is overwritten:

```
python "<the plugin's folder>/scripts/tracker.py" flow <flow file or goal> [--date DATE]
python "<the plugin's folder>/scripts/tracker.py" flow --targets <ids> [--event EVENT] [--date DATE]
```

A goal is its file's path, or a bare name — `release` reads `flows/FLOW-RELEASE.md` in the plan
set. **Both print, and neither writes**: what lands in the file is written by whoever asked, so
the one command that writes the plan stays the glyph conversion. **`--event` gives a proposal
the goal's event**, read as a file's *Event* line is, so its *Resolve first* lists the open
deferrals expiring at it; a proposal without one lists none. With a file it is refused as a
usage error: a file's *Event* line is its event.

**A block is stale when its structure moves** — a task added, cancelled or regrouped, a
dependency or a `Writes:` scope changed — and never because a box flipped, which changes only a
done mark. **A stale block is regenerated before a flow runs from it**, and `doctor` reports one,
comparing it with a fresh generation and ignoring the date and the done marks.

### Running a flow — `/kf:chunk --flow`

**A flow run takes its schedule from `wave --flow`, before every wave** — the one chunker, cut
over that flow's open tasks and computed fresh each time, so a phase run and a flow run never
drift apart. A flow is named by the letter its row starts with. The loop is §4's: `wave --flow` →
dispatch under the mode → barrier → flip boxes → recompute.

- **No flow named, every flow runs in row order, each finished before the next starts.** Each
  call cuts the first flow that still holds an open task, and names it.
- **A stale block stops the run before anything is dispatched.** `wave --flow` names the first
  line that moved, compared as `doctor` compares; the run names `/kf:plan --goal <goal>`, the one
  skill that writes flow files and shows a change in its pass, and writes nothing to the file
  itself. A grouping with a membership error stops it the same way.
- **A blocker stops the wave that would dispatch it, and no other**, so a flow's early waves
  still run: an open question in a task's `Deps:`, or a task with no `Read:`.
- **Two things on *Resolve first* never stop a run, and both are printed for the handoff.** A
  `runs: user` gate, read as *Resolve first* reads them, as in a phase run: a task carrying one
  itself — scoped to it, or opted into — lands `unverified` when its worker returns, and
  `/kf:verify` flips the box once the person runs the gate; a phase-scoped one is the phase's,
  so its tasks keep their boxes and the phase stays open until it runs (§5). And a deferral
  expiring at the goal's event: it blocks the event, which the expiry gate holds.
- **A named flow whose earlier flows still hold an open task it waits on stops before
  dispatch**, naming the task and the flow holding it. A flow whose open tasks can none of them
  start — each waiting on open work no flow takes — stops the run where it stands.
- **Phase-scoped gates run once per flow, after its last wave, for every phase whose last open
  task that flow closed** — so a run over every flow gates each phase as the flow that closes it
  ends, and a phase never closes ungated, however a flow took its tasks.

Every stop prints with its ⚠ line and exits 1, so a conductor never parses text to learn it must
stop; the command writes nothing.

### A changed goal is never an amendment

**A changed goal, or a regrouped flow, changes the authored half — the goal, its targets, or what
a flow takes — gains a revision-log line, and regenerates the rest.** No task changes, so no
amendment is owed; a new goal is a new file. A goal that needs a task the tracker lacks is a
different change: the task is added first, through the `plan` skill, and the flow computed after.

### A flow file never outranks the tracker

**The tracker stays the only place a task lives**, and its build order the only order of record
for the whole plan. A flow file is a view of one goal through it. **Where a flow file and the
tracker disagree, the flow file is stale** — it is regenerated, and the tracker is never edited
to match it.
