# Portable engineering patterns

> **What this file is.** Sixteen constraints on **the system being built** — not on the plan that
> describes it — each stated with the failure it prevents and the numbered file that records it.
> Load it when writing `02`–`07`, when reviewing a design before it is implemented, or when a
> `challenge` needs something sharper than taste to argue from.
>
> **Every other reference in this set is about the method.** This one is the exception, which is
> why it is the easiest to get wrong in two directions: a list of opinions nobody can check, or
> one stack's habits wearing the word *pattern*. §1 is written against both.
>
> It does not carry the deferral classes (`references/deferrals.md`), the gate table
> (`references/validation.md`), or the anatomy of the files it points into
> (`references/doc-set.md`). **Pointing is the whole design here; restating is how two files
> drift.**

---

## 1. What a pattern is here

**A pattern is a constraint with a named failure.** Both halves are load-bearing. A constraint
with no failure attached is a preference, and **preferences get traded away under deadline by
somebody who was never told what they were buying**. A failure with no constraint attached is a
war story.

So every entry below is written to one shape:

| Part | Holds |
|---|---|
| **The rule** | What must be true of the system, stated so it still binds a project with no store, no request path and no service tier |
| **Prevents** | The specific failure — **and whether it is silent**, because a loud failure is found by anyone and a silent one is found by a customer |
| **Recorded in** | The numbered file where a project writes it down. A pattern believed and written nowhere is a pattern the next person deletes, correctly |

### Named, never numbered

For the same reason gates are (`references/validation.md` §1): **a pattern has no identity to
protect and no history to preserve.** Nothing links to one from six months of commit messages,
and a seventeenth pattern is an addition rather than an allocation. Cite one by name.
**This is not a sixth register**, and the ceiling argument in `references/notation.md` is not
under pressure here.

### Not all sixteen apply to your project

**The test is whether the failure a pattern names can actually happen here.** A project with one
writer cannot suffer two; a project that stores nothing cannot lose the difference between intent
and fact. **Applying a pattern whose failure is unreachable is ceremony, and ceremony is what
gets a methodology switched off.**

What is never legitimate is silence about it. A pattern considered and dismissed is recorded as
dismissed — one line in the file that would have carried it — because *considered and dismissed*
and *never thought of* look identical on the page and cost very differently.

### Broken deliberately is a decision; broken unknowingly is a defect

They need opposite follow-up and they look identical in the code. `references/deferrals.md` §1
draws the same line for the register — *if nobody decided it, it is a defect* — and it resolves
the same way here:

| The break was | Lands as | Because |
|---|---|---|
| **Deliberate, and finished** | a `D-#` naming the pattern and what was bought instead | somebody chose, and the choice should be arguable later rather than rediscovered |
| **Deliberate, with the cost still outstanding** | a `DEF-#`, with the class its violation implies | this is shipping knowingly without something, which is that register's entire subject |
| **Unknowing** | a `Fix` task | nobody decided it, so there is nothing to argue with — only something to correct |

### Five arrived in one stack's spelling, and none were dropped

These were distilled from a relational, service-shaped production system, and five arrived
carrying its vocabulary. **Each was lifted to the constraint it expresses rather than quarantined
behind a banner.** The methodology names gates and never stack-specific commands, and its one
exemption — the preset library, `references/validation.md` §7 — is for commands a project must
literally run; nothing here is a command, so nothing here earns it.

| Arrived as | The constraint underneath | Where it is now |
|---|---|---|
| *a delete across a module boundary is a `409`* | refuse, and say who owns the thing | §2 *across a boundary, refuse rather than cascade* — the status code is one protocol's spelling of a refusal |
| *return `202` on the slow path* | **accepted is not finished**, and the caller is told which it got | §4 *every budget is named, with the place it is enforced* |
| *the service layer owns all writes — none in controllers, serializers, model hooks or signals* | one write path, and nothing invoked on your behalf may change state | §2 *one write path* — the list of implicit callers is per-stack; the rule is not |
| *enforced by a database constraint as the last defence* | the check also lives somewhere it cannot be raced | §4 *one idempotency key per inbound channel* |
| *partial unique constraints per NULL-combination* | a uniqueness rule with an absent case is more than one rule | §3 — **lifted, not quarantined**: the general claim is the half worth having, and the dialect detail is a thing to check rather than a thing to copy |

---

## 2. Ownership — who may write what

**A boundary that cannot refuse is not a boundary.** These five are about the direction of
writes, and four of the five fail the same way: a second writer appears, both writes succeed, the
later one survives, and **nothing in that sequence raises.**

### One owner per piece of state

**The unit that owns a capability owns the state behind it, and no second unit writes that
state.** Readers are unlimited; writers are one. *Owns* means the invariants on that state are
enforced in exactly one place — so there is one body of code to read to know what is true of it,
rather than an intersection of several.

**Prevents:** two writers to one record, each enforcing a different half of the rules.
**Silent** — both writes succeed, and the symptom is a value that is wrong with nobody to
attribute it to.

**Recorded in:** `03`'s ownership matrix, which exists for precisely this check
(`references/doc-set.md` §2).

### Dependencies flow one way; the way back is read-only

**Declare the layer order once, as an order.** A consumer may read upstream state and may never
write it. Nothing further up the order may depend on anything further down, and a cycle is a
design finding rather than an inconvenience to route around.

**Prevents:** the invariants enforced at the owning layer being bypassed by a write that entered
from below. **Silent** — the state is invalid, and the code that was supposed to reject it was
never on the path.

**Recorded in:** `02`, as a stack diagram **and** a prose sentence naming who may import whom.
Two renderings, because the diagram is what people look at and the sentence is what they quote.

### One write path, and nothing implicit may take it

**Every state change goes through one named layer, and nothing invoked on your behalf is allowed
to change state** — not a lifecycle hook, not a validator, not an event subscriber, not a
deserializer, not whatever the framework runs between the call site and the store. The point is
not where the layer sits; it is that **the write path can be read end to end by finding the calls
to it.**

**Prevents:** a write that happens during an operation nobody thought was a write. **Silent, and
worse than silent** — somebody auditing the write path by reading the explicit calls finds
nothing wrong, and draws a correct conclusion from the wrong evidence.

**Recorded in:** `03`'s per-module **Services** list, which names the actual functions rather than
describing them, plus `02`'s one-line golden rule.

### The name says whether it writes

**A caller must be able to tell a read from a write without opening the body.** Pick a prefix
convention and hold it: retrieval and resolution on one side; creation, application and recording
on the other. A name that reads as a question and answers by changing something is the defect
this prevents.

**Prevents:** a read-looking call placed in a loop, a log line, a render or a health check, where
it mutates state every time it is evaluated. **Silent**, and it survives review — because it is
reviewed as a read.

**Recorded in:** `03` for internal names, `05` for anything the outside can call.

### Across a boundary, refuse rather than cascade

**When something is asked to remove state that another owner depends on, the answer is a refusal
naming the owner and the dependents** — never a quiet cascade that takes the dependent state with
it. Within a single owner's own aggregate a cascade is fine and usually right; it is the boundary
crossing that makes it dangerous, because the caller cannot see what it is about to destroy.

**Prevents:** an irreversible deletion that **reports success**. The caller asked to remove one
thing, removed nine, and received the same acknowledgement either way.

**Recorded in:** `04`'s conventions block, which states the delete policy *across* a boundary
separately from the one *within* an aggregate — and `05`, so the refusal is a documented outcome
rather than a surprise.

---

## 3. Shape — what a record may hold, and what it can still reconstruct

**A system that overwrites the present cannot reconstruct the past.** Every pattern in this
section is a version of that sentence, and the group shares one property the other two do not:
**these are the ones you cannot fix later.** Deferring any of them knowingly produces a
`data-shape` entry — `references/deferrals.md` §2 calls it the irreversible class, and §3 gives
it the reversibility value it almost always carries: *irreversible-after: first real data*.

They are cheap on day one and impossible on day four hundred. That asymmetry is the whole reason
they are grouped.

### Two existences: intent and fact never share a record

**What something was configured to be and what it is observed to be are two records, not two
columns of one.** The first is written by a person stating an intention; the second is written by
the world. One record holding both means every observation overwrites an intention, and **the
question *what did we mean this to be?* becomes permanently unanswerable** the moment reality
moves.

A divergence between the two is **reportable, never reconciled.** Silently correcting one to match
the other erases the only signal that something went wrong — `references/voice.md` rule 6 is the
writing-side statement of the same rule.

**Prevents:** the loss of intent. **Silent and irreversible** — nothing is missing, nothing errors,
and the record reads as authoritative while describing only the present.

**Recorded in:** `04`, as two entities with a stated relationship, and the rationale blockquote
saying why the obvious single-record shape was not used.

### Origin time and arrival time are both stored

**When something happened and when we learned of it are different facts, and the gap between them
is the only evidence a project has of a delay, a retry, a backfill or an outage.** Store both.
Never let one overwrite the other, and never derive one from the other.

**Prevents:** a late batch reading as a burst, and a replay reading as new activity. **Silent** —
every number has the right shape, and the only person who could notice is somebody who already
suspected.

**Recorded in:** `04` for the fields, and `06`'s assertable-invariant list for the obligation.
`references/doc-set.md` §2 uses this exact invariant as its worked example of what that list is
supposed to look like.

### Resolve an association at a time; never keep a mutable "current" pointer

**An association that can change over time is answered by a function of the thing and a moment,
not by a field holding the latest value.** A *current* field answers today's question in one read
and destroys every question about any other day.

**Prevents:** a report about last month computed with this month's assignment. **Silent and
plausible** — the output is well-formed, internally consistent and wrong, and it gets reconciled
by hand several times before anybody suspects the shape of the data.

**Recorded in:** `04`, as the resolution rule rather than as a field — and `references/voice.md`
rule 5 is why the rejected single-field alternative belongs in the record beside it.

### Append-only record, derived views

**The authoritative record is appended to and never edited, and anything needing an aggregate
reads a view rebuilt from it rather than scanning the record itself.** Two halves, and dropping
either costs differently: without append-only, a correction destroys the thing that said what
happened; without the derived view, the system works at a thousand records and dies at a million.

This is *derive, don't duplicate* (`references/method.md` §4) pointed at a system instead of at a
tracker. The derived view is allowed to be stale. It is **not** allowed to be a second place where
facts are entered.

**Prevents:** an unrecoverable edit, and — separately — a read cost that grows with history.
**The first is silent; the second announces itself**, which is why the second gets deferred and
the first must not be. A knowing deferral of the view half is class `perf`, and a `perf` deferral
with no number is not a deferral.

**Recorded in:** `04` for the record, `06` for how and when the view is rebuilt.

### A uniqueness rule with an absent case is more than one rule

**Any uniqueness rule covering a field that may be absent is really several rules — one per
combination of present and absent — and each has to be decided and enforced separately.** The
decision to make explicitly is whether two absences collide. The common default, across relational
stores and most index implementations, is that **they do not**: absent counts as distinct from
absent, so *unique on (a, b)* silently permits unlimited rows where `b` is missing.

**Prevents:** duplicates accumulating under exactly the combination nobody enumerated. **Silent,
and it hides behind a constraint that exists, reports as enforced, and simply never fires.**

**Recorded in:** `04`'s key legend and conventions block, with each combination written out.
Confirming what your particular store does with an absent value is a check to run once — not a
command to copy from here.

---

## 4. Order — what must be true before something else happens

**Each of these fixes an order: what must already be durable, already recorded, or already
declared before something else is allowed to happen.** Get the order wrong and every individual
step still succeeds. That is why five of the six fail silently, and why a knowing deferral of any
of them is usually class `silent-wrong` — which `references/deferrals.md` §2 refuses to accept
without a detection mechanism.

### One idempotency key per inbound channel, enforced where it cannot be raced

**Every way work enters the system declares what makes two arrivals the same arrival** — and the
key is per channel, because the right answer genuinely differs between them and one global rule is
wrong for at least one. *Two arrivals are never the same* is a legitimate answer; what is not
legitimate is not having one.

**The check belongs in the code that receives and also in the store, as the last defence.** The
code-level check has a race: two concurrent arrivals both look, both see nothing, both proceed.
Only a constraint at the point of writing cannot be raced, and that is *prefer impossibility to
discipline* (`references/method.md` §4) in its most literal form.

**Prevents:** a retried delivery applied twice. **Silent** — nothing errors, and the symptom is a
total that is too high, found weeks later by whoever was reconciling by hand.

**Recorded in:** `05`'s conventions table for the inbound surface, and `06`'s job catalogue, whose
fourth column is idempotency for exactly this reason.

### Effects fire after the write is durable

**Anything observable outside the system — a message, a notification, a handoff to another system,
a file somebody else will read — happens after the state it describes is committed, never inside
the attempt to commit it.**

**This is the pattern whose violation is invisible in testing and obvious in production.** In a
test the write commits, so the ordering never matters and every assertion passes. The failure
needs a rollback, and rollbacks arrive with contention, a timeout, or a deploy at the wrong
moment — after which something has been announced about a change that did not happen, and **there
is no operation that un-announces it.**

**Prevents:** an effect that outlives the fact it reported. **Loud for the recipient and silent for
you** — they act on something that is not true, and your own record shows a successful send.

**Recorded in:** `06`, which is the file for everything off the main path whatever shape the
project is — `references/doc-set.md` §4 gives it its other titles.

### The audit entry is written in the same act as the change

**If the change survives, its audit line survives; if the audit line cannot be written, the change
does not happen.** One transaction, one commit, one atomic unit — whatever the store offers. An
audit written afterwards, or by a separate mechanism watching from the side, is an audit that can
be missing exactly when something went wrong enough to interrupt it.

**Prevents:** a hole in the record at the one moment anybody will ever care about it. **Silent, and
undetectable after the fact** — nothing knows how many entries there should have been, so a missing
one looks precisely like an action nobody took.

**Recorded in:** `07`, with what the audit covers stated as explicitly as what it does not.

### A deliberate correction outranks an automatic one

**When two sources disagree about the same fact, the precedence order is declared in advance, and a
human correction beats a late machine replay.** The losing value is kept as a note against the
entry, never discarded — the disagreement is itself information, and it is usually the only
evidence that the automatic source is wrong about something.

**The silent overwrite is the failure, not the conflict.** A replay that runs overnight and reverts
a correction somebody made deliberately teaches exactly one lesson: they re-correct it, it reverts
again, and after the second time they stop correcting anything at all.

**Prevents:** deliberate work being undone by a scheduled process. **Silent** — both operations
succeed, and the only person positioned to notice has no reason to look twice.

**Recorded in:** `06` for the replay and lateness semantics, `07` for the note the conflict leaves
behind.

### A source's health is an input to every signal derived from it

**A derived number must carry whether its inputs were actually present.** Otherwise *no data* is
rendered as *zero*, and that error runs in the dangerous direction: **the signal reads better, not
worse, when the thing producing it has stopped.** An outage becomes a quiet period, a dead feed
becomes a clean dashboard, and the alarm is wired backwards.

**Prevents:** absence being presented as a measurement. **Silent by construction** — the system is
behaving exactly as written, and the number is well-formed.

**Recorded in:** `06`'s observability section, which names the signals to surface **and what to
alert on** — and an alert on the absence of input is the one most often left out of it.

### Every budget is named, with the place it is enforced

**A latency budget with no enforcement point is an aspiration.** Name the number, name the step
that checks it, and say what happens when the work does not fit: the request is **accepted rather
than completed**, with a handle the caller can check later. A project with no path worth budgeting
says so once, rather than leaving a reader to assume a budget exists somewhere.

**Prevents:** two things. A budget nobody enforces drifts until something times out at a layer that
cannot explain why — **loud, late, and in the wrong place.** And an unbounded wait converts one
slow dependency into a failure of everything calling it, which is the quieter and more expensive
half.

**Recorded in:** `02`, with budgets drawn on the arrows and the hot path written as numbered steps
so the budget's boundary falls between two of them — plus `05` for the acknowledged slow path,
where *accepted* and *finished* have to be distinguishable by the caller.

---

## 5. What the sixteen have in common

### Three postures, applied to a system rather than to a plan

`references/method.md` §4 states three postures for building the *method*. Most of this file is
those three pointed at the thing being built, and seeing that is worth more than memorising
sixteen separate entries:

| Posture | The patterns that are instances of it |
|---|---|
| **Derive, don't duplicate** | append-only record with derived views · resolve an association at a time · health as an input to a derived signal |
| **Prefer impossibility to discipline** | the idempotency key enforced where it cannot be raced · the uniqueness rule with its absent case written out · two existences · refuse rather than cascade |
| **Defaults are safe, not convenient** | effects after the write is durable · the audit entry in the same act · the deliberate correction outranking the automatic one |

> **The remaining patterns are the ownership ones, and they are a posture of their own: one owner,
> one write path, one direction.** Everything in §2 is the same claim repeated at a different scale
> — **state, path, dependency order** — which is why a project that gets one of them right usually
> has all three, and a project that gets one wrong is rarely wrong only once.

### The altitude test

A pattern that cannot be stated so it means something for a project with **no database, no request
path and no service tier** has been stated at the wrong altitude. The plan set in
`examples/url-shortener/` is that project — a command-line tool whose store is a committed file and
whose output is a map a static host reads — and the five below are the ones most likely to be read
as somebody else's habit:

| Pattern | Misread as | What it actually binds there |
|---|---|---|
| *One owner per piece of state* | *each module owns its tables* | The store is written by one command path and everything else reads it. **An edited output map is a change to nothing**, and that property is this pattern |
| *Two existences* | *keep a config table and a state table* | The store says where a code **should** point; the published map is where it **does**. Rendering before publishing is what keeps them in step, and a divergence is reportable |
| *One idempotency key per inbound channel* | *deduplicate your inbound deliveries* | The key is a decision per channel — and **two arrivals are never the same** is the example's deliberate answer for its add path, declared rather than assumed |
| *Health is an input to a derived signal* | *alert on feed staleness* | If the store fails to load and the renderer reads it as empty, **the publish succeeds and every link stops working** |
| *Every budget is named* | *hold p95 and acknowledge early* | A project with no path worth budgeting writes that down once, in `02`, instead of leaving the question open |

> **Four of the five have no network, no concurrency and no persistence layer anywhere in sight,
> and all five still bind.** That is the test a pattern has to pass before it belongs in this file
> — and it is the test the source material fails, which is why §1 lifts five of them rather than
> reprinting them.

---

## 6. What this file does not cover

| For | Read |
|---|---|
| The thesis, the source-of-truth ladder, the twelve invariants and the three postures | [`references/method.md`](method.md) |
| Which numbered file carries what, and its per-stack retitling | [`references/doc-set.md`](doc-set.md) |
| Deferral classes, reversibility, expiry and the detection obligation | [`references/deferrals.md`](deferrals.md) |
| What a gate is, and the one place stack-specific commands are allowed | [`references/validation.md`](validation.md) |
| Register ids, anchors and the five-register ceiling | [`references/notation.md`](notation.md) |
| How to write any of this so somebody acts on it | [`references/voice.md`](voice.md) |
| The axes a design is argued on when a pattern is in dispute | [`references/interrogate.md`](interrogate.md) |
