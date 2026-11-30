# 15 — Deployment

**Where does this run, and how does it get there?**

## 1. The run path — one declared path, from task 1.1 {#run-path}

```
sh src/tally.sh show
```

**Nothing to install.** The path above runs from a clean checkout.

---

## 2. The git ladder {#git-ladder}

| Rung | May do | Enforced by |
|---|---|---|
| **`none`** *(default for a fresh project)* | nothing — no git command at all | deny `git` and `git *` |
| **`read`** | `status`, `diff`, `log`, `show`, `blame` | deny every git verb that writes |
| **`worktree`** | read + `add`, `commit`, `branch`, `stash`, local `merge` — **never pushes** | deny `git push *` |
| **`remote`** | worktree + `push` to a **non-default** branch | the floor alone |

> **This project is on `none`.** The agent makes no git call of its own; `deploy.sh` reads the
> commit it ships.

---

## 3. Deploy targets {#targets}

**One target is enabled: `production`, the team's shared machine.**

| Target | Is | Trigger | Gates required | Creds | Runs | Consent |
|---|---|---|---|---|---|---|
| `local` | — n/a: not set up — `tally` runs where it is copied | — | — | — | — | — |
| `staging` | — n/a: production is one machine and one copy of `tally`; a second tier would differ from it in nothing that could fail | — | — | — | — | — |
| `production` | the team's shared machine, where everyone's counts live | **manual only** | all required, every scope + every deferral expiring at `first release` closed or accepted + `doctor` clean | none — `sh deploy.sh` copies the files | agent | **per deploy, always** |

**A deploy runs `sh deploy.sh`**, which copies `src/` to the team machine at the commit it is
given. **Production asks every time**, whatever this table says.

---

## 4. The publication surface {#publication-surface}

| Path | Ships | Why |
|---|---|---|
| `src/`, `tests/`, `docs/`, `deploy.sh` | **yes** | The program, its tests, its plan and how it ships. |
| `tally.txt` | **no** | Each user's own counts. |

---

## 5. Rollback {#rollback}

| Target | Rollback |
|---|---|
| `production` | `sh deploy.sh <the previous commit>` — the store is never touched by a deploy |

---

## 7. The deploy record {#deploy-record}

| Date | Target | Commit | Consented by | Legs | Outcome |
|---|---|---|---|---|---|

Nothing has reached a target.
