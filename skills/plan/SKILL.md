---
name: plan
description: Design one large change against an existing kraftFlow plan set — produce a PLAN-<TOPIC> design doc, register the decisions and open questions it creates, update the vocabulary lock if a word moved, and append a new tracker phase whose tasks carry full Deps and Read annotations. With --goal, lay out the route to a goal instead — its target tasks, and the flows that reach them, written to the plan set's flows/ directory.
when_to_use: Use when a change is too large to execute directly as a chunk — a new subsystem, a pivot, an inbound requirement, a meeting that changed the shape of things. Use when the user asks to plan a feature, design a change, write a design doc, or add a phase to the tracker. Use with --goal when the user names something they want reached — a release, a design doc's work, a milestone — and wants the tasks it needs grouped into flows.
argument-hint: "<TOPIC> | --goal <the goal>"
disable-model-invocation: true
---

# Plan a change

**Designs one large change and lands it as a new phase** — or, with `--goal`, lays out the route
to a goal (*Goal mode*, at the end). Read
`${CLAUDE_PLUGIN_ROOT}/references/tracker.md` for the task-line grammar,
`${CLAUDE_PLUGIN_ROOT}/references/doc-set.md` for what belongs where, and
`${CLAUDE_PLUGIN_ROOT}/references/voice.md` before writing prose.

## The seam — check this before writing anything

**Classify every existing task against the change first** — *unaffected · intent-changed · now
unnecessary · now wrong · now blocked* — using the verdict tests in
`${CLAUDE_PLUGIN_ROOT}/references/amend.md`. **Every task gets a verdict, `unaffected` included.**

> **The moment any task is anything but `unaffected`, stop and hand to `/kf:amend`.** A new
> phase that contradicts half-built work is not an addition — it is an amendment wearing an
> addition's clothes. Append it anyway and both survive in the tracker, and somebody implements
> the stale one.

`plan` appends. It never edits, cancels or renumbers an existing task.

**The handover carries five things, and none of them carries an id:** the design doc, the
classification table, the proposed tasks, the decisions and questions, and the trigger with its
one-sentence statement. **`plan` stopped because it must not write — allocating numbers on the
way out would burn ids for tasks the blend may cancel before they exist.** Only the blend
allocates.

## What you produce

| Artifact | Holds |
|---|---|
| `docs/plans/PLAN-<TOPIC>.md` — `docs/` meaning wherever the plan set lives | the design, from `${CLAUDE_PLUGIN_ROOT}/templates/docs/plans/PLAN-TOPIC.md` |
| New `D-#` entries | every choice this change settles |
| New `Q-#` / `QS-#` entries | every choice it leaves open — **each with a ⭐ default** |
| `01 §4.1` updates | only if a locked word moved meaning |
| A new tracker phase | tasks with `Deps:` and `Read:` on every line |
| A changelog entry | headed `**Phase <N> planned**` — the phase's only dated record |
| `docs/flows/FLOW-<GOAL>.md`, with `--goal` — and nothing above | a goal's targets and the flows that reach them, from `${CLAUDE_PLUGIN_ROOT}/templates/docs/flows/FLOW-GOAL.md` |

## Order of work

1. **Write the design doc first.** The opening blockquote is the whole document in one screen —
   scenario, short answer, the load-bearing enabling fact, **what does not change**. If it does
   not fit one screen, this is two changes.
2. **Lock terminology before anything else** (§1 of the doc). A design argued in unpinned words
   produces agreement that evaporates on contact with code.
3. **Name the latent defects** (§3), each titled by severity, and **say explicitly which fail
   silently.** If the change decides who owns a piece of state, which way a dependency points,
   whether a write path is single or whether a slow path is *accepted, not finished*, load
   `${CLAUDE_PLUGIN_ROOT}/references/patterns.md` now — for the failure each choice prevents,
   silent or loud, and the numbered file that records it.
4. **Register the decisions and questions** — in `08` and `09`, or their folded sections.
5. **Sequence by letters** in the doc (A→G), not by task ids. A design doc must never pre-empt
   the numbering.
6. **Convert the sequence into tasks last**, allocating ids from the next free number in the
   phase. **Never guess an id; never reuse one.**

## Writing the tasks

- Every line carries `Deps:` and `Read:`. **`Read:` is the payload** — three or four anchored
  sections, not a file list. Lean on the tracker's *assumed for every task* block.
- **A task blocked on an unanswered question names that question in `Deps:`**, so it is visibly
  blocked rather than quietly guessed at.
- **Terminology before behaviour.** If a locked word moved, every rename task is ordered ahead of
  every behaviour task that depends on it — and the build order shows it.
- Re-derive `## Build order` after appending. State the reason for any divergence from numeric
  order.

## Rules

- **Never answer a design question silently.** Resolved → `D-#`. Unresolved → `Q-#` with a ⭐
  default, so the phase is startable regardless. Put to the user, it is a choice asked as
  `${CLAUDE_PLUGIN_ROOT}/references/asking.md` says — and **unanswered, it is that `Q-#`**, never
  a `D-#`.
- **Record rejected alternatives inside the decision they lost to**, with the axis they lose on.
  They get no register of their own — if you cannot find one by reading the decision it argues
  against, it is filed wrong.
- **Write no code.** This skill designs and schedules; `/kf:chunk` executes.
- **One `PLAN-` doc per change**, carrying a status line: `Active` · `Shipped in phase N` ·
  `Superseded by <doc>`.

## Finish

**Append the changelog entry, headed exactly
`### <YYYY-MM-DD> — **Phase <N> planned**: <the headline>`**, one phase per entry
(`${CLAUDE_PLUGIN_ROOT}/references/tracker.md` §8). `plan` writes no amendment, so this heading is
the only record of when the phase arrived, and the burn-up steps its scope at this entry. Leave it
out and the phase is drawn as present from before the changelog began — the scope line runs high
at every earlier point, and nothing says so.

Then hand off with: the doc written, the ids allocated (decisions, questions, tasks), the new
phase's position in the build order, **and what this change did to the longest chain** — the
schedule cost of a change belongs at the moment it is accepted, not a fortnight later.

## Goal mode — `--goal <the goal>`

**Lays out the route to a goal and changes no task**, so the seam, the design doc, the phase and
the changelog entry above do not apply. The goal is everything after `--goal`, as the person says
it — design docs or words. Follow `${CLAUDE_PLUGIN_ROOT}/references/orchestration.md` §7.

1. **Resolve the targets.** **Work no task covers stops here, nothing written** — named, and
   handed to `/kf:plan <TOPIC>` or `/kf:amend`. **A goal already reached** is said so and never
   filed; one with a file is marked `Reached <date>`, through the pass.
2. **Propose** — for a new goal, with `--event` only where the pass proposes one, run
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" flow --targets <ids> --event <event> --date <today>`;
   for a goal with a file, `flow <file> --targets <ids> --date <today>`. **Its exit 1 stops the pass.**
3. **One correction pass, as text that ends the turn** — the targets, the file's name, the event, the
   flows and block; a row above a kept one asks ⭐ keep the letters or re-letter; a stop gives its moves.
   **A reply that moves the targets brings the grouping back once more.** Nothing is written before it.
4. **Write** `docs/flows/FLOW-<GOAL>.md`, then the block `tracker.py flow <file> --date <today>`
   prints, and say any ⚠ at once. Every write adds a revision-log line to the file, and nothing
   else. Hand off with the file, its flows in order, and what it lists under *Resolve first*.
