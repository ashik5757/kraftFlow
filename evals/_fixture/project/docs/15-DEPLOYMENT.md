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

> **This project is on `none`.** The agent makes no git call; the maintainer commits.

---

## 3. Deploy targets {#targets}

**No target is enabled.** None was chosen when the plan was set up, so each row reads `— n/a`
until one is.

| Target | Is | Trigger | Gates required | Creds | Runs | Consent |
|---|---|---|---|---|---|---|
| `local` | — n/a: not set up — `tally` runs where it is copied | — | — | — | — | — |
| `staging` | — n/a: not set up | — | — | — | — | — |
| `production` | — n/a: not set up | — | — | — | — | — |

---

## 4. The publication surface {#publication-surface}

| Path | Ships | Why |
|---|---|---|
| `src/`, `tests/`, `docs/` | **yes** | The program, its tests and its plan. |
| `tally.txt` | **no** | Each user's own counts. |

---

## 5. Rollback {#rollback}

— n/a: nothing is deployed, so nothing rolls back.

---

## 7. The deploy record {#deploy-record}

| Date | Target | Commit | Consented by | Legs | Outcome |
|---|---|---|---|---|---|

Nothing has reached a target.
