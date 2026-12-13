---
name: preflight
description: Settle every call a run would stop on before it starts — read a phase, a flow or named tasks as their workers will, put each open question and each choice a task leaves open to the person, ⭐ first and four a round, record every answer where those workers read, and end with the prompt that starts the run in a fresh session. With --validate, check from a context that never saw the preflight that its record leaves nothing a worker would stop on. With --ui, ask either on a page in the browser instead of through the picker.
when_to_use: Use before a phase, a flow or a chain of several chunks runs — when the user asks to settle, grill or interview a run before it starts, to get every question out of the way first, or to prepare a run for another session. Use with --validate in a fresh session after a preflight, to check its record before the run starts. Add --ui when the user wants the calls on a page in the browser.
argument-hint: "[--validate] [--ui] <flow file> [<flow>] | --phase N | <ids> [draw <which>]"
disable-model-invocation: true
---

# Preflight

**Settles a run's calls before it starts — and never starts it, and never writes code.** Read
`${CLAUDE_PLUGIN_ROOT}/references/preflight.md` for the procedure, the five calls and the
validation; `${CLAUDE_PLUGIN_ROOT}/references/asking.md` §3 and §6 before asking anything;
`${CLAUDE_PLUGIN_ROOT}/references/execute.md` §8 for the prompt it ends with.

**The run is named as `/kf:chunk` takes it** — `--phase N`, `--flow <file> [<flow>]`, or task ids
— so the preflight and the run it prepares are always the same tasks.

## Stop before starting

| Check | If so |
|---|---|
| **No argument** | Name the three run forms and `--validate <run>`, and stop. |
| **No plan set found, or two** | **Stop**, as `/kf:chunk` does — none: nothing to settle; two: name both and ask which is live. |
| **The run holds no open task** | **Stop, and say so.** |
| **A flow's generated block is stale** | **Stop before asking anything**, naming `/kf:plan --goal <goal>`. |
| **`--validate` in the session that ran this run's preflight**, or one shown its interview | **Refuse** — see *Validation*. |

## The procedure

1. **Resolve the run to its open tasks.** For a flow,
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" flow <file>` prints its members and its
   *Resolve first*. Done and cancelled tasks are left out, and said to be.
2. **Read each task as its worker will** — its line, its `Read:` sections, the files they name.
   **Nothing wider:** a call the worker would never meet is not worth the person's attention.
3. **Find the five calls:**

   | Call | Put as |
   |---|---|
   | an open `Q-#` a task names | a choice, ⭐ the register's own |
   | a choice a task leaves to whoever implements it | a choice, ⭐ your recommendation and why |
   | a consent the run will need | **named, never asked** — what it would name does not exist yet |
   | a `runs: user` gate | **named, never asked** — its task lands `unverified` |
   | an open task with no `Read:` | a correction pass — a list proposed from the docs it names |

   **A call whose answer changes what a task does is an amendment** — name it, hand it to
   `/kf:amend`, and record nothing for it.
4. **Ask.** The `Read:` pass first, as text that ends the turn. Then the choices through the
   picker, **up to four a round**, ⭐ first, each standing on its own. *"Defaults, go"* takes every
   open ⭐, on the record as taken. **Silence, a dismissed dialog or a question in return is not an
   answer**; a choice still open when the person ends the preflight becomes a `Q-#` carrying its ⭐.
5. **Record**, in the plan set's registers: a `D-#` per answer; a `Q-#` per choice left open; an
   answered open question resolved where it stands, citing its `D-#`. **Then cite each record in
   the `Read:` of every open task it settles a call for, linking the register as a whole** —
   `[08 §Decisions](08-TRACEABILITY.md#decision-register) (D-<n> — <topic>)`, never the record's
   own anchor, which would join tasks into one chunk. Write each confirmed `Read:` into its open
   line. **Never a closed line.**
6. **Append one changelog entry, last**, headed exactly
   ``### <YYYY-MM-DD> — **Preflight** of `<run>`: <what is now settled>`` — every record with the
   tasks it settles, each `Q-#` left open and whether a `Deps:` names it, each consent and user
   gate with its task, anything handed to `/kf:amend`. **Nothing open still writes the entry.** It
   ends in a `Checks:` line from `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" lint` and
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"`.
7. **End with what was recorded and the next-session prompt**, naming
   `/kf:preflight --validate <run>` first and the run after it — and say why the run is not
   started here: a fresh session reads only what was written, which is the test a preflight
   exists to pass.

## Validation — `--validate <run>`

**Checks that the record leaves nothing a worker would stop on, from a context that took no part
in the preflight.** Read the run's newest *Preflight* entry, headed as step 6 says, and the
records it names — **none is a stop**, naming `/kf:preflight <run>` — then read each task as step
2 does.

**Per task, four findings:** a call left unrecorded · a decision that opens a new choice · two
decisions that disagree · a decision naming something that does not exist. **Never whether a
decision is right** — that is `/kf:challenge`.

**In the session that ran the preflight, refuse**: a context holding the answers fills each gap
from memory without noticing. End with the next-session prompt naming `--validate`. **Only on the
person's word, start a sub-agent instead, briefed with only the run and the command** — never the
answers, never a summary. A sub-agent asks nobody: it returns its findings, and this session asks.

**Each finding is asked and recorded as a preflight's calls are**, under one entry headed exactly
``### <YYYY-MM-DD> — **Validation** of `<run>`: clean`` or `: <n> recorded`. **A clean pass is
recorded as clean**, and its prompt names the run. **One that recorded anything recommends
another validation**, in another fresh session — its own records are unchecked.

## On the page — `--ui`

**`--ui <run>` asks the calls on a page in the browser instead of through the picker, and
`--validate --ui <run>` a validation's findings, once its refusal has had its say.** The record is
exactly step 5's, and the entry gains one bullet: *asked on the page*. Read
`${CLAUDE_PLUGIN_ROOT}/references/preflight.md` §8 first — the procedure, the commands of
`python "${CLAUDE_PLUGIN_ROOT}/scripts/preflight_ui.py"`, the shapes and limits live there alone.
**Refuse `--ui`, naming the route that remains**: a sub-agent returns its calls unasked; a `-p` run,
`dontAsk` or permission prompts off, plain text (`references/asking.md` §7); no Python, the picker.

**Words after the run, starting `draw`, name calls to draw** — one, several or `all`, by what each
is about or the task it stops — and those arrive drawn every round, in the shape §8 picks; a call's
thread may ask later, for itself alone: `draw`, then `reply`. **Nothing draws unasked, and a free
drawing only when asked for in clear words.** Without `--ui`, say drawings need it; use the picker.

**The `Read:` pass, the consents and the prompt stay in the terminal**; give the person the URL,
always. **Only a call's own controls answer it** — a thread question gets a `reply`, and the call
stays open. Hand-over files go in the system's temporary directory, never the project. A page
nobody can reach is reported: stop the server, and the open calls go through the picker.

## Never

- **Never start the run, and never write code.** The run's session reads only what is written.
- **Never ask a consent ahead of its act**, and never record a ⭐ as chosen when nobody chose it.
- **Never edit a closed task's line, or change what an open one does** — that is `/kf:amend`.
- **Never validate in the session that ran the preflight.**
- **Never record anything said in a page's thread as an answer.**
- **Never weigh whether a recorded decision is right.**

**No hedging.** The end names every id written, every call left open and why, and the exact
commands the next session runs.
