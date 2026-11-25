---
name: amend
description: Blend a change into a tracker that already has live, part-built work — classify every existing task, preview the whole blend as a dry run, and apply it only after approval, in a fixed order, without renumbering anything or touching a single done box.
when_to_use: Use when something changes a plan that is already being built — a meeting moved the requirements, a decision was taken, a defect was found, or a design doc touches existing tasks. Also when the user asks to update, re-plan, re-baseline or reconcile a tracker, or when plan hands over because a new phase would conflict with live work.
argument-hint: "[--rebaseline <spec>]"
disable-model-invocation: true
disallowed-tools: AskUserQuestion
---

# Amend

**Merges a change into live work.** Read `${CLAUDE_PLUGIN_ROOT}/references/amend.md` for the
routes, the blend rules by box state, the procedure and the `A-#` record;
`${CLAUDE_PLUGIN_ROOT}/references/tracker.md` for the form of a correction task.

## Nothing is written before approval

**The preview is a dry run and it is the whole point of this skill.** Emit the blend record and
the schedule delta as text, then **stop.** **Approval is a consent:** typed, naming the `A-#` the
preview proposes — never a button, a bare `yes` or a default. **`AskUserQuestion` is removed**, so
none can be offered; the removal holds only while this skill is active and clears at the person's
next message (`${CLAUDE_PLUGIN_ROOT}/references/asking.md` §5).

> **A preview leaves the repository byte-identical.** No file is touched, no id is allocated, no
> box moves. If the session ends immediately after a preview, nothing has to be undone — and
> that property is what makes it safe to ask for one on a change you are not sure about.

**Apply exactly what was previewed.** If applying reveals something the preview missed, **stop
and re-preview**: an approval is for a list of ids, not for a direction of travel.

## Stop before starting

| Check | If so |
|---|---|
| **No plan set found, or two** | **Stop.** None: there is nothing to blend into. Two: name both and ask which is live. |
| **No existing task is affected** | **This is `/kf:plan`, not `amend`.** An addition that touches nothing needs no `A-#`. |
| **Two unrelated changes arrived together** | **Two amendments, run separately.** One record covering two changes explains neither. |
| **One change, two design docs** | **One amendment.** A re-plan is a single blend however many documents describe it. |

## The procedure

1. **Read** the tracker, the affected design doc, and the decision, question and deferral
   registers. A blend written without reading the registers re-opens settled questions.
2. **Classify every existing task** — *unaffected · intent-changed · now unnecessary · now wrong
   · now blocked*. **Every task gets a verdict, `unaffected` included.**
3. **Preview, and stop.**
4. **Apply** in the fixed order: **renames → cancellations → amendments → additions → re-sort the
   build order.**
5. **Propagate** to the registers, to the doc sections touched, and to the changelog as an entry
   marked `— A-<n> applied`.

## Arriving from `plan`

A handover carries the design doc, **the classification table already built**, the proposed
tasks, the decisions and questions, and the trigger — **and none of it carries an id.** Inherit
the table rather than rebuilding it; **where you change an inherited verdict, show that in the
preview.** Two skills reaching different conclusions about one task is exactly what the preview
exists to surface.

## `--rebaseline <spec>`

The spec the plan was written against has a new version. Four steps:

1. **Diff old → new**, every changed clause becoming a `Topic | Was | Now | Effect` row.
2. **Declare the baseline change** in `00-README`'s opening blockquote. *A reader must never
   discover halfway down a file that they are reading against a dead spec.*
3. **Blend the effects** by the ordinary procedure, under **one** `A-#`.
4. **Re-check traceability both ways** — new clauses with no task, **and tasks whose clause no
   longer exists.**

> **Step 4 is the whole reason this is a separate route.** A task still faithfully implementing a
> requirement deleted two revisions ago has valid deps, a resolvable reading list, and will pass
> review — because the reviewer checks it against the plan, and the plan still says to build it.
> **Only a both-ways diff finds it.**

## What the preview must contain

- The **`A-#` heading, trigger and one-sentence statement** — the record is written before it is
  applied, not after.
- The **blend record** — `Added · Amended · Cancelled · Superseded`, **as ids**, an empty cell
  written as a dash.
- Every task that was classified, **grouped by verdict**, so the user can see what you decided
  about work you are not changing.
- The **schedule delta**, computed rather than estimated: longest chain **with its count of
  co-equal paths**, startable, **tasks newly gated** — the row nobody predicts — and the net.
  Get *after* by building the proposed tracker in a **scratch copy outside the repository** and
  running the same derived views over it, so both sides come from one implementation and the
  preview guarantee is intact. **Report a zero delta too:** it means somebody checked.
- Any decision retired, **and whether it is retired in full or in part.**

## Box states decide what is allowed

| Box | May be |
|---|---|
| `todo` | edited or cancelled |
| `active` · `unverified` | **split** — the shipped part closes with its as-built note, the rest takes a new id |
| `done` | **nothing.** The change ships as `Fix (corrects N.M)` or `Revise (supersedes N.M)` |
| `cancelled` | nothing; the number stays burned |

**Choose `Fix` versus `Revise` deliberately.** `Fix` asserts it was wrong when written and should
make someone ask *for how long?*; `Revise` asserts the world moved. Reaching for `Fix` because
the outcome is the same is how every requirement change comes to read as an engineering failure.

## Never

- **Never write anything before the user approves the preview.**
- **Never renumber, reuse or insert an id**, however much tidier the result would read.
- **Never delete a task.** Cancellation happens in place and the number stays burned.
- **Never edit a `done` box**, including its as-built note.
- **Never split one change across two `A-#` records.**
- **Never apply a partial blend.** If a step cannot be completed, stop and report — a half-applied
  amendment leaves a tracker nobody can trust, and no record saying so.

## Finish

Report: the `A-#` as written · what was added, amended, cancelled and superseded, **by id** ·
**what the change did to the longest chain and the startable set** · which registers moved.

**The schedule cost belongs in the record at the moment the change is accepted**, while the
before-state is still known. A fortnight later the graph has moved and it cannot be reconstructed.
