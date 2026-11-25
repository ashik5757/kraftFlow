# Orchestration

> **What this file is.** How one session runs a whole phase, or a goal's flows, by dispatching
> workers — the conductor/worker split, the two invariants that make it safe, the `Writes:` scope
> that makes parallel writes safe, and what happens when a worker fails. Load it only when running
> more than one task at a time.
>
> **Sequential is the default and needs none of this.** A project that never turns concurrency
> on behaves exactly as it does today, and nothing here becomes a tax on it. The chunk loop
> itself belongs to `references/execute.md`; the gate scopes to `references/validation.md`.

---

## 1. One conductor, many workers

The tracker has always known which tasks could run at once — `Deps:` makes it a directed acyclic
graph, and the startable set is already computed. **This is the piece that acts on it.**

A session takes a phase and dispatches one worker per task. **A worker is not a new execution
model:** it runs the ordinary chunk loop on one task id, with the same resolved `Read:` list, the
same rules in force, the same gates. Everything that makes a chunk trustworthy is unchanged —
the only new thing is that several are happening at once.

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

**In sequential mode `Writes:` is optional and ignored.** A project that never parallelises
should never pay for the annotation.

---

## 4. Scheduling

```
wave = the tasks that are startable (deps closed) AND write-scope-disjoint
loop: dispatch the wave → barrier → conductor flips boxes → recompute → repeat
```

### The barrier is not an optimisation to remove

**The conductor recomputes only after every worker in the wave has returned.** It is tempting to
dispatch a replacement the moment one finishes, and it is wrong for a reason that has nothing to
do with speed: **the next wave is computed from box states, and a box state is only true after
the conductor has written it.** Recomputing mid-wave means scheduling against a tracker that is
half updated — which is the same class of error as reading a file somebody is still writing.

### What a worker returns, and what it must not do

A worker returns **a structured result, never an edit**: the task id, what was created
concretely, the test count, every gate it ran with the real numbers, anything it deliberately
left out, any correction the user made, and — on failure — the actual output rather than a
summary of it.

**Ids are requested, never taken.** A worker that needs a `DEF-#`, `D-#` or `Q-#` returns the
*entry*, unnumbered. The conductor allocates. This is the second invariant doing its only job,
and it is invisible until the day two workers each open the same number.

> **A worker's handoff is input, not output.** It is written for the conductor to aggregate, not
> for the user to read — because the moment N handoffs reach a person, **the reconciliation the
> conductor exists to do has been delegated to the one participant with the least context.**

### The three modes

| Mode | Behaviour | Pick it when |
|---|---|---|
| **`sequential`** *(default)* | one task at a time — today's behaviour, unchanged | always, until you have a reason |
| `parallel N` | **at most N workers at once**, deps and scopes respected | you know what N your machine and your patience support |
| `wave` | the whole safe set at once, barrier, recompute | you have measured, and the safe set is small |

**`N` is mandatory in `parallel N` and the mode is refused without it.** A cap that defaults to
something is a cap nobody chose.

> **`wave` is the uncapped mode, and it is the one that surprises people.** On a wide phase the
> safe set can be fifteen tasks, and fifteen concurrent agents is a real cost that nobody
> authorised by typing one word. `parallel N` is the honest default for anybody who wants
> concurrency; `wave` is what you pick after watching a phase run.

**The preference is a standing project setting, not a per-run guess** — it comes out of the
guardrails interview and lives with the other agent rules, so a project that chose `sequential`
keeps it across sessions and whoever changes it changes it on the record.

**Sequential is the default for the same reason git starts at `none` and no deploy target is
enabled: the expensive, surprising option is the one you opt into.** A dozen concurrent agents is
a real cost, and **a thirty-task phase must not become thirty agents because nobody set a cap.**

### Computing the wave

```
python "<the plugin's folder>/scripts/tracker.py" wave [--phase N]
```

It prints the dispatch list with each task's scope, and **everything held back with the reason
it was held** — an intersecting scope naming the task it collides with, or an undeclared one.
*A list of what can go is half an answer; the other half is why the rest cannot.*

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

**A tracker where no task declares a scope yields an empty wave, and the command says why** —
*sequential is the only safe schedule; that is a tracker state, not a bug.* Printing a bare
*"nothing"* would read as *nothing can start*, which is the opposite of true.

### Worktree isolation — a preference, not a default

Where the harness supports it, each worker can run in its own checkout, merged by the conductor.
**That trades scope declaration for merge conflicts** — better for tasks that genuinely must
touch shared files, worse for everything else, because a merge conflict is discovered after the
work rather than before it.

---

## 5. Failure, gates and the handoff

- **On a worker failure: finish what is in flight, dispatch nothing new, report.** The failed
  task stays `active` with the failure recorded — never `done`, never silently retried.
  **A half-finished parallel phase with an honest tracker is recoverable; an optimistic one is
  not**, because nobody can tell which of the thirty boxes to trust.
- **Task-scoped gates run per worker. Phase-scoped gates run once, by the conductor, after the
  last wave** — which is what the scope column was always describing, now with something that
  enforces it.
- **One handoff for the phase, not N.** It aggregates what each task shipped, the cumulative test
  count, everything left `unverified`, and every failure — in the ordinary four-part format.
  **The conductor is the only thing that ever talks to the user**, for the same reason it is the
  only thing that writes the tracker: one voice, one record, no reconciliation.

### *Finish in flight* means finish, not cancel

**Workers already dispatched run to completion and their results are recorded normally.** The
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

Where no grouping is authored yet, the `plan` skill proposes one **from the tracker alone**, and
the person corrects it in one correction pass:

- **Tasks that cite the same design doc in `Read:`, or that the same amendment added, are
  proposed as one flow** — the unit somebody would review together.
- **A phase the goal needs whole is proposed whole.**
- **The flows are listed so each one's open dependencies sit in an earlier flow or are done** —
  which the generator checks rather than trusts.

A shared reference is not a rule — nearly every task cites one, so it would join everything — but
the person may still group by one in the correction pass.

### Order between flows is the row order

**Flows run in the order the authored table lists them, and that row order is the only order
between flows anybody writes.** No column says what a flow runs after — it would be a second
hand-kept order, free to disagree with `Deps:`. Instead the generated block prints, for each flow,
**which earlier flows it waits on and the task that makes it wait**.

### A whole phase is taken as it stands

**A flow that takes a whole phase takes that phase's open tasks as they stand at each
regeneration, and runs all of them.** A task added to the phase later joins at the next
regeneration; until then the block reads stale. **A task the targets do not need is listed as
*beyond the targets* — run, never dropped silently**: taking a phase whole is a choice to run it,
and a flow that quietly ran less would make *the whole phase* shorthand rather than a promise.

### Inside a flow — waves, then chunks

A flow's tasks are laid out **in waves by layer**: a task sits in the wave after the latest one
that holds a task it depends on, and a task whose dependencies are all done, or in an earlier
flow, sits in the first. **Each wave goes out as chunks** — one to three tasks that share context, run
by one worker: a dependency chain, tasks whose `Writes:` intersect and so must run in sequence
anyway, or tasks sharing a `Read:` section. Chunks are generated, never authored, and each is
printed with the reason it was cut.

- **A chunk is startable only when every open dependency of its members lies inside it**, so no
  worker ever waits on another mid-chunk.
- **Two chunks run together only where their `Writes:` are declared and disjoint** (§3), and only
  under a mode that allows it (§4). An undeclared scope runs alone, inside a flow as everywhere.
- **A chunk runs its own tasks in sequence**, so it may hold two tasks that write one file: they
  never reach two workers at once.

The arrows say the same in one line — `a → b → { c ∥ d }`, where `→` is *in sequence* and `∥` is
*together*, drawn only where `Writes:` allow it.

### Each chunk to a worker; the starting session only conducts

A flow runs under the `chunk` skill's conductor loop — §4's loop, over a flow instead of a phase.
**It sends each chunk to a worker by default, one at a time, and the session that started the run
only conducts**: it reads the tracker, dispatches, flips boxes, allocates ids and talks to the
person — **it never runs a task itself.** Its context stays the conductor's, so a long run does
not exhaust it, and every chunk starts from what is written. `sequential` stays the default and
means one worker at a time; `parallel N` and `wave` keep their meanings (§4).

### The two membership errors

| Error | Why it cannot stand |
|---|---|
| **A flow waiting on an open task in a later flow** | The row order cannot be run as written: the flow would reach the task and wait on work scheduled after it. |
| **An open task the targets need that no flow takes** | Every flow would finish and the goal would still not be reached. |

**Both are reported by the generator, loudly, and both are fixed in the authored half** — a task
or a row moved — never by editing the generated one.

### Resolve first — and where each is recorded

**Some things stop a flow before its tasks can be done well**, and the flow file lists each under
*Resolve first*, linked to the one place it is recorded:

| Blocker | Recorded in |
|---|---|
| an open question a task names in its `Deps:` | the open-questions register — `09`, or its section of the tracker where that is folded |
| an open deferral expiring at the event the flow file names | its entry in `13` |
| a gate the person runs — `runs: user` | the gate table |
| a task with no `Read:` | its own task line |

**The event is optional, and a flow file naming none lists no deferral.** It is written as a
deferral's expiry is — `v1 release`, `first real data` — and read as the expiry gate reads it
(`references/deferrals.md` §8), so the flow that should clear a deferral meets it before the
event rather than at it.

### The generated half is dated, and never hand-edited

**Everything derived in a flow file is one generated block**, between markers carrying the tool
and a date, as every generated block is (`references/tracker.md` §7): the waves and chunks, the
arrows, what each flow waits on, *Resolve first*, and how the flows were computed. It is
regenerated by `tracker.py`, never by hand, so a hand edit there is overwritten. **A stale block
is regenerated before a flow runs from it** — a schedule computed from old box states dispatches
against a tracker that has moved.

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
