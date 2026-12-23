# The lab

> **What this file is.** How a running copy of a project is built on one machine — a **replica**
> of a named server, or a **dev lab** for work in progress — in a directory outside the
> repository, from a worktree at a recorded commit, and how it is recorded beside the plan set
> without the plan ever citing it. Load it for `/kf:lab`.
>
> It owns the *procedure*. How a question is asked belongs to `references/asking.md`; what a task
> is, and why a check run on one machine is not one, to `references/tracker.md` §1; the git
> ladder, the deploy record, the drift map and the run-path contract to
> `references/operations.md` §2–§4; who writes a deny pattern to `references/guardrails.md` §2.
> **Restating any of them here is how a procedure drifts from the thing it is procedure for.**

---

## 1. What a lab is — and is not

**A lab is a running copy of the project on one machine**, built in a lab root outside the
repository from a worktree at a recorded commit, and recorded in the lab's records beside the plan
set. It comes in two kinds:

| Kind | Copies | Its source |
|---|---|---|
| **replica** | a named server — the commit it runs, its runtime as the person describes it, and, where asked, a copy of its data | a worktree detached at that commit |
| **dev lab** | no server — it is for work in progress, and claims to match nothing | a local `lab/<lab>` branch in a worktree of its own, or the project's own working tree |

| A lab is not | Because |
|---|---|
| **a deploy target** | a target is a place things are sent under gating, and its record is what other people rely on. `local` is the project's declared run path on its working tree, and `/kf:deploy` never deploys to a lab (`references/operations.md` §3) |
| **an environment** | an environment is a deployed place, recorded in `15`; a lab is a copy of one on a machine nobody else sees |
| **the server** | a replica never connects to it — no live database, no live service, no real outbound traffic (§7) |
| **the plan** | nothing in the plan cites a lab or its records (§3) |
| **a task** | a lab changes nothing the repository holds. A check run on one is a gate where it decides a box, and a local check where it decides nothing (`references/tracker.md` §1) |

---

## 2. Two places, and neither is the repository

### The lab root — named by the person, with nothing offered first

**On a project's first run the lab root is asked as a free answer** (`references/asking.md` §4),
and nothing is offered first: a path offered first is the answer taken by reflex, and where a
machine keeps its labs is the person's to say. **It must be outside the repository** — a path
inside the working tree is refused, and asked again. It is recorded in the lab's `README.md` and
not asked again. **Records with no lab root named are a first run too:** a restructure that moves a
check out of the tracker creates them before any lab exists (`references/restructure.md` §4).

```
<lab root>/
  <lab>/                one per lab: prod, staging, test, dev, …
    src/                the worktree — detached at a replica's commit, or on lab/<lab>
    compose.lab.yml     only where the project lacks a compose file of its own
    .env                the person's: the lab writes a template of keys, and never reads it
    data/               a supplied copy, if any — loaded by its path, never opened
```

> **The worktree is `<lab>/src/`, never `<lab>/` itself.** Runtime files written beside the
> source would sit inside a git tree — untracked, and one `git add` from a commit on a lab
> branch. One directory down, nothing the lab writes is ever inside a worktree, **and the lab
> writes nothing inside `src/`** — not a compose file, not an environment file (§6).

**A lab's name is lowercase letters, digits and dashes.** It is a directory, the branch
`lab/<lab>` and part of a Compose project name, and one alphabet holds all three. **Nothing under
the lab root is ever committed**: it is outside the repository, and every file in it describes
one machine.

### The lab's records — `_lab/`, beside the plan set

**The records sit in `_lab/` in the plan directory** — the top-level directory holding
`10-PROGRESS-TRACKER.md`. **With no plan set they sit in `docs/_lab/`, and the lab runs anyway:**
a replica's commit is named by hand, and there is no wall to check. Two plan sets found is a
stop: both are named, and the person says which is live.

- **Created from `templates/lab/` on the first run, with one anchored line in
  `.git/info/exclude`** — `/<plan dir>/_lab/`, its leading slash naming that directory and no
  other. `git check-ignore -q` says whether git already ignores the path; where it does, nothing
  is added. **Never `.gitignore`:** a tracked file would be a codebase change made outside a task,
  and would name the directory to every reader. **A `_lab/` git already tracks is hidden by no
  exclude line**, and the run says so before it writes there.
- **Local to one clone.** Each machine has its own labs, its own paths and its own ports; shared,
  they would collide between clones, and no absolute path could ever be written in them.
- **Moved when a plan set lands elsewhere.** Records left in `docs/_lab/` from before a plan set
  landed in another directory are moved into its `_lab/` on the next run, the exclude line with
  them, and the run says so.

What the seven files hold is §12.

---

## 3. The wall

**The lab reads the plan and writes nothing in it.** It reads `15 §1` for the run path, a
target's `Is` cell in `15 §3` for what a server is, and `15 §7`'s deploy record and `15 §8`'s
drift map for what a server runs. **The plan cites nothing in the lab:** no numbered file, design
doc, flow file or task line links into `_lab/` or names a lab root — and **`doctor` reports a
link into `_lab/` as an error, `forbidden-source`, and a `Read:` naming it as one,
`forbidden-read`**, as it reports `_prior/` and `temp/`. No file under `_lab/` is read as a plan
file, so its links, its machine paths and anything shaped like an id there report nothing.

> **A link into `_lab/` resolves on the machine that wrote it and nowhere else** — not on a
> teammate's clone, not in CI — and it carries one machine's paths into a file others read. On
> the author's machine every check passes, so the defect is found by whoever clones next. The
> way back is closed on purpose: the lab depends on the plan, and the plan depends on nothing in
> the lab.

- **A finding reaches the plan as words, never as a link** — a proposed task, written in its own
  words (§8).
- **No register id lives in `_lab/`.** Its decisions and questions are dated entries. An id space
  of its own would be a sixth register, and a plan id spent on one machine's state would be a
  decision the plan may not cite.
- **Two records, never reconciled into one.** The plan says what a server should run; the lab's
  records say what a replica does run. A replica whose record disagrees with the drift map is a
  fact about the replica, not a defect in either.

---

## 4. The run, in order

Each ask is named with its instrument (`references/asking.md` §1).

| # | Step | Asked as |
|---|---|---|
| 1 | **Find the plan set**, or none, and the lab's records — created on the first run, with the exclude line (§2) | — |
| 2 | **On a project's first run, the lab root** (§2) | a free answer, nothing offered |
| 3 | **The kind, and the lab's name** | a choice, replica or dev lab; the name a free answer in the lab's alphabet |
| 4 | **A replica's commit and its server's shape; a dev lab's source** (§5) | a correction pass; a choice — ⭐ a `lab/<lab>` branch in its own worktree, or the project's working tree |
| 5 | **The worktree**, at `<lab root>/<lab>/src/` (§5) | — at a rung refusing `git worktree`, the commands handed over, and the run waits |
| 6 | **The runtime** (§6) | a choice — ⭐ docker, where the project starts in it as it stands |
| 7 | **The data** (§7) | a choice — ⭐ fresh; a supplied copy loads on a typed consent naming the file and the lab |
| 8 | **The environment file** — a template of keys at `<lab>/.env` (§6) | — the values are the person's |
| 9 | **On a lab root's first build, the hand to `/kf:rules`** for its denies (§10) | — the person types `/kf:rules lab <lab root>`, and the run waits |
| 10 | **Build and start** under the lab's project name and ports (§6); `STATE.md`, `DEPLOYMENT.md` and `CHANGELOG.md` written | — |
| 11 | **A fix**, where the person makes one (§8) | a choice — ⭐ a lab branch, or the project's working tree |
| 12 | **Teardown** (§9) | a typed consent naming the lab, for anything that removes |
| 13 | **The finish** (§11) | — |

**A step the person did not ask for is not run.** A run that only checks something on a lab that
already stands starts at the check; one that only tears down starts at step 12.

---

## 5. The source — a commit, a worktree, and git kept narrow

### A replica's commit, with its source and its age

**Read from `15 §7` and `15 §8`**: for the named server, the newest row by date from either table
— on one date an observation, being no older, outranks a deploy, and a failed deploy supplies no
commit — exactly as `doctor` compares them (`references/operations.md` §3, *the drift map*).
**It is recorded with its source and date**: *`15 §8`, observed 2026-12-07*. Where the person
names a commit instead, that is the source, and **with no plan set the person always names it.**

> **A replica named for a server it no longer matches is the quiet failure here.** Built from the
> newest row, it runs last month's commit once a hotfix lands with no row written, and everything
> tested on it passes against code the server no longer runs. **So where the server's newest
> observation is older than its newest deploy, or its newest row is a failed deploy, the lab says
> so before it builds** — the same warnings `doctor` gives, at the moment they cost something.

**The server's shape** is read from what the repository shows — the run path in `15 §1`, the
target's `Is` cell, `15 §8`'s schema and config — beside the person's own description, and **shown
as a correction pass** (`references/asking.md` §6). A line that needs a preference is pulled out
and asked on its own.

### The worktree

| Kind | Command | Lands |
|---|---|---|
| replica | `git worktree add --detach <lab root>/<lab>/src <commit>` | detached at the server's commit |
| dev lab | `git worktree add -b lab/<lab> <lab root>/<lab>/src [<commit>]` | on a new local branch, at the commit named — `HEAD` where none is |
| dev lab, on the project's working tree | — no worktree; the runtime runs the working tree in place | the lab's runtime files still in `<lab root>/<lab>/` |

- **A worktree is named by its full path.** Every lab's ends in `src`, so `src` alone names
  nothing once there are two.
- **A branch is checked out in one worktree at a time**, and every branch is the repository's: a
  dev lab's `lab/<lab>` cannot also be checked out in the project's working tree while its
  worktree stands, and it is listed — and could be pushed — from the main checkout. It never is
  (§10).
- **A dev lab's name is never reused while its branch exists** — `-b` refuses a name that does.

### git, kept narrow

**git is limited to worktrees, reading and `fetch`:** `worktree add`, `list`, `remove` and
`prune`; `status`, `log`, `diff` and `show`; and `fetch` where a server's commit is not yet
present. **Commits land only on a lab branch, and only for the person's fix** (§8). **Never a push,
a tag, a merge, or a commit on the working branch.**

**At a rung refusing a command the lab needs** — `git worktree` is refused at `none` and at
`read` (`references/operations.md` §2) — **the exact commands are handed over, in order, and the
run waits** for the person to say they ran, as a deploy does on a target a person runs. **Raising
the rung is `/kf:rules`' act, never the lab's**, and no session override reaches it.

---

## 6. The runtime — docker first

| Rung | Taken | What the lab writes, in the lab root |
|---|---|---|
| **1. docker** ⭐ | where the project starts in it as it stands — its own compose file runs | the environment template; for a dev lab of a project with no compose file, `compose.lab.yml` |
| **2. the native runtime, isolated** | where docker is absent, or the project has nothing it can start in docker | an isolated environment in `<lab root>/<lab>/`, never the person's global one |
| **3. the person's own steps** | where neither fits | their steps, recorded in `DEPLOYMENT.md` |

The native rung, by stack — **one stack's instance, not a menu**:

| Stack | Isolated environment |
|---|---|
| Python | `python -m venv <lab root>/<lab>/venv`, then that environment's `pip install` |

**A dev lab uses docker where the project starts in it as it stands.** **What the project lacks
is written in the lab root, never in the repository** — a `compose.lab.yml` beside `src/`, its
build context `./src`, since a compose file's relative paths resolve from its own directory —
**and the gap goes to the plan as a proposed task.** A run path that works only in one lab is not
a run path, and the one person who could notice is the one whose lab now hides it
(`references/operations.md` §4). **A replica follows its server** as the person describes it,
read against what the repository shows.

### A project name and ports of its own

**Every lab's Compose project is named `<repo>-lab-<lab>`**, lowercased, every character outside
lowercase letters, digits, dashes and underscores becoming a dash — Compose refuses anything else
— **and the name is passed with `-p` on every command the lab runs or hands over.** Without it,
the name falls to an environment variable, a `.env`, the file's own `name:`, and last the
directory holding the compose file — which is `<lab>`, so every project's `prod` lab would share
the name `prod`.

> **Two labs sharing a project name is destructive, and reported as success.** Compose isolates
> by project name: under one name, each lab's containers are the other's, its named volumes are
> one set, and `down` in one stops the other — with `-v`, deletes its data — and says it
> succeeded. **A volume the compose file names with `name:` is shared whatever the project name**,
> and a lab whose file has one says so before it starts.

**Ports are the lab's own:** each host port the stack binds is checked free on this machine,
never one another lab or the project's own run already holds, and recorded in `DEPLOYMENT.md`
before the first start — a clash named then, never found by a failed bind. **A port the
project's compose file fixes, so that nothing outside the file can move it, is a gap proposed as a
task**, like anything else the project lacks.

### The environment file — outside the worktree

**The lab writes a template of keys at `<lab root>/<lab>/.env`** — from the project's example
environment file, where it has one — and **names it with `--env-file` on every command.** The
values are the person's, and the agent never reads them. Without the flag Compose reads the `.env`
in the project directory, which for the project's own compose file is inside `src/`.

**An `env_file:` the project's compose file reads from inside its own tree is the person's to
place**, and the lab names it in `DEPLOYMENT.md`. The lab writes nothing inside `src/`, not even
to save a step.

---

## 7. A server's data — a copy, never a connection

| Mode | Is | Asked as |
|---|---|---|
| **fresh** ⭐ | an empty store, built as the project builds one | a choice |
| **seeded** | from what the repository holds — fixtures, seed files | a choice |
| **a copy** | a file the person supplies — a dump, a snapshot — at `<lab root>/<lab>/data/` | **a typed consent naming the file and the lab** (`references/asking.md` §5) |

**A copy is loaded by its path and never opened** — not read, not searched, not summarised. It is
a server's data on a laptop, inside the agent's reach only because it is on this machine, and
nothing records that it was read once it has been. **The lab root's own denies (§10) cover its
environment files and keys, not a copy of a server's data** — a dump has no name a secret pattern
knows — so **never opening it is this procedure's refusal alone**, and the finish names the file
so the person knows it is there.

**Two refusals are not defaults**, and no session override sets either aside:

1. **A replica never connects to a live server** — not its database, not its services. No live
   credential enters through the lab: the environment file's values are the person's, and a
   value the person writes is theirs to have chosen.
2. **A replica's outbound channels are caught or stubbed** — mail to a local catcher, payments and
   webhooks to stubs — before it starts.

> **A replica that reaches a real customer is the dangerous failure.** Started with production's
> configuration, it sends production's email and charges against production's payment keys —
> from a laptop, with nothing in the replica to say it happened. The replica looks healthy; the
> customer gets a second invoice.

---

## 8. A local check, and a fix — the two ways a lab speaks to the plan

### A local check

**A dated entry in `STATE.md`:** what was checked, on which lab, at which commit, and what was
seen. **No id, no `Deps:`, no box the burn-up counts** — a local check blocks nothing in the plan.
A check that decides a box is not a local check: it is that box's gate, and its record is the
as-built note (`references/tracker.md` §1). **One that finds a defect sends it to the plan as a
proposed task**, in words.

**A check a restructure moved out of the tracker arrives here before it has been run**
(`references/restructure.md` §4). It is one entry of the same shape, titled in the task's own
words with no plan id, and it has two states:

| State | Heading dated | *Lab* and *Seen* |
|---|---|---|
| **not yet run** | the day it left the tracker | *not yet run* |
| **run** | **the day it ran** — the entry moves to the top of *Local checks*, and a line of its own, *Left the tracker*, keeps the day it moved | filled in, as any check's |

**`/kf:lab <lab> check` fills that entry in when the check runs, and never adds a second.** Two
entries for one check would leave one reading *not yet run* for good; and a heading still dated the
day it moved would read as a result seen before anybody looked.

### A fix

**Made where the person prefers — ⭐ on a lab branch, or in the project's working tree — and tested
in the lab.** **A replica is never patched:** a fix to what a replica shows is made in a dev lab
started at the replica's commit, or in the working tree, so the replica keeps matching its server
and its record stays true.

**A fix reaches the project as a task the lab proposes** — the finding, the lab, its commit, and
the branch holding the fix, written in words. **`/kf:amend` or `/kf:plan` lands it, `/kf:chunk`
builds it**, and may start from the branch's diff. **The lab never merges, never writes the
tracker, and never pushes the branch.**

> **A merged lab branch is codebase work that arrived outside the tracker** — the very thing a
> task exists to carry. Proposing the task costs one message; a merge the plan never saw costs a
> refresh, and somebody to notice it is needed.

---

## 9. Teardown

| Act | Asked as |
|---|---|
| **stop** — `docker compose -p <name> stop` | **free**: containers, networks and volumes all kept, and `start` brings the lab back |
| **`down`, in any form** | **a typed consent naming the lab** — a plain `down` removes the containers, and an anonymous volume's data is not mounted again by the next `up`; `-v` removes the named volumes as well |
| **removing a worktree holding changes** — `git worktree remove --force <path>` | **a typed consent naming the lab** — what it holds may exist nowhere else |
| **removing a clean worktree** — `git worktree remove <path>` | free — git refuses it unless the worktree is clean, and a clean one loses nothing |

**The answer names the lab** — *I consent to tear down `prod`* — and the consent is spent on the
acts the prompt named. **A lab branch outlives its worktree:** the lab never deletes a branch, and
`lab/<lab>` stays until the person removes it. **The records stay:** a torn-down lab keeps its
row in `README.md`, marked removed and dated, and its history in `CHANGELOG.md`.

---

## 10. What protects the lab root — and what never moves

### The lab root's denies

**The project's secret denies stop at the repository.** Each is written relative to the directory
the session starts in, so a lab root beside the repository is outside them — and a lab root holds
a replica's environment file and perhaps a copy of a server's data. **A file read outside the
working directories prompts rather than refuses**, and a prompt answered *yes* is not a deny.

So **on a lab root's first build, before anything starts, the lab stops and names
`/kf:rules lab <lab root>`** for the person to type — `rules` is theirs to call — and waits until
they say it ran. `rules` writes the lab root's own denies from `templates/claude-settings-lab.json`
— the same secret patterns, in the absolute form, and a deny on pushing a `lab/` branch, for both
shells — into `.claude/settings.local.json`, **never the tracked `.claude/settings.json`, which
would publish a machine path.** Where git does not already ignore the local file, `rules` excludes
it locally first. **The lab writes no settings itself**: a deny pattern is `rules`' to write
(`references/guardrails.md` §2). **The push deny sees command text only** — a push whose target
is implied, `git push origin HEAD` from a lab's worktree, names no `lab/` branch and passes it
(`references/operations.md` §2), which is why the lab never pushes at all.

**The local file reaches the sessions started where it is read** — on Windows, the directory a
session starts in. A session started inside a lab's worktree reads that worktree's own `.claude/`
instead, so **work on a lab from a session started in the repository.**

### Session overrides

**A session override sets aside one of the lab's own defaults, for this session only:** the lab
root, a kind's source, a worktree or the working tree in its place, docker first, the data mode,
or where a fix is made.

- **Asked as a typed consent naming the default**, never a choice.
- **Announced when it applies, and again in the finish.**
- **Written to no rule file and no settings file** — an override written anywhere a later session
  reads is a rule nobody adopted.
- **Recorded in `DECISIONS.md` as granted and as expired**, each dated, so a later session reading
  the record cannot take it for standing.

**Never overridable, whatever a session asks:** a secret read, a deny rule, a push, a live
connection, a real outbound channel — and the git rung, which is `rules`' to raise.

---

## 11. The finish

**It names every lab touched** — its kind, its commit and that commit's source and date, its
project name and ports, its data mode — **every override granted this session, and every file
written outside the repository.** It also names every command handed over and not yet reported
run, and every task proposed to the plan. **A finish that leaves out a file outside the
repository leaves the person a directory they cannot account for.**

---

## 12. The records — seven files

`templates/lab/` holds them; the first run copies them into `_lab/`.

| File | Holds |
|---|---|
| `README.md` | what the directory is, the wall, the lab root, and **a row per lab**: kind · commit and its source · runtime · data · state |
| `PLAN.md` | what is being built in the labs, as lettered steps — never a task id |
| `STATE.md` | **each lab as it stands**, and **the local checks**, dated |
| `DEPLOYMENT.md` | how each lab is built, started, stopped and removed — its commands, project name, ports, environment file, and any file the person placed |
| `DECISIONS.md` | the choices made for the labs, session overrides among them, granted and expired |
| `QUESTIONS.md` | what is undecided, each with its ⭐ |
| `CHANGELOG.md` | what happened, newest first |

**Every entry is dated and titled, and none carries a register id.** The records may link to the
plan — the lab reads it — and the plan never links back.

---

## 13. What the lab never does

| Never | Because |
|---|---|
| write a file inside the repository, the records and the exclude line aside | a lab that patches what the project lacks hides the gap from everyone else (§6) |
| write inside a worktree | a runtime file in a git tree is one `git add` from a commit |
| push, tag, merge, or commit on the working branch | a lab is one machine's; its work reaches the project as a task (§8) |
| delete a branch | a lab branch may hold the only copy of a fix |
| open a copy of a server's data, or read the environment file's values | a server's data and its secrets, on a laptop, inside the agent's reach |
| connect a replica to a live server, or let its outbound traffic through | the customer gets the second invoice (§7) |
| write a deny pattern or a rule itself | the deny list is `/kf:rules`' (§10) |
| write anything in the plan | the wall (§3) |
| take a `down`, a removal or a loaded copy as approved without a typed consent naming it | each takes back something a person may have been relying on |

---

## 14. What this file does not cover

| For | Read |
|---|---|
| How each question is asked, and what counts as an answer | [`references/asking.md`](asking.md) |
| What a task is, and what a check run on one machine is instead | [`references/tracker.md`](tracker.md) §1 |
| The git ladder, the deploy record, the drift map and the run-path contract | [`references/operations.md`](operations.md) §2–§4 |
| Who writes a deny pattern, and where | [`references/guardrails.md`](guardrails.md) §2 |
| Where `_lab/` sits beside the numbered set | [`references/doc-set.md`](doc-set.md) §1 |
