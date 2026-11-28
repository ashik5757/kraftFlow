---
name: challenge
description: Put a decision, phase or task under pressure against the plan's own record — restating its position from the docs, comparing it to an alternative on six fixed axes, checking whether its rationale has since been retired, and always saying one of three verdicts, writing only what the person adopts or asks to have recorded. Validation and comparison are the same act, so the output is the same either way.
when_to_use: Use when the user questions whether a decision is right or still right, proposes an alternative approach, asks to compare their way against the plan's, or wants a choice stress-tested before committing to it. Also before a milestone sign-off, when a rationale may have gone stale.
argument-hint: "<target> [--with \"<alternative>\"] [--as <role>] | --sweep"
disallowed-tools: Write, NotebookEdit
---

# Challenge

**Says a verdict on every challenge; writes only what the person decides.** Read
`${CLAUDE_PLUGIN_ROOT}/references/interrogate.md` §3 for the procedure, the axes and the verdicts;
`${CLAUDE_PLUGIN_ROOT}/references/patterns.md` for sixteen constraints on the system being built,
to argue from; `${CLAUDE_PLUGIN_ROOT}/references/amend.md` §2 when an adoption moves a task line.

**Two entry forms, one mechanism:** *is this still the right call?* and *here is my alternative.*
**Validation is comparison against an unnamed alternative; comparison is validation against a
named one.** One act, one format, one record — two challenges a year apart read against each other.

## The procedure

1. **Restate the plan's position from the docs, in its own terms** — the decision, its rationale,
   what it retired, what it interacts with. **Never from memory, never from the code.**
2. **State the alternative** — the user's, or when none is given, **the strongest one the plan
   did not take.**
3. **Compare on the six axes.**
4. **Check staleness.**
5. **Say the verdict — and write nothing yet.**

**Step 1 is the one that gets skipped** — and a decision restated from memory is a weaker one,
**which makes the alternative look better than it is**: the comparison was decided before it began.

## The six axes

| Axis | The question |
|---|---|
| **Correctness** | What fails — and **is the failure silent?** |
| **Blast radius** | Which tasks, docs and decisions change |
| **Reversibility** | Can we switch later, and at what cost |
| **Invariants** | Does it break anything the plan declared as one |
| **Cost** | Now, versus later |
| **Impossibility** | What does each make **impossible by construction** rather than by discipline |

**They are fixed so that two comparisons a month apart are comparable and the answer is not a
mood.** Score every axis, including the ones where the two options tie — *an axis nobody scored
and an axis that tied look identical afterwards.*

**Correctness asks *is it silent*:** a failure that announces itself and one that produces a
plausible wrong answer are **not comparable on "both can fail"**. **Impossibility is the axis
nobody brings unprompted and the one that most often settles it** — what each makes *unavailable*.

## Staleness — check it before arguing

Three questions, all answerable from the registers, and **all cheaper than the comparison**:

- Has the rationale been **retired by a later decision**, in full or in part?
- Did an open question it assumed **resolve the other way**?
- Has a **standing assumption flipped** since it was written?

> **A decision does not become wrong by aging, but because something it rested on moved** —
> checkable rather than arguable, which is why this runs before step 3 is worth doing.

## The three verdicts — always said, written only on the person's word

| Verdict | Asked | Written |
|---|---|---|
| **Upheld** | **nothing** — the person forces the alternative by saying so | nothing; **on request**, a `Rejected alternatives` entry |
| **Overturned** | **one choice: ⭐ adopt the alternative · keep the decision** | adopted, its record; kept, nothing — on request, the entry |
| **Undecided** | **the call, as a choice**, ⭐ the recommendation | adopted, its record; kept, the entry; unanswered, a `Q-#` with its ⭐ |

**An adopted or forced alternative is a decision:** its open questions first, ⭐ first, four a
round — unanswered, a `Q-#` with its ⭐ — then its record, a new `D-#` and the old one marked
retired where it stands. **Its blast radius moving no task line, write it yourself; moving one,
hand the comparison, the answers and the unnumbered decision to `/kf:amend`**, which previews.

**The entry:** the alternative **in its own best terms**, who raised it and the date, **which axis
it loses on** — or the person's call — what it wins on, and **what would reopen it**. **No new
register:** it is part of the decision it lost to, which **graduates to a section of its own**.

**`Undecided` is a real verdict, not a failure to reach one** — said, put to the person with a
default, findable later. **The failure this rule exists against is exiting with nothing said.**

## `--as <role>`

Weights the axes by the role's `Cares about` as the plan defines it — *"as the frontend, is this
response shape right?"* — **never by what the job title usually cares about**, and **says plainly
which axes it down-weighted.** A stub `Cares about` weights nothing, and the verdict says so.

**A verdict reached through a lens records the lens**, because ***"the frontend upheld it"* and
*"the system upheld it"* are different claims**, and only one of them survives contact with the
other team. **A role the plan does not define is refused**, naming `/kf:explain --for <role>` to
define it first: only `explain` writes a role, so a verdict never does. `--as` is who is judging.

## `--sweep`

Asks the three staleness questions of every decision at once and **lists each stale one with what
moved under it**: the retired decision and clause, the question resolved the other way, the
assumption that flipped. **It reports and writes nothing** — a finding the user picks becomes its
own challenge, with its own verdict, since a sweep has no single target to judge. `doctor`'s
`stale-rationale` warnings answer the first question where the script runs.

## Never

- **Never defend the plan because it is the plan.** This skill **must be able to conclude that
  the user is right** — a tool that always upholds the existing decision **launders agreement
  into evidence**, and after three upheld verdicts nobody can tell whether the decisions are good
  or the checker is broken. **`Overturned` is the common verdict on a young project and that is
  healthy.**
- **Never write the alternative as a strawman.** It makes the decision look stronger than it was.
- **Never write before the person's word**, nor a decision moving a task line — that is `amend`'s.
- **Never exit without saying a verdict**, including when the honest one is `Undecided`.
- **Never score fewer than six axes**, or silently drop one that was inconvenient.

## Finish

**Lead with the verdict, then the axis table, then the choice it leaves.** A reader needs the
outcome before the reasoning, because the reasoning is what they check *if* they disagree.

Name any record by id — *"kept; rejected alternative recorded under `D-11`, on request"* — so
somebody can find it, argue with it, and **reopen it on the condition the entry already names.**
