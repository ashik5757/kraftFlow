# Operations

> **What this file is.** The two ways work **escapes the working tree** — git and deployment —
> plus the run-path contract that decides whether the thing being deployed can be started at all.
> Load it when setting a project's git rung, when building or reading a deploy-target table, or
> when a change adds something that has to run.
>
> Both ladders **default to off**, and both are answered in the guardrails interview rather than
> assumed — `references/guardrails.md` owns the questions, this file owns what the answers mean.
> The *filled-in* target table lives in the project's own `15-DEPLOYMENT`, never here.

---

## 1. Everything before this file happens where mistakes are free

A chunk that writes the wrong code writes it into a working tree, and the cost of being wrong is
an edit. **Git and deployment are the two places where being wrong costs something that cannot
be taken back**, and they are in one file because that is the property they share, not because
they are the same subject.

The run path is the odd one out and belongs here anyway. **The ladders are about what the agent
may do; the run path is about what the project must be able to do** — and a project that cannot
be started on a second machine has no honest deploy story to configure, so the contract comes
before the table that depends on it.

---

## 2. The git ladder

| Rung | May do | Template, and what it denies beyond the floor |
|---|---|---|
| **`none`** *(default)* | nothing — no git command at all | `templates/claude-settings.json` — `git` and `git *` |
| **`read`** | `status`, `diff`, `log`, `show`, `blame` | `templates/claude-settings-read.json` — every porcelain verb that writes, `add` to `worktree`, with the plumbing most often reached for. A verb's reading form goes with it: `git branch`, `git stash list` and `git remote -v` are refused too |
| **`worktree`** | read + `add`, `commit`, `branch`, `stash`, local `merge` — **never pushes** | `templates/claude-settings-worktree.json` — `git push *` |
| **`remote`** | worktree + `push` to a **non-default** branch | `templates/claude-settings-remote.json` — nothing beyond the floor |

**It is a ladder rather than a set of toggles, and that is the design.** Each rung contains the
one below it, so a project has **one fact to know about itself** — *"we are at `worktree`"* —
instead of a matrix of booleans that nobody can recall correctly under pressure. A toggle set
with four independent switches has sixteen states, of which about three are coherent.

**Each template is a complete `.claude/settings.json`**, copied as it stands, never assembled:
`bootstrap` copies the one the interview chose, and moving a project to another rung is
`rules`' act, naming every pattern that moved. **Every shell pattern is written twice, as
`Bash(…)` and as `PowerShell(…)`**, because the two tools' rules are separate and a deny on one
leaves the same command open through the other. A pattern is written in the space-and-star
form — `git push *` — in which `*` stands for any text, spaces included, and a pattern with no
`*` matches one exact command; so a bare form that writes on its own — `git stash`, `git push
-f` — is named beside its starred one. Secret files are denied to `Read` and to `Edit`: a `Read`
deny also stops the file being written, and the `Edit` deny reaches the notebook editor, **while
a `Write(<path>)` rule is accepted and never matched, which is why none appears.**

### The floor is a railing, not a rung

**At every rung, `remote` included:** never force-push · never rewrite shared history · never
push to the default branch · never commit a file matching the secret patterns.

These do not get stronger as you climb and they are not what you are opting into when you climb.
**Opting out of the floor is a separate and explicit act**, and a project that wants it has to
say so in those words — which is the point, because every one of the four is irreversible for
somebody other than the person who did it.

**Every template carries the floor, word for word**, even `none`, whose `git *` already covers
it — so a rung edited by hand never loses the railing with the rung. What the patterns refuse:

| Floor | Refused as |
|---|---|
| force-push, and rewriting what others have | `--force` and `--force-with-lease` anywhere in a push, `-f`, a `+` refspec, `--mirror` |
| a push to the default branch | `main` and `master` named as the target, as `:main`, or as `heads/main` |
| a push whose target is implied | a bare `git push` and `git push origin`, which land wherever the upstream points |
| committing a secret | `git add` of a `.env`, `.pem`, `.key` or `id_rsa` file, and the bulk `git add -A`, `--all` and `.` that would sweep one in |

### What the floor's patterns cannot see

**A pattern matches the text of a command, never what the command does** — and the platform's
own documentation says a deny rule *isn't a security boundary around the program*. So the floor
holds for the commands an agent usually writes, and these pass it at every rung but `none`:

- **What a commit contains.** A directory added by name, a tracked secret staged by `git commit
  -a`, a shell glob — the secret is inside, and the text never names it.
- **Which branch an implied target is.** A bare push to a remote not named `origin`, or a
  default branch named something other than `main` or `master` until its name is added.
- **git in another form.** A global option ahead of the verb — `git -C . push --force` — git by
  its path, inside `sh -c`, or called from a script.

**Enforcement that does not depend on the command's text is the platform's sandbox, or a hook
that inspects a command before it runs; this method ships neither**, and states the limit
instead of implying the railing is complete. Whether each rung actually blocks what it names
shows only in the harness, and nothing this method ships runs it — a test of the templates
reads the patterns, never the harness, so a rung's blocking rests on the platform's documented
matching rules rather than on a run.

### Why the default is `none` and not `read`

Read-only is the obvious default and it is correct **for one trusted operator who has already
decided.** A methodology is installed by people who have not. `none` costs a single interview
answer to anyone who wants more and costs nothing at all to anyone who doesn't, and
***"may this agent touch my git?"* is a question better asked than assumed in either
direction.**

### What `read` buys the rest of the method

Worth enabling even when no writes ever will be:

- **A commit citing the tasks it implements** makes the tracker and the history one queryable
  thing. **The citation is a git trailer** — the message's last paragraph, `Tasks: 2.4, 2.5` —
  read by git's own trailer parsing, and **nothing else in a message counts**: a bare `2.4` in a
  subject cannot be told from a version number. `doctor` then cross-checks both ways, and **both
  directions warn** — a `done` task no commit cites, and a commit citing an id the tracker does
  not have — because a pushed message cannot be fixed, so an error there could never clear.
- **The cross-check starts at the first commit that cites a task.** That boundary is read from
  git on every run and stored nowhere, and `doctor` prints it on one informational line above
  its summary, counted as neither an error nor a warning: the commit it starts from and how many
  came before it, or that no commit cites a task yet. **A history from before the convention is
  reported once, as that line, and never task by task** — only a task whose changelog heading
  closes it on or after the boundary's day is expected to be cited. A `--root` that is not the
  top level of its own repository, such as a plan kept inside another project's, has no history
  of its own, and the line says so rather than reading a parent's commits against it; where git
  cannot be read at all, the check says that as a warning.
- **Time series read from commit timestamps rather than changelog headings.** A commit date is a
  fact; a heading is a convention, and a convention is only as good as the last person who
  followed it. So `chart` dates a `done` task a commit cites by **the last commit citing it** —
  counted from the first changelog entry on or after that commit's day, with one point added at
  the end for work committed after the last entry — and a task no commit cites keeps its
  heading's date (`references/tracker.md` §7).

---

## 3. Deploy targets

**A target is not an environment. It is a destination plus the conditions for reaching it** —
which is why the row has seven columns and not two. Every team already has a list of
environments, and nobody has ever been stopped by one.

| Column | Holds | The failure it prevents |
|---|---|---|
| **Target** | `local` · `test` · `staging` · `production`, or the project's own names | — |
| **Is** | what this environment actually is, in one clause | *"staging"* meaning a different thing to two people on one team |
| **Trigger** | manual · on phase complete · on milestone · on a branch match — **the branches named as backticked patterns, in the form GitHub's branch filter takes**: `` `release/*` ``, or `` `!main` `` for every branch but `main` | a deploy that happens because somebody felt it was time |
| **Gates required** | the gate names, by scope | *"the tests passed"* meaning whichever tests were convenient |
| **Creds** | where the credentials come from — **never the repository** | the target where hardcoding is most tempting being the one where it costs most |
| **Runs** | `agent` or `user` | an agent silently doing the thing nobody delegated |
| **Consent** | `config` · **per deploy** | a decision made once, in the abstract, standing in for a decision about *this* change |

**The shape is deliberately the gate table's shape** — named rows, a `— n/a: <why>` rule, columns
that mean exactly what they say. One discipline, learned once, applied to the two places a
project lies to itself.

**A target that does not apply is listed as `— n/a: <why>`, never omitted.** A reader must never
wonder whether `staging` was considered and dismissed or simply forgotten; those look identical
in an absence and cost very differently.

**A lab is never a target, and `local` is not a lab.** `local`, where a project lists it, is the
project's declared run path (§4) on its working tree — the dev loop. A lab is a running copy of
the project on one machine, built in a directory outside the repository from a worktree at a
recorded commit (`references/lab.md`): a place to try things, where a target is a place things
are sent under gating. **`/kf:deploy` never deploys to a lab, and no row of the table names
one** — a target a lab could stand in for would inherit three legs for a place nobody else ever
sees, and the deploy record below would start holding one machine's state. The lab reads this
section and the record; it writes neither.

**A branch named in a `Trigger` cell is read, never guessed from prose.** The generated CI
workflow runs on a push to exactly the branches the cells name — a list opening with `!` read
after `**`, since GitHub refuses a filter of `!` patterns alone — and **at most one cell may
hold a `!`**, because one filter cannot hold two exactly: a later list's `!` would drop a branch
an earlier one names. **A push opens the target's deploy gate and never passes it:** once the
gates the workflow carries are green, the run's summary says the gate is open and names
`/kf:deploy <target>`, which evaluates all three legs below and asks as `Consent` says. **The
workflow holds no credential and deploys nothing.**

### `Runs` and `Consent` answer different questions

These are the two columns teams conflate, always in the same direction: *production should be
`Runs: user`, so a person is responsible.* **`Runs` says whose hands are on it. `Consent` says
who agreed, and when.** A deploy an agent performs under per-deploy consent — naming the target,
the commit and what will change, before acting — has been checked. A deploy a person performs
under no consent step has not, and **"a human did it" is not a substitute for "somebody looked".**

Set `Runs` from capability and trust. Set `Consent` from what the target can destroy.

### Production consent is never granted by configuration

A project may mark its production target enabled and **the agent still asks, every single time**,
naming the target, the commit and the blast radius first.

> **A config flag is a decision made once, in the abstract. A production deploy is a decision
> about *this* change, now.** The two are not the same act, and a flag that could stand in for
> the second is a flag whose entire value is removing the moment somebody would have noticed.

### The gating is where three mechanisms lock together

A deploy to a target is permitted only when:

1. **every validation gate at that scope is green**, having actually run;
2. **every `DEF-#` whose expiry names that target is closed or explicitly accepted** as a `D-#`;
3. **`doctor` is clean.**

> **This is the moment the deferral register stops being a document you are supposed to read and
> becomes a thing that blocks a button.** Every other use of the register depends on somebody
> choosing to look. This one does not, and it arrives at the only moment the deferral is still
> cheap to act on — **the hour before the one-way door, which is exactly when nobody thinks to
> check.**

The rest of this section is what those three sentences mean to something that has to run them.
**A lock written as three bullets is a lock nobody can be stopped by**, because each one begs the
same question — *decided by what, exactly* — and an undecided gate resolves in favour of the
deploy every single time.

### The evaluation runs in three phases, and only the first short-circuits

```
resolve     the target row · the commit · the events this deploy causes
            no row, no commit, or a row reading `— n/a`  ->  stop here, run nothing
evaluate    gates · register · doctor — all three, always, even after the first refusal
            any leg not clean  ->  refuse, naming every leg that is not
consent     per the target's Consent column, carrying the numbers the evaluation produced
```

**Resolution short-circuits because an unresolvable target has nothing to evaluate.** There is no
scope to match gates against and no event to check the register for, so the only thing a run
could produce is a green standing beside a deploy that cannot happen — **and a green nobody can
act on is still a green somebody will quote.**

**Evaluation does not short-circuit, and that is the decision this section is worth having.** The
cheap design stops at the first red: it is faster, and the refusal it gives is true. It is also
**incomplete in a way the reader cannot see.** So the person clears the gate they were shown,
re-runs, meets the register, clears that, re-runs, meets `doctor` — three approaches to a one-way
door for one deploy, each later in the evening than the last. **The leg whose remedy is a
conversation rather than a command is the one most likely to be met third**, at the hour when the
cheapest way through it is to stop caring. Running all three costs machine time. Running them in
sequence costs judgement, spent at the worst moment anybody spends it.

**Consent is last because it is the only step whose quality depends on every step before it.**
Asked first, it asks a person to approve a deploy nobody has checked — *"a human did it" is not a
substitute for "somebody looked"*, inverted and wearing diligence as a costume. Asked last, the
prompt carries the counts, the commit and what the register said, so **the person is consenting
to a described thing rather than to a verb.**

### What "every required gate at that scope" resolves to

**Breadth is decided by what the target receives, not by what the last chunk touched.** A deploy
ships a commit, not a task — so the default is the widest scope, and narrowing it is a claim the
row has to make rather than a convenience it inherits:

| What the target receives | Breadth evaluated | Narrowing it is honest when |
|---|---|---|
| the repository, published | every scope — the `--all` entry point | never |
| a phase's work, to a shared environment | task + phase scope | the environment is rebuilt from scratch per branch |
| the working tree, on this machine | task scope | the target *is* the dev loop — see the commit rule below |

**The `Gates required` cell is a floor, never a selection.** It may name gates the scope would
not have run; it may never excuse one the scope demands. That is `validation.md` §5's additive
rule arriving at the far end of the method — **a target that could exempt itself from the gate
table is a target that will**, on the day somebody is in a hurry and the table is the only thing
in the way.

Three kinds of cell behave differently here, and the difference is the whole value of the
`— n/a:` split:

| The row says | The gate's answer | Why |
|---|---|---|
| `— n/a: does not apply` | **satisfied, silently** | nothing is owed; the project said so in advance |
| `— n/a: not built` | **red** | a required gate with no command is an unrunnable gate |
| `Required: no`, and red | **does not block** | the advisory split is the gate table's call, not this file's |

> **`— n/a: not built` on a required row is the exemption nobody notices.** It reads like every
> other `n/a` and it is the opposite claim: *this gate should exist and does not yet.* Counted as
> satisfied, a project ships past the one check it had already agreed it needed, and the only
> evidence is a cell that looks considered. `validation.md` §4 says the two are different claims.
> **This is the place where the difference costs something.**

#### A gate the agent cannot run

A `runs: user` gate in a target's required set is the interesting case, because the two obvious
answers are both wrong. **Run it anyway** — that is the single act the column exists to forbid.
**Count it satisfied because it is somebody else's job** — that is a vacuous pass with a
politeness on it.

**The rule: awaiting and red block identically and read differently.** The deploy does not
proceed either way. *Awaiting* names the exact command and what a good result looks like, and is
addressed to the person who can clear it; *red* names a defect, and is addressed to whoever broke
it. Collapse the two toward green and every `runs: user` gate is decorative at the one moment it
exists for. Collapse them toward red and somebody spends an afternoon hunting a bug that was only
ever their turn.

**The consequence is a fact about the target, and it is discoverable long before the first
deploy:** a target whose required set contains a `runs: user` gate **cannot be deployed
unattended**, whatever its `Runs` column says. `Runs: agent` means the agent's hands are on it;
it has never meant the deploy is automatable, and **a pipeline built on the assumption that it
does will hang rather than fail** — the more expensive of the two, because nothing is red.

#### A check that can only answer after the deploy is not a deploy gate

A smoke test against the deployed target cannot gate the deploy that creates it. A required set
listing one is **circular in a way that stays invisible until the first run**, and then resolves
either by blocking forever or by being quietly skipped — and the second is how it actually
resolves. It belongs in the rollback table as the condition that fires a recovery, with the
recovery named beside it.

### What "closed or accepted" resolves to

Leg 2 is the expiry check, invoked **once per event this deploy causes, before it causes any of
them.** The expiry rules, the two exits and why accepting costs a `D-#` belong to
`references/deferrals.md` §8 and are not restated here. What this file owns is the wiring.

**A target declares the events it causes, and a first production deploy usually causes more than
one.** Publishing the interface, taking real data and flipping `PROJECT_PHASE` can be the same
afternoon and are three different doors. The gate runs once per door, because **a register that
was checked and still let something through was usually checked against one event out of three.**

**Both exits are register states, and the gate reads the register rather than the world:**

| Exit | What the register must show | Anything else is |
|---|---|---|
| **closed** | `Status.` reads closed, naming the task that closed it | **open** — including work that is finished and unrecorded |
| **accepted** | `Status.` reads accepted, naming a `D-#` that resolves | **open** — including an `accepted` whose `D-#` does not exist |

> **Both of those read as pedantry and neither is.** The register is the only account of this
> that anybody can audit in six months, so an entry whose work landed and whose status did not is
> indistinguishable from one nobody touched — *to the only reader who will ever check.* And
> **`accepted` is one word anybody can type**: making the `D-#` resolve is what stops the
> cheapest way through a one-way door being a text edit.

**Neither exit is one the agent may take on its own initiative.** Closing and accepting are acts
a person names, and the `deferrals` skill refuses both otherwise — so **the one leg of this lock
that could be argued away in session is the leg the thing being blocked is not allowed to
touch.** That is as close to structural as a document gets, and it is why this is the leg that
still holds while the other two are being negotiated with.

### `doctor` clean, and whether a warning blocks

**Clean means the command in the gate table's `doctor` row exited zero.** This file has no second
opinion about warnings, and declining to have one is the decision rather than a gap in it:

> **The question *do warnings block a deploy?* is already answered, in the `Command` cell.** A
> project that wants warnings fatal writes the strict flag into the row; one that does not, does
> not. Either way the answer sits **in the table everybody audits**, and a rule invented here
> would be a second definition of *clean* — precisely the failure `validation.md` §6 names when
> it refuses to let a pipeline define its own.

**The warning count is reported at every deploy, blocking or not.** A number that moves between
two deploys is the signal; a number nobody prints is a number nobody notices, and **three
standing warnings become thirty one at a time, each individually unremarkable.**

**A standing warning is a deferral or it is a defect, and there is no third thing.** That is what
keeps the non-blocking answer honest — the warning is not free, it is accounted for somewhere a
reader can find it. **A suppression list would be a register with none of a register's
obligations**, which is why the accounting goes in the real one.

### An evaluation is bound to a commit, never to a clock

**The gates ran against a tree; the deploy ships a tree.** A gating result is evidence about the
tree it ran on and about nothing else, so the evaluation records the commit it evaluated, the
deploy records the commit it ships, and **if those two differ the evaluation did not happen for
this deploy.** It is not stale. It is about something else.

> **A time window is the obvious alternative and it is the wrong shape.** An evaluation of *this*
> commit is perfect evidence at three days old; an evaluation of a different one is worthless at
> ten minutes. `references/method.md` §2 already names the brownfield version of this mistake —
> *the repo is not the system* — and **this is the same mistake pointed the other way: believing
> a check happened to the thing in front of you because it happened recently.**

Three consequences, and the third is the one that surprises people:

- **A tree with uncommitted changes has no commit, so it cannot be gated.** Every target above
  the dev loop refuses it. The dev-loop target is the one honest exception — **it deploys a
  working tree on purpose**, which is also the reason it is the one target whose consent can
  reasonably sit in configuration.
- **A gate whose answer is not reproducible from the tree ages anyway** — a dependency advisory,
  a contract run against somebody else's live endpoint. Those re-run at every deploy whatever a
  previous evaluation said, and **a project should know which of its gates those are before it
  needs to know.**
- **Clearing a blocker changes the tree, so the evaluation runs again.** Accepting a deferral
  writes the register; the register is in the commit; the commit is what ships. The second run is
  cheap, because one file moved — and it is not skipped, because the entire point of binding to a
  commit is that **nobody gets to decide which of their own changes were unimportant.**

### Consent, and what counts as an answer

**The prompt is the evaluation.** Consent asked with a verdict attached — *"everything is green,
deploy?"* — is consent to a verb. The prompt carries the target and what it is, the commit, the
blast radius and the three leg counts in the refusal's own shape, **so the person is agreeing to
a described thing.**

**Blast radius is three named things, each read from somewhere**, and it is the field most likely
to decay into a sentence:

| It names | Read from |
|---|---|
| **what changes** | the commit at this target now, against the shipping one — the task ids between them and any `Blast:` they carry |
| **which doors do not close again** | the events this target declares |
| **what recovery exists, and what it does not cover** | this target's rollback row |

**A field that cannot be read is named `unknown`, never dropped.** *"Unknown — no previous deploy
to this target is recorded"* is something a person can weigh; an omission is something they read
as nothing to report. **A blast radius with a hole in it is worse than none, because it reads as
having been checked.**

**An acceptable answer names the target and the short sha.** Not `yes`, not `go`, not silence,
and not a message that merely carries on the conversation. **A question in return is not a
miss:** answer it, then ask again carrying the same numbers — the rule every question a skill
asks follows (`references/asking.md` §5).

> **The answer has to contain something only the prompt could supply.** `yes` is producible
> without reading and a short sha is not — that is the entire mechanism, and it costs two seconds
> that cannot be paid by reflex. **A consent step answerable by reflex produces the appearance of
> consent, which is worse than its absence:** it ends the question of whether anybody looked,
> with an answer nobody checked.

**Consent is spent on the pair it named** — this target, this commit, once. This is the commit
rule above rather than a second policy: **an evaluation that is evidence about one tree cannot
carry an agreement about a different one**, and an agreement that outlives the tree it was given
about is a configuration flag with a person's name on it.

### The refusal

**A refusal that names a rule has told the reader nothing they can act on.** *"Gating failed"*
and *"a deferral is open"* are both true, and the person reading either still has to go and find
out what, where, and whether it is theirs. Four things, every time:

| It names | So that |
|---|---|
| **the target and the commit** | the reader knows which deploy, of which tree, was refused |
| **every leg that is not clean** — never only the first | one approach to the door clears everything |
| **what each blocker costs to clear** — the work, a decision record, or somebody else's ten minutes | the decision can be made now rather than researched now |
| **who can clear it** | the reader learns in the first line whether this is theirs |

**Order the blockers by who clears them, not by the order they were checked.** The reader's first
question is whether this is their next ten minutes or a conversation with somebody else, and the
check sequence answers a question nobody asked.

**Name what is failing in the user's terms, not the register's** — the rule the `deferrals` skill
already carries, arriving where it costs the most. The shape, with the project's own nouns in the
angle brackets:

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

**A pass says the same four things with numbers**, because that report is what the consent step
is consenting to. A run that reports only a verdict has produced a yes-or-no nobody can audit
afterwards, and ***"everything is green"* is a sentence anybody can write without running
anything.**

### Every failure mode has one answer

| What happened | The gate's answer |
|---|---|
| a required gate red | refuse; carry the gate's **actual output**, not a summary |
| a required gate unrunnable — command missing, suite collects nothing | refuse, **as red** |
| a required row reading `— n/a: not built` | refuse — an unrunnable gate wearing an `n/a` |
| a required row reading `— n/a: does not apply` | satisfied, silently |
| an advisory gate red | does not block; reported by name |
| a `runs: user` gate with no result | refuse — **awaiting**, addressed to whoever can clear it |
| an open `DEF-#` at an event this deploy causes | refuse; name the entry in the user's terms, with both exits |
| an entry marked `accepted` whose `D-#` does not resolve | treat it as **open** |
| `doctor` non-zero | refuse |
| `doctor` zero, warnings standing | pass — **and print the count** |
| the gated commit is not the shipping commit | **the evaluation did not happen.** Re-run it; never reason about the difference |
| an uncommitted change, on any target above the dev loop | refuse — there is no commit to gate |
| no row for this target, or a row reading `— n/a` | refuse at resolution, **running no gates at all** |
| an answer that does not name the target and the commit | **not consent.** Re-ask once, carrying the same numbers; a second miss ends the deploy |
| a question in return | **not a miss.** Answer it, then ask again carrying the same numbers |
| a standing instruction to stop asking, on a target serving real users or real data | refuse — **configuration cannot grant this consent through any channel**, including a conversation |
| a deploy that failed after acting | **record it before diagnosing**, and never retry — a retry is a second deploy of the same commit into an unknown state |

**Two rows carry one lesson from opposite ends.** An unrunnable gate counted green and a suite
run for a target that cannot be deployed are both **a green that was never about anything** — the
first bought with a missing command, the second with a missing target. Nobody investigates a
green, which is what makes it the most expensive cell on this table.

### The deploy record — and why it goes nowhere new

**A deploy leaves no trace in the repository.** The tree is byte-identical before and after, so
nothing in a project says what is actually at a target — only what is *supposed* to be, in the
table at the top of this section. That is `references/method.md` §2's *the repo is not the
system* arriving at the one moment it is cheap to fix, and it is why **"we thought that was
deployed" survives in teams that write everything else down.**

So the deploy is recorded, and the record is **a section of the project's `15-DEPLOYMENT.md`,
appended.** Three alternatives were considered and each loses for a different reason:

| Rejected | Why it loses |
|---|---|
| **a deploy log file** | a second source of truth about one fact — the failure the no-sidecar rule exists to forbid, arriving by the back door with an operational-sounding justification |
| **the tracker's changelog** | a changelog entry describes a change to the repository, and **a deploy changes nothing in it.** It would also spread the answer to *what is at this target* across the longest file in the set |
| **the version tag** | it records that a commit was tagged — never that it arrived, never who agreed, never what the gates said at the time |

> **The target table and the record are plan and fact, and they belong in one file for exactly
> that reason.** §3 above says where this is supposed to run; the record says where it did. **A
> divergence between them is the most valuable thing either one can show**, and it is only
> visible when the two are read together.

**One row per deploy**, holding the date, the target, the commit, who consented, the three leg
counts at that moment, and the outcome. Three rules decide what gets a row:

| Rule | Why |
|---|---|
| **A row is keyed by a commit** | so the dev-loop target, which ships a working tree, has nothing to key one on and is not recorded — the same fact that lets its consent sit in configuration |
| **A refusal is never recorded** | nothing moved. An account of what did not happen is not a record of what is there, and a file answering both questions answers neither |
| **A failure always is** | the target is in a state nobody planned, which is precisely the fact this record exists to carry |

**Never record a deploy nobody observed.** On a `Runs: user` target the row is written from what
the person reports and names them. No report, no row — and **a missing row says *nobody knows
what is at this target*, which is true, and is the only useful thing to say.**

### What each environment runs — the drift map

**The deploy record says what was sent; it cannot say what is there now.** A hotfix, a migration
run by hand, a setting changed in a console — each changes an environment with no deploy, and a
record only the method writes is blind to all three. So `15` carries one more section, **appended
after the deploy record as its last**, because `15`'s section numbers are cited and an inserted
section would renumber them:

| Environment | Commit | Schema | Config | Observed | Read by |
|---|---|---|---|---|---|

**Path D writes the first rows at adoption** — its inventory reads each environment separately
(`references/bootstrap.md` §6) — and after that **a person adds a row whenever an environment
changed outside the method.** A deploy made through the method needs no row here: the deploy
record is the other source of an environment's commit. A row is what somebody read from the
environment, `Read by` says how and who, and an observation nobody made is never written.

**`doctor` compares on every run, offline.** Per environment it takes the newest row by date from
either table — on one date an observation, being no older, outranks the deploy — and holds its
commit against the default branch:

| `doctor` reports | When |
|---|---|
| **a warning** | the commit is **not on the default branch at all** — not an ancestor of it: a hotfix, or a branch deployed and never merged |
| **a warning** | the environment's **newest observation is older than its latest deploy**, so the schema and config recorded for it describe what ran before |
| **a warning** | the environment's **newest row is a failed deploy** — what it runs is unknown until somebody records an observation |
| **its informational line**, outside the counts | **how far behind the default branch** each environment is — normal between deploys, and not drift |

**A failed deploy supplies no commit**, whatever its Commit cell holds: a row whose outcome begins
*failed* says when the target was left in a state nobody planned, never what it runs. An
observation dated after it is compared as usual, and a failed deploy older than a good one
changes nothing.

**The default branch is read from git on every run and stored nowhere** — what the remote's
`HEAD` names, else a local `main`, else `master`. Where none resolves and there are rows to
compare, `doctor` says so as a warning rather than compare against a guess. Schema and config are
recorded for the map and compared by nothing: `doctor` reads files and git and never a network,
and **an environment read live would need credentials and give an answer no second run could
repeat.** A section with no rows has nothing to check, and says in one line why it is empty. Like
the commit cross-check (§2), the comparison runs only where `--root` is the top level of its own
repository.

> **Drift is a fact about the world, not a defect in the plan**, which is why none of it is an
> error: an error would block every deploy — the one that reconciles the drift included.

---

## 4. The run-path contract

**A project declares exactly one run path, and it exists before the first service does** — from
task 0.1, not from the first time somebody else needs to start it.

Three rules, and the second is the load-bearing one:

1. **One declared path per project.** Not a preferred one among several.
2. **Every new service is wired into it in the same change that creates the service.** A service
   that runs only on its author's machine **is not done, whatever its tests say.**
3. **The deployment doc is kept current in the same change**, exactly as every other doc is.

### The rule is the declared path, not the tool

Containers are the common instance and they are not the requirement. A methodology that hardcodes
one runtime is a methodology that works on projects shaped like the one it was written on.

| Project shape | A path it might declare |
|---|---|
| Services with dependencies | a container compose file |
| A web app with a worker | a process manifest |
| A library | the test command — there is nothing to *run*, and saying so is the declaration |
| A plugin or an editor extension | the install-and-reload loop of its host — or, where the host can load the working tree in place for one session, that session, which installs nothing |
| A scheduled job | the scheduler unit, plus the one command that runs it by hand |

**This table is a list of instances, not a menu to choose from** — the question each row answers
is *what would somebody type to make this project do its thing*, and a project matching no row
answers that question in its own words.

> **"No local-only path" is the half that does the work.** Declaring a path is easy and stays
> true for about three weeks. The rule that keeps it true is that **wiring the new service in is
> part of the change that creates it** — because the moment it is a follow-up task, it is a task
> that competes with features, and it loses every time until somebody new joins and cannot start
> the project.

---

## 5. The publication surface

**A repository that is about to be public needs somebody to have decided what is in it**, and
that decision has no natural owner: the git rung governs what the agent may *do* to the
repository, and the release target governs what gets tagged. **Neither says which files exist at
the other end.**

Three questions, answered once:

| Question | The test |
|---|---|
| **Does this directory ship?** | Does a reader or an installer need it? *Build history is evidence, not clutter, if the project's claim rests on it* |
| **Is it generated?** | Generated output is never tracked. It carries the build machine's paths, and it is reproducible by definition |
| **Is it private?** | Then it is excluded **locally**, not in a tracked ignore file — see below |

### No absolute path, in anything tracked

**Not in source, not in a fixture, not in a generated artifact that slipped in.** A machine path
tells a reader the author's username, directory layout and often their operating system, and
**it is the one leak a code review never catches**, because reviewers read diffs of source and
compiled output is not source.

The practical rule is that **the sweep runs once, at the moment the repository is first made
public, and becomes a check immediately afterwards** — a one-time sweep is a fact about one
afternoon, and the next contributor's machine has a different directory layout.

### A private directory is excluded locally, never in `.gitignore`

`.gitignore` is **itself a published file.** Listing a private directory in it does not hide the
directory — **it announces that the directory exists** and invites exactly the question it was
meant to avoid. Repository-local exclusion keeps it out of history without putting its name in
front of every reader.

> **The cost is real and it is the right cost:** a local exclusion is per-clone, so it is not
> shared with collaborators and a fresh clone does not inherit it. That is correct for something
> only one person has, and wrong for something a team shares — **which makes the choice a test of
> which one it actually is.** A directory several people need ignored belongs in `.gitignore`,
> named, because at that point it is not a secret, it is a convention.

---

## 6. What this file does not cover

| For | Read |
|---|---|
| The interview that sets the rung and the targets | [`references/guardrails.md`](guardrails.md) §1 |
| What a gate is, its scopes, and what *green* means | [`references/validation.md`](validation.md) |
| Deferral classes, expiry events and the expiry gate | [`references/deferrals.md`](deferrals.md) §8 |
| The standing-assumption flip at the first production deploy | [`references/tracker.md`](tracker.md) |
| The skill that performs a deploy, asks for consent and logs it | `skills/deploy/SKILL.md` |
| The filled-in ladder and target table for *this* project | its own `15-DEPLOYMENT` |
