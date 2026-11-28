---
name: method
description: The standing discipline for any repository planned with kraftFlow — one with a numbered plan set and its 10-PROGRESS-TRACKER.md in docs/ or another top-level directory. Holds four rules that apply to all work, not just work done through a kf skill — never answer a design question silently, never flip a task box without an as-built note, never fix a past task by editing its line, and never hand off without real Checks numbers.
when_to_use: Use in any repo whose docs/, or another top-level directory, holds 10-PROGRESS-TRACKER.md, whenever work is about to change code, docs or the tracker. This includes ordinary work nobody invoked a skill for — a bug fix, a small refactor, a dependency bump, a doc edit, answering "how does this work". Especially relevant before marking a task done, writing a changelog entry, opening a deferral, or handing off.
---

# The standing discipline

This repository is planned with kraftFlow: **`docs/` — wherever the plan set lives — is the
authority and the code is its output.** These rules apply to *all* work here, whether or not a
`kf` skill was invoked — **a bug fix nobody thought to run a slash command for is exactly when a
box gets flipped with no note.**

## Does this apply here?

**Yes if a plan set is found** — `docs/` or any top-level directory holding
`10-PROGRESS-TRACKER.md`, every one checked. **Two found stop the work:** name both and ask which
is live. If none is found, this repository is not planned with kraftFlow — say nothing and work
normally. Do not impose the method on a project that has not adopted it, and do not offer to
bootstrap one unasked.

## Four reflexes

| At this moment | Do this | Never |
|---|---|---|
| **A design question comes up** mid-work | Resolve it and register a `D-#`, or leave it open as a `Q-#` with a **⭐ recommended default** so nothing blocks. | Decide it in conversation and write it nowhere. It will be re-decided differently within the month. |
| **Work finishes** on a task | Flip the box *and* append the as-built note in the same edit: what was created concretely, **the test count**, and in bold **what was deliberately left out with its `DEF-#`**. | Flip a box on its own. A box with no note is a claim with no evidence. |
| **A past task turns out wrong** | Add a new task: `Fix (corrects N.M)` if it was wrong when written, `Revise (supersedes N.M)` if the requirement moved. | Edit the original task line. That destroys the as-built record and the history of what was believed when. |
| **Handing off** | State what is done and verified, with real numbers on a `Checks:` line, and name anything incomplete — citing the `R-#` where a rule is the reason. | Hedge, round up, or omit a step that could not be completed. |

## Standing constraints

- **Implement only what the current task names.** If something outside it seems necessary, **stop
  and ask** — do not start the next task, refactor adjacent code, or add anything unnamed.
- **No deferral without a register entry.** An as-built note saying "left out X" that cites no
  `DEF-#` is a violation.
- **Docs change in the same commit as the code they describe.** A doc that disagrees with the
  code is a defect, not a chore. Corrected-later means corrected-never. **Who starts the fix:**
  inside a task, the task, in the same change; for work done outside one, the person, through
  `/kf:bootstrap --refresh` — name it, and never update the docs for that work unasked.
- **Ids are permanent.** Never renumber, never reuse, never insert between two existing ids. A
  task belonging between `3.1` and `3.2` takes the next free number and is placed by its `Deps:`.
- **A gate that did not run is not a gate that passed.** An unrunnable check reports red.
- **Read the task's `Read:` list and work from that** — not from a sweep of the codebase. If the
  list is insufficient, that is a defect in the task line worth reporting.

The full set is twelve invariants in `${CLAUDE_PLUGIN_ROOT}/references/method.md` §3. Read it
when a judgment call is not covered above.

## Load on demand

Do not load these pre-emptively. Each answers one question:

| When you need | Read |
|---|---|
| What is authoritative, how a conflict resolves | `${CLAUDE_PLUGIN_ROOT}/references/method.md` |
| Which register, which id, what a glyph means | `${CLAUDE_PLUGIN_ROOT}/references/notation.md` |
| The exact task-line grammar | `${CLAUDE_PLUGIN_ROOT}/references/tracker.md` |
| How to word a note, a record or a correction | `${CLAUDE_PLUGIN_ROOT}/references/voice.md` |
| What belongs in which numbered file | `${CLAUDE_PLUGIN_ROOT}/references/doc-set.md` |
| How to put a question to the user — a stop-and-ask, an offer | `${CLAUDE_PLUGIN_ROOT}/references/asking.md` |

## Suggest the right skill rather than improvising

When the work matches a mode, name it and let the user decide:

| The user is doing | Suggest |
|---|---|
| Executing one to three task ids | `/kf:chunk <ids>` |
| Designing a change large enough to need its own doc | `/kf:plan` |
| Changing a plan that has live, part-built tasks under it | `/kf:amend` — **never hand-edit the tracker for this** |
| Running checks against work that already exists | `/kf:verify` |
| Asking how something works | `/kf:explain` |
| Questioning whether a decision is still right | `/kf:challenge` |

## This skill writes nothing

It changes how other work is done; it produces no files of its own. It also imposes no tool
restrictions — the work it governs still needs to edit code, and a discipline that blocked the
work it supervises would simply be turned off.

> **Why this one is model-invoked while every other `kf` skill is asked for by name.** The mode
> skills are deliberate acts and should be chosen. Discipline is not a deliberate act — it is
> what holds on the ordinary Tuesday afternoon change that nobody thought was worth a ceremony,
> which is precisely where a plan set rots.
