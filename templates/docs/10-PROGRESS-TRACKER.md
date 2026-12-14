# 10 — Progress tracker

**★ What is the build order, what is done, and what is next?**

<One paragraph anchoring the build order to the milestones in `01` and to the dependency layers:
what this phase set is driving toward, and what part of the milestone is *not* this repo's work.>

**Legends — box states, question statuses and scope tags — are declared once in
[00 §Legends](00-README.md#legends)** and are read by both the human and the parser.

---

## Standing assumptions {#standing-assumptions}

**Assumed for every task in this file — never re-asked per task.** Each flag states what it
permits, what happens when it flips, and who sweeps this file on the flip.

```
PROJECT_PHASE    = <development | production>     BREAKING_CHANGES = <allowed | deprecate-first>
DATA_POLICY      = <wipe-and-reseed | preserve>   TARGET_SCALE     = <the number that matters>
```

### `PROJECT_PHASE = development`

<!-- The highest-leverage block in the tracker: one named flag that silences a whole class of
     recurring questions, WITH ITS OWN WRITTEN REVOCATION CLAUSE. Keep it. -->

**A standing assumption for every task in this file — never re-ask it per task.** Until this line
reads `production`, the database holds **no data worth preserving** and may be wiped and
re-seeded at any time. Concretely:

- **Destructive migrations are allowed.** No backfill step is required, and none should be
  written "just in case".
- **"What happens to existing rows?" is not a design constraint.** *Wipe and re-seed* is an
  acceptable answer. Do not raise it as an open question, an assumption at handoff, or a caveat.
- **Breaking API changes need no deprecation alias.**
- **Seed fixtures are the recovery path**, not migrations.

**When this flips to `production`,** all four allowances are withdrawn: migrations must be
backward-compatible or carry a backfill, API paths need a deprecation window, and **whoever flips
it sweeps this file for tasks that assumed otherwise.**

<!-- ADAPTING THIS BLOCK. The four allowances above are written for a project with stored data,
     which is the common case. A project with none keeps the SHAPE and substitutes its own four:
     what may be changed freely now, what question is not a design constraint, what needs no
     compatibility shim, and what the recovery path is. The mechanism is "one named flag, four
     named allowances, and an explicit revocation clause" — not the word "migration".

     A project adopting this methodology against a system ALREADY RUNNING starts at
     `PROJECT_PHASE = production`, so all four allowances are withdrawn from its first task
     rather than withdrawn later by someone's memory. -->

### `<OTHER_FLAG> = <value>`

<What it permits · what happens when it flips · who sweeps this file on the flip.>

---

## How to use each task {#how-to-use-each-task}

Each task carries annotations so it can be picked up part-by-part:

- **Deps:** the task ids that must be complete first (`—` = none beyond project setup). May name
  an unresolved question, so a task blocked on an answer is *visibly* blocked.
- **Read:** the doc sections to read to implement *that* task, with the topic in parentheses.
- **Gates:** *(optional)* opt-in validation gates beyond the defaults, as `+name`.
- **Writes:** *(optional)* the write scope, for parallel dispatch. Undeclared is never
  parallelised.

**A task changes what the repository holds** — code, configuration, tests, docs, the plan, a
release; a check run on one machine is never a task: where it decides a box it is that box's gate,
and where it decides nothing it is a local check, kept in the lab's records with its date.

> **Assumed for every task, not repeated:** read [00-README](00-README.md) and
> [01-OVERVIEW](01-OVERVIEW.md) once for context; read [03-MODULES](03-MODULES.md) for the target
> module's responsibilities; follow the **Definition of done** at the bottom of this file.

<!-- This blockquote is the cheapest device in the tracker: it is what keeps Read: lists to three
     or four entries instead of ten. A Read: list long enough to feel like homework gets skipped,
     and that costs the method its one distinguishing property. -->

---

## Phase 0 — <theme>

<!-- A phase carrying a design shift opens with a blockquote brief: what inverts, which design
     doc specifies it, what it supersedes, and a numbered "N things bound this whole phase".
     A deliberate deviation from the design doc's ordering is declared here, WITH THE REASON. -->

- [ ] **0.1** <area>: <what ships, imperative, naming the concrete artifacts>.
  - **Deps:** — · **Read:** [<doc>](<doc>.md#<anchor>) (<topic>)
- [ ] **0.2** <area>: <what ships>.
  - **Deps:** 0.1 · **Read:** <…>

## Phase 1 — <theme>

- [ ] **1.1** <area>: <what ships>.
  - **Deps:** <ids> · **Read:** <…>

<!-- A large phase — around thirty tasks — also carries a context-mapping table:
     | Design § | Task | Decisions / locked artefacts |
     one row per design-doc section. That is how a thirty-task phase stays traceable. -->

---

## Build order {#build-order}

```
<0 → 1 ∥ 2 → 3>
```

`→` is *then*; `∥` is *may run alongside*. **Derived from `Deps:`, re-sorted on every amendment.**

<!-- Where execution order diverges from numeric order, state why in one sentence here.
     A divergence with no stated reason is a lint failure. -->

## Critical path {#critical-path}

<!-- kf:generated:critical-path · <tool> · <YYYY-MM-DD> -->
<Regenerated, never hand-edited. Longest chain, the startable set, and the blocked set with
blockers named. If more than one chain shares the maximum depth, say how many.>
<!-- /kf:generated:critical-path -->

---

## Definition of done {#definition-of-done}

**Per task, every task:**

1. **Implement only what the task names.** Anything outside it → stop and ask. **Anything the
   task adds that runs is wired into the declared run path
   ([15 §1](15-DEPLOYMENT.md#run-path)) in the same change, or the task is not done.**
2. **Run every validation gate matching the task** (table below).
3. **Flip the box** — never without an as-built note.
4. **Write the as-built note:** what was created concretely, **the test count**, and in bold
   **what was deliberately left out, with its `DEF-#`**.
5. **Append a changelog entry** ending in a `Checks:` line with real numbers.
6. **Hand off** in four parts: What I did · Commands to verify · Anything to check · Not
   completed. **No hedging.**

### Validation gates

<!-- The gate NAME is universal; only the Command column is stack-specific. A gate that does not
     apply is listed as "— n/a: <why>", never omitted. An unrunnable gate reports RED, never
     green — a vacuous pass buys confidence it has not earned.

     The `doctor` row runs the installed plugin's script, so its command names the variable the
     plugin's folder fills: the verification and deploy skills write their own folder in its
     place before they run the row, and the generated CI workflow fetches the release you
     installed and sets the variable to it. The row carries no strict flag: errors fail and
     warnings are counted. Write the flag into the cell if you want warnings to fail too —
     locally and in CI alike, since both run this one cell. -->

| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `unit` | `<command>` | task | agent | yes |
| `types` | `<command>` | task | agent | yes |
| `lint` | `<command>` | task | agent | yes |
| `build` | `<command or — n/a: why>` | phase | agent | yes |
| `contract` | `<command or — n/a: why>` | phase | agent | yes |
| `doctor` | `python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"` | phase | agent | yes |
| `e2e` | `<command or — n/a: why>` | phase | <user> | yes |
| `security` | `<command or — n/a: why>` | milestone | agent | <no — advisory> |

---

<!-- FOLDED REGISTERS GO HERE. A project that chose to fold 08, 09 and 12 into this file, rather
     than keep the default separate files, writes them as three sections between the definition
     of done and the changelog - in this order, under these anchors, which are the ones 00's ▸
     cells link:

         ## Decision register {#decision-register}   08 - the D-# table, then 08's other axes
         ## Open questions {#open-questions}         09 - every Q-# with its ⭐ default
         ## Amendments {#amendments}                 12 - every A-# record

     An amendment record is ### A-<n> here, not the ## A-<n> its own file uses, because the
     section heading has taken the ##. Open questions keep their ### Q<n> here: the section
     heading stands in for 09's "## Ours - Q-#", and 09's other sections - Owed by someone else,
     Resolved, Out of scope, Locked - follow the last question at ###, each only if used.
     Here and nowhere else: above the phases they would bury
     the startable work under history that only grows, and everything below "## Changelog" is
     the log, to a reader and to `chart` alike. Kept separate, delete this comment. 13 is never
     folded, here or anywhere. -->

## Changelog {#changelog}

Running log of work, one entry per chunk. Newest at top. **Dates are absolute (UTC)** — the
burn-up chart reconstructs its series from these headings, and a relative date cannot be parsed.

### <YYYY-MM-DD> — **<ids>** done: <the headline, as "what is now true">

- **<id> — <the claim>.** <why it was previously safe> <the failure mode, and whether it was silent>
- **<the design choice> is <X>, not <Y>.** <why the alternative fails>
- **Checks:** <gate> **<N> passed** (<M> new); <gate> clean; <gate> clean.
