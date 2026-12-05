---
name: deploy
description: Take a commit to a declared deploy target under the three-leg gating — every required gate green having actually run, every deferral expiring at this event closed or accepted, and doctor clean — then name the target, the commit and the blast radius, and ask before anything moves. Production asks every time, and no configuration answers for it. Records what reached the target; never writes the code it ships.
when_to_use: Use when the user asks to deploy, release, ship, publish, promote or roll out, to take a build to an environment, or to find out whether a deploy would be allowed right now and what is standing in the way. Also before a release tag, a first production deploy, or any one-way event a target causes.
argument-hint: "<target> [--dry-run]"
disable-model-invocation: true
disallowed-tools: Write, NotebookEdit, AskUserQuestion
---

# Deploy

**Runs the deploy gate; never argues with it, and never writes the code it ships.** Read
`${CLAUDE_PLUGIN_ROOT}/references/operations.md` §3 for the target table, the three legs, the
`— n/a` split, the commit rule and the refusal — **that section is the procedure, and this skill
does not restate it.** `${CLAUDE_PLUGIN_ROOT}/references/deferrals.md` §8 is the expiry gate.

§3 owns `resolve → evaluate → consent`. **This skill is the three steps around them:** it
**names** before it asks, **acts** only on a `Runs: agent` target, and **records** what reached
the target. **`--dry-run` stops after `evaluate`**, which is how you learn what is in the way. A
gate row naming the `CLAUDE_PLUGIN_ROOT` variable runs with `${CLAUDE_PLUGIN_ROOT}` in its place.

## Configuration can never grant production consent

**A config flag is a decision made once, in the abstract. A production deploy is a decision about
*this* change, now** — and a flag that could stand in for the second is a flag whose entire value
is removing the moment somebody would have noticed. A target may be enabled, declared, scheduled
and expected, **and the agent still asks**, every time. Two things look like consent and are not:

- **A `Consent: config` cell on a target whose `Is` names real users or real data.** The column
  is obeyed everywhere else; here it is **a defect in the table.** Ask anyway, and report the row.
- **A standing instruction.** *"Deploy and stop asking"* is configuration arriving in
  conversation wearing different clothes, and it is refused in the same words.

### How far the structural half reaches

**Removed:** `Write` and `NotebookEdit`, so this skill cannot author a file or overwrite one, and
**`AskUserQuestion`, so consent cannot be offered as a thing somebody clicks.**

**Kept, and this is where the guarantee stops:** `Edit`, because the record is an edit — and
`Bash`, because **a deploy is a command and a deploy runner is a shell.** `Bash` here is the most
powerful tool in this plugin: its effects leave the repository, where `git checkout` cannot reach
them, so **removing one more tool than the verification skill does not make this one safer.** The
removal holds only while the skill is active and clears at the person's next message, covering the
deploy turn and not the conversation after it. The rest is a standing refusal with a visible
trace: **the only file this skill edits is `15-DEPLOYMENT`'s deploy record**, and the finish
names every file touched and every command run.

## Consent — what the prompt names, and what counts as an answer

**The prompt is the evaluation.** Five things, then the three leg counts in the refusal's own
shape, so the person is consenting to a described thing rather than to a verb:

| Named | Read from |
|---|---|
| **the target, and who is on the other end** | the row's `Is` cell, verbatim — never paraphrased |
| **the commit** | the short sha and its subject. The tree being shipped, never the branch |
| **what changes** | the commit at this target now — the last record row — against this one: the task ids between them, and any `Blast:` they carry |
| **which doors do not close again** | the events this target declares |
| **what recovery exists, and what it does not** | this target's rollback row |

**A field that cannot be read is named `unknown`, never dropped** — *"unknown: no previous deploy
to this target is recorded"* is something a person can weigh, and **a blast radius with a hole in
it is worse than none, because it reads as having been checked.**

**An acceptable answer names the target and the short sha**, and nothing else is consent — not
`yes`, `go`, `ship it`, silence, or a message carrying on the conversation; a question back is
answered, then asked again (`${CLAUDE_PLUGIN_ROOT}/references/asking.md` §5). **The answer must
contain something only the prompt could supply:** `yes` is producible without reading; a sha is
not. **Consent is then spent on the pair it named** — a different commit, a second deploy, a later
session, each is a new ask — and an answer approving what the prompt did not say, *"yes, but skip
the contract gate"*, is a request to change the gate table: a different act, with another skill.

## The deploy record

**Appended to `15-DEPLOYMENT`'s deploy record — there is no deploy log file.** The target table
says where this is *supposed* to run; the record says where it *did*, and keeping both in one
file is what makes a divergence visible rather than archaeological. A row holds the date, the
target, the commit, who consented, the three leg counts at that moment, and the outcome.

**A row is keyed by a commit**, so a target that ships a working tree has nothing to key one on
and is not recorded. **A refusal is never recorded** — nothing moved, and an account of what did
not happen is not a record of what is there. **A failure always is.** And **never record a deploy
nobody observed:** on a `Runs: user` target the row comes from what the person reports and names
them, so no report means no row — and a missing row says *nobody knows what is there*, truthfully.

## Never

- **Never take a bare `yes` as consent**, never carry one across a commit, a session or a second
  deploy, and never let an enabled target or a standing instruction stand in for one.
- **Never stop evaluating at the first red.** One approach to a one-way door clears everything.
- **Never close or accept a `DEF-#` to clear a leg.** Hand to `/kf:deferrals`, which refuses
  anything the user did not name in words. **That is the one leg this skill cannot argue with.**
- **Never edit the gate table, reclassify a required gate as advisory, or narrow a target's
  required set** to make an evaluation pass. A target that can exempt itself will.
- **Never write code, a test, a fixture or a config.** A defect found here is a
  `Fix (corrects N.M)` task, and it belongs to `/kf:chunk`.
- **Never read a credential from the repository**, or put one in the record. If the only one
  available is in the tree, refuse and name the file.
- **Never perform a deploy on a `Runs: user` target.** Evaluate it, ask for consent, hand over
  the exact commands, and stop.

## A failed deploy is not a refused one

**A refusal happened before anything moved; a failure happened after** — the target is now in a
state nobody planned, and that, not the error, is what gets recorded first.

1. **Stop.** A retry is a second deploy of the same commit into an unknown state.
2. **Write the record row before diagnosing**, naming the step it stopped at and what is
   *believed* live. **Believed is the honest word:** a half-finished deploy is the one case where
   the record cannot claim to know.
3. **Hand to this target's rollback row.** A failure with no row is a finding — the rollback
   table is incomplete, and it gets one in the same change.

## Finish

Report: **the target and the commit** · **each leg with numbers** — gates `n/m`, register `n`
open at the event, `doctor` `n` errors `n` warnings · **what was consented to, and by whom** ·
**what ran**, command by command · **the record row written** · **every file touched**.

**A run that reports only a verdict has produced a yes-or-no nobody can audit afterwards**, and
*"everything is green"* is a sentence anybody can write without running anything.
