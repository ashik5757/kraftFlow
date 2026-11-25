---
name: chunk
description: Execute one to three tasks from a kraftFlow tracker end to end — read exactly the sections each task names, implement only what it names, run every matching validation gate, flip the box with its as-built note, append a changelog entry with real numbers, and hand off in four parts.
when_to_use: Use when the user names task ids to implement, asks to do the next task or the next chunk, or asks to continue the build against a tracker. Also when they want work done against a plan set rather than an ad-hoc request.
argument-hint: "<ids> | --phase N [--no-verify \"<reason>\"]"
disable-model-invocation: true
---

# Chunk

**Executes work against a tracker.** Read `${CLAUDE_PLUGIN_ROOT}/references/execute.md` for the
loop, the definition of done and the handoff; `${CLAUDE_PLUGIN_ROOT}/references/tracker.md` for
the as-built note's mandatory parts; `${CLAUDE_PLUGIN_ROOT}/references/validation.md` for which
gates match and what "green" means. **For `--phase`, and only then**, also read
`${CLAUDE_PLUGIN_ROOT}/references/orchestration.md`.

## Stop before starting

| Check | If so |
|---|---|
| **No plan set found** — no top-level directory holds `10-PROGRESS-TRACKER.md` — **or two** | **Stop.** None: there is nothing to execute against, and `/kf:bootstrap` installs a plan set. Two: name both and ask which is live. |
| **A named task has an open dependency** | **Stop and say which.** Blocked is computed from `Deps:`, so this is a fact about the tracker, not a judgement call. |
| **More than three ids** | **Ask before proceeding.** The limit is about what a person can review, not a quota — but it is not waived silently. |
| **A named task is already `done`** | **Stop.** Re-doing it means editing a closed task's line. A defect becomes a new `Fix (corrects N.M)` task. |

## The loop

1. **Resolve the `Read:` lists and read exactly those sections** — the sections, not the files
   around them. Read the tracker's *assumed for every task* block once per session.
2. **Load the rules in force** — global `R-#`, the current phase's `R-#@<n>`, and any `RULES:`
   block in the prompt. **Before the first line is written: a rule read at handoff is a rule
   that was already broken.**
3. **Implement only what the tasks name.** Anything outside → **stop and ask.**
4. **Run every matching gate.** This is the default, not a step to remember.
5. **Flip the box and write the as-built note in the same edit.**
6. **Open a `DEF-#`** for anything deliberately left out.
7. **Append a changelog entry** ending in a `Checks:` line with real numbers.
8. **Hand off in four parts.** A commit, where the git rung allows one, ends `Tasks: <ids>`.

## The three outcomes

| Outcome | Box | Record |
|---|---|---|
| Every **required** gate green | `done` | the gates that ran, with real numbers |
| Skipped under `--no-verify "<reason>"` | `unverified` | `**Gates skipped:** <names> — <reason>`, the reason verbatim |
| A required gate **red** | stays `active` | the failing gate and its **actual output** |

**`--no-verify` is refused without a reason.** The escape hatch is legitimate and the trace is
what makes it legitimate — the as-built note names **which** gates were skipped and quotes the
reason **verbatim**, because a paraphrase is always more reasonable than the original.

**A gate that ran and failed cannot be skipped retroactively.** The flag selects gates not to
run; it has no power over results that already exist.

> **Never park a red task as `unverified`.** `unverified` means a gate did not run; red means it
> ran and failed. A red task filed as unverified reads as *waiting on a test run* to everybody
> who was not in the room, and that is the single most expensive misfiling available here.

## Writing the as-built note

Three parts, no exceptions: **what was created**, concretely — file and function names, not
*"the service layer"*; **the test count**; and in bold, **what was deliberately left out, with
its `DEF-#`.** The third is the one people skip and the one that pays.

Distinguish **deliberately left out → `DEF-#`** from **belongs to a sibling task** — the second
is not a deferral, and filing it as one inflates the register until nobody reads it.

## Never

- **Never flip a box without an as-built note**, and never in a separate edit from it.
- **Never edit a past task's line to fix it.** `Fix (corrects N.M)` for a defect,
  `Revise (supersedes N.M)` for a changed requirement. The two assert different things.
- **Never renumber, reuse or insert a task id.**
- **Never answer a design question silently.** Resolved → `D-#`. Unresolved → `Q-#` with a ⭐
  default, so nothing blocks waiting for an answer.
- **Never start the next task** because it is obviously ten minutes.
- **Never flip a box on a gate that was skipped rather than passed.**

## Conductor mode — `--phase N`

**Only on `--phase`; without it none of this applies and execution is sequential.** A worker
runs this same loop on one id — same `Read:` list, same rules, same gates. Nothing about a chunk
changes except that several happen at once. Modes are `sequential` (default) ·
`parallel N` · `wave` — a standing project setting, and **`N` is asked, never defaulted.**

**Two invariants, and a conductor that delegates either has stopped being one:** only the
conductor writes the tracker — workers return a result, never an edit — and **only the conductor
allocates ids**, since two workers opening the same `DEF-#` corrupts a register in a way nothing
downstream can detect.

**The loop:** `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" wave --phase N` → dispatch →
**barrier** → flip boxes → recompute. **Recompute only after the whole wave returns:** the next
wave is computed from box states, and a box state is true only once the conductor has written it.

**On failure: finish what is in flight, dispatch nothing new, report.** Dispatched workers run
to completion — **a cancelled worker leaves a half-written file with no record of what it
reached.** The failed task stays `active`: never `done`, never `unverified`.

**Phase gates run once, after the last wave** — `/kf:verify --phase N` — and **a red phase gate
does not reach back into the tasks.** Each keeps the box its own gates earned. **One handoff,
not N**, naming ids rather than a fraction: *"7 done; 4.6 failed on `unit`; 4.8 never dispatched
— scope intersects 4.6."*

## Finish

Hand off in four parts — **What I did** (naming task ids) · **Commands to run/verify** (exact,
each with what a good result looks like) · **Anything to check** (assumptions first) · **Not
completed** (plainly, or the word `nothing`).

**Where a rule is the reason something was not done, cite its number:** *"the integration test is
not written — **R-7** forbids touching the live datastore."* The number is lookup-able and
changeable; the sentiment is not.

**If the user corrected you during the chunk, offer once — here, not mid-correction — to keep it
as a rule**: *⭐ no · global · this phase only*, asked as
`${CLAUDE_PLUGIN_ROOT}/references/asking.md` says. **A declined offer leaves no residue.** This
is the most common way a rule set actually grows, and the one an opening interview cannot reach.

**No hedging.** Either it is done and verified, or the handoff says exactly what is not —
*"tests pass"* is a sentence anybody can write without running anything, and **"42 passed, 2
skipped" is not.**
