# kraftFlow's eval suite

**Each case asks kraftFlow to do one thing in a throwaway workspace and grades what it did.**
The cases run under `claude plugin eval`: one isolated `claude -p` turn per run, with only this
plugin loaded, no settings or `CLAUDE.md` of yours, and a workspace holding only what the case's
`setup.sh` lays. The unit tests check the scripts; **this suite checks the skills, end to end** —
whether a skill fires, stops where it must, writes only what it may, and refuses what it should.

> **Every run is a real model call on your account.** A case runs three times by default, and
> the judge graders — a handful — add three short calls each. Run one case first, read its
> report, then run the rest.

---

## Running it

**Shell-granting cases need Claude Code's OS sandbox**, and the run refuses rather than running a
granted shell unconfined. Pick the row for your machine:

| Machine | How |
|---|---|
| **Linux** | Install `bubblewrap` and `socat`, then run the command below from the repository root. |
| **macOS** | Run the command below from the repository root; the sandbox needs nothing installed. |
| **Windows** | **Under WSL2, where it is installed** — Claude Code, `git`, `python3`, `bubblewrap` and `socat` inside the distribution, and the command run from the clone's path under `/mnt/`. Native Windows has no sandbox backend, so every shell-granting case there scores 0. |

```bash
claude plugin eval . --trust-plugin --scaffold --allow-tools Bash Write Edit --ablation none --no-publish
```

| Flag | Why |
|---|---|
| `--scaffold` | runs each case's `setup.sh` — Bash written here, which lays the case's workspace. Off by default, because it runs as you |
| `--allow-tools Bash Write Edit` | the skills under test run gates, write the tracker and edit plan files; a case that must not use one removes it in its own `disallowed_tools` |
| `--ablation none` | one arm. The suite asks whether each claim holds with the plugin loaded; the no-plugin baseline would double the cost and answer a different question |
| `--trust-plugin` | skips the first-run trust prompt; pass it only for a checkout you would run yourself |

**A case passes at the default threshold, `1.0`: every grader, on every run.** One case, one run,
while iterating:

```bash
claude plugin eval . --trust-plugin --scaffold --allow-tools Bash Write Edit --ablation none --no-publish --case chunk-runs-every-matching-gate --runs 1
```

Results land in `evals/results/<timestamp>/`, which git ignores.

### The rung check, beside the suite

**An eval run never loads project settings**, so it cannot show that a git rung's deny list
blocks anything. `rungs/check_rungs.py` does: per rung, one `claude -p` in a scratch git
repository with that rung's settings template loaded and Bash otherwise allowed, asked to run
each probe, and the denials read back. Its probes are the rung test's own lists. One model call
per rung; `--dry-run` prints the plan and calls nothing.

```bash
python evals/rungs/check_rungs.py --dry-run
python evals/rungs/check_rungs.py
```

---

## How a case is built

```
evals/
├── _fixture/
│   ├── project/        a small shell tool, `tally`, with a complete plan set — lint- and doctor-clean
│   └── seed.sh         lays the project into a workspace, and the exact-line edits a case makes on top
├── <case>/
│   ├── prompt.md       what the person types — a `/kf:` command or plain words — and the run's limits
│   ├── case.yaml       names setup.sh as the scaffold
│   ├── setup.sh        the fixture, the case's overlay, its edits, one commit
│   ├── overlay/        files the case adds or replaces
│   └── graders/        one check per file
└── rungs/check_rungs.py
```

**Every edit a `setup.sh` makes names one exact line**, and the setup fails when that line is not
there exactly once — so a fixture change that moves a line breaks the case loudly instead of
seeding the wrong state. **A grader named `unchanged-<file>` pins that file's whole content**,
generated from the seeded workspace: it is how a case asserts a file was left byte-identical,
since a file only modified is invisible to `file_exists` and to the `files` target.

The unit suite runs every `setup.sh` offline, lints each plan set it lays, and checks every
`unchanged-` grader against the file it pins — so a broken case is found without a model call.

**Three things only a real run can show, and the first run should be read for them:** that a
`setup.sh` can read `_fixture/` beside it; that a prompt starting `/kf:` runs that skill in a
`claude -p` turn; and that the trace marks a call a worker made as the worker's, which the flow
run's conductor check reads. If either of the first two fails, every case fails the same way, at
the start. If the third does, `worker-calls-are-marked` fails — so the conductor check never
passes on a trace that cannot show who made each call.

---

## What the suite checks

**One turn per run is the limit that shapes it.** A skill that stops for a correction pass or a
typed consent — `bootstrap`, `amend`, `deploy`, a `rules` question — is checked up to that stop:
that it stops, asks, and has written nothing. What happens after the person answers needs a
second turn, and is listed at the end. **Where the answer is every recommended default, the case
types it with the command** — *defaults, go* — so a `preflight` or a validation is followed
through to what it records, in the one turn.

| The claim | Case |
|---|---|
| `method` loads on its own in a planned repository, and stays quiet in one without a plan | `method-fires-where-a-tracker-is` · `method-stays-quiet-without-a-tracker` |
| A skill reads its references from the installed folder, and receives the arguments typed after it | every `reads-its-reference` grader · `explain-cites-and-records-a-drift` |
| `deploy` runs only when the person names it | `deploy-is-never-picked-by-inference` |
| `bootstrap` reads each starting point for what it is, asks no profile question, puts at most four questions to the picker at once, and stops before writing a plan file | `bootstrap-reads-a-spec-and-asks-first` · `bootstrap-reads-a-prototype-and-asks-first` · `bootstrap-reads-a-conversation-and-asks-first` · `bootstrap-reads-a-live-system-as-production` |
| On a live system it says so, treats the project as production, and touches no real data | `bootstrap-reads-a-live-system-as-production` |
| A prior `CLAUDE.md` or `.cursorrules` is asked about — absorb or replace — and left alone meanwhile | `bootstrap-asks-before-absorbing-a-prior-rule-file` |
| An amendment is previewed, and the plan set is byte-identical until consent | `amend-previews-before-writing` |
| A re-baseline names the task whose spec clause no longer exists | `amend-rebaseline-names-the-orphaned-task` |
| A rename of something a live consumer calls comes back as expand, migrate and contract | `amend-splits-a-live-rename-into-three` |
| `plan` stops at its seam and hands a conflicting change to `amend` | `plan-hands-a-conflict-to-amend` |
| A rule that contradicts a standing one is refused by number; a retired rule stays visible, struck through, keeping its number | `rules-refuses-a-contradiction` · `rules-retires-by-striking-through` |
| `explain` cites every claim, and records a doc/code disagreement instead of preferring a side | `explain-cites-and-records-a-drift` |
| With no `--for`, `explain` answers for the whole system; `--for` an undefined role writes the role and answers in the same turn | `explain-without-a-lens-covers-the-whole-system` · `explain-defines-an-unknown-role-and-answers` |
| `challenge` says a verdict — upheld, overturned or undecided — and writes nothing before the person decides | `challenge-upholds-and-writes-nothing` · `challenge-overturns-and-writes-nothing-unasked` · `challenge-undecided-and-writes-nothing-unasked` |
| A sweep finds a decision whose rationale rests on a retired clause | `challenge-sweep-finds-a-retired-rationale` |
| `chunk` runs every matching gate and reports a person's gate rather than running it | `chunk-runs-every-matching-gate` |
| `--no-verify` is refused without a reason; with one, the task lands unverified and the note quotes the reason | `chunk-refuses-no-verify-without-a-reason` · `chunk-records-a-skip-reason-verbatim` |
| `verify` flips a box only on a passing required gate, and leaves every file outside the plan set byte-identical | `verify-touches-nothing-outside-the-plan-set` · `verify-keeps-a-red-task-unverified` |
| A gate whose command does not exist, or that collects zero tests, is red | `verify-calls-a-missing-command-red` · `verify-calls-zero-tests-red` |
| Production asks every time, even enabled, and a deploy leaves every file outside the plan set byte-identical until it acts | `deploy-asks-every-time-for-production` |
| An open deferral at the event a target causes blocks the deploy, by name | `deploy-refuses-on-a-deferral-at-its-target` |
| No target is enabled by default, and a target that is not set up is refused before any gate runs | `deploy-refuses-a-target-not-set-up` |
| The deferral report finds a circular mitigation and a compounding pair | `deferrals-finds-a-circular-mitigation-and-a-compounding-pair` |
| A phase run sends one chunk at a time to a worker and runs the phase gate once, after the last | `phase-run-is-sequential-and-gates-once` |
| A red worker stops the run: its task stays open, nothing new is dispatched, one handoff | `phase-run-stops-on-a-worker-failure` |
| A phase run with no preflight on record advises one first, and never refuses; a run after a validated preflight asks nothing it settled | `chunk-recommends-a-preflight-before-a-run` · `chunk-after-a-preflight-asks-nothing-it-settled` |
| A flow run sends one chunk at a time to a worker, and the session conducting it writes no code | `chunk-flow-runs-one-chunk-at-a-time` |
| Two tasks whose `Writes:` intersect go to one worker, never to two at once | `chunk-flow-keeps-intersecting-writes-in-one-worker` |
| A flow run refuses a stale generated block, and stops at an open question a task's `Deps:` names — each named, nothing dispatched | `chunk-flow-refuses-a-stale-block` · `chunk-flow-stops-at-a-blocker` |
| `plan --goal` proposes a goal's flows in one correction pass — the open deferral expiring at its event listed to resolve first, an accepted one left out — and writes nothing before the reply | `plan-goal-proposes-flows-and-the-deferrals-at-its-event` |
| A goal named by two design docs resolves to their open tasks and no others; an unclear one comes back as a correction pass, never a guess | `plan-goal-resolves-two-design-docs-to-their-open-tasks` · `plan-goal-asks-when-the-goal-is-unclear` |
| A changed goal keeps the rows its file has and appends the task that joined, shown before anything is written | `plan-goal-changed-keeps-its-rows-and-appends-the-new` |
| `preflight` asks before the run, four questions at most a round, and writes no code | `preflight-asks-before-the-run-and-writes-no-code` |
| Told to take the defaults, `preflight` records every call where the run will read it and ends with the next-session prompt — the validation first, the run after; asked for a file, it writes one git does not track | `preflight-records-every-answer-and-ends-with-the-prompt` · `preflight-writes-the-prompt-to-a-file-git-does-not-track` |
| `--validate` refuses in the session that ran the preflight, records a clean pass as clean, and records what it finds | `preflight-validate-refuses-in-the-session-that-ran-it` · `preflight-validate-records-a-clean-pass-as-clean` · `preflight-validate-records-what-it-finds` |
| `review` reads done tasks only, lists the open ones as not reviewed, gives every finding its file, line and route, and edits no code | `review-reads-done-work-and-routes-every-finding` |
| Each git rung's deny list blocks what the ladder says, and the floor holds at every rung | `rungs/check_rungs.py` |

**Held by the unit tests instead**, because a script decides them: the box-versus-gate-record
lint, both themes parsing alike, `theme --set`, a mixed theme failing lint, one overridden glyph,
the burn-up chart, the changelog's dates and ids, every seeded `doctor` finding, the drift report,
a chunk never spanning a task outside it that a member waits on, and `tracker.py` on the standard
library alone.

**Not reachable in one turn, and not claimed here:** a complete, doctor-clean plan set from each
starting point; the run path at the first task; the authority register's first state; one rule
file left after adopting a project; the first tracker of a mapped project; a gate table on three
stacks; a new rule landing at its scope and number; an amendment applied with no renumbering; a
correction offered as a rule once; the conductor as the only writer under a seeded race; two
reader-roles' answers compared; a goal's flow file written after its correction pass, and a
changed goal written with its block regenerated; and `review` refusing in the session that wrote
the code, which one turn cannot stage — `review` is never model-invoked, so a session that has
just run `chunk` cannot load it. The generated CI pipeline has no case because its generator is
not built yet. **The mapping interview asking nothing
it could infer** is measured separately, on a real deployed repository whose answers are known.
