# The methodology core

> **What this file is.** The thesis, the source-of-truth ladder and the twelve hard invariants —
> the part of kraftFlow that every skill depends on and none may contradict. Load it when you
> need to know *what is true and who decides*. It deliberately does not carry the notation, the
> task-line grammar or the writing rules; those live in `references/notation.md`,
> `references/tracker.md` and `references/voice.md`, and **duplicating them here is how a grammar
> drifts from its parser.**

---

## 1. The thesis

**The docs directory is the authority; the code is its output.**

A fixed, numbered set of plan files answers one question each and never overlaps. One of them —
the tracker — is simultaneously the build order, the dependency graph, the per-task reading list,
the done-state, the as-built record and the changelog.

This inverts the usual relationship. In most projects the code is the truth and the docs are a
lagging description of it, which is why they rot: nothing depends on them, so nothing notices
when they are wrong. Here the plan is what work is dispatched from, so **a wrong doc produces
wrong work immediately** — and that is the property that keeps it correct.

### The property that pays for the ceremony

**A fresh agent, given only `docs/` and a task id, can implement that task correctly without
reading the rest of the codebase** — because the task line itself names its dependencies and the
exact doc sections to read.

Everything else in this methodology exists to protect that sentence. Judge any proposed change
against it: a change that makes task lines less self-contained is a regression, however tidy it
looks. The practical payoff is that context windows stay small and work stays resumable — across
sessions, across agents, and across months.

**`docs/` here means wherever the plan set lives** — the top-level directory holding
`10-PROGRESS-TRACKER.md`, found by search (`references/doc-set.md` §1) — and a path under it,
`docs/_prior/` among them, is relative to that directory.

---

## 2. The source-of-truth ladder

Conflicts between inputs resolve **by rank, deterministically** — never by whoever happens to be
reading. Every project declares its own ladder in `00-README`, in this shape:

```
1. docs/ (this plan)              <- wins over everything below
2. <the upstream spec, with its version and date>
                                  <- on a project already built, its copy in docs/_reference/
3. docs/_<OtherTeam>/             <- inbound, read-only, reconciled against
   docs/_reference/               <- the project's own documents still in force, copied in
4. the existing prototype code    <- reference scaffold only; where it disagrees, the plan wins
5. vendor / framework docs
```

> **Rank 4 is the load-bearing one.** In a prototype-based project the code is explicitly *not*
> authoritative. Without that rank the plan degrades into a description of whatever was already
> built, and loses the one thing it was for: the ability to say **"this is wrong."**

**`docs/_reference/` sits by what it holds.** A project already built brings documents of its
own, copied into the plan set rather than moved (`references/bootstrap.md` §6). **A spec copied
there is rank 2** — the line points at the copy, which is the version the plan follows — and
**any other document still in force is rank 3**, beside inbound docs. **A `Read:` may point into
it**: *still in force* means a task may read it.

### What is never authoritative

| Location | Means | Rule |
|---|---|---|
| `temp/` | Scratch — prompts, gap analyses, one-off notes. | Nothing here is authoritative. The docs supersede it explicitly, and a `Read:` may never point into it. |
| `docs/_<OtherTeam>/` | Inbound from a team whose docs you consume but do not own. | Read-only. Quoted and reconciled against, never edited. |
| `docs/_prior/` | **Your own past** — what the project used before it adopted this method, copied in and superseded. | Superseded on adoption. More dangerous than another team's docs *precisely because it is yours*, so the ladder names it as superseded and `doctor` flags any `Read:` into it. |
| `docs/_lab/` | **The lab's records** — what each running copy of the project on one machine is, and the local checks run on it. | Local to one clone, and never cited: no plan file links into it, and a `Read:` may never point into it — `doctor` reports either as an error. The lab reads the plan; the plan reads nothing of the lab. |

`docs/_reference/` is not in this table: what it holds is still in force, and the ladder ranks
it. **Where bootstrap could not tell which a document was, its copy went to `_prior/`** — a
superseded copy cannot be built on quietly, and promoting it is one move.

### The brownfield inversion

A project adopting this method against **a system already deployed and running** cannot declare
on day one that the docs are the authority, and pretending otherwise is how this methodology
fails on brownfield. The running product is ground truth and the plan is catching up, so
**authority is earned per area, in order, never declared globally:**

| State | Means | A conflict resolves to |
|---|---|---|
| `observed` | Mapped from the code and the running system; not yet verified. | **the system** |
| `mapped` | Written up, with a `Read:`-able section and an owner. | the system — but a divergence is now a *finding* |
| `planned` | Verified against observed behaviour, under gates, with tests. | **the docs** — normal rules resume |

Until every area is `planned`, the ladder's top reads:

```
1. the running system in <env>   <- ground truth for any area still `observed`
2. docs/ (this plan)             <- authoritative for areas marked `planned`
3. the repo's default branch     <- what SHOULD be running; a gap from 1 is a finding, not a fact
```

> **Rank 3 is the one people get wrong. The repo is not the system.** On a live product the
> deployed commit, the applied schema and the live config can all differ from the default branch
> — hotfixes get applied, migrations get run by hand, flags get toggled. *"We thought that was
> deployed"* is one of the most expensive sentences in software, and it is only ever caught by
> treating the branch as a claim rather than a fact.

**An area becomes `planned` only when something checked it** — never because enough words were
written about it.

---

## 3. The twelve hard invariants

Breaking one of these is a defect, not a style choice. Each states the rule and the cost of
ignoring it.

**Authority — what is true**

1. **The docs are the authority; the code is its output.** A doc that disagrees with the code is
   a defect, and it is fixed **in the same change**, not added to a list. Docs corrected later
   are docs corrected never. **Who starts the fix is where the change was made:** inside a task,
   the task, in the same change; outside one — a commit citing no task — the person, through
   `/kf:bootstrap --refresh`, and nothing else updates the docs for that work unasked. What a
   plan set does not yet hold in its shape — documents written outside it, a newer layout — is the
   person's to bring in too, through `/kf:bootstrap --restructure`.
2. **Never answer a design question silently.** A resolved choice becomes a `D-#`; an unresolved
   one becomes a `Q-#` carrying a **⭐ recommended default**, so no task is ever blocked waiting
   for an answer. A choice made in conversation and written nowhere will be re-made differently
   within the month.
3. **Stub-with-reason beats absence.** A row with nothing to say still exists, saying
   *"not applicable: <why>"* — and a numbered file not yet created still has its row in `00`'s
   table, naming its trigger or its reason. A reader must never have to wonder whether a concern
   was considered and dismissed, or simply forgotten — those two look identical and cost very
   differently.

**Identity — what things are called**

4. **Numbers are identity.** A number is never renumbered, never reused, and never inserted
   between two others. A task that belongs between `3.1` and `3.2` is numbered `3.9` and placed
   by its `Deps:`. Insertion breaks every external reference — commit messages, code comments,
   changelog entries — and buys only cosmetic tidiness.
5. **Identity is not sequence.** Ids never move; execution order lives in `## Build order` and is
   re-sorted freely. **Numeric order is not chronological order**, and a reader who assumes it is
   will implement a superseded task.
6. **Terminology before behaviour.** When a locked word changes meaning, every rename task is
   ordered ahead of every behaviour task that depends on it. A codebase where one word means two
   things for three weeks produces bugs that survive the rename.

**Evidence — what is claimed**

7. **Never flip a box without an as-built note**, and the note carries three things without
   exception: what was created, concretely; the **test count**; and in bold, **what was
   deliberately left out, with its `DEF-#`**. The third is the one people skip and the one that
   pays.
8. **No deferral without a register entry.** An as-built note that says "left out X" and cites no
   `DEF-#` is a violation. Nothing important is allowed to exist only in prose, because prose is
   not queryable and nobody can answer *"what are we exposed to right now?"* from it.
9. **A gate that did not run is not a gate that passed.** An unrunnable gate — command not found,
   a suite collecting zero tests — reports **red, never green**. A vacuous pass buys confidence it
   has not earned, and it is the most common way a pipeline lies to a team for months.

**Conduct — what the agent does**

10. **Implement only what the chunk names.** If something outside it seems necessary, **stop and
    ask** — do not start the next task, refactor adjacent code, or add anything not named. Scope
    taken silently cannot be reviewed.
11. **Never fix a past task by editing its line.** A defect becomes `Fix (corrects N.M)`; a
    changed requirement becomes `Revise (supersedes N.M)`. The distinction is not pedantry: `Fix`
    asserts something was wrong and should make someone ask *for how long?*, while `Revise`
    asserts the world moved. Conflate them and every requirement change reads as an engineering
    failure, until nobody reads the fix tasks at all.
12. **No hedging at handoff.** Either it is done and verified, or the handoff says exactly what is
    not — with real numbers on the `Checks:` line and the rule cited where a rule is the reason.
    A step that could not be completed is stated plainly, never omitted.

> **These twelve are fixed methodology content, not a register.** Nobody adds to them per
> project; they are identical everywhere this method is installed. The per-project equivalent is
> the `R-#` agent-rule set, which *is* a register and *is* added to for the life of the project.
> Keeping these two apart is what stops the invariants becoming a dumping ground.

---

## 4. Three design postures

Not invariants — these are not mechanically checkable — but they decide most arguments about how
a mechanism should be built.

- **Derive, don't duplicate.** Blocked state, dependency layers, the critical path and the
  parallel wave are *computed* from `Deps:`. A derived view can be stale-and-obviously-so; a
  hand-maintained one is stale-and-silently-so.
- **Prefer impossibility to discipline.** Where a guarantee can be made structural, make it
  structural. A skill that *cannot* edit code proves more than a skill instructed not to, and the
  proof survives pressure, fatigue and a long context window.
- **Defaults are safe, not convenient.** The expensive or surprising capability — git writes, an
  enabled deploy target, parallel execution — is always opted into. Costing one interview answer
  is cheaper than any of the failures the other default permits.

---

## 5. What this file does not cover

| For | Read |
|---|---|
| Registers, anchors, box states, scope tags | [`references/notation.md`](notation.md) |
| The task-line grammar, phases, build order, changelog | [`references/tracker.md`](tracker.md) |
| Per-file anatomy of the numbered set, when each file exists, where the registers live, stack retitling | [`references/doc-set.md`](doc-set.md) |
| The writing rules, with before/after pairs | [`references/voice.md`](voice.md) |
| The chunk loop, definition of done, the handoff format | [`references/execute.md`](execute.md) |
| Gate tables, scopes, runners, skipping | [`references/validation.md`](validation.md) |
| The blend algorithm | [`references/amend.md`](amend.md) |
| Deferral classes and the analyses | [`references/deferrals.md`](deferrals.md) |
| Git rungs, deploy targets, the run path | [`references/operations.md`](operations.md) |
| Conductor/worker split, write scopes, wave scheduling | [`references/orchestration.md`](orchestration.md) |
| Explain altitudes, challenge axes, the three verdicts | [`references/interrogate.md`](interrogate.md) |
| The agent-rule interview and lifecycle | [`references/guardrails.md`](guardrails.md) |
| How a skill asks — choice, free answer, consent, correction pass, and the picker's limits | [`references/asking.md`](asking.md) |
| The portable engineering patterns, and the failure each one prevents | [`references/patterns.md`](patterns.md) |
