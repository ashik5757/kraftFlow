---
name: bootstrap
description: Install the kraftFlow plan set into a project — the numbered docs/ set, CLAUDE.md and the permission deny list — from a spec, from an existing prototype, from nothing but a conversation, or from a system already deployed and running. Runs the vocabulary lock, the scope-boundary question, the reader-role table, the run path and the guardrails interview, then emits a phase 0 that is startable the same day.
when_to_use: Use when the user asks to set up, install, adopt or bootstrap kraftFlow in a project, or asks for a plan set, a numbered docs set or a dependency-mapped tracker to be created. Also when they describe having a spec, a half-built prototype, a live product already serving users, or only an idea, and want it turned into a buildable plan.
argument-hint: "[--refresh | --restructure [<target>]]"
disable-model-invocation: true
---

# Bootstrap a plan set

**Installs the methodology into a project.** Read
`${CLAUDE_PLUGIN_ROOT}/references/bootstrap.md` for the paths and interview scripts, and
`${CLAUDE_PLUGIN_ROOT}/references/doc-set.md` for what belongs in each file and what creates it.

## Stop before starting

| Check | If so |
|---|---|
| **A plan set is found** — `docs/` or any top-level directory holding `10-PROGRESS-TRACKER.md` | **Stop, naming every one found.** This project is already bootstrapped. Adding a phase is `/kf:plan`; changing live tasks is `/kf:amend`. **Two exceptions, each only when the person asks and on the one plan set found, with none of the spine: `--restructure`, the next row, and `--refresh`** — the plan catching up with commits that cite no task (with no plan set, there is nothing to refresh). For a refresh, run `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" unplanned` — a non-zero exit is said, and ends it — then rerun the inventory over those commits' changes alone. **One preview, a row per doc section or module touched, listing its commits:** what only adds to the plan is a doc update; what contradicts it — a decision, a module's owner, the target shape — is a reconcile task, the tasks a new phase; an open task made wrong goes to `/kf:amend`, never patched. **Nothing is written before a typed consent naming the last commit read** — *I consent to the refresh through `<sha>`* (`${CLAUDE_PLUGIN_ROOT}/references/bootstrap.md` §8). |
| **`--restructure` is asked for** — what the plan set does not yet hold in its shape, brought in | **Follow `${CLAUDE_PLUGIN_ROOT}/references/restructure.md`, which is the procedure.** **Bare, ask what to restructure and never act unasked:** the layout upgrade first, as ⭐, only where `00` declares an older layout — no `layout:` line is `1.0`; then each document the scan finds, saying what it left out; then a target, a free answer. **Stop and write nothing** with no plan set (plain `/kf:bootstrap` already takes a project's documents in) or two, on a layout newer than the newest known (update the plugin), on a value naming no layout (name the line), on a snapshot no run finished (hand over its `RESTORE.md`), and on the `CLAUDE.md` holding the plan's rules as the target (`/kf:rules`). **The upgrade:** a correction pass over the open tasks, each a local check or a task; a closed one never moves. **A target:** its content mined as at adoption, an open task it makes wrong handed to `/kf:amend`, a numbered file reshaped with every anchor still resolving, each original handled by where it sits. **One per run, one preview, then a typed consent** — *I consent to the restructure to layout `1.2`*, ending *as A-<n>* where a task moves, or *I consent to the restructure of `<target>`* — the snapshot first and the finish last. |
| **`docs/` holds anything but dot-files and `_lab/`** — absent, or holding only a `.gitkeep`, an operating-system file or the lab's records, `_lab/`, it is used without asking | **Not a stop — ask where the plan set goes, before the interview and before any write:** ⭐ a new directory, offered as `docs-kf/` then `dev-docs/`, or a name of the person's own; or the same `docs/`, beside what is there. **Only free names are offered:** one already holding anything but dot-files is left out and the next moves up to ⭐; with both taken, the ⭐ is the first free of `docs-kf-2/`, `docs-kf-3/`, …, beside the same `docs/`. **On the same `docs/`, check every name the set could write at once** — `NN-*.md` for `00`–`15`, `plans/`, `flows/`, `_prior/`, `_reference/` — and on a clash name each taken one and put the question back, the new directory still offered. **`_lab/` is the set's own name, never a clash**, and stays where it is. **A new directory must be new:** a name the person types that already holds anything but dot-files is refused, named, and another name asked. Nothing is overwritten, on either answer (`${CLAUDE_PLUGIN_ROOT}/references/bootstrap.md` §2). |
| **The system is deployed, with users or real data** | **That is Path D — say so and switch to it.** Never approximate it with Path B, which assumes no users and no real data: that assumption is what authorises destructive work. |
| **A prior `CLAUDE.md`, `AGENTS.md` or `.cursorrules` exists** | Ask whether to absorb it into the `R-#` set or replace it — never copy it into `_prior/`. **Never leave two rule files side by side** — that is the exact state the guardrails interview exists to prevent. |

## Pick the path

| Input the user has | Path |
|---|---|
| A requirements document, brief, or meeting notes | **A — from a spec** |
| An existing codebase, no users, no real data | **B — from a prototype** |
| An idea and a conversation | **C — from nothing** |
| A deployed product with users and real data | **D — from a live system** |

If it is ambiguous, ask. The paths differ in where content comes from, which files exist on day
one, and what phase 0 contains — and picking wrong produces a plan that describes the wrong thing.

> **Path D changes the spine below, not just its inputs.** It starts at `PROJECT_PHASE =
> production`, it writes an authority register instead of declaring the docs authoritative, and
> its phase 0 is a map rather than a skeleton. Read `${CLAUDE_PLUGIN_ROOT}/references/bootstrap.md`
> §6 **before** running any of the nine steps against a live system.

> **On Paths B and D, copy in what the project already has, never move it** — plan-like documents in
> its own `docs/`, top-level markdown and other tools' folders: `_reference/` if still in force,
> `_prior/` if superseded or unclear, a documentation site left in place. **Never the front-page
> files** — `README`, `LICENSE`, `CHANGELOG`, `CONTRIBUTING`, `SECURITY`, `CODE_OF_CONDUCT`,
> `SUPPORT`, `GOVERNANCE`, `CHANGES`, `HISTORY`, `NEWS`, `AUTHORS`, `CONTRIBUTORS`, `NOTICE`, in any
> case. One correction pass, nothing copied before the reply, an `INDEX.md` in each; **the plan
> follows the copy**; a new original is `/kf:amend --rebaseline <spec>`. **Then ask what the first
> tracker covers** — ⭐ the next work and the parts it touches, the whole system, or one area; the
> rest is inventoried and waits, with no tasks (`${CLAUDE_PLUGIN_ROOT}/references/bootstrap.md` §6).

> **On Path D, phase 0 is the map, then the system-wide findings, whatever the focus** — a task
> to reconcile each drifted environment, to build each gate `— n/a: not built`, to carry each
> deferral triaged *intolerable* (an *accepted* one is a consent, never a task). **Phase 1 holds
> only the focus's area-bound findings**, such as a module with no owner — all presented for
> correction first. **The person supplies only the roadmap**, and it becomes the phases after.

## The spine — in this order

1. **Detect the project type** → which column `04`–`07` take.
2. **Lock the vocabulary** — 5–9 nouns, each with what it is **not**. Refuse past twelve.
3. **Ask the scope-boundary question.** Signed boundary → two tags, one spec, no fork. No
   boundary → one tag, and `01 §2` says so plainly.
4. **Ask who reads this plan** → the role table, in `00` until it passes about four roles.
   `Owns` and `Never needs` are enough to start.
5. **Derive the doc set — never pick it** (`${CLAUDE_PLUGIN_ROOT}/references/bootstrap.md` §2):
   `02`–`07` from what the starting point already describes, `11` from the external boundary,
   `14` from the role count. **Infer the external boundary from the path's evidence; never ask
   it as a question of its own**, and never confuse it with the scope boundary, which creates no
   file. Present every file's mark for correction at once; once the reply is in — never in the
   same turn — ask the step's only question: where `08`, `09` and `12` live — ⭐ separate files,
   or folded into `10`. Never by team size; `13` is never folded.
6. **Declare exactly one run path**, before the first service exists.
7. **Run the guardrails interview** (`${CLAUDE_PLUGIN_ROOT}/references/guardrails.md`) — and
   **report which rules actually bind and which are requests.**
8. **Build the gate table** from the detected stack, proposing each row from the preset library
   (`${CLAUDE_PLUGIN_ROOT}/references/validation.md` §7) for the user to confirm or edit. A gate
   that does not apply is `— n/a: <why>`, never omitted; one that should exist but does not yet
   is `— n/a: not built` **plus a task to build it.**
9. **Emit phase 0**, startable the same day — on Path D, the map and the system-wide findings.

Each step feeds the next. Skipping one makes a later one guesswork.

## What you write

| Write | Never write |
|---|---|
| the derived set in `docs/` — wherever the plan set lives — from `${CLAUDE_PLUGIN_ROOT}/templates/docs/`, `00`'s `layout:` line as the template has it | **any code, ever** |
| `CLAUDE.md` from `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.md`, its opening sentence and every link into the plan set naming the directory chosen — **a hint every session reads, never the authority**: the set is still found by search | tests |
| `.claude/settings.json` from the template for the chosen git rung — `${CLAUDE_PLUGIN_ROOT}/templates/claude-settings.json` for `none`, else `claude-settings-<rung>.json` beside it | configuration beyond those three |

**When `02`–`07` settle a shape** — who owns a piece of state, which way a dependency points,
whether a write path is single, whether a slow path is *accepted, not finished* — load
`${CLAUDE_PLUGIN_ROOT}/references/patterns.md` at that moment, for the failure each choice
prevents and the numbered file that records it.

> **The project skeleton is task 0.1 of the tracker you just generated**, and it goes through
> `/kf:chunk` like everything else. Building it here would put the first code in the repository
> with no task id and no as-built note — setting exactly the precedent this methodology exists to
> prevent, on day one, by the tool meant to prevent it.

## Rules while running

- **Every choice ships a ⭐ default.** A user who answers *"defaults, go"* must get a safe,
  opinionated setup in one keystroke — all but target scale, the one question it never answers,
  *asked, never defaulted* on purpose. **Silence and a question back never take it** — which
  questions are choices, and how each is asked, is `${CLAUDE_PLUGIN_ROOT}/references/asking.md`.
- **Defaults are safe, not convenient.** Git starts at `none`, no deploy target is enabled,
  execution is sequential.
- **Fill every placeholder or delete it.** A template shipped with `<ANGLE>` markers still in it
  is worse than no template — it reads as finished.
- **Stub-with-reason beats absence — in `00`'s rows, never in stub files.** A file whose trigger
  has not fired is not created; its row names the trigger it waits for, or why it never applies.
  A bare ○ or — makes a concern dismissed look exactly like one forgotten.
- **Leave `09` heavy if the answers were thin.** Your job is not to extract certainty that does
  not exist; it is to record the uncertainty precisely enough that work proceeds anyway.

## Finish

Report in the four-part handoff: what was created, the command to verify, what the user should
check — **and which of their rules are harness-enforced versus honour-system.** Then name the
startable tasks in phase 0.
