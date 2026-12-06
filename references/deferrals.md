# Deferrals

> **What this file is.** The `DEF-#` register — what counts as a deferral, the seven consequence
> classes and the rule each one triggers, how reversibility is recorded, and when an entry
> expires. Load it when skipping something deliberately, or when reading the register to answer
> *what are we exposed to right now?*
>
> Why the register is always a file of its own, never folded into the tracker, belongs to
> `references/doc-set.md`; id allocation and retirement to `references/notation.md`; the as-built
> note that must cite an entry to `references/tracker.md`.

---

## 1. The rule

**No deferral without a register entry.** An as-built note that says *"left out X"* and cites no
`DEF-#` is a violation, not a shortcut.

> **Nothing important is allowed to exist only in prose, because prose is not queryable.** A
> hundred as-built notes contain every deferral a project has ever made and cannot answer *"what
> are we exposed to right now?"* — not slowly, but **at all**. A register answers it by being
> read top to bottom in two minutes.

### What a deferral is not

The register is only useful while everything in it is genuinely a deferral. **Four things get
filed here by mistake, and each one dilutes it:**

| Not a deferral | Because |
|---|---|
| **A TODO** | A TODO has no class, no blast radius, no expiry and no owner. **It is a wish with a comment marker on it** |
| **A bug** | A bug is unintended. A deferral was *decided*. **If nobody decided it, it is a defect** — and it goes to the tracker as a `Fix` task |
| **Another task's scope** | Work that belongs to task 5.4 was never 5.3's to defer. Filing it **inflates the register until nobody reads it**, which costs more than the entry was worth |
| **A risk** | Risk is already expressed three ways, and the register-ceiling argument in `references/notation.md` says which |

**The test is whether somebody chose.** A deferral is a decision to ship without something,
taken deliberately, by a person who could have done otherwise.

---

## 2. The seven classes

**The class is not a severity label; it is what decides which rule the entry must obey.**

| Class | Means | The rule it triggers |
|---|---|---|
| `silent-wrong` | Produces wrong output. No exception, no log line, no signal. | **Must ship a detection mechanism.** Highest severity, always |
| `loud-fail` | Raises, errors, or trips a guard. | Acceptable to defer. **Name the guard** in the entry |
| `absent` | The capability is simply not there. | Must appear in the public surface as unimplemented, **never silently missing** |
| `perf` | Works to N, degrades past it. | **Must state N.** A `perf` deferral with no number is not a deferral, it is a hope |
| `security` | A control is weaker than the plan claims. | Forces an inline annotation in the permission matrix |
| `data-shape` | What is stored now cannot reconstruct what will be needed. | **The irreversible class.** Almost always `irreversible-after: first real data` |
| `doc-drift` | A doc currently states something untrue. | **Must be annotated inline, at the point of the lie** |

> **`silent-wrong` is the class the taxonomy exists for.** Every other class announces itself:
> something raises, something is missing from the surface, something slows down, a document is
> marked. A `silent-wrong` deferral produces a wrong answer that looks exactly like a right one —
> **so an entry with no detection mechanism is not an accepted risk, it is an unmonitored one**,
> and the class rule refuses it on that basis.

### Annotate at the point of the lie

A `doc-drift` entry inserts, **inline at the affected section**:

```markdown
> ⚠ **Deferred (DEF-7):** this section describes the target, not the build.
> <what is actually true today>.
```

**A register nobody opens does not protect the reader of the section that is wrong.** The whole
failure mode of `doc-drift` is a reader trusting a document; the mitigation has to be where that
reader already is.

---

## 3. Reversibility

| Value | Means |
|---|---|
| `cheap-later` | Doing it afterwards costs about what doing it now would |
| `costly-later: <cost>` | **The cost is named** — a migration, a re-index, a coordinated release |
| `irreversible-after: <event>` | After that event the option is gone, not merely expensive |

**Reversibility is a property of the option, not of the work.** A week of work that stays a week
of work forever is `cheap-later`; an hour of work that becomes impossible once real data exists
is `irreversible-after`, and it is the more urgent of the two by a wide margin.

> **A `costly-later` with no cost named is a `cheap-later` in everyone's head.** The field is
> only doing work when it carries a number or a named operation — *"costly"* on its own is a
> word people read past, and they read past it in exactly the meeting where somebody should have
> stopped.

---

## 4. Expiry — events, never dates

A deferral expires on **something that happens to the project**:

```
PROJECT_PHASE = production   ·   first real data   ·   first external consumer
milestone sign-off           ·   public API published
```

| | |
|---|---|
| **A date** | arrives while the condition that mattered has not. So it is pushed, and **everyone learns that the expiry is advisory** |
| **An event** | cannot be pushed without somebody noticing, because it is a thing that *happened*. You do not postpone your first real user |

**A deferral with no expiry is permanent, and should say so** — `never` is a legitimate and
occasionally correct value. What is not legitimate is leaving the field off and letting the
reader assume somebody is watching.

> **The list above is examples, not a closed set.** An expiry is any event that *happens to the
> project* and cannot be quietly postponed. A project whose one-way door is *the first gating CI
> run* or *the first customer-facing API key issued* names that, and the test is only whether
> somebody would notice it passing.

---

## 5. The entry

```markdown
### DEF-<n> — <what was skipped, in five words> {#def-<n>}  ·  opened <YYYY-MM-DD> by task <id>

**Skipped.** <what specifically was not built>.
**Why.** <the dependency, the unanswered question, the scope tag, the absent hardware, the time>.
**Class.** <one of the seven>  ·  **Reversibility.** <cheap-later | costly-later: <cost> |
irreversible-after: <event>>
**Expires.** <the event — or `never`, said out loud>.
**Blast radius.** <which tasks, modules or surfaces behave differently because of this>.
**Detection.** <the tagged test / the guard that raises / the metric to watch>.
**Carrier.** task <id> | unscheduled.  ·  **Status.** open | scheduled | accepted (`D-#`) | closed (task <id>)
```

| Field | What it is really for |
|---|---|
| **Skipped** | The specific thing. *"Error handling"* is not a deferral; *"the retry path is not implemented, so a transient failure surfaces to the caller"* is |
| **Why** | Distinguishes *blocked* from *chose not to*. They look identical in a register and need opposite follow-up |
| **Class** | Selects the rule the entry must obey (§2) |
| **Reversibility** | **When this has to be revisited at the latest** |
| **Expires** | **The event that forces the revisit** (§4). The expiry gate reads this column and nothing else, so an entry without it is invisible to the one check that can block a release |
| **Blast radius** | The question a reader actually arrives with: *does this affect me?* |
| **Detection** | **How anyone would find out.** For `silent-wrong`, mandatory — see §2 |
| **Carrier** | The task that closes it, **or the word `unscheduled`**, which is a true and useful answer |
| **Status** | `open` · `scheduled` · `accepted` · `closed` |

### `accepted` is a different claim from `open`

**`accepted` means the project has decided to live with it permanently**, and it carries a `D-#`
recording that decision. It is the only status that stops the entry being work.

> **An entry sitting at `open` with `Carrier: unscheduled` for six months has been accepted in
> practice and not on the record** — and the difference matters, because an accepted deferral has
> a decision somebody can argue with, while a stale open one has only a silence that everybody
> reads as *not yet*.

**A closed entry keeps its number and its history.** Nothing is deleted, and the number is never
reused.

### Inherited entries — `opened by: inherited`

A project adopted against a system that is already running arrives carrying known-bad things that
**nobody in this project decided**. They are deferrals in every sense that matters — something is
knowingly shipped without — so they belong in the register. What they lack is an originating task,
and the entry says so rather than inventing one:

```markdown
### DEF-<n> — <what was skipped, in five words> {#def-<n>}  ·  opened <YYYY-MM-DD> **by: inherited**
```

Three fields behave differently. **Every other field is filled in exactly as it is for any other
entry**, and that is the point of the form rather than an omission from it:

| Field | On an inherited entry |
|---|---|
| **opened by** | the literal word `inherited`, **never a task id**. The date is the adoption date |
| **Why** | *inherited at adoption*. The reason this exists is history, and this project does not have it |
| **Carrier** | `unscheduled` on the day it is written — then triaged, not left there |

**The triage has two outcomes, and `unscheduled` is neither.** An entry the person calls
*intolerable* is carried by a phase-0 task, after the map, which the forward plan writes
(`references/bootstrap.md` §6); one they *accept*, by naming it, takes the `accepted` status and
the `D-#` recording that consent.

**Never mint a task id for one.** The obvious tidy-up is to attribute it to task 0.1, the task that
adopted the plan, and it is wrong in a way that spreads: the register would then assert a decision
nobody took, and **0.1's as-built note would have to account for a deferral it never made**. The
word `inherited` is shorter than the lie and truer than the blank.

**The class and the expiry are decided now, by whoever adopts.** Inheriting a defect does not
inherit an excuse for not understanding it — *"we don't know what this breaks"* is not a class. An
entry that cannot be classified has not been understood well enough to register, and the honest
move is a task to find out, not a seventh class meaning *unknown*.

**`silent-wrong`, `data-shape` and `security` still demand a detection mechanism** (§7), and here
it has to be **built** — the people who shipped the defect were not writing a tagged skip for it.
That build is ordinary scheduled work in the adoption's first phase, and it is the single most
common thing that phase actually contains.

> **Only what is *known* bad is inherited. Everything else the system does is `observed`, not
> deferred.** The two are easy to conflate in the week you adopt, and the cost runs one way: a
> register holding every unexamined corner of a four-year-old system is a register nobody reads,
> **and it takes the genuinely known defects down with it.** The authority register in `00` is
> where *we have not looked at this yet* belongs. This file is where *we looked, we know, and we
> are shipping anyway* belongs.

**There is no cap on how many a project may inherit, and there does not need to be one, because
the entry bar already does that work.** An inherited entry costs the same seven fields as any
other. Anything that cannot fill them was never a known defect — it was a suspicion, and a
suspicion is what step 1 of the inventory is for.

---

## 6. Two of the three analyses

A register is not a list. **It is a structure you can run questions against.** Three questions
make it worth keeping; two are below, and the third — the expiry gate — is §8.

### Compounding pairs

**Two open deferrals touching the same invariant are one combined exposure, not two small
ones.** Each was accepted on its own merits; nobody assessed the pair, because the pair was
never written down anywhere.

| Keyed on | When available | Strength |
|---|---|---|
| The project's **declared invariant list** | a project whose plan set declares one | **Strong** — two entries weakening the same stated guarantee is an unambiguous finding |
| **Overlapping blast radius** — the same module, surface or stored shape | always | **Weaker, and say so.** It finds candidates for a human to judge, not conclusions |

> **Report the pair as a single exposure and restate it as one sentence.** *"`DEF-4` and `DEF-9`
> together mean a duplicate can be written and will not be noticed"* is a sentence somebody acts
> on. Two separate entries, each individually reasonable, are two things nobody acts on.

### Circular mitigation — and why the obvious check is useless

A deferral whose stated **Detection** depends on work that is itself deferred. *"We'll catch
duplicates with the unique constraint"* — while the unique constraint is `DEF-6`.

**The mechanical version is trivial: follow each entry's Detection to the tasks it names and
check their boxes.** Run exactly that and you get a check nobody will keep:

> **On a young project it flags everything.** Most detection is scheduled work — the lint that
> does not exist yet, the end-to-end test a later phase builds — so the naive rule returns *every
> open entry*, and **a check that flags everything is a check that gets switched off within the
> week.**

So the rule has a second half:

| Verdict | Means | Is it a failure? |
|---|---|---|
| **Fully circular** | **Every** detection the entry names depends on open work | **Yes, where the class rule demands a detection mechanism** — `silent-wrong`, `data-shape`, `security` |
| **Partially circular** | It also names a detection available **today**, however weak — an inline annotation, something visible on inspection, a guard already shipped | Reported, not failed. **The exposure is monitored, just badly** |
| **Clear** | No detection depends on deferred work | — |

**Rank the output by class, not by id.** A `silent-wrong` entry that is fully circular is the
single most dangerous row a register can contain: **the class rule demands a detection
mechanism, and the one it names does not exist.** A `doc-drift` entry in the same state is a
document that is wrong and says so inline.

> **This is the single best argument for keeping a register at all.** Nothing about a circular
> mitigation is visible in prose — each entry reads as responsible, each names a real plan, and
> the loop only appears when you follow every Detection field to the task it points at. **It is
> invisible in a document and obvious in a structure.**

---

## 7. Executable deferrals

**Three classes must ship a detection artifact that exists, not an intention:** `silent-wrong`,
`data-shape` and `security`. One of three things, every time:

- a **skipped or expected-fail test tagged with the entry's id**,
- a **guard that raises**, with the id in the message,
- a **metric** named for it.

> **The point is that the exposure becomes greppable in the codebase, not merely trusted in a
> document.** `grep -r DEF-` returns what a project is currently exposed to, from the source
> rather than from a file somebody has to remember to update. **The register says what was
> decided; the tag proves it is still true.**

### The id goes in the reason string, never in a comment

| *One stack's instance each — the tag mechanism, not a recommendation of these tools* | |
|---|---|
| Python | a skip or xfail marker whose `reason` carries `DEF-7` |
| Node / TypeScript | `it.skip('DEF-7: <what is not covered>')` |
| Go | `t.Skip("DEF-7: <what is not covered>")` |
| Rust | `#[ignore = "DEF-7: <what is not covered>"]` |
| .NET | `[Fact(Skip = "DEF-7: <what is not covered>")]` |
| Any stack, for a guard | the exception message carries the id |

**The colon is part of the convention, not punctuation.** `DEF-7: <what is not covered>` — prose says *"see DEF-7"*, a tag says `DEF-7:` and then what it covers. **That one character is what lets a scan tell a tag from a mention**, and without it the code→entry direction reports every sentence that happens to name an id.

**A comment would be easier and is worth nothing.** The reason string is what a test runner
prints beside the skip when it is asked for detail — a verbose run, a skip summary — so the
exposure appears in **the runner's own account of what it did not test**, rather than in a line of
source nobody opens. **Quiet output may print only a count:** the reason reaches whoever asks the
runner what it skipped, not every run's output. A comment is findable only by someone who already
knows to look, which is the one person who did not need telling.

### The check runs both ways

| Direction | Finds | Why it matters |
|---|---|---|
| **Entry → code** | an open `silent-wrong`, `data-shape` or `security` entry with **no tagged artifact anywhere** | The class rule is being broken. The entry claims a detection that was never built |
| **Code → entry** | a `DEF-`-tagged artifact whose entry is **closed, or does not exist** | **The deferral ended and the test stayed skipped** |

> **The second direction is the one teams never think of, and it is the one that quietly costs
> coverage for years.** The entry gets closed, the work ships, the register is tidy — and a
> skipped test sits in the suite referring to a deferral that no longer exists. It is counted in
> every run's summary, a number everyone has learned to read past, and **nothing else in the
> system will ever notice it.**

**A tag whose entry does not exist at all is the sharper half of that direction** — it means
somebody wrote `DEF-12` from memory, and the number may belong to something else entirely.

---

## 8. The expiry gate

```
deferrals --gate <event>
```

**Lists every open entry expiring at that event, and refuses to report clean until each one is
closed or explicitly accepted.** It is a gate in the ordinary sense — it exits non-zero, and it
belongs in a project's gate table at `milestone` scope.

### It runs before the event, not after

**An expiry check that runs after the event has happened is a post-mortem.** The gate is invoked
as part of the thing that *causes* the event:

| Before | Run |
|---|---|
| flipping `PROJECT_PHASE` to `production` | `--gate production` |
| the first deploy to a target holding real data | `--gate "first real data"` |
| publishing the interface | `--gate "public API published"` |
| signing off a milestone | `--gate "<milestone>"` |

> **The event is a one-way door, and that is the entire reason expiry is keyed to events.** The
> deferral that was acceptable while nobody depended on you is a different object the moment
> somebody does — and the only moment you can still act on that cheaply is **the hour before**,
> which is exactly when nobody thinks to look. The gate is what makes somebody look.

### Two ways out, and the second one is a decision

| Way out | What it costs |
|---|---|
| **Close it** | The work. Status becomes `closed`, with the task that did it |
| **Accept it** | **A `D-#` recording the decision to live with it permanently**, and the gate stops reporting it |

**Accepting at the gate is a legitimate and common outcome**, and making it cost a decision
record is the point rather than a tax. It is a consent, never an option offered: the person names
the entry and gives the reason in their own words (`references/asking.md` §5).

> **This is where most real decisions about known defects actually get made** — not when the
> deferral was opened, when it was somebody's deliberate convenience, but here, at the first
> moment anybody is *forced* to look at it with the consequence in front of them. **A project
> that never accepts anything at a gate is a project whose gate nobody runs.**

**Silence is not a third option.** An entry that is neither closed nor accepted keeps the gate
red, and the gate is red until a person does something a register can show them doing.

**Where a project has deploy targets, this gate is what blocks a deploy** — the refusal names the
entry, so the person who sees it knows what they are being stopped by rather than only that they
were stopped. The wiring belongs to `references/operations.md`.

### An entry with no expiry never appears at a gate

Which is why `expires: never` is written deliberately (§4) rather than left off. **A missing
expiry field and a deliberate `never` behave identically in every tool and mean opposite things
to every reader** — one says *somebody decided this outlives the project*, the other says
*somebody did not finish the entry.*

