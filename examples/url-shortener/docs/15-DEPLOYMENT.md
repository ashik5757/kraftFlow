# 15 — Deployment

**Where does this run, and how does it get there?**

Everything here is about work **escaping the working tree**. Both ladders default to off, and
both were set by the guardrails interview rather than assumed.

---

## 1. The run path — one declared path, from task 1.1 {#run-path}

| What | Command | Notes |
|---|---|---|
| **Start the dev loop** | `make dev` | Renders the store and serves `build/` on `localhost:8080`, so a code can be followed without publishing. |
| **Render once** | `go run ./cmd/shrt build` | Writes `build/_redirects` and exits. No server. |
| **Build the binary** | `go build -o bin/shrt ./cmd/shrt` | Identical on every platform; a Go toolchain is the only requirement. |

> **Every new command is wired into `make dev` in the same change that creates it**, which is
> the half that does the work. Declaring a path is easy and stays true for about three weeks;
> what keeps it true is that wiring the new thing in is **part of the change that creates it.**
> As a follow-up task it competes with features and loses, until somebody new joins and cannot
> start the project.

---

## 2. The git ladder {#git-ladder}

| Rung | May do | Enforced by |
|---|---|---|
| **`none`** *(default for a fresh project)* | nothing — no git command at all | deny `git` and `git *` |
| **`read`** | `status`, `diff`, `log`, `show`, `blame` | deny every git verb that writes, `add` to `worktree` — and with it the reading forms of `branch`, `stash` and `remote` |
| **`worktree`** | read + `add`, `commit`, `branch`, `stash`, local `merge` — **never pushes** | deny `git push *` |
| **`remote`** | worktree + `push` to a **non-default** branch | the floor alone |

**The floor holds at every rung, `remote` included:** never force-push, never rewrite shared
history, never push to the default branch, never commit a secret. These are not rungs — **they
are the ladder's railing**, denied for both `Bash` and `PowerShell` at every rung. **A pattern
sees a command's text, never what it does**, so a secret inside a directory added by name still
reaches a commit — which is one more reason a person reads every diff here.

> **This project is on `worktree`, enforced by the deny list in `.claude/settings.json`.** The
> agent commits and never pushes. That is a rung and not a preference, because the store *is* the
> audit trail — **a link reaching the default branch without a person reading the diff has
> defeated [D-1](10-PROGRESS-TRACKER.md#decision-register).**

---

## 3. Deploy targets {#targets}

**A target is not an environment — it is a destination plus the conditions for reaching it.**

| Target | Is | Trigger | Gates required | Creds | Runs | Consent |
|---|---|---|---|---|---|---|
| `local` | `build/` served from this machine | manual | `unit`, `lint`, `build` | none | agent | **config** |
| `preview` | a throwaway site per branch | each push to a branch that is not the default — `!main` — once its gates are green | all `task` + `phase` gates but `e2e`, which runs against it | token from the environment, **never the repository** | agent | **config** |
| `production` | the real short domain | **manual only** | all required, every scope — `e2e` read from `preview` at the same commit + **every deferral expiring at `first external consumer` closed or accepted** + `doctor` clean | token from a vault | agent | **per deploy, always** |
| `staging` | — n/a: **`preview` is already production-shaped** — one static host, one map file, the same redirect engine. A third tier would differ from production in nothing that could fail, and a tier that cannot fail differently cannot catch anything. | — | — | — | — |

**The gating is where three mechanisms lock together:** every gate at that scope **green, having
actually run**; every `DEF-#` expiring at that target **closed or explicitly accepted**; `doctor`
clean.

> **Right now that blocks production, and it should.** All four open entries in
> [13](13-DEFERRALS.md) expire at `first external consumer`, which is what a production publish
> *is*. **The register is not a document somebody is supposed to read — it is the thing holding
> the button down.**

**`e2e` gates `production` from `preview`, never from `production` itself.** A smoke test of the
live domain can only answer after the publish it would gate, so it is not a gate — it is how a bad
map is found, and it sits in [§5](#rollback) beside the recovery it fires. `preview` is
production-shaped, which is why `staging` is `— n/a`, so its smoke at the same commit answers the
same question before the door. For the same reason it is no gate of `preview`'s own.

> **Because `e2e` is `runs: user`, `production` is never published unattended, whatever its
> `Runs` column says.** `agent` names whose hands are on the upload, not that nobody else's are
> needed — and the wait costs nothing, because `production` is manual only and asks every time.

**Production consent is never granted by configuration.** The target may be marked enabled and
**`shrt publish production` still asks, every time**, naming the target, the commit and how many
links the map holds. A config flag is a decision made once, in the abstract; a production publish
is a decision about *this* map, now.

---

## 4. The publication surface {#publication-surface}

| Path | Ships | Why |
|---|---|---|
| `cmd/`, `internal/`, `docs/`, `Makefile` | **yes** | The program, the plan, and the command that runs it. |
| `links.json` | **yes** | It *is* the project. A shortener whose store is private is one nobody can review a change to. |
| `build/` | **no** | Generated from the store, reproducible in one command. |
| `.env` | **no** | The host token. `.env.example` ships and names it; the value never does. |

**No absolute path appears in anything tracked.** A machine path names the author's username and
directory layout, and **it is the one leak a code review never catches**, because reviewers read
diffs of source and generated output is not source.

---

## 5. Rollback {#rollback}

| Failure | Recovery |
|---|---|
| A bad map reaches `production` — found by `e2e` against `production`, after the publish | `git checkout <good-sha> -- links.json && shrt publish production`, where `<good-sha>` is the last `shipped` row for `production` in [§7](#deploy-record). Anyone holding the token may run it; one publish. **There is no such row before the first publish**, so a bad first map is fixed forward. |
| The map is corrupted on the host | Re-render and republish. **The map is a pure function of the store**, so nothing is recovered — only recomputed. |
| A link was removed by mistake | `git show <sha>:links.json` has it, with its code. Re-adding by hand restores the original code; `shrt add` would mint a new one. |
| A code was reused and now points at the wrong target | **No recovery for the holder of the losing link** — see [DEF-1](13-DEFERRALS.md#def-1). This row is the honest one, and it is why that entry expires where it does. |

> **Row two is true only while the store stays in git.** A future `shrt` that writes links
> anywhere else makes it false without touching this table. **A rollback row that has quietly
> stopped being true is worse than a missing one**, so these are re-checked whenever the program
> gains the ability to write something it could not write before.

---

## 6. CI/CD {#ci-cd}

**The pipeline is generated from the two tables above**, so there is no second place where
*green* or *deployable* is defined. It carries the gate table's agent-run, task-scope rows and its
`doctor` row — `unit`, `lint`, `build` and `doctor` — and `doctor` reports the workflow stale the
day its commands and the table's differ, or its push filter and `preview`'s `!main`.

```
every pull request                   →  unit · lint · build · doctor, read-only, no secret
push to a branch but main (`!main`)  →  the same gates
  ↳ green                            →  the run's summary: preview's deploy gate is open — /kf:deploy preview
  ↳ preview published                →  e2e awaits your run against it
production                           →  never automatic; manual only, and it asks every time
```

**A green push opens `preview`'s gate; it never publishes.** The workflow holds no host token and
deploys nothing — `/kf:deploy preview` publishes, under `preview`'s `config` consent, with the
token from the environment it runs in. **The Go toolchain and the linter are this project's to
install on the runner**, in the workflow's setup block, which regeneration keeps as written.

> **A CI file that re-declares `go test ./...` by hand is a second source of truth, and it will
> drift from the gate table within a month.** This one is printed from the table and checked
> against it.

---

## 7. The deploy record {#deploy-record}

**What actually reached a target, as opposed to what §3 says is supposed to.** Plan and fact share
one file because a divergence between them is the most valuable thing either can show.

| Date | Target | Commit | Consented by | gates · register · `doctor` | Outcome |
|---|---|---|---|---|---|

**No rows, and the two halves are empty for different reasons.** `local` is never recorded: it
serves the working tree, so there is no commit to key a row on. `preview` and `production` are
empty because nothing has reached them — `shrt publish` is task 2.2 and does not exist yet, and
§3 refuses `production` until all four deferrals are closed or accepted.

A row is keyed by a commit; a refusal is never recorded, because nothing moved; and **a failure
always is, written before anybody diagnoses it.**

> **A deploy nobody observed is never recorded.** A map uploaded by hand and never reported gets
> no row, and the gap says the one true thing there is: nobody knows what that target is serving.

---

## 8. What each environment runs {#environments}

**What each environment was found running, as opposed to what §7 says was sent.** `doctor`
compares the newest of the two with the default branch, offline, on every run.

| Environment | Commit | Schema | Config | Observed | Read by |
|---|---|---|---|---|---|

**No row: no deploy has reached `preview` or `production`, and this example keeps no history of
its own** — it lives inside the repository that ships the method, so there is no commit of
`shrt`'s for a row to name.
