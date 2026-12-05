# 10 — Progress tracker

**★ What is the build order, what is done, and what is next?**

Two phases drive to [MS-2](01-OVERVIEW.md#2-milestones): phase 1 makes a link exist, phase 2
makes it resolve. **Not this repo's work:** serving the redirect. The host does that.

**Legends are declared once in [00 §Legends](00-README.md#legends)** and read by both the human
and the parser. The decision register, the open questions and the amendments are the three
sections before the changelog — folded in by choice, not filed as `08`, `09` and `12`
([D-3](#decision-register)).

---

## Standing assumptions {#standing-assumptions}

**Assumed for every task — never re-asked per task.**

```
PROJECT_PHASE    = development        BREAKING_CHANGES = allowed
DATA_POLICY      = store is git       TARGET_SCALE     = 2,000 links
```

### `PROJECT_PHASE = development`

**Until this reads `production`, no published code resolves to anything a stranger has seen.**

- **Store field names may change without a migration** — `shrt` rewrites the whole file on every
  write, so a shape change is a re-render.
- **"What about links people already have?" is not a design constraint.** Nobody has one.
- **A code may be regenerated.** Stability is promised at the first publish, not before.
- **The recovery path is `git checkout` on the store**, not a restore.

**When this flips — at the first publish to the real domain, task 2.3 —** all four are withdrawn,
and **whoever flips it sweeps this file for tasks that assumed otherwise.**

### `DATA_POLICY = store is git`

Nothing to back up, nothing to migrate. **The store's history *is* `git log`**, which is what
makes [NFR-2](01-OVERVIEW.md#6-non-functional-requirements) free rather than a feature.

---

## How to use each task {#how-to-use-each-task}

**Deps:** ids that must close first. **Read:** the sections to read for *that* task.
**Gates:** opt-in gates, as `+<name>`. **Writes:** the write scope — *undeclared is never
parallelised*. **Blast:** / **Rollback:** on anything that changes what a visitor sees.

> **Assumed for every task, not repeated:** read [00](00-README.md) and [01](01-OVERVIEW.md) once;
> follow the **Definition of done** below; honour [00 §Principles](00-README.md#principles).
> **Everything here is `v1` scope.**

---

## Phase 1 — The store and the terminal

- [x] **1.1** Repo skeleton: the Go module, `docs/` with its registers folded into `10`, the run path, the filled-in gate table. _(`go.mod`, `cmd/shrt/main.go`, `Makefile`, six plan files, 2 tests. **The gate table was filled in before the first command existed**, so `build` and `lint` already ran when 1.2 landed. **Nothing left out.**)_
  - **Deps:** — · **Read:** [15 §1](15-DEPLOYMENT.md#run-path) (run path), [10 §Gates](10-PROGRESS-TRACKER.md#gate-table) (what to fill in)
- [x] **1.2** The store: the link record, the loader, a validator that refuses a malformed file. _(`internal/links/store.go` — `Load`, `Save`, `Validate`; the record is `code`, `url`, `note`; an unparseable store is a hard error, **never a silent empty set**, 9 tests. **Provenance left out → [DEF-2](13-DEFERRALS.md#def-2).**)_
  - **Deps:** 1.1 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (store vs map), [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-4)
- [x] **1.3** Code generation: random base62(5), scanned against the loaded store before the code is handed back. _(`internal/links/code.go`; `Generate` redraws on a hit and errors after 8 rather than looping, 11 tests. The decision is [D-2](#d-2), **challenged and upheld 2026-10-30**. **Left out: a re-check at publish time, so a duplicate drawn on two branches survives the merge → [DEF-1](13-DEFERRALS.md#def-1).**)_
  - **Deps:** 1.2 · **Read:** [01 §7](01-OVERVIEW.md#7-design-targets-and-assumptions) (code space), [10 §D-2](10-PROGRESS-TRACKER.md#d-2) (why not a hash)
- [x] **1.4** `shrt add <url> [--note]` — generate, append, save. _(`cmd/shrt/add.go`; a second `add` of one URL yields a second code, which [MS-1](01-OVERVIEW.md#2-milestones) requires and a hash would refuse, 6 tests. **Nothing left out.**)_
  - **Deps:** 1.3 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1 acceptance)
- [x] **1.5** `shrt list` and `shrt rm <code>`. _(`cmd/shrt/list.go`, `cmd/shrt/rm.go`; `rm` **burns the code** per [00 §Principles](00-README.md#principles) rule 2, 7 tests. **Whether that is right is [Q2](#q2), carrying a ⭐ default so nothing waits.**)_
  - **Deps:** 1.4 · **Read:** [00 §Principles](00-README.md#principles) (rule 2, code reuse)
- [x] **1.6** `shrt build` — one `<code>/index.html` per link, meta refresh. _(`internal/render/html.go`, 5 tests. **Superseded by [A-1](#a-1) → 2.6**: it shipped, it worked, and the requirement moved. It stays `done` and keeps its number — **which is why 2.6 is a `Revise` and not a `Fix`.** Nothing left out.)_
  - **Deps:** 1.4 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (map)

## Phase 2 — Publishing

> **This phase opens with a change of mechanism.** [A-1](#a-1) replaced per-code HTML with the
> host's native map after a code followed locally reached its target with no referrer. **Three
> rules bind the rest:** the map is rendered and never edited; nothing publishes without
> rendering first; `production` asks every time, whatever the config says.

- [-] **2.1** ~~The no-JS fallback page and the 404 template.~~ _(**Cancelled by [A-1](#a-1)**: the host's redirect engine answers both — an unmatched path gets the host's own 404, and a native redirect needs no JavaScript. The number stays burned.)_
  - **Deps:** 1.6 · **Read:** [10 §A-1](10-PROGRESS-TRACKER.md#a-1) (why this went away)
- [ ] **2.2** `shrt publish <target>` — render, then upload the map. _(**Amended [A-1](#a-1):** publishes one map file rather than a directory tree.)_
  - **Deps:** 2.6 · **Read:** [15 §3](15-DEPLOYMENT.md#targets) (targets), [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-4) · **Writes:** `internal/publish/**`, `15 §3`
- [ ] **2.3** Wire `local`, `preview` and `production` — token from the environment, per-deploy question on `production`.
  - **Deps:** 2.2 · **Read:** [15 §3](15-DEPLOYMENT.md#targets) (consent vs config), [15 §2](15-DEPLOYMENT.md#git-ladder) (the rung) · **Blast:** every live short link · **Rollback:** [15 §5](15-DEPLOYMENT.md#rollback), republish from a known-good commit
- [ ] **2.4** Refuse to publish a map holding a duplicate code, naming the code and both links, or more lines than the host's rule limit. **Carries [DEF-1](13-DEFERRALS.md#def-1) and [DEF-4](13-DEFERRALS.md#def-4).** _(**Amended [A-1](#a-1):** checks the rendered map rather than the directory tree.)_
  - **Deps:** 2.2 · **Read:** [13 §DEF-1](13-DEFERRALS.md#def-1) (the exposure), [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-1)
- [ ] **2.5** Link provenance: `created` and `by`, written on `add` and never edited after. **Carries [DEF-2](13-DEFERRALS.md#def-2).**
  - **Deps:** 1.2 · **Read:** [13 §DEF-2](13-DEFERRALS.md#def-2) (what cannot be reconstructed), [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (the store) · **Writes:** `internal/links/**`, `01 §4.1`
- [x] **2.6** **Revise (supersedes 1.6):** emit `build/_redirects`, the host's native map. _(`internal/render/redirects.go`, 8 tests; `html.go` **deleted in the same change** — two renderers is the two-sources-of-truth failure in miniature, and the one nobody deletes later because neither looks unused. **Nothing left out.**)_
  - **Deps:** 1.6 · **Read:** [10 §A-1](10-PROGRESS-TRACKER.md#a-1) (the amendment), [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (map)
- [?] **2.7** Check the rendered map against the host's redirect syntax before it can be published. _(`scripts/check-redirects.sh`, `redirects_test.go`, 4 tests. **Gates skipped:** contract — the host's validator is a network call and nothing here may make one during a chunk. The box is `unverified`, and `verify --gate contract` closes it. **Left out of the check: the host's 404 → [DEF-3](13-DEFERRALS.md#def-3), its rule limit → [DEF-4](13-DEFERRALS.md#def-4).**)_
  - **Deps:** 2.6 · **Read:** [10 §Gates](10-PROGRESS-TRACKER.md#gate-table) (the contract row) · **Gates:** +contract

---

## Build order {#build-order}

```
1  →  2
```

**Derived from `Deps:`, re-sorted on every amendment.** Execution order matches numbering here
and stops doing so the moment a third phase exists — [A-1](#a-1) already added 2.6 and 2.7 after
2.1 through 2.5 were written.

## Critical path {#critical-path}

**Generated — never hand-edited.** Regenerate with
`python scripts/tracker.py --docs examples/url-shortener/docs graph --emit`.

<!-- kf:generated:critical-path · tracker.py · 2026-11-17 -->
```
1.1 → 1.2 → 1.3 → 1.4 → 1.6 → 2.6 → 2.2 → 2.3
```

**8 deep.** **There are 2 co-equal chains of this depth, not one** — shortening any single one changes nothing until the others move too.

**Startable now:** 2.2, 2.5
<!-- /kf:generated:critical-path -->

---

## Definition of done {#definition-of-done}

1. **Implement only what the task names.** Anything outside it → stop and ask. **Anything the
   task adds that runs is wired into the declared run path ([15 §1](15-DEPLOYMENT.md#run-path))
   in the same change, or the task is not done.**
2. **Run every matching gate.** **An unrunnable gate is red, never green.**
3. **Flip the box** — never without an as-built note.
4. **Write the note:** what was created, **the test count**, and in bold **what was left out,
   with its `DEF-#`**.
5. **Append a changelog entry** ending in `Checks:` with real numbers.
6. **Hand off** in four parts, **no hedging**.

### Gate table {#gate-table}

**The gate name is universal; only the command is this project's.** A gate that does not apply is
`— n/a: <why>`, never omitted.

| Gate | Command | Scope | Runs | Required |
|---|---|---|---|---|
| `unit` | `go test ./...` | task | agent | yes |
| `lint` | `golangci-lint run` | task | agent | yes |
| `build` | `go build ./...` | task | agent | yes |
| `contract` | `scripts/check-redirects.sh build/_redirects` | phase | agent | yes |
| `doctor` | `python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"` | phase | agent | yes |
| `e2e` | `scripts/smoke.sh <target>` | phase | **user** | yes |
| `security` | `govulncheck ./...` | milestone | agent | **no — advisory** |
| `types` | — n/a: **the Go compiler is the type check**, and `build` runs it | — | — | — |
| `a11y` | — n/a: no interface — a browser only ever sees a redirect | — | — | — |
| `perf` | — n/a: the host serves a static file; nothing has a runtime budget | — | — | — |
| `migrations` | — n/a: the store is a file, versioned by git | — | — | — |

> **`e2e` is `runs: user`, and that is not a formality.** It needs a published map and a real
> browser, so the agent reports it as *awaiting your run* — **it never runs it and never records
> it as passed.** `contract` is opt-in, named by 2.7, because a rendered map is all it can check.
>
> **`doctor` is the one command that is not this project's** — it is the plugin's, run from the
> installed copy, so its cell names the variable that copy's folder fills. The skills that run
> gates fill it in themselves, and CI fetches the release installed. The cell carries no strict
> flag, so warnings are counted and do not fail, here and in CI alike.

### Definition of done — MS-2 {#definition-of-done--ms-2}

- [ ] A code added at a terminal resolves in a browser **within one publish**.
- [ ] **A duplicate code refuses the publish**, naming the code and both links — closing [DEF-1](13-DEFERRALS.md#def-1).
- [ ] `production` asks before every publish, **with the target enabled in config** — verified, not assumed.
- [ ] A bad publish is undone by the command in [15 §5](15-DEPLOYMENT.md#rollback), from a clean checkout.
- [ ] The repository holds **no host token**; `.env.example` names it and holds nothing.
- [ ] `shrt build` on an unchanged store produces a byte-identical map.

---

## Decision register {#decision-register}

*`08-TRACEABILITY`, folded into this file by choice — [D-3](#decision-register).*

| # | Decision | How it is handled |
|---|---|---|
| **D-1** | **The store is a JSON file in the repository. There is no datastore.** | Every link is a reviewed diff and its history is `git log`. A hosted key-value store buys instant writes and costs the audit trail, the free rollback, and running with nothing installed. |
| **D-2** | **A code is random base62(5) with a collision scan — not a truncated hash of the URL.** | See below. **Challenged 2026-10-30 and upheld**, and recorded at the maintainer's request, so the alternative is read rather than re-argued. |
| **D-3** | **The decision register, the open questions and the amendments are folded into this file, not filed as `08`, `09` and `12`. `13` stays its own file.** | A two-phase plan measured in weeks gains from one file to open: a `Read:` into a register lands in the file already open. **Separate files are the default, and lost here on that alone.** Unfolding later moves every anchor that points in, so it would be an amendment. |
| **D-4** | **The map is the host's native redirect file, not HTML with a meta refresh.** | *Registered 2026-11-02 by [A-1](#a-1).* Preserves the referrer, one request instead of two, no JavaScript. Retires the renderer built at 1.6 in full. |

### D-2 — random code with a scan, not a hash of the URL {#d-2}

*Registered 2026-10-08 (task 1.3).*

**The decision.** Draw 5 random base62 characters, scan the loaded store, redraw on a hit; eight
hits in a row is an error, not a ninth attempt.
**Why it is feasible.** The store is loaded in full anyway, so the scan costs nothing a publish
was not already paying.
**Consequences.** Two `add`s of one URL give two codes, which [MS-1](01-OVERVIEW.md#2-milestones)
requires. The scan is linear — the first thing to look at past ~10,000 links ([Q1](#q1)).
**Interacts with** [D-1](#decision-register): the scan is free only because the store is already
in memory.

#### Rejected alternatives

**The first 5 base62 characters of `sha256(url)`** — raised by the maintainer, 2026-10-30.

**Loses on correctness:** truncated hashes collide, and **the failure is silent.** Two URLs
produce one code, the second write wins, and everyone holding the first link lands somewhere else
— no exception, no log line. A scan can refuse; **a hash has nothing to refuse with**, because by
the time the collision exists the code has already been handed out as correct.

**Wins on idempotence and statelessness:** re-adding a URL would be a no-op, and a code could be
recomputed from the URL with no store in hand. Both are real; the second would matter if codes
ever had to be regenerated offline.

**Would be reopened by:** a requirement that one URL must always give one code — printing codes
on physical signage would do it — **or** a code length past 10 characters, where truncated
collisions stop being a practical concern at this scale.

---

## Open questions {#open-questions}

*`09-OPEN-QUESTIONS`, folded into this file by choice — [D-3](#decision-register).*
**Every question ships a ⭐ default, so no task is blocked waiting for an answer.**

### Q1 — How long should a code be? {#q1} ⏳
Five characters is 916 million combinations. Both the collision rate and the linear scan cost
move with store size. **⭐ Five, revisit at 10,000 links** — not because five breaks there, but
because that is where the scan stops being free and the two questions should be answered together.

### Q2 — Does `rm` free the code for reuse? {#q2} ⏳
Currently burned. Reuse would keep codes short forever. **⭐ No — burned.** A reused code points
somewhere new for everyone already holding it, which is [DEF-1](13-DEFERRALS.md#def-1)'s failure
by another road. *The default costs longer codes eventually; the alternative costs a wrong
redirect nobody can detect.*

---

## Amendments {#amendments}

*`12-AMENDMENTS`, folded into this file by choice — [D-3](#decision-register).*

### A-1 — the redirect map replaces per-code HTML {#a-1} · 2026-11-02

**Trigger.** Following a code through `make dev`, the maintainer saw the request reach its target
with no referrer — the meta-refresh page had dropped it.

**In one sentence.** The map becomes the host's native redirect file rather than one HTML page
per code — the referrer survives, one request instead of two, no JavaScript.

**Blend record**

| Added | Amended | Cancelled | Superseded |
|---|---|---|---|
| 2.6, 2.7 | 2.2 (intent + deps), 2.4 (what it checks) | 2.1 — the host's own 404 and a native redirect answer both halves | 1.6 → 2.6 |

**Decisions.** New: [D-4](#decision-register). Nothing retired — **[D-2](#d-2) survives
unchanged**, because how a code is generated has nothing to do with what serves it, and an
amendment that swept it along would retire a decision nobody reconsidered.

**Vocabulary.** **Map** moves meaning: *the tree of rendered pages* → *the single redirect file*.
The lock's third column names the retired meaning, and **2.6 is ordered ahead of 2.2 and 2.4**
because both read the word.

**Docs touched.** [01 §3](01-OVERVIEW.md#3-scope-adjustments) ·
[01 §4.1](01-OVERVIEW.md#vocabulary-lock) · [11](11-EXTERNAL-CONTRACTS.md) ·
[15 §1](15-DEPLOYMENT.md#run-path) · this file.

**Deferrals.** None opened or closed — but **[DEF-1](13-DEFERRALS.md#def-1) gets worse**: a
duplicate code was two directories, and is now two lines the host reads top to bottom.

**Schedule delta.** startable now 3 → 2 · longest chain 7 → 8 · 1 existing task newly gated on 2.6.

**Cost.** +2 tasks, −1 cancelled, 1 superseded. Net +1.

> **It added two tasks and the startable set got smaller.** That is the number the delta exists
> to surface — *a change that grows the plan can shrink what you can do today* — and it is
> invisible in *"+2 tasks"*.

---

## Changelog {#changelog}

One entry per chunk, newest at top. **Dates are absolute (UTC).**

### 2026-11-12 — **2.7** done: the map is syntax-checked, and the box says `unverified` rather than done

- **The `contract` gate did not run, so the box is `[?]`.** The host's validator is a network
  call. **A gate that did not run is not a gate that passed** — and recording it green because
  the local check covers most of it is exactly what the box state exists to prevent.
- **Two reliances the check cannot see are counted, not assumed:** the host's own 404 →
  [DEF-3](13-DEFERRALS.md#def-3), and its rule limit → [DEF-4](13-DEFERRALS.md#def-4), which 2.4
  now carries beside DEF-1.
- **Checks:** `unit` **52 passed** (4 new); `lint` clean; `build` clean; `contract` **skipped,
  awaiting `verify --gate contract`**.

### 2026-11-02 — **2.6** done: a short link keeps its referrer, under A-1

- **The meta-refresh page was never wrong** — it was a redirect performed by the wrong
  participant.
- **The old renderer was deleted in the same change.** Two renderers is the two-sources-of-truth
  failure in miniature, and neither looks unused, so nobody deletes it later.
- **A-1 applied:** 2.1 cancelled, 2.2 and 2.4 amended, 2.6 and 2.7 added, 1.6 superseded.
- **Checks:** `unit` **48 passed** (8 new); `lint` clean; `build` clean.

### 2026-10-05 — **1.1 → 1.6** done: a link can be created, listed and rendered

- **The gate table was filled in before the first command existed.** Ten minutes, and `build` and
  `lint` were already running when there was something to run them on.
- **The collision scan is the whole of [NFR-1](01-OVERVIEW.md#6-non-functional-requirements)
  until 2.4 lands**, and the gap between them is [DEF-1](13-DEFERRALS.md#def-1).
- **Checks:** `unit` **40 passed** (40 new); `lint` clean; `build` clean.
