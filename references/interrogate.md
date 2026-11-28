# Interrogate

> **What this file is.** The two ways a plan set is *read back* — `explain`, which answers *how
> does this work*, and `challenge`, which puts a decision under pressure and **always leaves a
> written verdict.** Load it when explaining part of a system from the docs, when validating a
> choice, or when comparing somebody's alternative against the one the plan took.
>
> Target resolution is the same machinery `Read:` lists use and belongs to
> `references/doc-set.md`; the registers a verdict writes into belong to `references/notation.md`;
> the blend an overturned decision triggers belongs to `references/amend.md`.

---

## 1. Why reading the plan back is a mechanism and not a habit

A plan set stores rationale. **Nothing in the rest of this methodology ever reads it.** Tasks
cite `Read:` sections to *implement* from; `doctor` checks the set against itself; neither one
asks *is this still the right call?* or *why is it like this?*

Those two questions get asked constantly anyway — in chat, from memory, against the code. **An
argument that happened in conversation and left no record is the exact failure this whole
methodology exists to prevent**, and it is the failure most likely to happen to the people who
understand the system best, because they are the ones who get asked.

---

## 2. `explain` — how does this work?

Targets: a module, an entity, an endpoint, a hot path, a phase, a task, a `D-#`, or the whole
system.

### The procedure, and the order is the point

1. **Resolve** the target to its doc sections.
2. **Read the docs first. Read code only to verify, never to substitute.**
3. **Answer at the requested altitude** (below).
4. **Cite every claim to a doc anchor.** An uncited claim is the agent's opinion, and it is
   labelled as one rather than blended in with the cited ones.
5. **End with the confidence line** — what was verified against code, what was taken on the
   docs' word, and **anywhere the two disagree.**

> **Step 2 is the one that decides whether the answer is worth having.** An explanation assembled
> by grepping the codebase describes **what someone built**. An explanation from the plan set
> describes **what was meant.** Both are useful and they are not the same document — and
> **the gap between them is the finding**, not an inconvenience to smooth over.

> **Step 5 is why this is a skill rather than "ask Claude".** It turns every act of reading into
> a drift check. `doctor` catches drift when somebody remembers to run it; **`explain` catches it
> at the moment somebody actually cares about that part of the system**, which is the moment it
> is cheapest to act on and the only moment anyone will. A disagreement it finds is not a
> footnote: it opens a `doc-drift` `DEF-#`, or a `Fix (corrects N.M)` task.

### The three altitudes are three questions, not three lengths

| Altitude | Answers | Shape |
|---|---|---|
| `--brief` | **what is this?** | one paragraph — the thing's job and its one load-bearing constraint |
| *(default)* | **how does it work?** | the mechanism, in the order data actually flows |
| `--trace` | **what happens to one request?** | numbered steps through the real path, with the budget marked |

**Treating these as short, medium and long produces three truncations of one answer instead of
three answers.** A `--brief` that is the default explanation with the middle cut out tells you
what the parts are called and not what the thing is for; a `--trace` that is the default
explanation with more words in it never names a single concrete step. **Each altitude is written
from its own question or it is not that altitude.**

`--onboard <area>` emits a reading order for somebody new: which files, in what sequence, and
**what question each one answers.** It is the plan set's own *how to read this* table, scoped to
one area — which is why it is a flag rather than a document somebody maintains.

### Role lenses are opt-in, and a lens never changes what is true

**The default is unchanged: no role means the whole-system answer.** A lens reorganises the
answer around **that role's boundary rather than the system's structure** — what it leads with,
what it omits, which vocabulary it speaks, which open questions it surfaces.

> **The invariant, and it is not negotiable: a lens changes what is included, ordered and
> emphasised. It never changes what is true.** If two roles would receive contradictory answers
> about the same behaviour, **that is a defect in the docs, not a difference in perspective**,
> and it is reported as one. Role explanations are a projection of a single truth, never separate
> truths per team — the moment they are separate, you have the two-documents problem the whole
> *one spec, no fork* rule exists to prevent.

**The lens is spelled `--for <role>`, with `--to` as its alias — who is *reading*.** What follows
is the mechanism it runs on: what a role is, what makes one valid, what a preset may ship, how an
undefined role is defined, and the three operations a lens is permitted to perform.

#### The six fields, and the failure each blank one causes

**What each field holds is `references/doc-set.md` §2**, which also carries `Never needs`'s
argument. What follows is the other half — what goes wrong when one is left blank — because **a
field with no stated purpose is a field people leave blank.**

| Field | The failure a blank one causes |
|---|---|
| **Owns** | The answer has no centre, so it falls back to the system's own structure — **the default answer, reached by a longer route and wearing a role's name.** |
| **Consumes** | The boundary is invisible, and the answer cannot tell *what this reader calls* from *what they build*. **A consumer is handed an implementation** and has to find their own edge inside it. |
| **Reads, in order** | The role has a set of files and no path through them. **A reading list with no order is a pile**, and the file read first decides what every file after it means. |
| **Never needs** | Nothing is ever dropped, so the answer grows back to the whole system one section at a time — **and it does it while still looking like a lens.** |
| **Vocabulary** | Every substitution the lens makes is undeclared, so a reader cannot tell a translation from a different claim. **An undeclared rename is indistinguishable from a disagreement.** |
| **Cares about** | Emphasis has no basis, so the answer leads with whatever the doc happened to put first — **the author's order, never the reader's.** |

#### What makes a role definition valid

Eight rules. **Severity here is a claim about decidability, not about importance:** an error is
what a checker can be certain of without reading for meaning; a warning is what it can only
suspect.

| Rule | Severity |
|---|---|
| All six field labels are present. | error |
| **No label stands with nothing after it.** A field with nothing to say still says why. | error |
| `Reads, in order` and `Never needs` name no file in common. | error |
| Every file a role names exists in `00`'s file table. | error |
| A `Vocabulary` line that cites a locked term cites one the lock actually holds. | error |
| A `Vocabulary` line declaring a substitution and citing no locked term. | warning |
| Two roles whose `Owns` name the same module. | warning |
| More roles than the bound at which `00`'s table graduates into `14`. | warning |

> **An empty `Never needs` is the case this list exists to settle, and the answer is that the
> blank is the error rather than the emptiness.** A role that genuinely needs all of it writes
> `Nothing — <why>` and is valid; a label with nothing after it is not, because **a blank and a
> considered *nothing* look identical on the page and cost very differently.**

> **Why the last three are only warnings.** A substitution citing no locked term may be a word
> the lock never locked, which is legitimate; two roles owning one module may be real
> co-ownership, and `03`'s ownership matrix is what decides that, not this table; and the
> graduation bound is *about* four, which is a judgement with a number beside it rather than a
> number. **A check that fails the build on something it cannot decide is a check somebody
> switches off — and it takes the decidable half with it.**

Section boundaries are not a role rule: a `Reads, in order` entry pointing at an anchor that does
not exist is caught by ordinary anchor resolution, and duplicating that check here would give the
set two answers to one question.

**`doctor` checks all eight**, on every role in `00` and, once the table has graduated, in `14` —
where the count no longer applies. A `Never needs` naming part of a file that `Reads, in order`
names — *`06`'s scheduled jobs* beside `06` — is the rest of that file being read, not a file in
common: only a whole file, or one section, named in both is the error.

#### The nine presets — three fields written, three asked

**A preset may ship what is a fact about the role, and may not ship what is a fact about the
project.** That single test decides the whole question:

| Arrives written | Arrives as a named question |
|---|---|
| `Reads, in order`, **as numbers and mandated sections** | `Owns` — which modules in `03` |
| `Never needs` | `Consumes` — and where that contract is written |
| `Cares about` | `Vocabulary` — no preset can know this project's lock |

**A number always; a named section only where the set mandates one.**
`references/doc-set.md` §4 already settles this tension for titles — the number is fixed, the
title is not — and a preset inherits the same discipline one level down. `05` is safe to name in
every project, and so is *`05`'s conventions table*, because the set requires every `05` to carry
one. **`05 §4` is not:** it is a guess at how this project numbered its own subsections, and it
is wrong in the first project that numbered them differently. Naming the technology a role
happens to work in fails the same way, everywhere that technology is not used.

| Role | Reads, in order | Never needs | Cares about |
|---|---|---|---|
| `frontend` | `01`'s lock → `05` → `06` → `09` | `04` beyond response shape · `06`'s scheduled jobs · `02`'s hot path | payload shape · the error envelope and its codes · the timestamp unit · pagination · what is realtime versus polled |
| `backend` | `01`'s lock → `02` → `03` → `04` → `05` | `05`'s client-side states · `15` beyond the run path | module ownership · the write path · delete and transaction boundaries · idempotency · `06`'s invariant list |
| `mobile` | `01`'s lock → `05` → `04`'s field tables → `07`'s authentication section | `02`'s internals · `03` · `06`'s scheduled jobs | everything `frontend` cares about, **plus the three it does not**: offline behaviour · version skew · what a client too old to update may still call |
| `qa` | `01`'s lock → `05` → `06`'s invariant list → `10`'s gate table → `13` | `02`'s tier diagram · `03`'s service lists · `04`'s rationale | every assertable invariant · which gate covers what · the error codes · **what each deferral makes untestable** |
| `devops` | `15` → `02`'s deployment shape → `06`'s transports → `07`'s machine auth | `03` · `04`'s field tables · `05`'s per-surface rows | the run path · environments and promotion · rollback · secrets · what a deploy may not do without consent |
| `security` | `07` → `04`'s field tables → `05` → `11` where there is one → `13` | `02`'s latency budgets · `10`'s build order | trust boundaries · human versus machine authentication · what is audited · every security-class deferral and its expiry |
| `data` | `04` → `06`'s data lifecycle → `03`'s ownership matrix → `07`'s permission matrix | `05`'s client-facing states · `15` | what is stored and why that shape · lineage · retention and deletion · **who may write each field** |
| `product` | `01`'s milestones → `10`'s build order → `09` → `13` | `02` · `03` · `04`'s field tables · `05`'s conventions | what ships when · what is undecided and what its default is · what was knowingly skipped and what it costs |
| `new-joiner` | `00` → `01` → `02` → `10`'s startable set | `12`'s amendment history and `08`'s traceability — **both are archaeology, and both are what a new joiner reaches for by mistake** | why the system is shaped this way · the vocabulary · which file answers which question · where to start |

> **A preset whose six fields are placeholders is a name rather than a preset**, and one that
> hardcodes a section is wrong in the first project that numbered things differently. The three
> written fields are exactly the ones that stay true wherever the role works — which is why they
> can be written by somebody who has never seen the project.

**Which subset is proposed** follows the project type the interview has already detected
(`references/bootstrap.md` §2):

| Project type | Proposed from the nine |
|---|---|
| Backend service | `backend` · `frontend` or `mobile` where a client exists · `qa` · `devops` |
| Frontend app | `frontend` · `qa` · `product` · `backend` only where the same team owns the service |
| Data pipeline | `data` · `devops` · `security` where the data is personal |
| CLI tool | **none of the nine** — one `maintainer`, plus `integration-partner` the day somebody scripts against the exit codes |
| Library / SDK | **none of the nine** — `maintainer` and `consumer`, and `consumer` is the role the public surface exists for |

> **Two of the five columns get no preset at all, and that is the answer rather than a gap.** A
> custom role is defined by the same six fields and behaves identically, so **bending `frontend`
> onto a library's consumer would ship a role whose `Never needs` is wrong** — and a wrong
> `Never needs` drops the section the reader came for. `ml-eng`, `firmware`,
> `integration-partner` and `support` are first-class for exactly that reason.

**Propose at most four, and let the user cut.** Four is also the bound at which `00`'s table
graduates into `14`, so an interview proposing six has grown the project's doc set before it has
written a line of code.

#### Lazy definition at first use — the role is defined by the answer that needed it

`--for <role>` against a role the plan does not define **runs the interview, writes the role, and
answers — in one turn.** No new skill, no new register, no form.

1. **Resolve the role before resolving the target** — against the project's own table, then
   against the nine. An unknown name is not an error; it is step 2. **One case is refused rather
   than interviewed: a name that is an `actor` in `07` and not a reader-role.** Ask which is
   meant. Defining a reader-role named after an actor rebuilds, inside the project's own files,
   the collision the vocabulary lock exists to have settled.
2. **Propose two fields; never prompt for six.** `Owns` and `Never needs`, drafted from what the
   plan already says — `03`'s ownership matrix, `00`'s file table, `05`'s module groups — as one
   short block the user can answer with a correction or with nothing.
3. **The proposal is the default and it stands unless corrected.** Nothing blocks waiting for the
   answer, which is the same rule every open question in this methodology carries. It is a
   correction pass, not a question — shown as text, never put through the picker, and left
   standing by silence where silence never takes a question's default (`references/asking.md` §6).
4. **Write the role before answering.** Appended to `00`'s role table — or to `14` where that
   exists — with the four unasked fields **present and reading *not yet established; filled at
   first use***, and with the date. **Write it even if the answer is never read:** what makes
   this cheap is that it happens once.
5. **Answer in the same turn, from the two fields it has.** `Owns` orders, `Never needs` prunes,
   and **the four stubs contribute nothing rather than being guessed at.**
6. **Say what was written, in one line, after the confidence line.** A lens that edited the plan
   without mentioning it is a silent write.

> **Answering in the same turn is the whole design, not a courtesy.** A lens that makes somebody
> fill in a form before it will answer their question is used once — and the role table it was
> protecting stays empty for the life of the project. **The six-field interview is two questions
> and four stubs.**

**A stub is filled the first time a use of it would have changed the answer** — `Consumes` when a
question crosses the role's boundary, `Vocabulary` the first time the role's word collides with a
locked noun — proposed one field at a time, the same way. **Never on a schedule and never all
four at once**, which is only the interview it just avoided, arriving late.

#### Applying the lens — three operations, and only three

| Operation | Is | Driven by |
|---|---|---|
| **Select** | dropping sections outright | `Never needs` |
| **Order** | resequencing what survives around the role's boundary | `Owns` and `Consumes` |
| **Emphasise** | which constraint, open question and deferral leads | `Cares about` |

**Anything that is not one of these three is a rewrite, and a rewrite can change a fact.** That
is how the invariant above is held mechanically rather than by care: **the lens never composes a
sentence the unlensed answer would not have contained.**

**Contract-surface-first, for any role that consumes rather than owns.** The answer opens at the
boundary — the surface, the envelope, the shape — and reaches internals only where the question
needs them. One that opens with internals makes a consumer read until they find their own edge,
**and the part they skimmed on the way there is where their answer was.**

**Pruning drops; it does not summarise.** A one-line summary of a `Never needs` section is that
section still being in the answer, now also incomplete — **it is how a lens drifts back into the
whole-system answer with extra steps.**

> **The exception that keeps the invariant: a pruned section the answer genuinely needs is not
> pruned — it is the finding.** When answering honestly requires a section this role never needs,
> exactly one of three things is true and the answer says which: the question is outside the
> role's boundary, the role's `Never needs` is wrong, or the plan has put something in the wrong
> file. **It is never settled by quietly including the section, and never by answering without
> it.**

**An open question or a deferral is selected by blast radius, never by location.** One surfaces
for a role when what it exposes touches that role's `Owns` or `Consumes` — **even when the entry
itself lives in a section the role never needs.** Selection drops sections and never register
entries: **a register entry is a fact about the system, and the lens does not get to drop facts.**

**Vocabulary substitution is display-only and declared.** The lens may use the role's word only
where `Vocabulary` declares the mapping, and it names the locked term the first time. An
undeclared substitution is a rename nobody agreed to, performed by a tool, inside an answer that
reads as though a person wrote it.

**How a lensed answer is checked: every claim in it cites the anchor the unlensed answer would
have cited.** A claim with no unlensed counterpart is not a perspective — **it is a fabrication**
— and that sentence is the assertable form of the invariant this section opened with.

#### One reader is one role, not nine

A project with a single reader defines **exactly one role, and none of the nine is proposed for
it.** The failure a lens exists to prevent — one reader handed the other reader's document — is
unreachable when there is one reader, and **applying a mechanism whose failure is unreachable is
ceremony. Ceremony is what gets a methodology switched off.**

What survives at one reader is the **definition**, not the lens. A solo `Never needs` is not a
boundary between readers but a boundary around the system: **what is within reach and
deliberately untouched** — the parts of a platform this project does not use, the capability it
decided against. That is worth the two minutes on day one of a one-person project, and it is the
field most likely to save the second person a week.

`--for` against the only defined role returns the default answer **and says that it did**, rather
than performing a projection with nothing to project away.

> **The test for a second role: name one section the first reader needs and the second must
> skip.** If you cannot, the second is a job title rather than a reader-role — and a job title in
> this table produces two explanations differing only in their heading, which is worse than one
> explanation, because now somebody has to keep both true.

---

## 3. `challenge` — is this right, and what about my way?

Two entry forms, **one mechanism**: *is this still the right call?* and *here is my alternative,
compare it.*

> **Validation is comparison against an unnamed alternative; comparison is validation against a
> named one.** Treating them as one act is what keeps the output format — and every record one
> leaves — identical either way, so two challenges a year apart can be read against each other.

### The procedure

1. **Restate the plan's position from the docs, in its own terms** — the decision, its rationale,
   what it retired, what it interacts with. **Never from memory, and never from the code.**
2. **State the alternative** — the user's, or when none is given, **the strongest one the plan
   did not take.**
3. **Compare on the six fixed axes.**
4. **Check staleness** (below).
5. **Say one of exactly three verdicts. It never exits without saying one — and it writes
   nothing by default.** Only the person's word changes the plan (below).

**Step 1 is the step people skip, and skipping it is how a challenge becomes a conversation about
what somebody remembers the decision being.** A decision restated from memory is already a
different decision, and it is usually a weaker one — which makes the alternative look better than
it is.

### The six axes

Fixed, so that **two comparisons a month apart are comparable and the answer is not a mood.**

| Axis | The question |
|---|---|
| **Correctness** | What fails — and **is the failure silent?** |
| **Blast radius** | Which tasks, docs and decisions change |
| **Reversibility** | Can we switch later, and at what cost |
| **Invariants** | Does it break anything the plan declared as one |
| **Cost** | Now, versus later |
| **Impossibility** | What does each make **impossible by construction** rather than by discipline |

**Correctness asks *is it silent* and not merely *what fails*** — because a design whose failure
mode announces itself and a design whose failure mode produces a plausible wrong answer are not
comparable on *"both can fail"*. That is the same distinction the deferral taxonomy's
`silent-wrong` class exists for, arriving at the moment a design is chosen rather than after.

**Impossibility is the axis nobody brings to a design argument unprompted, and it is the one that
most often settles it.** Two designs that look equally good on paper usually differ in what they
make *unavailable* — and a guarantee that survives pressure, fatigue and a long context window is
worth more than one that holds while everybody is paying attention.

### Staleness — the whole of the "is it still right?" case, and it is mechanical

Three questions, all answerable from the registers:

- Has the original rationale been **retired by a later `D-#`**, in full or in part?
- Did a `Q-#` the decision assumed **resolve the other way**?
- Has a **standing assumption flipped** since it was written?

> **A decision does not become wrong by aging; it becomes wrong because something it rested on
> moved.** That is checkable rather than arguable, which is what makes it the first thing to run
> and the cheapest challenge there is. Because it is mechanical it needs no challenger: run across
> the whole register at once, it finds the decisions nobody thought to dispute.

**`challenge --sweep` is that run.** For each decision it follows the ids its own text cites — a
`D-#` that now carries a retirement mark, a `Q-#` resolved against what the decision assumed —
and reads the tracker's standing assumptions for a flag that flipped after the decision was
registered. Each stale decision is listed with what moved under it: the retired decision and the
clause that died, the question and its answer, the flag and its new value.

**A sweep reports and writes nothing.** A finding becomes a challenge when the user picks it,
with a verdict of its own. The rule that a challenge never exits without a verdict binds each of
those challenges, not the sweep: a sweep has no single target to judge, and a verdict on *the
register* would be a verdict on nothing.

`doctor`'s `stale-rationale` check finds the candidates for the first question mechanically: a
decision whose text cites a `D-#` carrying a retirement mark, in full or in part. The mark is
made in the retired decision's own row or section — a struck clause and the bold label that
claims it, `**Retired <date> (A-<n>):**` or `**Clause retired by A-<n>:**` — so a sentence
elsewhere saying some decision *retired* a thing is a mention, and marks nothing. **It warns and
never errors, because a citation can be the reason a decision rests on or a historical mention of
the half that died, and only a reader can tell which.** The other two questions have no check in
`doctor`: whether a question resolved *against* what a decision assumed is checkable by a reader
and by no pattern.

### The three verdicts

| Verdict | What is asked | What is written |
|---|---|---|
| **Upheld** | **nothing** — the person forces the alternative by saying so | nothing; **on request**, a `Rejected alternatives` entry |
| **Overturned** | **one choice: ⭐ adopt the alternative · keep the decision** | adopted, its record (below); kept, nothing — on request, the entry |
| **Undecided** | **the call itself, as a choice**, ⭐ the recommendation | adopted, its record; kept, the entry; unanswered, a `Q-#` carrying the ⭐ |

**The verdict is said; only the person's word is written.** A challenge is an argument over an
option the plan already chose, so its verdict — the skill's judgment — does not belong in the
plan. Where it favours the alternative the person is asked once, the verdict's side starred
(`references/asking.md` §3); where it upholds the decision nothing is asked, because nothing
would change.

**An alternative adopted — or forced, on an upheld verdict — is a decision, and is recorded as
one:**

1. **First the questions it leaves open**, as choices, ⭐ first and four a round. An unanswered
   one is a `Q-#` carrying its ⭐ — never a default written as chosen.
2. **Then its record:** a new `D-#`, and the old decision marked retired, in full or in part,
   where it stands.
3. **Who writes it is the blast-radius axis's answer.** Where no task line moves, `challenge`
   writes the record itself: a change to the register alone has nothing to preview. **Where one
   moves, it is an amendment** — `challenge` hands the comparison, the answers and the proposed
   decision, unnumbered, to `amend`, whose preview and typed consent come first
   (`references/amend.md` §2).

**The `Rejected alternatives` entry is written only where the decision stands on the person's
word** — a challenge they ask to have recorded after an upheld verdict or one kept against it, and
an undecided call they answer by keeping the decision. It takes the four fields of the format
below: the alternative in its own best terms, who raised it and the date; **which axis it loses
on, and why** — or **the person's call**, where no axis settled it or the axes favoured it; which
it wins on, or `nothing`; and **what would reopen it**, or `nothing foreseeable`.

**`Undecided` is a real verdict and not a failure to reach one.** It is said, its call goes to the
person with a default, and unanswered it is a `Q-#` — so work continues and it is findable six
months later. The failure mode this rule exists against is not indecision — it is **exiting with
nothing said**, which looks identical to never having asked.

**No new register.** A rejected alternative is not a thing of its own; **it is part of the
decision it lost to**, and it lives inside that decision's record. The format — four fields,
ending in *would be reopened by* — is the `Rejected alternatives` subsection of
`templates/docs/08-TRACEABILITY.md`.

### `challenge` is not the plan's advocate

**It must be able to conclude that the user is right and the plan is wrong.** A tool that always
defends the existing decision is worse than no tool, because **it launders agreement into
evidence** — and after two or three upheld verdicts nobody can tell whether the decisions are
good or the checker is broken.

**`Overturned` is the common verdict on a young project, and that is healthy.** A challenge
mechanism that has never overturned anything has not been used; it has been consulted.

---

## 4. What this file does not cover

| For | Read |
|---|---|
| Anchors, register ids and what each register holds | [`references/notation.md`](notation.md) |
| The per-file anatomy a target resolves into, and what the six role fields hold | [`references/doc-set.md`](doc-set.md) |
| The interview that first asks who reads this plan, and writes the role table | [`references/bootstrap.md`](bootstrap.md) |
| What an adopted alternative that moves a task line does to a live tracker | [`references/amend.md`](amend.md) |
| Deferral classes, and what a `doc-drift` entry owes | [`references/deferrals.md`](deferrals.md) |
