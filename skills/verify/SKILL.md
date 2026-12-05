---
name: verify
description: Run a kraftFlow project's declared validation gates against work that already exists, and flip unverified tasks to done when every required gate passes. Five modes — outstanding gates, named tasks, a phase, one gate repo-wide, or everything plus a doctor run. Reports and records; it does not repair.
when_to_use: Use when the user asks to verify, re-check or confirm tasks, to run the gates or the tests against the plan, to clear the awaiting-verification list, or to check whether a phase or the whole project is green before a release or a deploy.
argument-hint: "[<ids>] [--phase N] [--gate <name>] [--all]"
disallowed-tools: Write, NotebookEdit
---

# Verify

**Runs the gates; never repairs what they find.** Read
`${CLAUDE_PLUGIN_ROOT}/references/validation.md` for the gate table, what *green* means and the
`runs: agent|user` split; `${CLAUDE_PLUGIN_ROOT}/references/tracker.md` for the gate record and
the `Checks:` line.

## The separation this skill exists for

**An agent that can both run the tests and edit the source will, under pressure, make the tests
pass** — which is not the same act as making the code correct, and is almost impossible to spot
in review. That is the whole reason `verify` is a skill of its own rather than
`chunk --verify-only`. **A failing gate here produces a report**, and if you want it, a
`Fix (corrects N.M)` task. **Never a quiet repair inside the verification step.**

### How far the guarantee reaches, stated exactly

**Structural:** `Write` and `NotebookEdit` are removed from this skill, so it cannot create a
file or overwrite one. Authoring an implementation, replacing a module, writing a new test — all
unavailable, not merely discouraged. **The removal holds while the skill is active and clears at
your next message**, so it covers the verification turn and not the conversation after it.

**Not structural, and this project does not get to call a refusal a guarantee:** `Edit` stays,
because flipping a box and appending a `Checks:` line *are* edits; and `Bash` stays, because **a
gate is a command and a gate runner is a shell.** Either could reach source.

So the rest is a standing refusal with a visible trace:

- **Every file this skill edits is inside `docs/`** — wherever the plan set lives. No exception,
  and no "just this once".
- **The finish names every file touched.** A `verify` run listing a source file is a defect you
  can see without reading anything.
- A fix belongs to `/kf:chunk`, against a task with a box and an as-built note of its own.

**The gap between *cannot* and *will not* is real, and it is written here rather than left for
somebody to discover.** A project that wants it closed can say so with a rule — `R-#`,
*"`verify` may edit nothing outside `docs/`"* — which makes the refusal citable at handoff
instead of merely intended.

## The five modes

```
/kf:verify                  # every unverified task's outstanding gates
/kf:verify 3.1 3.2          # named tasks, whatever their box
/kf:verify --phase 4        # the phase-scoped gates, once
/kf:verify --gate contract  # one gate, repo-wide
/kf:verify --all            # every gate in every scope, plus a doctor run
```

**`--all` is the pre-release bar.** It includes the gate table's `doctor` row — or
`python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"` where the table has none: a plan set that no
longer agrees with itself is not a green project, however many tests pass. **CI runs the same
table without a session** — `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" pipeline` prints a
workflow carrying its agent-run, task-scope rows and its `doctor` row, and `doctor` reports the
workflow stale where the two differ — so *green* still has one definition.

**Where a row's command names the `CLAUDE_PLUGIN_ROOT` variable**, which a command's environment
does not carry, write `${CLAUDE_PLUGIN_ROOT}` in its place before running it.

**With no arguments, start from `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" next`** — the
*awaiting verification* list is the work queue, and the age column is why it is worth clearing.

## What a result does to the box

| Outcome | Box | Record |
|---|---|---|
| Every **required** gate green | `unverified` → `done` | the gates that ran, with real numbers |
| A required gate **red** | **stays `unverified`** | the failing gate and its **actual output**, not a summary |
| An **advisory** gate red | does not block the flip | reported anyway, by name |
| A gate still skipped | **no flip** | unchanged — the gate record still names it |

**A skipped gate never counts as a pass**, and a gate that cannot run has not passed either: a
command that is not found, or a suite that collects zero tests, is **red**. A vacuous pass buys
confidence it has not earned, and nobody investigates a green.

**Only `unverified` flips.** A task at `active` needs more code, which is `chunk`'s job, and a
`done` box is never re-opened — a regression is a new `Fix (corrects N.M)` task.

## Never

- **Never edit code, a test, a fixture or a config to make a gate pass.** That inverts the
  relationship the skill exists to protect.
- **Never flip a box on a gate that was skipped rather than passed.**
- **Never run a `runs: user` gate.** Report it as awaiting, with the exact command and what a
  good result looks like.
- **Never remove or downgrade a gate row**, or reclassify a required gate as advisory, to clear
  a red. That is the gate table exempting itself from its own table.
- **Never report green while a required gate is red, unrun or unrunnable.**

## Finish

Report in this order: **the commit this run was evaluated against** · **what ran**, with real
numbers per gate · **what flipped**, by task id · **what is still red**, with the actual output ·
**what is awaiting your run** · **every file touched**.

**The commit is the short sha — or `<short sha> + uncommitted changes` when the tree is dirty,
said in those words.** A gate result is evidence about the tree it ran on and about nothing else,
so **a result carrying no commit cannot be reused by anything downstream**: a deploy that wants
to stand on an earlier run instead of re-running has nothing to compare it to. Reporting a
dirty tree as its last commit is the one wrong answer here — **the run happened against a tree
that exists nowhere else.**

**Lead with the counts, not the verdict.** *"`unit` 92 passed, `lint` 0 errors, `doctor` 0
errors 3 warnings — 3.4 and 3.7 flipped to done, 4.1 still red on `contract`"* is something
somebody can act on. *"Mostly green"* is not, and **"tests pass" is a sentence anybody can write
without running anything.**
