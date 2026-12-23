---
name: lab
description: Build and run a local copy of the project on this machine — a replica of a named server at the commit it runs, or a dev lab for work in progress — in a lab root outside the repository, from a git worktree, docker first. Records each lab beside the plan set in records the plan never cites, loads a server's data only as a supplied copy it never opens, and never connects a replica to a live server, pushes a branch, or writes the plan.
when_to_use: Use when the user asks to reproduce a server locally, spin up a local copy, replica or test environment, set up a development environment for the agent, run the project in docker on this machine, check something on a local copy, or stop or tear one down.
argument-hint: "[<lab>] [stop | teardown | check <what>]"
disable-model-invocation: true
---

# Lab

**Builds a running copy of the project on this machine, and never touches the plan.** Read
`${CLAUDE_PLUGIN_ROOT}/references/lab.md` — **it is the procedure, and this skill restates none
of it:** what a lab is, the lab root and the records, the wall, the run in thirteen steps, the
source, the runtime, the data, a check and a fix, teardown, the denies, session overrides and the
finish. Every question is put as `${CLAUDE_PLUGIN_ROOT}/references/asking.md` says.

## Stop before starting

| Check | If so |
|---|---|
| **Two plan sets** — two top-level directories holding `10-PROGRESS-TRACKER.md` | **Stop, naming both**, and ask which is live. The records' place and the wall come from one. |
| **No plan set** | **Not a stop.** The records go to `docs/_lab/`, a replica's commit is named by hand, and there is no wall to check. |
| **A lab root inside the repository** | **Refused**, named, and asked again — runtime files inside the working tree are one `git add` from a commit. |
| **The git rung refuses `git worktree`** | **Hand over the exact commands, in order, and wait** for the person to say they ran. Raising the rung is `/kf:rules`' act, never this skill's. |

## The arguments

| Called as | Does |
|---|---|
| `/kf:lab` | lists the labs on record — a row each in the records' `README.md` — and asks which, or a new one |
| `/kf:lab <lab>` | **builds the lab where none stands**, from the run's first step; where it stands, brings it up and reports its state |
| `/kf:lab <lab> stop` | stops it — free, and nothing is removed |
| `/kf:lab <lab> teardown` | asks its typed consent, naming the lab and each act that removes, then removes only what was named |
| `/kf:lab <lab> check <what>` | runs the check on that lab and records it in `STATE.md`, dated — a local check, never a task. **One already there reading *not yet run*, moved out of the tracker, is filled in and re-dated**, never added twice |

**A fix is asked for in words, on any call** — and reaches the project as a task this skill
proposes, never as a merge.

## What it asks, and how

| Question | Instrument |
|---|---|
| the lab root, on a project's first run | **free answer**, with nothing offered first |
| the kind | choice — a replica of a named server, or a dev lab |
| the lab's name | free answer, in lowercase letters, digits and dashes |
| a replica's commit and its server's shape | correction pass — the commit with its source and date, the shape read from the repository beside the person's description |
| a dev lab's source | choice — ⭐ a `lab/<lab>` branch in a worktree of its own, or the project's working tree |
| the runtime | choice — ⭐ docker, where the project starts in it as it stands |
| the data | choice — ⭐ fresh; seeded; or a copy the person supplies |
| where a fix is made | choice — ⭐ a lab branch, or the project's working tree |
| **loading a supplied copy** | **consent**, typed, naming the file and the lab |
| **a session override** | **consent**, typed, naming the default set aside |
| **a teardown that removes** — `down` in any form, a worktree holding changes | **consent**, typed, naming the lab |

**A consent is typed, never a button.** The picker stays for the choices, so here — as in
`rules` — that is discipline rather than structure: `yes`, `go` and silence are not consent; a
question back is answered, then the same consent asked again; and a consent is spent on what it
named — another lab, another file or a later session is a new ask.

## The hand to `/kf:rules`

**On a lab root's first build, before anything starts, stop:** name
`/kf:rules lab <lab root>` for the person to type, and wait until they say it ran. `rules` is the
person's to call, and a deny pattern is its to write — never this skill's. **Build nothing before
the lab root's denies stand**: until then, a replica's environment file and a copy of a server's
data sit where nothing denies the agent.

## How far the structural half reaches

**Nothing is removed from this skill's tools.** It writes files outside the repository and asks
choices, so it keeps `Write` and the picker, and **`Bash` runs git and docker** — whose effects
land outside the repository, where `git checkout` cannot reach them. What holds it is three
things: `disable-model-invocation`, so a lab — disk spent, processes started — is never built on
an inference; **the lab root's denies, once `rules` has written them**; and the refusals below,
with a finish that names every file written and every command run.

## Never

- **Never write inside the repository but `_lab/` and its one exclude line**, and never inside a
  worktree. What the project lacks is written in the lab root and proposed to the plan as a task.
- **Never push, tag, merge, delete a branch, or commit on the working branch.**
- **Never open a supplied copy of a server's data, or read the environment file's values.**
- **Never connect a replica to a live server, or let its outbound traffic out.** No session
  override reaches either, nor a secret read, a deny rule or a push.
- **Never write the plan** — a task line, a box, a decision or a rule. A finding reaches the plan
  as a task proposed in words, which `/kf:amend` or `/kf:plan` lands.
- **Never run `down` as a stop.** Stopping is `stop`; `down` removes, and asks first.

## Finish

Name **every lab touched** — its kind, its commit and that commit's source and date, its project
name, ports and data — **every session override granted, and that it expired**, **every file
written outside the repository**, every command handed over and not yet reported run, and every
task proposed to the plan.

**A finish that leaves out a file outside the repository leaves the person a directory they cannot
account for**, and a lab nobody can account for is one whose data nobody remembers is there.
