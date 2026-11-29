# Execute

> **What this file is.** How one chunk of work actually runs — the loop, the definition of done
> it is judged against, the four-part handoff that closes it, and the next-session prompt a
> session ends with when its run is not done. Load it before implementing anything against a
> tracker.
>
> It owns the *procedure*. The task-line grammar and the as-built note's parts belong to
> `references/tracker.md`; the rules in force and their scopes to `references/guardrails.md`; the
> gate table, its columns and what "green" means to `references/validation.md`. **Restating any
> of them here is how a procedure drifts from the thing it is procedure for.**

---

## 1. The loop

```
/kf:chunk 3.1 3.2        [+ an optional RULES: block for this chunk only]
  → resolve the Read: lists → read exactly those sections, and nothing else
  → load the rules in force: global R-# + phase R-#@N + this chunk's ad-hoc rules
  → implement only what the tasks name; anything else → stop and ask
  → run every validation gate matching these tasks — the default, not a step to remember
      · every required gate green     → the box flips to done
      · --no-verify "<reason>" given  → the box flips to unverified, and the note says which
                                        gates were skipped and why, verbatim
      · a required gate red           → the box stays active; report the real output
  → flip the box and write the as-built note in the same edit
  → open a DEF-# for anything deliberately left out
  → append a changelog entry ending in a Checks: line with real numbers
  → where the git rung lets the agent commit: commit, the message ending in a Tasks: trailer
  → hand off in four parts
  → if the user corrected you during the chunk, offer once to make it a durable R-#
```

**The order is load-bearing, not stylistic.** Reading before implementing is what keeps the chunk
small; gates before the box is what keeps the box honest; the box and the note in one edit is
what keeps a claim from ever existing without its evidence.

**Where the git rung lets the agent commit** — `worktree` and above, `references/operations.md`
§2 — **the message ends with a `Tasks:` trailer naming the tasks the commit implements**, as its
last paragraph: `Tasks: 3.1, 3.2`. It is the only citation `doctor`'s commit cross-check reads, so
an id anywhere else in the message is prose. Below that rung the person commits, and the trailer
is theirs to write.

---

## 2. One to three task ids

**A chunk is one to three tasks.** Not a phase, not "everything in the file I happen to have
open."

| Why not more | |
|---|---|
| **The handoff stops being readable.** | A seven-task handoff is a changelog, and a changelog is skimmed. The review that was supposed to happen does not. |
| **Scope becomes unreviewable.** | With three tasks a reader can hold what was asked for and check what arrived. With ten, they check the diff compiles. |
| **A failure takes the whole chunk down with it.** | One red gate in task six means six tasks' worth of work reported at once, none of it closeable. |

**Where two tasks genuinely cannot be separated, say so and do both** — the limit is about what a
person can review, not a quota.

---

## 3. Read exactly what the task names

Resolve the `Read:` annotation and read those sections. **Not the files they live in — the
sections.** The property this whole method exists to produce is that *a fresh agent, given only
`docs/` and a task id, can implement that task correctly without reading the rest of the
codebase*, and a chunk that opens five files out of curiosity has already spent the budget that
property buys. **`docs/` here means wherever the plan set lives** — the top-level directory
holding `10-PROGRESS-TRACKER.md`.

**What is assumed for every task is stated once in the tracker and is not in any `Read:` list.**
Read it once per session, not once per task.

> **A `Read:` list long enough to feel like homework is a `Read:` list that gets skipped**, and
> the skip is invisible — the work still happens, just with less context than the plan promised.
> Three or four entries is the working size. More than that usually means the shared assumptions
> are not being carried.

---

## 4. The rules in force

Three scopes stack, and **all three load before the first line is written**:

| Scope | Comes from | Lives for |
|---|---|---|
| **Global** `R-#` | the project's rule file | until retired |
| **Phase** `R-#@<n>` | the opening brief of the phase these tasks sit in | that phase |
| **Chunk** — unnumbered | the `RULES:` block of this prompt | this chunk |

Adding, superseding and retiring them belongs to `references/guardrails.md`. What belongs here is
**loading them, citing them, and offering to keep one.**

> **Load them before the first line is written, not after the last one.** A rule discovered at
> handoff is a rule that was already broken — and the agent is then choosing between reporting a
> violation and quietly redoing the work. **That is not a choice anybody should be handed**, and
> one read at the top of the loop avoids it entirely.

### The ad-hoc `RULES:` block

```markdown
RULES:
- Don't touch the serializer, I have it open.
- Prefer the existing helper over a new one, even where it is uglier.
```

**Unnumbered and undurable by design** — it expires when the chunk does. A chunk rule the user
wants to keep is promoted deliberately; it is never inherited by the next chunk because nobody
cleared it.

### Citing a rule in *Not completed*

```markdown
**Not completed** — the integration test is not written: **R-7** forbids touching the live datastore.
```

**Cite the number, not the sentiment.** *"I didn't want to touch production"* is an opinion;
`R-7` is something the user wrote, can look up, and can change. **A rule that keeps appearing in
*Not completed* is a rule costing more than it saves** — and because it is numbered, that is
visible rather than merely felt.

### The correction offer — once, at handoff, defaulting to no

If the user corrected you during the chunk — *"don't do that again"*, *"use the other helper"* —
**offer exactly once, at handoff, to make it durable:**

> You asked me not to <X>. Shall I keep that as a rule? *(⭐ no · global · this phase only)*

It is a choice, asked as `references/asking.md` §3 says — the ⭐ first, through the picker where
there is one. Three properties, each load-bearing:

- **Once.** Asked after every correction it becomes noise, and noise is declined reflexively. A
  question in return is explained and the same offer made again, which is still once.
- **At handoff**, never mid-correction. Interrupting a correction to ask about process is how an
  agent reads as obtuse at the exact moment it is being told it was wrong.
- **Default no**, and **a declined offer leaves no residue** — no note, no *considered and
  rejected* line. The user declined a rule, not a record of having been asked.

> **This is the most common origin of a rule by a wide margin, and the one an interview cannot
> reach.** Without the offer the same correction is issued every session, the user concludes the
> methodology does not stick, and **they are right** — nothing in the system was ever going to
> remember.

---

## 5. Implement only what the chunk names

If something outside the chunk seems necessary — a refactor of code you are touching, a fix to an
adjacent bug, the next task because it is obviously ten minutes — **stop and ask.**

> **Scope taken silently cannot be reviewed.** The reviewer compares the diff against the task
> they approved; work that is not in that task is work nobody agreed to and nobody checks. The
> cost of asking is one message. The cost of not asking is paid later, by someone who does not
> know the change is there.

This is also what makes a `Deps:` graph mean anything. A chunk that quietly implements half of
task 4.7 leaves 4.7 open, startable and wrong.

---

## 6. Gates, and the three outcomes

**Every gate matching the task runs, by default.** Matching is **computed, not chosen**: every
row of the project's gate table whose `Scope` covers this work, plus anything the task's `Gates:`
annotation names. What the columns mean belongs to `references/validation.md`; what belongs here
is what each outcome does to the box:

| Outcome | Box | What the record says |
|---|---|---|
| Every **required** gate green | `done` | the gates that ran, with real numbers |
| Gates skipped under `--no-verify "<reason>"` | `unverified` | **which** gates were skipped, and the reason verbatim |
| A required gate **red** | stays `active` | the failing gate and its **actual output**, not a summary |

> **`unverified` and red are not the same state, and conflating them is the mistake that costs.**
> `unverified` means a gate did not run. Red means it ran and failed. A red task parked as
> `unverified` disappears into the awaiting-verification queue, where it reads as *waiting on a
> test run* rather than *known broken* — and the difference is invisible to everyone who was not
> in the room.

**An unrunnable gate is red.** A command that is not found, or a suite that collects nothing, has
not passed.

### `--no-verify "<reason>"`

**The reason is mandatory and the flag is refused without one.** Beyond skipping, it does three
things:

1. The task lands **`unverified`, not `done`.** Unverified is not done, and the tracker says so
   in the one place everybody looks.
2. The as-built note records **which gates were skipped, and the reason verbatim** — not
   paraphrased, because the paraphrase is always more reasonable than the original — in the
   marked form `**Gates skipped:** <names> — <reason>`, which is what makes the record findable
   rather than merely present.
3. The task joins the standing **awaiting verification** list, so it cannot quietly age.

> **This is the honest version of something people do anyway.** Everyone occasionally ships a
> chunk without running the slow suite. **The failure is not the skip — it is the skip that
> leaves no trace and gets marked done.** Make the escape hatch first-class, cheap, and
> impossible to confuse with a verified task, and it stops being a problem.

**A gate that ran and failed cannot be skipped retroactively.** `--no-verify` selects gates *not
to run*; it has no power over results that already exist. A red gate re-labelled as skipped is
the one move that would make this whole mechanism worthless, because it converts a known failure
into a pending one — and pending is what the awaiting-verification list is for.

---

## 7. The definition of done

Per task, every task:

1. **Implement only what the task names.** Anything outside it → stop and ask. **Anything the
   task adds that runs is wired into the declared run path (`15 §1`) in the same change, or the
   task is not done.**
2. **Run every validation gate matching the task.**
3. **Flip the box — and never without an as-built note.**
4. **Write the as-built note**, carrying its three mandatory parts (`references/tracker.md`).
5. **Append a changelog entry** ending in a `Checks:` line with real numbers.
6. **Hand off in four parts.**

**Steps 3 and 4 are one edit, not two.** Between them lies a file that claims work is complete
and offers no evidence — and that is the exact state the as-built note exists to make
impossible. A window that small sounds harmless right up until the session ends inside it.

> **A task is not done because the code works.** It is done when the evidence that it works
> exists in the place the next person will look. Those are different achievements, and only one
> of them survives the week.

**Nothing deliberately left out ships without a `DEF-#`.** An as-built note saying *"left out X"*
and citing no register entry is a violation, not a shortcut — prose is not queryable, and nobody
can answer *"what are we exposed to right now?"* from a hundred as-built notes.

---

## 8. The handoff — four parts, in this order

```markdown
**What I did** — <the change>, covering tasks <ids>.
**Commands to run/verify** — `<exact command>` → <what a good result looks like>.
**Anything to check** — <assumptions> · <open questions> · <spots to look at>.
**Not completed** — <plainly, citing the R-# where a rule is the reason, or "nothing">.
```

- **What I did** names task ids, not a narrative. The ids are what the reader can look up.
- **Commands** are exact and runnable, each with its expected result. *"Run the tests"* is not a
  command, it is a suggestion.
- **Anything to check** is where an assumption goes — the thing you decided without being told,
  which is usually the only part of the handoff worth a reviewer's full attention.
- **Not completed** is mandatory, and says **`nothing`** when nothing was left. An absent section
  reads as *nothing was left out*, which is a claim; make the claim deliberately or state the
  gap.

### No hedging

Either it is done and verified, or the handoff says exactly what is not. **A step that could not
be completed is stated plainly, never omitted and never softened into *mostly*.** The `Checks:`
line carries real numbers for the same reason: *"tests pass"* is a sentence anybody can write
without running anything, and **"42 passed, 2 skipped" is not.**

> **Hedging is not politeness, it is cost transfer.** It moves the work of finding out what
> actually happened from the person who already knows to the person who does not.

### The next-session prompt — when the run is not done

**A session that ends before its run is done ends with the prompt the next session starts
from**, beside the handoff and after it:

- **a preflight**, which never starts its run (`references/preflight.md` §6);
- **a validation that recorded anything**, whose records nothing has checked yet;
- **a run cut short** — a conductor stopped on a red, a blocker or a stale flow block, or a
  session that ran out before its last chunk;
- **a check refused in the session it would check** — a preflight's validation, or a review of
  code, invoked where the work it judges was done.

**It is not a handoff.** The handoff reports to the person what happened; the prompt is what the
next session is told to do. Two jobs, two names — so neither is ever read as the other.

| Form | When | Writes |
|---|---|---|
| **In the reply** ⭐ | by default, every time | nothing |
| **A file** — `temp/handoff/<YYYY-MM-DD>-<run>.md` | only when the person asks: a prompt that must outlive its session | the file; and `/temp/` added to `.git/info/exclude` where git does not already ignore `temp/` — **never to `.gitignore`** |

`<run>` is the run as a slug — `phase-4`, `flow-release-b`, `4.2-4.3`. **The exclusion goes in
`.git/info/exclude` because a published `.gitignore` names what it hides**, and `temp/` is
scratch nobody else needs ignored (`references/method.md` §2). `git check-ignore -q temp/` says
whether git already ignores it; where it does, nothing is added.

**Either form carries only ids and commands that resolve in the plan set** — the run, the task
ids, the register ids a preflight recorded, the changelog entry it wrote, and the commands in the
order they run. **Never a decision, a finding or a state the plan set does not hold.** A prompt
carrying one is a second record of the project, and the two drift the first time somebody edits
one; a prompt that holds only what the plan set holds is a view of the record, so deleting it
loses nothing. **Where the next session needs something the plan set does not say, it is recorded
there first** — a `D-#`, a `Q-#`, an as-built note — and the prompt names its id.

**It tells the next session to read the tracker first**, because the tracker says where every task
the prompt names stands, and the prompt never does. Its shape is
`templates/prompts/next-session.md`:

```
Read docs/10-PROGRESS-TRACKER.md first: it says where every task below stands.
Then run, in order:

/kf:preflight --validate --phase 4
/kf:chunk --phase 4

The run: --phase 4 — tasks 4.1, 4.2, 4.3. Recorded for it: D-<n>, D-<n>, Q-<n>, under the
changelog entry headed "<YYYY-MM-DD> — Preflight of `--phase 4`".
```

---

## 9. What a chunk never does

| Never | Because |
|---|---|
| Edit a past task's line to fix it | A defect becomes `Fix (corrects N.M)`, a changed requirement `Revise (supersedes N.M)` — the two assert different things about history |
| Renumber, reuse or insert a task id | Every external reference breaks at once, and it buys only tidiness |
| Answer a design question silently | It becomes a `D-#`, or a `Q-#` with a ⭐ default so nothing blocks |
| Start the next task because it is small | That is the whole of §5, and *small* is how every scope creep begins |
| Flip a box on a gate that was skipped | A skip is not a pass, and the one place it would be invisible is the box |
| Carry a chunk rule into the next chunk | It expired with the chunk. Promotion is deliberate (§4), never inheritance |
