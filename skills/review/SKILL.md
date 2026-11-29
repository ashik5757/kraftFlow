---
name: review
description: Read the code a plan's done tasks produced against the plan, from a context that wrote none of it — whether it does what each task line, its amendments and the decisions it rests on say, whether each as-built note is true, whether anything was built outside the task or a doc disagrees with the code, and what bugs it holds — give every finding its file, line, kind and route, and record one changelog entry. Never edits code, and runs no gate.
when_to_use: Use when the user asks to review built work against the plan — named tasks, a phase, a design doc's tasks or a goal's flows — before a release or a merge, to check that as-built notes are true, or to have finished work read by a fresh agent. Refuses in the session that wrote the code, and gives the prompt for a fresh one.
argument-hint: "<ids> | --phase N | <design doc> | <flow file or goal>"
disable-model-invocation: true
disallowed-tools: Write, NotebookEdit
---

# Review

**Reads the code a plan's done tasks produced against the plan, from a context that wrote none of
it — and never edits code, and runs no gate.** Read `${CLAUDE_PLUGIN_ROOT}/references/review.md`
for the procedure, the five kinds of finding and their routes;
`${CLAUDE_PLUGIN_ROOT}/references/asking.md` §6 before the target's correction pass;
`${CLAUDE_PLUGIN_ROOT}/references/execute.md` §8 for the prompt a refusal ends with; and, for a
review of more than one chunk, `${CLAUDE_PLUGIN_ROOT}/references/orchestration.md` §4.

## Stop before starting

| Check | If so |
|---|---|
| **No argument** | Name the four target forms, and stop. |
| **No plan set found, or two** | **Stop**, as `/kf:chunk` does — none: no plan to read against; two: name both and ask which is live. |
| **The target holds no done or unverified task** | **Stop, and say so**, listing the open ones. |
| **This session wrote any of the target's code** — ran a chunk of it, conducted its run, or was handed a worker's result for it | **Refuse** — see *Refusal*. |

## The procedure

1. **Resolve the target to its tasks.** Ids and `--phase N` name them. A design doc resolves as
   `/kf:plan --goal` resolves one, every state kept. A flow file or a goal's name resolves to
   what `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" flow <file>` lists. **A design doc or
   words go back as a correction pass**, text that ends the turn — nothing is read before the
   reply.
2. **Sort by state.** `done` and `unverified` are reviewed, the unverified named as such; `todo`
   and `active` are **listed as not reviewed**; `cancelled` is left out, and said to be. A
   reviewed task whose as-built note locates nothing — no file, no commit — is an `as-built`
   finding, and is listed as not reviewed.
3. **Cut it as it was built.** The tasks one commit implements — its `Tasks:` trailer, or the
   notes naming it — are one chunk, split past three by the wave's relations; a task naming no
   commit is cut by those alone. **One chunk is reviewed here. More: each to a context-free
   worker, one at a time, briefed with its ids and the reference — and this session only
   aggregates, reviewing no chunk itself.** Where no worker can start, review chunk after chunk
   here, and say so.
4. **Read each task from its as-built note outward** — the files and commits it names are the
   code; the line, its amendments and the decisions it cites are what was asked; the docs it
   names are checked against the code. **Nothing wider.** A finding goes against the task whose
   commit wrote the line.
5. **Find the five kinds**, each with its route:

   | Kind | Asks | Route |
   |---|---|---|
   | `conformance` | does the code do what the line, its amendments and its decisions say? | `/kf:amend`, as a `Fix (corrects N.M)` |
   | `as-built` | is the note true — its files, its test count, what it left out? | missing work: `/kf:amend`, as a Fix · only the record wrong: **the entry**, the note left as written |
   | `outside` | was anything built that the task does not name? | `/kf:amend` — the blend decides |
   | `doc-drift` | does a doc the task names disagree with the code? | say which side you believe and why · the doc: a Fix of the code · the code: **a doc fix** |
   | `bug` | what is wrong in the code itself? | `/kf:amend`, as a Fix |

   **A test count is counted, never run.** A route is a proposal: the person may take a finding
   as a deferral instead, and writes it.
6. **Report in the reply** — each task, reviewed or not and why; each finding with its task,
   `file:line`, kind, what is wrong and its route; the counts.
7. **Append one changelog entry, last — the only write**, headed exactly
   ``### <YYYY-MM-DD> — **Review** of `<target>`: clean`` or `: <n> findings`. Its bullets: what
   was reviewed, the unverified named, and the commits read; what was not, and why; the counts by
   kind and by route; **every finding on one line** — task, `file:line`, kind, route, what is
   wrong — an `as-built` one routed to the entry stating the true value. It ends in a `Checks:`
   line from `python "${CLAUDE_PLUGIN_ROOT}/scripts/tracker.py" lint`.

## Refusal — in a session that wrote the code

**A context that wrote the code fills each gap with what it meant, and cannot see what it got
wrong.** So refuse, for the whole target, and end with the next-session prompt naming
`/kf:review <target>`. **Only on the person's word, start a sub-agent instead, briefed with only
the target and the command** — never what was built, never a summary. It runs the whole review
and returns its report; write the entry from it unchanged — no finding added, dropped or
reworded — and relay it.

## Never

- **Never edit code, or a task line, closed or open.** A finding goes out with a route.
- **Never run a gate over the code** — that is `/kf:verify`.
- **Never review in the session that wrote the code, or review open work.**
- **Never weigh whether a decision is right** — that is `/kf:challenge`.
- **Never report a finding without its file, line, kind and route.**
- **Never write anything but the one entry** — a deferral, a decision or a fix is the person's.

**How far that reaches:** `Write` and `NotebookEdit` are removed for the invoking turn, so no file
is created. `Edit` and the shell stay — the entry is an edit, and reading a commit is a command —
so *never edits code* is a refusal, not a structure. **The one file a review edits is the
tracker**, and the report says so.

**No hedging.** The report names every task reviewed and not, every finding with its route, and
the counts; a refusal names the exact command the next session runs.
