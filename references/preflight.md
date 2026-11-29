# Preflight

> **What this file is.** How a run's open calls are settled before it starts — what a preflight
> reads, the five kinds of call it finds, how each is put to the person and recorded, why the run
> then belongs to another session — and how a preflight is validated from a context that never
> saw it. Load it for `/kf:preflight`, in either mode.
>
> It owns the *procedure*. How a question is asked belongs to `references/asking.md`; what a
> worker returns, and why it never talks to the person, to `references/orchestration.md` §4; the
> next-session prompt a preflight ends with to `references/execute.md` §8. **Restating any of
> them here is how a procedure drifts from the thing it is procedure for.**

---

## 1. What a preflight is for

**A worker never talks to the person.** A call it meets mid-chunk — a choice its task leaves
open, a question the plan never answered — goes back in its result unanswered, and the conductor
asks it (`references/asking.md` §7). By then the chunk has been dispatched, the worker has
stopped, and the run waits on somebody who may have walked away. **Every call met that way costs
a stopped chunk; a run of eight chunks can meet eight.**

**A preflight moves those calls to before the run**: it reads the run's tasks as their workers
will, finds every call a worker would return to ask, puts each to the person, and records each
where those workers read. **It never starts the run and never writes code.**

| A preflight is not | Because |
|---|---|
| a review of whether a decision is right | that is `/kf:challenge`, which weighs one decision against an alternative; a preflight asks only what is still open |
| a gate run | gates belong to the run and to `/kf:verify`; a preflight runs none over the code |
| a change to what a task does | a task's intent changes through `/kf:amend`'s preview and consent (§3) |
| a flow's *Resolve first* | that block reports what would stop a flow; a preflight settles what can be settled and records it |

---

## 2. The run, and what is read

**The run is named as `/kf:chunk` takes it** — `--phase N`, `--flow <file> [<flow>]`, or task
ids — so the preflight and the run it prepares can never mean two different sets of tasks.

| Run | Its tasks |
|---|---|
| `--phase N` | the phase's open tasks |
| `--flow <file> [<flow>]` | the open tasks of the flow named, or of every flow in row order — as `python "<the plugin's folder>/scripts/tracker.py" flow <file>` lists them, its *Resolve first* included |
| `<ids>` | the tasks named |

**Done and cancelled tasks are not in the run**, and are said to be left out. A task blocked by
open work outside the run stays in it — its calls are still the run's, met later.

**Each task is read as its worker will read it: its line, the sections its `Read:` names, and the
files those sections and the line name. Nothing wider.** A call found by reading what the worker
never reads is a call the worker never meets, and asking it spends the person's attention on a
question nobody would have stopped on.

### Stop before starting

| Check | If so |
|---|---|
| **No plan set found, or two** | Stop, as `/kf:chunk` does: none means nothing to settle; two are named, and the person says which is live. |
| **The run holds no open task** | Stop, and say so. There is nothing a worker could stop on. |
| **A flow's generated block is stale** | Stop before asking anything, naming `/kf:plan --goal <goal>`. The run would refuse the block too, and a preflight against a grouping about to move settles the wrong run. |

---

## 3. The five calls

| Call | Found in | Put to the person as | Recorded as |
|---|---|---|---|
| **An open `Q-#` a task names** — in its `Deps:` or its `Read:` | the task's line, and the question's register | a choice, its ⭐ the register's own | answered: a `D-#`, and the question resolved where it stands, citing it. Unanswered: it stays open — **and where the task's `Deps:` names it, the run still stops there**, which the preflight says |
| **A choice a task leaves to whoever implements it** | the line and its `Read:` sections | a choice, its ⭐ the preflight's recommendation with its reason | answered: a `D-#`. Unanswered: a `Q-#` carrying the ⭐ — named in no `Deps:`, so it blocks nothing and the worker takes the ⭐ |
| **A consent the run will need** — a deploy, an amendment's approval, a deferral accepted, any act in `references/asking.md` §5 | a task whose work ends in one | **not asked — named** | the entry names it and the task that meets it |
| **A gate the person runs** — `runs: user`, scoped to a task, opted into by a task's `Gates:`, or scoped to a phase the run closes | the gate table | **not asked — named** | the entry names it, and that its task lands `unverified` until the person runs it |
| **An open task with no `Read:`** | its line | a correction pass — a list proposed from the docs the task and its phase brief name | written into the open line on the reply |

**A choice is one a worker would stop on rather than pick** — where picking would write a design
decision with nobody's name on it. The signs: the line or a section names options without taking
one; a value the task needs — a limit, a name, a format, a default — that no doc sets; two
sections that say different things about one behaviour. **A preference the code will settle
either way, and nobody would notice which, is not a call.**

**Consents and user gates are named, never asked, because neither can be settled before the
run.** A consent is spent on what it names — a commit, a preview's amendment — and before the run
that thing does not exist, so a *yes* given now names nothing (`references/asking.md` §5). A user
gate never stops a run: its task lands `unverified` and `/kf:verify` flips it once the person runs
the gate. **Asking either would record an answer that settles nothing** — the consent is still
asked at the act — so the preflight names both, and the person meets neither unannounced.

**A missing `Read:` is a correction pass, not a question** (`references/asking.md` §6): every
entry comes from a doc the agent read, and the person catches a wrong one faster than they could
write the list. It goes out as text and never shares a turn with a picker. **An open line may gain
a `Read:`; a closed line never does** — a reading list added to finished work claims a reading
that work never had.

> **A call whose answer changes what a task does is not a preflight's.** The line says what the
> task does; a decision inside it — which of two shapes, what limit — is a preflight's to record.
> An answer that would add to the line, remove from it or contradict it is an amendment, and
> recording it as a decision would change a task without the preview and consent an amendment
> owes. **The preflight names it, hands it to `/kf:amend`, and records nothing for it.**

---

## 4. Asking

**Every rule in `references/asking.md` holds**, and four matter most here:

- **Choices through the picker, up to four a round, the ⭐ first** with its reason, each question
  standing on its own — the dialog may be all the person can see. A question whose options depend
  on another's answer waits for it.
- **The correction pass for a missing `Read:` goes out first, as text that ends the turn.** The
  questions open after its reply.
- ***"Defaults, go"*** answers every choice still open with its ⭐, and the record says the person
  took it.
- **Silence, a dismissed dialog or a question in return is not an answer.** A question in return
  is explained and the same item asked again. **A choice still open when the person ends the
  preflight is recorded as a `Q-#` carrying its ⭐** — the work may run on the ⭐; the record never
  says it was chosen.

---

## 5. Recording — where the run will read it

**Every call is recorded before the preflight ends**, in the plan set's own registers: a `D-#` in
the decision register for each answer, a `Q-#` in the open-questions register for each choice left
open, and an existing question resolved where it stands — its text struck through, the answer and
the date appended (`references/notation.md` §5).

**Each record is then cited in the `Read:` of every open task whose call it settles**, because
**a fresh worker reads its task's `Read:` and nothing else** (`references/execute.md` §3). A
decision recorded only in its register is a decision the worker never meets, and it stops on the
same call the preflight settled. The citation links **the register as a whole**, the record named
in the parenthesis:

```markdown
  - **Deps:** 4.1 · **Read:** [05 §Billing](05-PUBLIC-SURFACE.md#billing) (the refund endpoint), [08 §Decisions](08-TRACEABILITY.md#decision-register) (D-<n> — refunds round to the cent)
```

**Never the record's own anchor.** A link to one record is shared context, and two tasks citing it
are cut into one chunk (`references/orchestration.md` §4, *Computing the wave*) — so a citation
meant only to be read would move the run's cuts, and leave a flow's generated block stale. A
register linked as a whole joins nothing.

### The entry

**One changelog entry, appended last**, after every record it names, headed exactly:

```markdown
### <YYYY-MM-DD> — **Preflight** of `<run>`: <what is now settled>
```

`<run>` is the run's argument as `/kf:chunk` takes it — `--phase 4`, `--flow release B`,
`4.2 4.3`. **The heading's words are fixed so the run can find it**: a conductor looking for the
preflight of its run reads the newest entry headed so, and nothing else. Its bullets name each
record with the tasks it settles; each `Q-#` left open, and whether a task's `Deps:` names it; each
consent and user gate, with its task; each call handed to `/kf:amend`; and any task left out of
the run. **A preflight that found nothing open still writes the entry** — *nothing open* — so
the record shows the run was read, rather than that nobody looked.

It ends in a `Checks:` line: `tracker.py lint` and `doctor.py`, from the plugin's `scripts/`,
over the plan set the preflight just wrote — a `Read:` written into a line that no longer parses
is a broken line the run meets first. Where Python is absent, the line says neither ran.

---

## 6. The run starts in another session

**A preflight never starts its run, and says why when it ends**: a fresh session reads only what
was written, so whatever the interview settled and did not record is lost there. **That is the
test a preflight exists to pass.** The session that ran the interview holds every answer in its
context, so a run started there would succeed whether the record was complete or not — and prove
nothing about the record the next run, or the next person, will read.

**It ends with what it recorded and the next-session prompt** (`references/execute.md` §8), which
names the validation first and the run after it:

```
/kf:preflight --validate --phase 4
/kf:chunk --phase 4
```

---

## 7. Validation — `/kf:preflight --validate <run>`

**Validation checks that a preflight's record leaves nothing a worker would stop on, from a
context that took no part in it.** It takes the same run, reads the newest preflight entry of
that run and the records it names, and reads each task as §2 does — its line, its `Read:`
sections, now citing the records, and the files they name. **Per task, it finds four things:**

| Finding | Means |
|---|---|
| **A call left unrecorded** | something a worker would still stop on — missed, or settled aloud and never written |
| **A decision that opens a new choice** | the answer is recorded, and carrying it out needs a call nobody made |
| **Two decisions that disagree** | each recorded, and a worker cannot follow both |
| **A decision naming something that does not exist** | a task, a section, a file or a record the plan set does not hold |

**It never asks whether a decision is right.** A recorded answer is the person's; weighing it
against an alternative is `/kf:challenge`. The validation reads the way a worker would and asks
only what that reading raises.

**No preflight entry for the run is a stop**, naming `/kf:preflight <run>`: there is no record to
check.

### It refuses in the session that ran the preflight

**A context holding the interview's answers cannot see what the record lacks** — it fills each gap
from memory without noticing it did. So invoked in the session that ran this run's preflight, or
one that was shown its interview, the validation refuses, and ends with the next-session prompt
naming `/kf:preflight --validate <run>`. **On the person's word — never offered as the default —
it starts a sub-agent instead, briefed with only the run and the command**: a brief carrying the
interview's answers, or a summary of them, carries the context the check exists to be without.

**A sub-agent asks nobody** (`references/asking.md` §7). It returns its findings unasked, and the
session asks them.

### Its findings are asked and recorded as a preflight's are

Each finding is a call: asked as §4 asks, recorded and cited as §5 records. The entry is headed
exactly:

```markdown
### <YYYY-MM-DD> — **Validation** of `<run>`: clean
### <YYYY-MM-DD> — **Validation** of `<run>`: <n> recorded
```

**A clean pass is recorded as clean** — the one heading the run can read as *checked, and nothing
found*. **A validation that recorded anything recommends one more**, because recording made it a
writer, and nothing has checked what it wrote; its prompt names `--validate` again, for yet
another fresh session. A clean one's prompt names the run.

---

## 8. What a preflight never does

| Never | Because |
|---|---|
| Start the run | the run's session must read only what is written (§6) |
| Write code | it settles calls; the code is the run's |
| Change what a task does | that is an amendment, with its preview and consent (§3) |
| Edit a closed task's line | a closed line is never edited; a `Read:` is written into open lines only |
| Ask a consent ahead of its act | the thing it would name does not exist yet (§3) |
| Record a ⭐ as chosen when nobody chose it | an unanswered choice is a `Q-#` carrying its ⭐ (§4) |
| Validate in the session that ran it | that context cannot see what the record lacks (§7) |
| Weigh whether a decision is right | that is `/kf:challenge` |

---

## 9. What this file does not cover

| For | Read |
|---|---|
| The four instruments, the picker's limits, and what counts as an answer | `references/asking.md` §1–§6 |
| What a worker returns, and the loop a run follows | `references/orchestration.md` §4 |
| A flow's *Resolve first*, and running a flow | `references/orchestration.md` §7 |
| The next-session prompt, its two forms and what it may carry | `references/execute.md` §8 |
| The `Q-#` register, its statuses and what ⭐ means in it | `references/notation.md` §5 |
| Changing what a task does | `references/amend.md` |
