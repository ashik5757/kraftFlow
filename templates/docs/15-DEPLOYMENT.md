# 15 — Deployment

**Where does this run, and how does it get there?**

Everything in this file is about work **escaping the working tree**. Both ladders below default
to off, and both are set by the guardrails interview rather than assumed.

<!-- This file exists from task 0.1, before the first service does. A deployment doc written
     after the system runs describes whatever happened; one written first is a contract the
     system has to meet. The rungs, columns and rules below ship filled in because they are what
     this file enforces; only the rows are yours to fill. -->

---

## 1. The run path — one declared path, from task 0.1 {#run-path}

**This project declares exactly one run path, and it exists before the first service does.**

| What | Command | Notes |
|---|---|---|
| **<start the system>** | `<the one command>` | <what it brings up> |
| **<run one component>** | `<command>` | <when you would> |

<!-- THE RULE IS THE DECLARED PATH, NOT THE TOOL. Containers are the common instance and not the
     requirement: a process manifest, a dev-server script, scheduler units, the install-and-
     reload loop of a host application, or a host session that loads the working tree in place
     and installs nothing are all legitimate answers. A library's answer is its test
     command - there is nothing to *run*, and saying so IS the declaration.

     Give every spelling a reader might need. A command that resolves on only one operating
     system is wrong on half the machines this is meant to run on, and the failure is found late
     and blamed on something else. -->

**Every new service is wired into this path in the same change that creates it.** A service that
runs only on its author's machine is not done, whatever its tests say.

> **"No local-only path" is the half that does the work.** Declaring a path is easy and stays
> true for about three weeks. What keeps it true is that wiring the new service in is **part of
> the change that creates it** — the moment it is a follow-up task it competes with features, and
> it loses every time until somebody new joins and cannot start the project.

---

## 2. The git ladder {#git-ladder}

<!-- Ships filled in. The rungs and their deny patterns are the same in every project; what is
     yours is which rung you are on, and whether the harness actually enforces it. -->

| Rung | May do | Enforced by |
|---|---|---|
| **`none`** *(default for a fresh project)* | nothing — no git command at all | deny `git` and `git *` |
| **`read`** | `status`, `diff`, `log`, `show`, `blame` | deny every git verb that writes, `add` to `worktree` — and with it the reading forms of `branch`, `stash` and `remote` |
| **`worktree`** | read + `add`, `commit`, `branch`, `stash`, local `merge` — **never pushes** | deny `git push *` |
| **`remote`** | worktree + `push` to a **non-default** branch | the floor alone |

**The floor holds at every rung, `remote` included:** never force-push, never rewrite shared
history, never push to the default branch, never commit a file matching the secret patterns.
These are not rungs — **they are the ladder's railing**, and opting out of them is a separate,
explicit act.

Every pattern is denied for both `Bash` and `PowerShell`, and every rung carries the floor's:
force-push in any form, a push naming `main` or `master` or leaving its target implied, and
`git add` of a secret file or of everything at once. **A pattern sees a command's text, never
what it does** — a secret inside a directory added by name, or `git -C . push --force`, passes it.

> **This project's current rung is `<rung>`, enforced by `<the deny list / nothing yet>`.**
> <!-- Say which. A rung the harness enforces and a rung everybody remembers are different
>      things, and the whole point of the guardrails interview is to make that difference
>      visible instead of letting everyone assume their rules bite. -->

---

## 3. Deploy targets {#targets}

**A target is not an environment — it is a destination plus the conditions for reaching it.**
A target that does not apply is listed as `— n/a: <why>`, **never omitted**: a reader must never
wonder whether it was considered and dismissed or simply forgotten.

| Target | Is | Trigger | Gates required | Creds | Runs | Consent |
|---|---|---|---|---|---|---|
| `local` | <the dev loop on this machine> | manual | `<gates>` | none | agent | **config** |
| `test` | <a shared throwaway environment> | <on phase complete> | `<gates>` | **from the environment or a vault, never the repository** | agent | **config** |
| `staging` | <production-shaped> | <on milestone> | <all required + `doctor` clean> | vault | agent | **per deploy** |
| `production` | <real users> | **manual only** | all required, every scope + deferrals expiring at `<event>` + `doctor` clean | vault | <user or agent> | **per deploy, always** |

<!-- A TRIGGER THAT IS A BRANCH names it as a backticked pattern, in the form GitHub's branch
     filter takes - `release/*`, or `!main` for every branch but main - and the generated CI
     workflow runs on a push to exactly those branches. Prose names nothing a generator can read:
     "each push to a feature branch" is a sentence, and only the person reading it can match it.
     A cell naming no pattern adds nothing to the workflow. At most one target's patterns may
     hold a `!`, because one branch filter cannot hold two exactly. -->

<!-- `Runs` and `Consent` answer DIFFERENT questions, and the two are conflated in one direction:
     "production should be Runs: user so a person is responsible". `Runs` says whose hands are on
     it; `Consent` says who agreed and when. A deploy an agent performs under per-deploy consent
     has been checked. A deploy a person performs under no consent step has not - and "a human
     did it" is not a substitute for "somebody looked".

     Set `Runs` from capability and trust. Set `Consent` from what the target can destroy. -->

**The gating is the point, and it is where three mechanisms lock together.** A deploy is permitted
only when every validation gate at that scope is **green, having actually run**; every `DEF-#`
whose expiry names that target is **closed or explicitly accepted** as a decision; and `doctor` is
clean.

> **This is where the deferral register stops being a document you are supposed to read and
> becomes a thing that blocks a button.** Every other use of it depends on somebody choosing to
> look. This one does not, and it arrives at the only moment a deferral is still cheap to act on
> — **the hour before the one-way door, which is exactly when nobody thinks to check.**

**The three legs are evaluated in this order, and only the first stops early:**

```
resolve     the target row · the commit · the events this deploy causes
            no row, no commit, or a row reading `— n/a`  ->  stop here, run nothing
evaluate    gates · register · doctor — all three, every time, even after the first refusal
            any leg not clean  ->  refuse, naming every leg that is not
consent     per this target's Consent column, carrying the numbers the evaluation produced
```

<!-- EVALUATION DOES NOT STOP AT THE FIRST RED, and that is deliberate. A refusal naming one
     blocker is true and incomplete: the reader clears it, re-runs, meets the second, clears
     that, re-runs, meets the third - three approaches to a one-way door for one deploy, each
     later in the evening than the last. The leg whose remedy is a conversation rather than a
     command is the one most likely to be met last, at the hour when the cheapest way through it
     is to stop caring. Machine time is the cost of running all three; judgement is the cost of
     the other order, spent at the worst moment anybody spends it.

     RESOLUTION stops early because an unresolvable target has nothing to evaluate - no scope to
     match gates against, no event to check the register for. The only thing a run could produce
     is a green standing beside a deploy that cannot happen.

     CONSENT IS LAST because it is the only step whose quality depends on every step before it.
     Asked first, it asks somebody to approve a deploy nobody has checked. -->

**Four kinds of gate row behave differently here**, and getting this wrong is the common way a
deploy ships past a check the project had already agreed it needed:

| The gate row says | At a deploy gate | Why |
|---|---|---|
| `— n/a: does not apply` | **satisfied, silently** | nothing is owed; the project said so in advance |
| `— n/a: not built` | **red** | a required gate with no command is an unrunnable gate |
| `Required: no`, and red | **does not block** | reported by name anyway, never silently |
| `runs: user`, no result yet | **awaiting — and awaiting blocks** | the agent must not run it and must not count it |

> **`— n/a: not built` on a required row is the exemption nobody notices.** It reads like every
> other `n/a` and it makes the opposite claim: *this gate should exist and does not yet.* Counted
> as satisfied, the project ships past the one check it had already agreed it needed — **and the
> only evidence is a cell that looks considered.**

**Awaiting and red block identically and read differently.** *Awaiting* names the exact command
and what a good result looks like, and is addressed to the person who can clear it; *red* names a
defect. The consequence is a fact about the target: **one whose required set contains a
`runs: user` gate cannot be deployed unattended**, whatever its `Runs` column says, and a
pipeline built on the assumption that it can will hang rather than fail.

**A gating result is evidence about the commit it ran on and about nothing else.** If the gated
commit is not the shipping commit the evaluation did not happen for this deploy — it is not
stale, it is about something else. **A dev-loop target is the one honest exception:** it deploys
a working tree on purpose, which is also the reason it is the one target whose consent can
reasonably sit in configuration.

**A refusal that names a rule is useless; one that names the entry, the target and what it would
cost is actionable:**

```
Refused — <target>, commit <short sha>.

  gates     <n>/<m> required green
            <gate> red — <the first line of its real output>
            <gate> awaiting your run — <the command from its row>
  register  <n> open at <event>
            <DEF-#> — <what shipping it would mean, in one clause>
            closing it is <the work>; living with it costs a decision record
  doctor    <n> errors, <n> warnings
  consent   not reached
```

<!-- TWO THINGS HERE ARE YOURS TO DECIDE, and neither has a safe default:

     1. WHICH EVENTS EACH TARGET CAUSES. The expiry gate runs once per event, and a first
        production deploy usually causes more than one - publishing the interface, taking real
        data and flipping PROJECT_PHASE can be the same afternoon and are three different doors.
        A register that was checked and still let something through was usually checked against
        one event out of three. Name the events in the target's `Gates required` cell.

     2. WHETHER A WARNING BLOCKS. `doctor` clean means the command in your gate table's doctor
        row exited zero - so the question is already answered, in that `Command` cell. A project
        that wants warnings fatal writes the strict flag there. Either way the answer sits in the
        table everybody audits rather than in the head of whatever performs the deploy, and a
        rule invented here would be a second definition of "clean". Report the warning count at
        every deploy regardless: a number that moves between two deploys is the signal, and three
        standing warnings become thirty one at a time.

     A STANDING WARNING IS A DEFERRAL OR IT IS A DEFECT, and there is no third thing. That is
     what keeps the non-blocking answer honest - the warning is accounted for somewhere a reader
     can find it, and a suppression list would be a register with none of a register's
     obligations.

     ORDER THE BLOCKERS IN A REFUSAL BY WHO CLEARS THEM, not by the order they were checked. The
     reader's first question is whether this is their next ten minutes or a conversation with
     somebody else, and the check sequence answers a question nobody asked. -->

**Production consent is never granted by configuration.** A project may mark the target enabled
and **the agent still asks, every single time**, naming the target, the commit and the blast
radius before acting. A config flag is a decision made once, in the abstract; a production deploy
is a decision about *this* change, now.

**And an acceptable answer names the target and the short sha** — not `yes`, not `go`, not
silence, and not a message that merely carries on the conversation. **The answer has to contain
something only the prompt could supply:** `yes` is producible without reading and a short sha is
not. **Consent is then spent on the pair it named**, because an evaluation that is evidence about
one tree cannot carry an agreement about a different one.

<!-- A CONSENT STEP ANSWERABLE BY REFLEX produces the appearance of consent, which is worse than
     its absence: it ends the question of whether anybody looked, with an answer nobody checked.
     A standing instruction - "deploy and stop asking" - is configuration arriving in conversation
     wearing different clothes, and it is refused in the same words. -->

---

## 4. The publication surface {#publication-surface}

<!-- Delete this section on a repository that will never be public. Keep it, filled in, on one
     that will - including one that is private today and might not be, because the decision is
     cheap now and archaeological later. -->

**What a published repository contains, decided before it is published and not after.** Every
directory is listed, shipped or not.

| Path | Ships | Why |
|---|---|---|
| `<dir>` | **yes** | <what a reader or an installer needs it for> |
| `<dir>` | **no** | <generated · private · reproducible> |

**No absolute path appears in anything tracked** — not in source, not in a fixture, not in a
generated artifact that slipped in. A machine path tells a reader the author's username,
directory layout and often their operating system, and **it is the one leak a code review never
catches**, because reviewers read diffs of source and compiled output is not source.

> **A private directory is excluded locally, never in `.gitignore`.** That file is itself
> published: listing a private directory in it does not hide the directory, **it announces that
> the directory exists.** The cost of a repository-local exclude is that it is per-clone and
> unshared — correct for something one person has, wrong for something a team shares, **which
> makes the choice a test of which one it actually is.**

---

## 5. Rollback

| Failure | Recovery |
|---|---|
| <a bad deploy reaches `<target>`> | <the exact recovery, and who may run it> |
| <the previous version is gone> | <what makes that impossible, or what it costs> |
| <data was changed> | <the restore path, and the window it covers> |

<!-- Every row is a recovery somebody can perform, not a reassurance. A row reading "roll back
     to the previous version" with no command behind it is the one that will be read at 3am.

     A row whose recovery is "cannot happen by construction" is the most valuable kind and the
     most dangerous: it is true until somebody builds the thing that makes it false, and then it
     is a rollback table that is wrong - which is worse than one that is missing. Re-check these
     rows whenever a tool gains the ability to write something it could not write before. -->

---

## 6. CI/CD

**The pipeline is generated from the two tables above**, so there is no second place where
*green* or *deployable* is defined. It carries the gate table's agent-run, task-scope rows and its
`doctor` row, copied in when it is printed — a checkout without the plan set has no table to read
— and `doctor` reports the workflow stale the day its commands and the table's differ, or its
push filter and the one the `Trigger` cells above give.

```
every pull request                         →  the gates the workflow carries, read-only, no secret
push to a branch a target's Trigger names  →  the same gates
  ↳ green                                  →  the run's summary: that target's deploy gate is open
production                                 →  never automatic; manual only, and it asks every time
```

**The gates are leg one of three.** A branch match *opens* the deploy gate; it never passes it,
and **the workflow holds no credential and deploys nothing** — the deploy is the skill the
summary names, under the target's own `Consent` cell. The register and `doctor` are evaluated at
the deploy and not at the push, because **the register can change between the two** — and the
whole value of the expiry check is that it runs in the hour before the door, not whenever the
last commit happened to land.

<!-- Every pull request runs it, a fork's included, with a read-only token and no secret - never
     under the event that hands a fork's code the repository's token. Everything it fetches is
     pinned to what cannot move: each action by its full commit, the runner by a versioned image,
     Python by an exact minor version, and the plugin by the commit its release tag names. The
     tools your gate commands need on the runner go between the workflow's two setup markers,
     which regeneration prints back as they stand and the stale check never compares - the
     only part of the workflow it does not hold to this plan. -->

> **A CI file that re-declares the test commands by hand is a second source of truth, and it will
> drift from the gate table within a month.** This one is printed from the table, and checked
> against it at every `doctor` run.

---

## 7. The deploy record {#deploy-record}

<!-- Ships as a skeleton with its rules already filled in. What goes in the rows is yours; what
     decides whether a row exists at all is not. -->

**What actually reached a target, as opposed to what §3 says is supposed to.** §3 is the plan and
this is the fact, and **a divergence between them is the most valuable thing either one can
show** — which is the whole reason they are in one file rather than two.

| Date | Target | Commit | Consented by | gates · register · `doctor` | Outcome |
|---|---|---|---|---|---|
| `<YYYY-MM-DD>` | `<target>` | `<short sha>` | `<who, by name>` | `<n/m · n open · n errors, n warnings>` | shipped |
| `<YYYY-MM-DD>` | `<target>` | `<short sha>` | `<who, by name>` | `<n/m · n open · n errors, n warnings>` | **failed at `<step>`** — `<what is believed live>` |

**Three rules decide what gets a row, and none of them is a preference:**

- **A row is keyed by a commit**, so the dev-loop target — which ships a working tree on purpose
  — has nothing to key one on and is not recorded. Every other target does.
- **A refusal is never recorded.** Nothing moved, and an account of what did not happen is not a
  record of what is there. A table answering both questions answers neither.
- **A failure always is**, and it is written **before** anybody diagnoses it. The target is in a
  state nobody planned, and that is precisely the fact this table exists to carry.

<!-- NEVER RECORD A DEPLOY NOBODY OBSERVED. On a `Runs: user` target the row is written from what
     the person reports, and it names them. No report, no row - and a missing row says "nobody
     knows what is at this target", which is true and is the only useful thing to say.

     THERE IS DELIBERATELY NO DEPLOY LOG FILE. A second source of truth about one fact is what
     the no-sidecar rule exists to forbid, and it arrives by the back door with an operational-
     sounding justification. A changelog entry is the other tempting home and it is the wrong
     shape: a changelog describes a change to the repository, and a deploy changes nothing in it.

     AN EMPTY TABLE IS AN HONEST STATE, not an unfinished one. Say which half is empty because
     nothing has been deployed and which because that target is never recorded. -->

---

## 8. What each environment runs {#environments}

<!-- Path D writes the first rows at adoption, one per environment, from what each was found
     running. After that a person adds a row whenever an environment changed outside the method
     - a hotfix, a hand-run migration, a console edit. A deploy made through the method needs no
     row here: the deploy record above is the other source of an environment's commit. `doctor`
     compares the newest of the two with the default branch on every run, offline - it reads
     this file and git, never the environment itself.

     A FAILED DEPLOY SUPPLIES NO COMMIT. Where a deploy-record row whose outcome begins "failed"
     is an environment's newest row, `doctor` warns that what it runs is unknown - and a row
     here, dated after the failure, is how that warning clears. -->

**What each environment was found running, as opposed to what the deploy record says was sent
there.** The two disagree exactly when something changed outside the method, and that
difference is the drift this section exists to show.

| Environment | Commit | Schema | Config | Observed | Read by |
|---|---|---|---|---|---|
| `<environment>` | `<short sha>` | `<schema version, or the last migration applied>` | `<config fingerprint>` | `<YYYY-MM-DD>` | `<how it was read, and by whom>` |

**Per environment, `doctor` takes the newest row by date — here or in the deploy record — and
compares its commit with the default branch:**

- **a warning is real drift** — the commit is not on the default branch at all, a hotfix or a
  branch deployed and never merged; or the newest row here is older than the latest deploy, so
  the schema and config it records describe what ran before;
- **how far behind the default branch each environment is** goes on `doctor`'s informational
  line, outside the counts. Behind is normal between deploys, and it is not drift.

Schema and config are recorded for the map and for whoever reads it; only commits are compared.

<!-- NEVER RECORD AN OBSERVATION NOBODY MADE - the deploy record's rule, for the same reason. A
     row is what somebody read from the environment, and `Read by` says how and who.

     AN EMPTY TABLE IS AN HONEST STATE. Say in one line why it holds no row yet: nothing has
     reached a recordable target, or every change so far went through the deploy record. -->
