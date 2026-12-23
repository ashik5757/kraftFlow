# Amend

> **What this file is.** How a change gets blended into a tracker that is already half built —
> the five routes in, the seam that keeps them apart, what may be done to a task in each box
> state, and the five-step procedure with its mandatory preview. Load it whenever a change
> touches work that already exists.
>
> The task-line *form* of a correction — how `Fix (corrects N.M)` is written — belongs to
> `references/tracker.md`; this file decides **which of the two a blend should produce.** Ids and
> retirement belong to `references/notation.md`, the chunk loop to `references/execute.md`.

---

## 1. The problem

Phase 4 is half done. A meeting moves the requirements. **Every instinctive response is wrong:**

| The instinct | What it destroys |
|---|---|
| Edit the done task lines | The as-built record — the only evidence of what was actually built, and why |
| Renumber so it reads tidily | Every external reference at once: commit messages, code comments, changelog entries |
| Start a second tracker | The single source of truth. **Now there are two, and both are partly right** |
| Append the new work and move on | Nothing visibly — which is the problem. **Stale tasks survive, and somebody dutifully implements one** |

An amendment is the alternative: **a numbered, dated, first-class record with a defined merge
procedure and a preview that stops before writing anything.**

---

## 2. Five routes in

| Route | Trigger | Who runs it | `A-#`? |
|---|---|---|---|
| **Additive** — new work, no existing task touched | a feature request; a design doc for a fresh area | `plan` appends a phase | no |
| **Amendment** — existing tasks touched, no new design doc | a meeting, a decision taken, a defect found | `amend` | yes |
| **Re-plan** — a new design doc **and** existing tasks touched | a pivot; a design doc's second revision | `plan` designs, then **hands to** `amend` | yes — **one `A-#` covers the whole blend** |
| **Re-baseline** — the upstream spec itself changed | a new version of the document the plan was written against | `amend --rebaseline` | yes |
| **Restructure** — the plan set's own shape changed | a layout newer than the one `00` declares, or documents written outside the plan | `bootstrap --restructure`, on its own preview and consent (`references/restructure.md`) | **only where it moves a task out of the tracker** — one `A-#`, however many move. An open task its target makes wrong comes here, as an amendment |

### The seam rule

**`plan` classifies before it appends, and stops the moment any existing task is affected.**

> Without that stop, `plan` quietly appends a phase 12 that contradicts the half-built phase 4;
> both survive in the tracker, both look valid, and **somebody implements the stale one.** A new
> phase that conflicts with live work is not an addition — **it is an amendment wearing an
> addition's clothes**, and the only moment it is cheap to notice is before it is written.

The classification itself is step 2 of the procedure below; it is the same step in both skills,
which is what makes the handover lossless rather than a restart.

### The classification — the step both skills run

Five verdicts, one per existing task. **Every task gets one, `unaffected` included** — a task
nobody classified and a task nobody checked are indistinguishable once the blend is applied.

| Verdict | The test | What it becomes |
|---|---|---|
| `unaffected` | the change does not alter what this task must produce | nothing — **but it is listed** |
| `intent-changed` | it still ships, differently | amended in place if `todo`; split if `active` or `unverified`; a `Revise` task if `done` |
| `now unnecessary` | the change removes the need for it | cancelled if open. **If `done`, nothing** — see below |
| `now wrong` | it would now produce something the change forbids | cancelled if open; `Fix` or `Revise` if `done` |
| `now blocked` | it now depends on something the change leaves open | its `Deps:` gains the question id, so it is **visibly** blocked |

> **A `done` task never becomes *un*done, however unnecessary it turns out to be.** The work
> exists; something was built. If it must now be removed, **that is a new task to remove it**,
> with its own box and its own evidence — not a cancellation, which asserts the work never
> happened. The two are different claims about the past, and only one of them is true.

### The handover, and why it is lossless

When `plan` stops, it hands `amend` five things:

| Handed over | Why |
|---|---|
| The design doc | the reasoning, so the blend is not re-derived from a summary |
| **The classification table** — every existing id with its verdict | this is step 2, already done. `amend` inherits it rather than rebuilding it |
| The proposed new tasks, **unnumbered** | see below |
| Decisions settled and questions opened, **also unnumbered** | same reason |
| The trigger and the one-sentence statement | the first two fields of the `A-#` record |

**Nothing arrives carrying an id, and that is the rule that makes the stop safe.** `plan` stopped
precisely because it must not write; allocating numbers on the way out would burn ids for tasks
the blend may cancel before they exist. **Only the blend allocates.**

**`amend` may change an inherited verdict, and the preview shows which ones changed.** The two
skills looking at the same task and reaching different conclusions is useful information — it is
exactly the kind of disagreement the preview exists to surface, and hiding it would make the
handover look cleaner than it was.

---

## 3. The blend rules, by box state

**What an amendment may do to a task depends entirely on what state that task is in.**

| Box | An amendment may… | Must record |
|---|---|---|
| `todo` | edit the intent, the deps or the reading list; or cancel it | `_(**Amended A-#:** <what changed>)_` appended to the line |
| `active` | **split it** — close the shipped part with an as-built note, move the remainder to a new id | both lines cite the `A-#` |
| `unverified` | the same split, and **the gates already skipped stay skipped** on the closed half | both lines cite the `A-#`; the closed half keeps its gate record unchanged |
| `done` | **nothing.** | the change ships as a **new task** — `Fix` or `Revise`, see below |
| `cancelled` | nothing. **The number stays burned** | — |

> **`active` is the only state where the change arrives mid-flight, and the split is what keeps
> the record true.** What shipped gets its as-built note; what did not gets a new number. The
> alternative — rewriting the task to describe the new intent — makes the half already built
> invisible, and it is the half most likely to surprise someone later.

**A `done` box is immovable, and that is the point.** It is a claim with evidence attached. An
amendment that could reach back and alter it would make every other `done` box in the file a
little less trustworthy, which is a price paid by the whole tracker to save one line.

### Which correction the blend produces

| It was… | The new task is | And it asserts |
|---|---|---|
| **wrong when it was written** | `Fix (corrects N.M)` | a defect existed. Belongs in a post-mortem; may imply bad data was written; **should make somebody ask *for how long?*** |
| **right then, and the world moved** | `Revise (supersedes N.M)` | an ordinary change. No defect is implied, and none should be inferred |

**The classification is the amendment's job, and it is not a formality.** Reaching for `Fix`
because the outcome is the same is how every requirement change comes to read as an engineering
failure — and once that is the house style, **nobody reads the fix tasks at all, which is where
the real defects are.**

---

## 4. The procedure — five steps, and the third one stops

1. **Read** the tracker, the affected design doc, and the decision, question and deferral
   registers. An amendment written without reading the registers re-opens settled questions.
2. **Classify every existing task** against the change: *unaffected · intent-changed · now
   unnecessary · now wrong · now blocked.* **Every task gets a verdict, including `unaffected`**
   — a task nobody classified is a task nobody checked, and the two are indistinguishable
   afterwards.
3. **Preview.** Emit the blend record and the schedule delta as a **dry run, and stop. Nothing
   is written.**
4. **Apply**, in a fixed order: **vocabulary renames → cancellations → amendments → additions →
   re-sort the build order.**
5. **Propagate** to the decision, question and deferral registers, to the doc sections the change
   touched, and to the changelog — **once**, in one of the two shapes below.

### How an application reaches the changelog

An amendment is applied in one of two shapes, and **both are specified, because both are what
`tracker.py chart` reads**:

| Shape | Written as |
|---|---|
| **An entry of its own** | `### <YYYY-MM-DD> — **A-<n> applied**: <the headline>` |
| **A bullet inside the entry of the chunk that applied it** — or of the restructure | `- **A-<n> applied:** <what moved>` |

Either way the burn-up's scope line steps at that entry, by the ids in the record's blend table
(§6; `references/tracker.md` §7). So **`lint` checks the three things a machine can be sure of:
the application names an `A-#` record that exists, that record carries a blend table with at
least one row, and the amendment is applied once.** A header with no row steps nothing, so it
counts as no table; an amendment that moved nothing writes a row of dashes. A mention of `A-<n>`
in prose is not an application, and neither shape reads one.

### Why the apply order is fixed

- **Renames first**, because *terminology before behaviour*: a codebase where one word means two
  things for three weeks produces bugs that survive the rename.
- **Cancellations before additions**, so the new tasks are written against the set that will
  actually exist rather than against one that is about to shrink.
- **Re-sort last**, because build order is derived. Sorting before the set is final produces an
  order for a graph that never existed.

### The schedule delta — computed, never estimated

The preview carries four rows, and **each one answers a question the task count cannot**:

| Row | Before → After | What it actually tells you |
|---|---|---|
| **Longest chain** | `14 → 16`, with the **count of co-equal chains** | whether the end moved. Report the count: *shortening one of four changes nothing until the others move* |
| **Startable now** | `3 → 1` | whether anybody can begin this morning |
| **Newly gated** | ids, or `—` | work that could start before this amendment and cannot now |
| **Net** | `+4, −1 cancelled, 1 superseded. Net +3` | the size of the change, which is the only row people estimate correctly |

> **The row that matters most is almost never the task count.** An amendment adding ten tasks
> *off* the longest chain costs a great deal of work and no time; one adding a single task *onto*
> it moves the end date. **Those two are identical as `+10` and `+1`, and opposite as a delta** —
> which is the entire reason this is computed rather than described.

**`Newly gated` is the row nobody predicts.** Pointing an existing task's `Deps:` at a new task
strands work that was startable this morning, and the effect is invisible in the blend record —
it shows up as *amended deps*, which reads like an edit rather than a stoppage.

**A zero delta is still reported.** *"longest chain 14 → 14 · startable 1 → 1"* is a finding:
this amendment did not move the schedule, somebody checked, and the next reader does not have to.

#### How *after* is computed without writing anything

**Build the proposed tracker in a scratch copy outside the repository and run the same derived
views over it.** The before-numbers come from the real plan set; the after-numbers come from a
throwaway one. Nothing in the repository is touched, so the preview guarantee is intact — and
the two sides of the comparison are produced by **one implementation**, which is what stops the
after-figure from being a guess dressed as a number.

**A proposed id in a preview is not an allocated one.** Only the apply step allocates, so a
blend that changes before approval moves its proposals, and nothing is burned by a preview that
was never accepted.

### The preview is the artifact, not a formality

**Approval is a consent** (`references/asking.md` §5): typed, naming the `A-#` the preview
proposes, so it cannot be given without the preview having been read. Never a picker button —
the dialog can hide the very preview it would approve — and never a bare `yes`, a default, or a
reply that merely carries on.

**Apply exactly what was previewed.** If applying reveals something the preview missed — a task
whose classification was wrong, a dependency nobody saw — **stop and re-preview.**

> **An approval is for a list of ids, not for a direction of travel.** The user who approved
> agreed to *these* cancellations and *that* new phase. Quietly extending the blend because the
> extension is obviously necessary converts a reviewed change into an unreviewed one, and it does
> it at the exact moment everybody has stopped paying attention.

---

## 5. What an amendment never does

| Never | Because |
|---|---|
| Renumber anything | Ids are identity. Insertion and reuse break every external reference |
| Delete a task | Cancellation is `cancelled`, in place, with the number burned |
| Touch a `done` box | It is a claim with evidence; a new task carries the change |
| Apply without a preview | The preview *is* the review. Skipping it means nobody reviewed the blend |
| Split one change across two `A-#` records | A re-plan is **one** amendment. Two records of one change means neither is the whole story |

---

## 6. The `A-#` record

One record per amendment, written **before it is applied** — the preview and the record are the
same document, which is what makes the preview worth reading.

| Field | Holds | Why it is a field |
|---|---|---|
| **Heading** | `A-<n> — <the change in five words>` + anchor + **absolute date** | A relative date in a register is unreadable within the month |
| **Trigger** | what caused it, and its source | *"We changed our minds"* and *"the client changed the spec"* produce the same tasks and need very different follow-up |
| **In one sentence** | what is now true that was not | If it does not fit one sentence it is probably two amendments |
| **Blend record** | `Added · Amended · Cancelled · Superseded`, **as ids** | The one table that answers *"what did this actually do?"* — and the only one a tool can check |
| **Decisions** | new, retired, **partially retired** | A half-retired decision recorded as fully retired destroys the half still carrying weight |
| **Vocabulary** | any word that moved, and the rename task | The hook for *terminology before behaviour* — it is where the ordering constraint becomes visible |
| **Docs touched** | the sections, not the files | A file name sends the next reader to re-read everything |
| **Deferrals** | opened and closed | An amendment is the commonest moment for both, and the commonest moment to forget |
| **Schedule delta** | startable, longest chain, newly gated tasks | **What saying yes cost** |
| **Cost** | +added, −cancelled, superseded, net | The one-line version of the row above |

**Every cell is ids, never prose about ids**, and an empty cell is a dash rather than a blank —
a blank reads as unfinished, and six months later nobody can tell *nothing was cancelled* from
*nobody filled this in.*

> **The schedule delta is the field people skip and the one they most want later.** It belongs in
> the record at the moment the change is accepted, while the before-state is still known. A
> fortnight afterwards it cannot be reconstructed — the graph has moved — so the honest options
> are *write it now* or *never know*.

**A withdrawn amendment keeps its number** and says it was withdrawn, with what was done instead.
Deleting it leaves a gap in the sequence that nobody can explain, and the next reader assumes a
mistake.

---

## 7. Re-baselining — when the spec itself gets a new version

**The largest blend there is: the document the whole plan was written against has been
superseded.** Four steps, and the fourth is the one that pays.

1. **Diff old → new.** Every changed clause becomes a row in the traceability delta table:
   `Topic | Was | Now | Effect`. **The `Effect` column is the only one that produces work** — the
   other three are what make the effect reviewable.
2. **Declare the baseline change** in `00-README`'s opening blockquote: *"v3 supersedes v2;
   sections 4 and 7 of this plan were written against v2; the delta is in the traceability
   table."* **A reader must never discover halfway down a file that they are reading against a
   dead spec**, and that blockquote exists for exactly this moment.
3. **Blend the effects** by the ordinary procedure — classify, preview, apply, propagate —
   **under a single `A-#`.** A re-baseline is one amendment however many clauses moved.
4. **Re-check traceability in both directions.**

### Step 4 is why this is its own route

Every other check in this system runs forward: *does each task have valid deps, a resolvable
reading list, a gate record?* **A task still faithfully implementing a requirement that was
deleted two revisions ago passes all of them.** It has valid deps. Its `Read:` list resolves. It
will pass review, because the reviewer is checking it against the plan, and the plan still says
to build it.

So the re-check runs **both ways**:

| Direction | Finds | Becomes |
|---|---|---|
| **New clause → task** | a requirement nobody has planned for | new tasks, in the same blend |
| **Task → clause** | a task whose clause **no longer exists in the new spec** | a classification — usually `now unnecessary`, occasionally `now wrong` |

> **The second direction is the one that only a re-baseline performs, and the only one that finds
> work being done for a reason that stopped existing.** Nobody notices it from inside the task:
> the task is correct, well-specified and traceable. It is simply obsolete, and obsolescence is
> invisible to every check that starts from the plan.

**Where a task's clause is gone, say so explicitly in the blend record** rather than quietly
cancelling it. *"4.7 cancelled — clause 3.2.1 removed in v3"* is a sentence somebody can argue
with; a cancelled box with no reason is one they can only accept.

