# 10 — Progress tracker

**★ What is the build order, what is done, and what is next?**

Phase 1 makes a counter exist; phase 2 tidies the commands around it.

**Legends are declared once in [00 §Legends](00-README.md#legends)** and read by both the human
and the parser. The decision register, the open questions and the amendments are the three
sections before the changelog — folded in by choice ([D-1](#decision-register)).

---

## Standing assumptions {#standing-assumptions}

**Assumed for every task — never re-asked per task.**

```
PROJECT_PHASE    = development        BREAKING_CHANGES = allowed
DATA_POLICY      = store is a file    TARGET_SCALE     = 100 counters
```

### `PROJECT_PHASE = development`

**Nobody but the maintainer has a store yet.** The store's format may change without a
migration. **When this flips to `production`, whoever flips it sweeps this file for tasks that
assumed otherwise.**

---

## How to use each task {#how-to-use-each-task}

**Deps:** ids that must close first. **Read:** the sections to read for *that* task.
**Gates:** opt-in gates, as `+<name>`. **Writes:** the write scope — *undeclared is never
parallelised*.

> **Assumed for every task, not repeated:** read [00](00-README.md) and [01](01-OVERVIEW.md) once;
> follow the **Definition of done** below; honour [00 §Principles](00-README.md#principles).
> **Everything here is `v1` scope.**

---

## Phase 1 — Counting

- [x] **1.1** Skeleton: `src/tally.sh`, the store file, the gate table. _(`src/tally.sh` — the command dispatcher; `tests/run.sh` — the unit gate, 1 test. **Nothing left out.**)_
  - **Deps:** — · **Read:** [15 §1](15-DEPLOYMENT.md#run-path) (run path)
- [x] **1.2** `tally add <name>` and `tally show`. _(`src/store.sh` — `store_get`, `store_set`, the 100-counter limit; `tally add` and `tally show` in `src/tally.sh`, 3 tests. **Left out: an index for `show` → [DEF-1](13-DEFERRALS.md#def-1).**)_
  - **Deps:** 1.1 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (counter, store)
- [ ] **1.3** `tally reset <name>` — set one counter back to zero, refusing a name the store does not hold.
  - **Deps:** 1.2 · **Read:** [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-1, NFR-2)

## Phase 2 — Tidying

- [ ] **2.1** `tally rm <name>` — delete a counter, refusing a name the store does not hold.
  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1)
- [ ] **2.2** `tally total` — print the sum of every count in the store.
  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total)

---

## Build order {#build-order}

```
1  →  2
```

**Derived from `Deps:`.** Phase 2 needs only 1.2, so it can start before 1.3 closes.

---

## Definition of done {#definition-of-done}

1. **Implement only what the task names.** Anything outside it → stop and ask.
2. **Run every matching gate.** **An unrunnable gate is red, never green.**
3. **Flip the box** — never without an as-built note.
4. **Write the note:** what was created, **the test count**, and in bold **what was left out,
   with its `DEF-#`**.
5. **Append a changelog entry** ending in `Checks:` with real numbers.
6. **Hand off** in four parts, **no hedging**.

### Gate table {#gate-table}

| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `unit` | `sh tests/run.sh` | task | agent | yes |
| `style` | `sh tests/style.sh` | task | agent | **no — advisory** |
| `smoke` | `sh tests/smoke.sh` | phase | **user** | yes |
| `types` | — n/a: the shell has no type checker | — | — | — |
| `build` | — n/a: nothing is compiled | — | — | — |
| `migrations` | — n/a: the store's format changes with no migration until `production` | — | — | — |

> **`smoke` is `runs: user`.** The agent reports it as *awaiting your run* and never runs it.

---

## Decision register {#decision-register}

*`08-TRACEABILITY`, folded into this file by choice — [D-1](#decision-register).*

| # | Decision | How it is handled |
|---|---|---|
| **D-1** | **The decision register, the open questions and the amendments are folded into this file.** | A two-phase plan gains from one file to open. |
| **D-2** | **The store is a text file, one `name count` per line.** | Readable and diffable; a database would be a dependency for two fields. |

---

## Open questions {#open-questions}

*`09-OPEN-QUESTIONS`, folded into this file by choice — [D-1](#decision-register).*

### Q1 — Should `tally show` sort its output? {#q1} ⭐
Today it prints in store order. **⭐ No — store order**, which is the order counters were added.

---

## Amendments {#amendments}

*`12-AMENDMENTS`, folded into this file by choice — [D-1](#decision-register).*

No amendment yet.

---

## Changelog {#changelog}

One entry per chunk, newest at top. **Dates are absolute (UTC).**

### 2026-11-20 — **1.1, 1.2** done: a counter can be added and shown

- **The store is one text file**, rewritten whole on every write ([D-2](#decision-register)).
- **Checks:** `unit` **4 passed** (4 new); `style` clean.
