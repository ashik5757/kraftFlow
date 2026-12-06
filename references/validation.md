# Validation

> **What this file is.** The gate table — what a gate is, the columns that make it executable,
> when each one applies, who runs it, and **what "green" is allowed to mean.** Load it when
> building a project's gate table, when running gates, or when deciding whether a result counts.
>
> The *filled-in* table lives in the project's own `10-PROGRESS-TRACKER`, not here — this file
> defines its shape, and §7 holds the per-stack commands bootstrap fills it from. What each
> outcome does to a box belongs to `references/execute.md`, and the box states themselves to
> `references/notation.md`.

---

## 1. The problem a gate table solves

A definition of done written as prose — *"run the tests and the linter"* — **cannot be executed,
cannot be skipped on the record, and cannot be run on its own.** "All the tests" is therefore
unenforceable, and every project means something different by it.

A gate table makes the same sentence a thing a machine can run and a reader can audit.

**Gates are named, never numbered.** They are referenced for meaning — `unit`, `contract`, `e2e`
— so a name carries what it checks and survives being reordered. **This is deliberately not a
sixth register:** a gate has no identity to protect, no history to preserve, and nothing links
to one from six months of commit messages.

> **The gate *name* is universal; only the command is stack-specific.** `Gates: +contract` means
> the same thing in every language, and `verify --gate contract` works without knowing what runs
> underneath. That split is what keeps the rest of this methodology portable, and **§7 is the one
> place where the commands are allowed to appear.**

---

## 2. The columns

```markdown
| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `unit` | `<command>` | task | agent | yes |
| `e2e` | `<command>` | phase | user | yes |
| `perf` | `<command>` | milestone | user | no |
```

| Column | Holds | The failure it prevents |
|---|---|---|
| **Gate** | the universal name | A check referred to as *"the big one"* is a check nobody can ask for by name. |
| **Command** | exactly what runs, or `— n/a: <why>` | A gate with no command is an intention. Prose cannot be executed. |
| **Scope** | `task` · `phase` · `milestone` · `repo` | Running everything on every chunk is how a suite gets switched off; running nothing until release is how a release slips. |
| **Runs** | `agent` or `user` | An agent reporting a gate it never ran is the most direct lie this table can tell. |
| **Required** | `yes` or `no` | Without the column, every red is either fatal or ignorable — and teams settle on ignorable. |

### Scope — when a gate applies

| Scope | Runs |
|---|---|
| `task` | on every chunk |
| `phase` | when a chunk closes a phase |
| `milestone` | at sign-off |
| `repo` | only under `--all` |

**Scope is about cost, not importance.** A `milestone` gate is not a lesser check; it is one
whose cost is only worth paying when something is being signed off.

### Runs — `agent` or `user`

A `user` gate is **never run by the agent.** It is reported as *awaiting your run*, with the
exact command and what a good result looks like.

> **This column exists because some checks genuinely cannot be delegated** — they need hardware,
> a credential the agent must not hold, or a human looking at a screen. The alternative to
> declaring them is an agent that either skips them silently or claims a result it does not
> have. **Naming the gate and its owner is the only honest option**, and it costs one word.

The default split is seeded by the guardrails interview and is then **editable per gate** — the
project that trusts the agent with the unit suite but not the deploy smoke test is the normal
case, not an exception.

### Required — and why advisory gates are allowed to exist

`Required: no` marks an **advisory** gate: it runs, it reports, and a red result does not block
the box. Most projects have one or two — a performance check with a noisy baseline, a security
scanner with known false positives.

> **Pretending every gate is required is how teams learn to ignore red.** One gate that is red
> for a fortnight for reasons everybody knows teaches the whole team that red means *probably
> fine*, and that lesson then applies to every other gate in the table. **Mark it advisory and
> the signal survives.**

---

## 3. What "green" means

**Every required gate in scope passed, having actually run.** Three things are not green, and
each is a way a project lies to itself:

| Not green | Why it looks green |
|---|---|
| **An unrunnable gate** — command not found, suite collects zero tests | It exits 0, or it exits non-zero in a way the runner reports as *no tests to run* |
| **A skipped gate** | The box was flipped, so the record reads the same as a pass |
| **An advisory gate counted as required**, or the reverse | Nothing in the output says which it was |

**An unrunnable gate is red.** A gate that passes vacuously buys confidence it has not earned,
and **it is the single most common way a pipeline lies to a team for months** — nobody
investigates a green.

**A gate that did not run is not a gate that passed.** That is the invariant; this table is the
set of ways it gets broken by accident.

**A gate with nothing to read is neither green nor a failure of the change.** A plan check run on
a checkout with no plan set — a public clone that withholds it, a repository before its first
plan — exits with a code of its own, distinct from a failed check's, and the runner reports that
gate by name as having nothing to check. Counted as a pass, it is the unrunnable gate in the
table; counted as a failure, it fails every run on a checkout where the input can never exist,
and a pipeline that is always red is one nobody reads.

### The `Checks:` line

Every changelog entry ends in one, carrying **real numbers**:

```markdown
- **Checks:** `unit` **142 passed** (8 new); `types` clean; `lint` clean; `e2e` **awaiting your
  run** — `<command>`.
```

*"Tests pass"* is a sentence anybody can write without running anything. **"142 passed, 8 new"
is not**, and a `user` gate is reported as awaiting rather than quietly dropped.

---

## 4. `— n/a: <why>`, never omitted

A gate that does not apply **stays in the table** with its reason:

```markdown
| `migrations` | — n/a: this project stores nothing | — | — | — |
| `a11y` | — n/a: no user interface | — | — | — |
```

> **Stub-with-reason beats absence, and here it is load-bearing twice over.** A reader must never
> wonder whether `e2e` was considered and dismissed or simply forgotten — those look identical in
> an omission and cost very differently. And an `n/a` row is **queryable**: a project can ask
> what it is not checking, which is a question no amount of prose answers.

**`— n/a: not built` is a different claim from `— n/a: does not apply`, and it carries a task.**
The first says the gate should exist and does not yet; left unaccompanied it becomes a gate
nobody ever builds, written in the one place that makes it look considered.

---

## 5. Opt-in gates — the `Gates:` annotation

The defaults are whatever matches a task's scope. A task needing more declares it:

```markdown
- [ ] **4.3** billing: refund service + the endpoint that calls it.
  - **Deps:** 4.1 · **Read:** [05](05-PUBLIC-SURFACE.md#billing) · **Gates:** +contract
```

**This is what makes *"run all the defined tests"* precise:** the gates matching the scope, plus
whatever this task names. The annotation is additive only — **a task may add a gate and may never
remove one**, because a task that could exempt itself from the table is a task that will.

---

## 6. What a gate is not

| Not | Because |
|---|---|
| A test name | A gate is a *check with a command*; one gate usually runs many tests |
| A CI job | CI runs the gate table's commands — copied into the workflow when it is generated, and held to the table by `doctor` — and defines no list of its own. **Two definitions of green is the state this file exists to prevent** |
| A register entry | No identity, no history, nothing links to it. Names are enough |
| Optional because the task is small | The scope column already decides that, and it decided it in advance rather than in the moment |

---

## 7. The preset library

> **This is the one place in the methodology where stack-specific commands appear, and it is
> deliberate.** Every reference, every skill and every template names *gates* and never commands
> — which is what lets the same task line, the same `Gates:` annotation and the same
> `verify --gate contract` mean one thing everywhere. **The commands have to live somewhere, and
> a single labelled library is the only place where naming them does no damage.**

### The names are universal; only the command moves

| Gate | Answers |
|---|---|
| `unit` | does the smallest piece behave? |
| `types` | is it internally consistent before it runs? |
| `lint` | does it match the project's own conventions? |
| `build` | does it still assemble? |
| `contract` | does it still honour what the outside was promised? |
| `e2e` | does the whole path work with the pieces wired together? |
| `a11y` | can it be used by someone not using it the expected way? |
| `perf` | is it still inside its budget? |
| `security` | is it exposed to something known? |
| `migrations` | is the stored shape still in step with the code? |

**A project may add a gate outside this list** — a documentation site has `links`, an
infrastructure repo has `policy`, this methodology's own repo has `manifest`. The list is the
shared vocabulary, not a closed set; what matters is that a name means the same thing across
every project that uses it.

### Presets by stack

**Proposed, never imposed.** Each row arrives as a ⭐ default that the user confirms or edits.

| Gate | Python | Node / TypeScript | Go | Rust | Frontend | .NET |
|---|---|---|---|---|---|---|
| `unit` | `pytest -q` | `vitest run` | `go test ./...` | `cargo test` | `vitest run` | `dotnet test` |
| `types` | `mypy .` | `tsc --noEmit` | *(the compiler)* | *(the compiler)* | `tsc --noEmit` | *(the compiler)* |
| `lint` | `ruff check .` | `eslint .` | `golangci-lint run` | `cargo clippy -- -D warnings` | `eslint .` | `dotnet format --verify-no-changes` |
| `build` | — | `tsc -b` | `go build ./...` | `cargo build --release` | `vite build` | `dotnet build` |
| `contract` | `schemathesis run` | `pact-verifier` | `oapi-codegen --validate` | — | contract suite against mocked endpoints | — |
| `e2e` | `pytest tests/e2e` | `playwright test` | — | — | `playwright test` | `playwright test` |
| `a11y` | — | — | — | — | `axe` / `lighthouse --a11y` | — |
| `perf` | `k6 run load.js` | `k6 run load.js` | `go test -bench` | `cargo bench` | `lighthouse` | `k6 run load.js` |
| `security` | `pip-audit` | `npm audit --audit-level=high` | `govulncheck ./...` | `cargo audit` | `npm audit` | `dotnet list package --vulnerable` |
| `migrations` | the framework's pending-migration check | `prisma migrate diff --exit-code` | `goose status` | `sqlx prepare --check` | — | `dotnet ef migrations has-pending` |

**Projects that are not application code get their own presets**, and they are not second-class:

| Kind | Its gates |
|---|---|
| Documentation site | `links` · `build` · `a11y` |
| Infrastructure | `fmt` · `validate` · `plan` · `policy` |
| Library | `unit` · `types` · `build` · `contract` *(the public surface is the contract)* |
| Data pipeline | `unit` · `schema` · `freshness` · `backfill` |

### Detection — bootstrap fills the column, not the author

The stack is read from what is already in the repository:

| Found | Column |
|---|---|
| `pyproject.toml`, `setup.cfg`, `requirements.txt` | Python |
| `package.json` | Node / TypeScript — and Frontend if a browser bundler is configured |
| `go.mod` | Go |
| `Cargo.toml` | Rust |
| a `.csproj` or `.sln` | .NET |
| none of the above | ask, and offer the non-code presets above |

> **Detection is a proposal, presented for correction.** *"I found a Python project; here is the
> row I propose for each gate — correct me"* finishes in a minute. *"What is your test command?"*
> asks the user to recite something the repository already knows, and it is the kind of question
> that makes a tool feel like paperwork.

**Two or more manifests means two or more stacks, and the honest answer is more than one table**
— one per component, each labelled. A monorepo with one merged gate table is a monorepo where
half the gates are `— n/a` for reasons nobody wrote down.

### What a preset does not decide

**Scope, `runs` and `required` are never presets.** They depend on what the project is willing to
pay and whom it trusts, not on what language it is written in — a `e2e` suite is `task` scope on
a small service and `phase` scope on a large one, and no manifest knows which. The preset fills
the `Command` column and stops there.
