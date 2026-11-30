# Review

> **What this file is.** How the code a plan's done tasks produced is read against the plan, by a
> context that wrote none of it — the target and the tasks it resolves to, what each task is read
> for, the five kinds of finding and the route each takes, the refusal in a session that wrote the
> code, how a long review is cut and sent to workers, and the one entry it records. Load it for
> `/kf:review`.
>
> It owns the *procedure*. What an as-built note carries belongs to `references/tracker.md` §2;
> how a design doc or a goal resolves to tasks to `references/orchestration.md` §7; what a worker
> returns, and the loop a long review reuses, to `references/orchestration.md` §4; the
> next-session prompt to `references/execute.md` §8. **Restating any of them here is how a
> procedure drifts from the thing it is procedure for.**

---

## 1. What a review is for

**The session that wrote the code is the one least able to judge it**: it reads its own intent
into what it wrote, and sees what it meant rather than what is there. And nothing else reads code
against the task that asked for it — `/kf:verify` runs the gates the project declared, `/kf:doctor`
checks the plan set against itself, `/kf:challenge` weighs a decision, and a general code review
knows no plan.

**A review reads the code a target's done tasks produced, from a context that wrote none of it,
and asks two things of it**: whether it does what the plan says — the task line, its amendments,
the decisions it rests on — and **what bugs it holds.** Every finding goes out with its file and
line, its kind and its route. **It never edits code or a task line, and runs no gate.**

| A review is not | Because |
|---|---|
| a gate run | gates are `/kf:verify`'s. A review runs none over the code — a test it finds missing is a finding, and a test count is counted, never run |
| a fix | the reviewer would become the writer, and nothing would have checked the fix. Each finding goes out with a route, and whoever takes the route makes the change |
| a challenge of the plan | whether a decision is right is `/kf:challenge`'s. A review asks whether the code does what the decision says |
| a review of open work | findings on half-built work are noise. Open tasks are listed as not reviewed |
| a quality pass | a finding traces to the plan or is a bug. A preference about how code reads traces to neither, and a report full of them buries the findings that matter |

---

## 2. The target, and what it resolves to

| Target | Its tasks |
|---|---|
| `<ids>` | the tasks named |
| `--phase N` | the phase's tasks |
| a design doc | the tasks of the phase whose brief names it, and every task whose `Read:` cites it — resolved as `/kf:plan --goal` resolves one (`references/orchestration.md` §7), **every state kept**, since a review wants the done ones |
| a flow file, or a goal's bare name | the tasks its flows take, as `python "<the plugin's folder>/scripts/tracker.py" flow <file>` lists them, done ones marked |
| a goal in words | the tasks the words name, a milestone or a scope tag expanded to its tasks; words naming a goal with a file are that goal, as above |

**A design doc or words go back as a correction pass before any code is read**
(`references/asking.md` §6): the tasks resolved, which are reviewed and which are not. A wrong
resolution reviews the wrong code, and the person catches it in one look. **Ids, a phase or a
flow file name their tasks exactly**, and need no pass.

**Which tasks are reviewed:**

| State | In the review |
|---|---|
| `done` | reviewed |
| `unverified` | **reviewed** — implemented, with only a gate outstanding, so its code is not half-built; the report names it as unverified, and the gate stays `/kf:verify`'s |
| `todo`, `active` | **listed as not reviewed** — the work is unfinished |
| `cancelled` | left out, and said to be |

**A reviewed task whose as-built note locates nothing** — no file, no commit — is a finding of its
own (`as-built`, §3), and is listed as not reviewed: there is no code to read that the plan says
is its.

### Stop before starting

| Check | If so |
|---|---|
| **No plan set found, or two** | Stop, as `/kf:chunk` does: none means there is no plan to read against; two are named, and the person says which is live. |
| **The target holds no done or unverified task** | Stop, and say so, listing the open ones. Nothing is built to read. |
| **This session wrote any of the target's code** | Refuse — §5. |

---

## 3. What each task is read for

**Each task is read from its as-built note outward.** The files and commits the note names are
the code. The task line, the amendments tagged on it, and the decisions its line and `Read:`
cite are what it was asked to do. The docs its line and `Read:` name, and any doc the note says it
changed, are the docs checked against the code. **Nothing wider** — a review bounded to the code
the tasks touched stays a review of those tasks, and a finding outside them traces to nothing the
target holds.

**Where the note names commits**, each commit's diff is what the task produced, and the files as
they stand now are what it left. **A finding is filed against the task whose commit wrote the
line**; one on a line a task outside the target wrote is reported as outside the target, never
filed against a task that did not write it. **Where the note names no commit** — a project whose
agent does not commit — the files are read as they stand, and each finding says so.

**Five kinds of finding:**

| Kind | Asks | Read by |
|---|---|---|
| **`conformance`** | does the code do what the task line, its amendments and the decisions it rests on say? | each clause of the line, and each cited record, against the diff |
| **`as-built`** | is the as-built note true — its files, its test count, what it left out? | each claim against the tree: a named file or function exists, a counted test exists, a left-out item is absent, a `DEF-#` it cites is in the register |
| **`outside`** | was anything built that the task does not name? | the diff against the line — a file, a behaviour or a flag nobody asked for |
| **`doc-drift`** | does a doc the task names disagree with the code? | the docs above, against what the code does |
| **`bug`** | what is wrong in the code itself — a wrong result, a crash, a case left unhandled — whatever the plan says? | the code the commits touched, read as code |

**A test count is counted, never run**: the tests the note claims are found by reading the files
its commits added. Whether they pass is a gate's question, and a review runs none.

**A doc that disagrees with the code is never resolved by quietly preferring one side.** The
finding says which one is believed, and why — on a greenfield plan the docs win by the
source-of-truth ladder (`references/method.md` §2); on an adopted system the authority register
decides, per area — and that choice sets its route.

---

## 4. Routes — where each finding goes next

**A review recommends; it never acts.** Each finding carries one route, the one this table gives
for its kind, and the person takes it — or another, below.

| Kind | Route |
|---|---|
| `conformance`, `bug` | **through `/kf:amend`**, as a `Fix (corrects N.M)` — the task was wrong when written |
| `as-built`, the claimed work missing | **through `/kf:amend`**, as a `Fix (corrects N.M)` |
| `as-built`, only the record wrong — a count, a name — while the work is there | **the entry**: the finding's line states the true value, and the note stays as written, a closed line |
| `outside` | **through `/kf:amend`** — its blend decides whether a `Fix (corrects N.M)` removes the work or a task comes to own it |
| `doc-drift`, the doc believed | **through `/kf:amend`**, as a `Fix (corrects N.M)` of the code |
| `doc-drift`, the code believed | **a doc fix** — the open section corrected, never a closed task line |

**Which correction form a change takes is decided in the blend, not here** — `references/tracker.md`
§2 owns the form and `references/amend.md` the choice. The review names the task it would
correct, and the blend confirms it.

**The route is a proposal.** A finding the person decides to live with until an event becomes a
**deferral** instead, written by whoever decides, with its class (`references/deferrals.md` §2) —
a bug left in place is `silent-wrong` or `loud-fail`, and a doc fix that waits is `doc-drift`,
marked at the point of the lie. **The review writes none of these**: its one write is its entry
(§7).

---

## 5. It refuses in a session that wrote the code

**A context that wrote the code cannot see what it got wrong** — it fills each gap with what it
meant, without noticing it did. So invoked in a session that wrote any of the target's code — that
ran a chunk of it, conducted a run of it, or was handed a worker's result for it — the review
refuses, for the whole target, and ends with the next-session prompt naming
`/kf:review <target>` (`references/execute.md` §8).

**On the person's word — never offered as the default — it starts a sub-agent instead, briefed
with only the target and the command**: a brief carrying what the session built, or a summary of
it, carries the context the review exists to be without. **The sub-agent runs the whole review**
— chunk after chunk itself, where it cannot start workers of its own — and returns its report.
The session writes the entry from that report unchanged, adding no finding, dropping none and
rewording none, and relays it.

> **The refusal is the point, not an inconvenience.** A review run where the code was written
> passes whether the code is right or not, because the reviewer already believes it is — and the
> release that cites it then relies on a check that never happened.

---

## 6. A long review — each chunk to a worker

**In a fresh session, a target of one chunk is reviewed in the session. A target of more than one
sends each chunk to a context-free worker**, one at a time by default, and the session only
aggregates — it reads the tracker, dispatches, collects and writes the entry, and **reviews no
chunk itself**, so its context never fills with a whole phase's code. The loop is
`references/orchestration.md` §4's — dispatch, barrier, next — with nothing flipped between.

**Chunks are cut as the tasks were built.** The tasks one commit implements — named by its
`Tasks:` trailer, or by the as-built notes naming that commit — form one chunk, because a diff
read once by one worker keeps a seam between tasks built together in one view. A task in several
commits joins its first commit's chunk, and the chunk reads every commit its tasks name.

- **A commit of more than three tasks is split** as `references/orchestration.md` §4 cuts a wave
  — a dependency first, then intersecting `Writes:`, then a shared `Read:` entry, at most three to
  a chunk, a tie to the lower id.
- **A task naming no commit** is cut by those relations alone.

**A worker gets its chunk's ids and this file — never another chunk's findings**, and returns,
per task: reviewed or not and why, each finding with its file and line, kind, what is wrong and
its route, and what it read. **It asks nobody** (`references/asking.md` §7) — a review asks the
person nothing after the target's pass anyway.

**Where the session cannot start a worker**, it reviews chunk after chunk itself, and the report
says so.

---

## 7. The report, and the one entry

**The report, in the reply**: each task, reviewed or not and why; each finding — its task,
`file:line`, kind, what is wrong in a sentence or two, and its route; then the counts.

**One changelog entry, appended last** — the review's only write — headed exactly:

```markdown
### <YYYY-MM-DD> — **Review** of `<target>`: clean
### <YYYY-MM-DD> — **Review** of `<target>`: <n> findings
```

`<target>` is the argument as given. **The heading's words are fixed so a release can find it**:
a review nothing records cannot be cited by the release that relied on it. Its bullets name:

- **what was reviewed** — the tasks, which of them were unverified, and the commits read;
- **what was not, and why** — each open task, and each note that located nothing;
- **the counts** — findings by kind, and by route;
- **every finding, one line each** — its task, `file:line`, kind, route and what is wrong. An
  `as-built` finding routed to the entry states the true value here, and this line is its
  correction. A finding routed in a later session must be readable there, and a next-session
  prompt may carry only ids (`references/execute.md` §8).

It ends in a `Checks:` line from `tracker.py lint`, from the plugin's `scripts/`, over the tracker
the entry went into — the one check over what the review wrote, never a gate over the code. Where
Python is absent, the line says it did not run.

---

## 8. What a review never does

| Never | Because |
|---|---|
| Edit code | the reviewer would become the writer, and nothing would have checked the change |
| Edit a task line, closed or open | a finding goes out with a route; a line changes through `/kf:amend` |
| Run a gate over the code | gates are `/kf:verify`'s; a test count is counted, never run (§3) |
| Review in a session that wrote the code | that context cannot see what it got wrong (§5) |
| Review an open task | findings on half-built work are noise (§2) |
| Weigh whether a decision is right | that is `/kf:challenge` |
| Report a finding without its file, line, kind and route | a finding nobody can locate or act on is an opinion |
| Write anything but its one entry | a deferral, a decision or a fix is the person's, taken by the route (§4) |

**How far *never edits code* reaches, stated exactly.** The skill removes `Write` and
`NotebookEdit` for the turn it is invoked in, so a review creates no file. **`Edit` and the shell
stay, and cannot go** — its entry is an edit, and reading a commit is a command — and the
platform removes whole tools, never narrowing one to a path. So the rest is a refusal with a
visible trace: **the one file a review edits is the tracker**, and its report says so. A report
naming any other file touched is a defect anybody can see without reading the diff.

---

## 9. What this file does not cover

| For | Read |
|---|---|
| What an as-built note carries, and the correction forms | `references/tracker.md` §2 |
| How a design doc or a goal resolves to its tasks | `references/orchestration.md` §7 |
| What a worker returns, the loop, and how a wave is cut | `references/orchestration.md` §4 |
| The next-session prompt, its two forms and what it may carry | `references/execute.md` §8 |
| Which correction a change takes | `references/amend.md` |
| Deferral classes, and what a `doc-drift` entry owes | `references/deferrals.md` §2 |
