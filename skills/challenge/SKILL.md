---
name: challenge
description: Put a decision, phase or task under pressure against the plan's own record — restating its position from the docs, comparing it to an alternative on six fixed axes, checking whether its rationale has since been retired, and always leaving one of three written verdicts. Validation and comparison are the same act, so the output is the same either way.
when_to_use: Use when the user questions whether a decision is right or still right, proposes an alternative approach, asks to compare their way against the plan's, or wants a choice stress-tested before committing to it. Also before a milestone sign-off, when a rationale may have gone stale.
argument-hint: "<target> [--with \"<alternative>\"] [--as <role>] | --sweep"
disallowed-tools: Write, NotebookEdit
---

# Challenge

**Puts a decision under pressure and always leaves a written verdict.** Read
`${CLAUDE_PLUGIN_ROOT}/references/interrogate.md` §3 for the procedure, the axes and the verdicts;
`${CLAUDE_PLUGIN_ROOT}/references/patterns.md` for sixteen constraints on the system being built,
to argue from; `${CLAUDE_PLUGIN_ROOT}/references/amend.md` when a verdict comes back `Overturned`.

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
5. **Write the verdict.**

**Step 1 is the one that gets skipped, and skipping it turns a challenge into a conversation
about what somebody remembers the decision being.** A decision restated from memory is already a
different decision, usually a weaker one — **which makes the alternative look better than it
is**, and the comparison was decided before it started.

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

**Correctness asks *is it silent*, not merely *what fails*.** A design whose failure announces
itself and one whose failure produces a plausible wrong answer are **not comparable on "both can
fail"**. **Impossibility is the axis nobody brings unprompted and the one that most often settles
it** — two designs equal on paper usually differ in what they make *unavailable*.

## Staleness — check it before arguing

Three questions, all answerable from the registers, and **all cheaper than the comparison**:

- Has the rationale been **retired by a later decision**, in full or in part?
- Did an open question it assumed **resolve the other way**?
- Has a **standing assumption flipped** since it was written?

> **A decision does not become wrong by aging. It becomes wrong because something it rested on
> moved** — which is checkable rather than arguable, and it is why this runs before step 3 is
> worth doing.

## The three verdicts — never exit without one

| Verdict | What gets written |
|---|---|
| **Upheld** | A `Rejected alternatives` entry under the decision: the alternative **in its own best terms**, who raised it, the date, **which axis it loses on**, what it wins on, and **what would reopen it** |
| **Overturned** | **Stop and hand to `/kf:amend`** — a new decision, the old one retired or **partially** retired, tasks reclassified, all under one amendment |
| **Undecided** | A new `Q-#` with a ⭐ default, so **nothing blocks waiting for it** |

**`Undecided` is a real verdict, not a failure to reach one.** It is written down, it carries a
default so work continues, and it is findable later. **The failure this rule exists against is
exiting with nothing — which looks identical to never having asked.**

**No new register.** A rejected alternative is **part of the decision it lost to**. A decision
that acquires one **graduates from a register row to its own section**, with the row kept and
pointing at it.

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
- **Never apply an `Overturned` verdict yourself.** It goes to `amend`, which previews first.
- **Never exit without a verdict**, including when the honest one is `Undecided`.
- **Never score fewer than six axes**, or silently drop one that was inconvenient.

## Finish

**Lead with the verdict, then the axis table, then what was written and where.** A reader needs
the outcome before the reasoning, because the reasoning is what they check *if* they disagree.

Name the record by id — *"upheld; rejected alternative recorded under `D-11`"* — so somebody can
find it, argue with it, and **reopen it on the condition the entry already names.**
