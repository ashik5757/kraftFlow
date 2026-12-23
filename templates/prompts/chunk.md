# Chunk — <IDS>

<!-- Paste this to start a chunk. Every <ANGLE> slot is filled from the tracker before the
     prompt is used; a slot still carrying its placeholder means the prompt was not prepared,
     and a prompt that was not prepared produces work that was not either.

     Once `tracker.py chunk <ids>` exists this file is generated, with the Read: lists already
     resolved to anchors. Until then it is filled by hand from the task lines. docs/ below means
     wherever the plan set lives. -->

Implement tasks **<IDS>** from `docs/10-PROGRESS-TRACKER.md`.

## The tasks, as written

<!-- Copy each task line verbatim, box and all - its note block too: an amendment mark sits
     there, and a line copied without it is the task as it stood before the amendment. Verbatim
     matters: a paraphrased task is a second, slightly different specification, and the tracker
     is the one that wins. -->

- [ ] **<id>** <title, exactly as it appears in the tracker>
  - **Deps:** <ids> · **Read:** <as written>
- [ ] **<id>** <title>
  - **Deps:** <ids> · **Read:** <as written>

**Deps check.** <All dependencies are closed.> | <**STOP** — `<id>` is still open; this chunk is
not startable.>

## Read these, in this order

<!-- The resolved Read: lists, merged and de-duplicated, each with the topic it is being read
     for. Section anchors, not file names - "read 04" is not a reading list. -->

1. [`<file> §<n>`](<path>#<anchor>) — <the topic this chunk needs from it>
2. [`<file> §<n>`](<path>#<anchor>) — <the topic>
3. [`<file> §<n>`](<path>#<anchor>) — <the topic>

**Assumed, not repeated:** <the tracker's *assumed for every task* line, verbatim>.

> **Read these sections and not the files around them.** The property this method exists to
> produce is that a fresh agent can implement a task from its reading list alone. Opening five
> more files out of curiosity spends the budget that property buys.

## Gates that apply to this chunk

<!-- From the tracker's gate table: every gate whose scope matches these tasks, plus anything
     named in a task's `Gates:` annotation. A gate marked `runs: user` is reported, never run. -->

| Gate | Command | Runs | Required |
|---|---|---|---|
| `<name>` | `<command>` | `agent` | yes |
| `<name>` | `<command>` | `user` | yes |

**Opt-in gates named by these tasks:** <`+<name>`> | <none>.

## Definition of done

Follow the definition-of-done block at the bottom of the tracker. In short:

1. **Implement only what these tasks name.** Anything outside → **stop and ask.**
2. **Run every gate above.** A gate that cannot run is **red**, never green.
3. **Flip the box and write the as-built note in the same edit** — what was created, the test
   count, and in bold what was deliberately left out with its `DEF-#`.
4. **Append a changelog entry** ending in a `Checks:` line with real numbers.
5. **Hand off in four parts:** What I did · Commands to run/verify · Anything to check · Not
   completed.

**No hedging.** Either it is done and verified, or the handoff says exactly what is not.

## Anything you must not do here

- Do not start the next task, however small it looks.
- Do not refactor adjacent code you happened to touch.
- Do not edit a past task's line to correct it — a defect is a new `Fix (corrects N.M)` task.
- Do not answer a design question silently — it becomes a decision record, or an open question
  with a ⭐ recommended default.

## Rules in force

<!-- Global rules and the current phase's are loaded from the project's rule file and the phase
     brief; they are not copied here. What goes below is only what is true for THIS chunk. -->

RULES:
- <a rule that applies to this chunk only>
- <another>

<!-- Delete the block entirely if there are none. An empty RULES: heading reads as a rule
     somebody forgot to write. -->

> These are unnumbered and expire with this chunk. If one of them should outlive it, say so at
> handoff and it becomes a numbered rule — it is never carried forward silently.
