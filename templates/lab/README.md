# The lab's records

**What this directory is.** The records of the labs on this machine — running copies of this
project, each built in the lab root below from a worktree at a recorded commit: a **replica** of a
named server, or a **dev lab** for work in progress. **Local to this clone:** one anchored line in
`.git/info/exclude` keeps it out of git, so it is never committed and reads differently on every
machine.

> **The wall.** The lab reads the plan and writes nothing in it, and **nothing in the plan links
> here or names the lab root.** A finding reaches the plan as a proposed task, in its own words.
> No entry here carries a plan id: a decision or a question is a dated entry.

**Lab root:** `<the directory the person named on the first run — outside the repository>`

Every lab's worktree, compose file, environment file and data sit under it, one directory per lab.
Nothing under it is ever committed.

## Labs

| Lab | Kind | Commit — and its source | Runtime | Data | State |
|---|---|---|---|---|---|
| `<lab>` | <replica of `<server>` · dev lab> | `<sha>` — <`15 §8`, observed `<YYYY-MM-DD>` · `15 §7`, deployed `<YYYY-MM-DD>` · named by the person · `lab/<lab>`> | <docker · native · the person's steps> | <fresh · seeded · a copy> | <running · stopped · removed `<YYYY-MM-DD>`> |

<!-- One row per lab, kept when the lab is torn down: its State reads `removed <YYYY-MM-DD>`.
     A lab's name is lowercase letters, digits and dashes — it is a directory, the branch
     `lab/<lab>` and part of the Compose project name `<repo>-lab-<lab>`. -->

## The seven files

| File | Holds |
|---|---|
| `README.md` | this — what the directory is, the wall, the lab root, a row per lab |
| [`PLAN.md`](PLAN.md) | what is being built in the labs, as lettered steps |
| [`STATE.md`](STATE.md) | each lab as it stands, and the local checks |
| [`DEPLOYMENT.md`](DEPLOYMENT.md) | how each lab is built, started, stopped and removed |
| [`DECISIONS.md`](DECISIONS.md) | the choices made for the labs, session overrides among them |
| [`QUESTIONS.md`](QUESTIONS.md) | what is undecided, each with its ⭐ |
| [`CHANGELOG.md`](CHANGELOG.md) | what happened, newest first |

**Every entry is dated and titled.** The records may link to the plan; the plan never links here.
