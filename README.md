# kraftFlow

Turn a spec, a prototype, a conversation, or a system already running into a numbered plan set
and a dependency-mapped tracker — then build against it chunk by chunk without losing a decision.

kraftFlow is a Claude Code plugin: fifteen skills, the references they read, the templates they
fill, and three optional Python scripts. **The plan set is the authority and the code is its
output**, so a fresh agent handed the plan and one task id can build that task without reading
the rest of the codebase — in this session, or three months from now.

---

## A 90-second walk-through

**This is an abridged walk-through, not a recorded session.** Each `>` line is what a person
types, and the reply beneath it is abridged from the files of the worked example,
[`examples/url-shortener/`](examples/url-shortener/) — a complete plan set for a small Go
command-line tool. Each `$` block is the real output of this repository's scripts, run against
that example from the repository root.

**1. Plan.** From a spec, a prototype, a system already running, or nothing but a conversation.

```
> /kf:bootstrap
  baseline    no upstream spec — 01-OVERVIEW is the spec of record
  vocabulary  6 nouns locked: link · code · store · map · target · publish
  plan set    00 01 10 11 13 15 written · 04 05 06 14 when their trigger fires ·
              08 09 12 folded into 10 · 02 03 07 not applicable, each saying why
  git         worktree — the agent commits and never pushes
  startable   1.1 Repo skeleton
```

**2. See the shape.** Build order, blocked work and the critical path are computed from each
task's dependencies, never typed by hand.

```
$ python3 scripts/tracker.py --docs examples/url-shortener/docs graph
tasks: 13 · layers: 8
longest chain: 8 deep, in 2 co-equal path(s)
  1.1 → 1.2 → 1.3 → 1.4 → 1.6 → 2.6 → 2.2 → 2.3
  1.1 → 1.2 → 1.3 → 1.4 → 1.6 → 2.6 → 2.2 → 2.4

startable now: 2.2, 2.5
blocked: 2
  2.3    waiting on 2.2
  2.4    waiting on 2.2
```

**3. Build one chunk.** The task names what to read, and its box does not flip without evidence.

```
> /kf:chunk 2.7
  2.7     Check the rendered map against the host's redirect syntax before it can be published
  read    10 §Gates — the contract row
  built   scripts/check-redirects.sh · redirects_test.go — 4 tests
  checks  unit 52 passed (4 new) · lint clean · build clean
          contract skipped — the host's validator is a network call
  box     [?] unverified, not [x]: a gate that did not run is not a gate that passed
```

```
$ python3 scripts/tracker.py --docs examples/url-shortener/docs next
startable now (2): 2.2, 2.5

awaiting verification (1):
  2.7    gates outstanding: contract — the host's validator is a network call and nothing here may make one during a chunk
```

**4. Change the plan on the record.** An amendment moves scope where everyone can see it.

```
$ python3 scripts/tracker.py --docs examples/url-shortener/docs chart --ascii
  date         done  impl  scope
  2026-10-05     6     6     11  ████████████████████████····················
  2026-11-02     7     7     12  ████████████████████████████····················  A-1
  2026-11-12     7     8     12  ████████████████████████████····················
```

**5. Ask what you are exposed to** before a door that only opens one way.

```
> /kf:deferrals --gate "first external consumer"
  4 open entries expire at this event · 0 closed · 0 accepted
    DEF-1  silent-wrong  duplicate codes survive a merge    carried by 2.4
    DEF-2  data-shape    a link records no provenance       carried by 2.5
    DEF-3  absent        nothing checks the host's 404      unscheduled
    DEF-4  silent-wrong  nothing counts the map's lines     carried by 2.4
  compounding  DEF-1 + DEF-2 — a wrong redirect becomes one nobody can investigate
  red          production stays closed until each is closed or accepted
```

**6. Check the plan against its own claims.**

```
$ python3 scripts/doctor.py --docs examples/url-shortener/docs --root examples/url-shortener
warn  deferral-untagged    DEF-1                        class silent-wrong with no tagged artifact — scheduled at task 2.4, and unmonitored until it lands
warn  deferral-untagged    DEF-2                        class data-shape with no tagged artifact — scheduled at task 2.5, and unmonitored until it lands
warn  deferral-untagged    DEF-4                        class silent-wrong with no tagged artifact — scheduled at task 2.4, and unmonitored until it lands

info  history: examples/url-shortener has no history of its own — it is not the top level of a git repository, so nothing in git is read against this plan
6 file(s) checked · 0 error(s), 3 warning(s)
```

Three warnings, because three of those entries owe a tagged test and the example ships its plan,
not its program. On Windows, type `python` where these say `python3`.

---

## Install

One repository, two ways in.

**1. From the marketplace** — installed, and there in every session:

```
claude plugin marketplace add ashik5757/kraftFlow
claude plugin install kf@kraftflow
```

Inside a session, the same two steps are `/plugin marketplace add ashik5757/kraftFlow` and
`/plugin install kf@kraftflow`. The skills answer as `/kf:<skill>`.

**2. From a clone, for one session** — loads the working tree and installs nothing:

```
git clone https://github.com/ashik5757/kraftFlow
claude --plugin-dir <path-to-clone>
```

A clone is also where the scripts run from, as in the walk-through above.

---

## When not to use this

The plan set is ceremony, and it pays only where its one property is worth having: **an agent
holding nothing but the plan and a task id builds that task correctly.** Where nothing needs
resuming, the ceremony costs more than it saves.

- **Work that fits in one session.** A bug fix, a script, an afternoon's feature: there is no
  next session to hand anything to, and a numbered plan set and a tracker cost more to write
  than the change does.
- **A spike.** While you are still finding out what to build, every discovery is an amendment and
  every decision recorded is one you will throw away. Spike first, then bootstrap from the
  prototype — the plan treats it as a reference scaffold, never as the authority.
- **A plan nobody will dispatch work from.** The docs stay true only because work is taken from
  them, so a wrong doc produces wrong work at once and gets fixed. If changes will land with no
  task id and no as-built note, the plan rots like any other documentation, and the tracker
  starts to lie.
- **Beside a tracker you already keep.** Run this next to an issue board or a roadmap and there
  are two build orders, both partly right. Adopt it as *the* plan, or not at all.

---

## Where to look next

**[`examples/url-shortener/`](examples/url-shortener/)** — the worked example the walk-through
reads. Its README gives a reading order of about ten minutes, and says what each file is there to
show.

**The fifteen skills:**

| Skill | What it does |
|---|---|
| `/kf:bootstrap` | Install the plan set into a project — from a spec, a prototype, a conversation, or a system already running |
| `/kf:plan` | Design one large change: a design doc, the decisions and questions it creates, and a new tracker phase — or, with `--goal`, lay out the flows that reach a goal |
| `/kf:amend` | Blend a change into a tracker with live work — previewed as a dry run, applied only after approval |
| `/kf:preflight` | Settle every question a run would stop on before it starts, record each where its workers read, and hand the run to a fresh session — or, with `--validate`, check that record from a session that never saw it. With `--ui`, ask on a page in your browser instead: a round's questions in a menu, the one you choose with each option a card you click, and its thread beside it, which never answers it. Add `draw` and the questions you want drawn — or `draw all` — after the run, or ask in a question's thread, and its cards carry drawings; nothing is drawn unasked. Served from your own machine, with Python |
| `/kf:chunk` | Build one to three tasks end to end: read what they name, run the gates, flip the box with its as-built note |
| `/kf:verify` | Run the declared gates against work that exists, and flip unverified tasks to done when every required gate passes |
| `/kf:review` | Read the code finished tasks produced against the plan, from a session that wrote none of it — for what the tasks asked and for bugs — and give every finding its file, line and route, editing nothing |
| `/kf:deferrals` | Report what the project is exposed to, and run the expiry gate before a one-way event |
| `/kf:deploy` | Take a commit to a declared target — gates green, deferrals settled, `doctor` clean — and ask before anything moves |
| `/kf:lab` | Build a running copy of the project on your machine — a replica of a server at the commit it runs, or a dev lab for work in progress — in a directory outside the repository you name, docker first, with records beside the plan that the plan never cites. A server's data arrives only as a copy you supply, and a replica never reaches a live server |
| `/kf:doctor` | Check the plan set against its own claims; it reports and never repairs |
| `/kf:explain` | Explain how part of the system works, from the plan, with every claim cited |
| `/kf:challenge` | Put a decision, phase or task under pressure against an alternative, say a verdict, and write only what you adopt or ask to record |
| `/kf:rules` | Add, narrow or retire the project's numbered agent rules, and say which ones are actually enforced |
| `/kf:method` | The standing discipline — four rules for all work in a planned repository, not only work done through a skill |

**Requirements.** Claude Code. Python 3 only for the three optional scripts, and so for the
preflight page, `/kf:preflight --ui` — standard library, nothing to install.

**Roadmap.** [`ROADMAP.md`](ROADMAP.md) — the work accepted from issues, and the milestones past
1.0.0.

**Contributing.** Open an issue first, then a pull request — [`CONTRIBUTING.md`](CONTRIBUTING.md)
says how, what to run, and the rules every change keeps.

**License.** MIT — see [`LICENSE`](LICENSE).
