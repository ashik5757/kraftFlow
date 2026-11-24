# Orchestration

> **What this file is.** How one session runs a whole phase by dispatching workers — the
> conductor/worker split, the two invariants that make it safe, the `Writes:` scope that makes
> parallel writes safe, and what happens when a worker fails. Load it only when running more
> than one task at a time.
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
