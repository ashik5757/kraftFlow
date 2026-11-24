# 13 — Deferrals

**What did we knowingly not do, and what does that cost?**

**The rule: no deferral without a register entry.** An as-built note that says "left out X" and
cites no `DEF-#` is a violation. **Nothing important is allowed to exist only in prose**, because
prose cannot answer *"what are we exposed to right now?"*

Ids are permanent and append-only. **A closed deferral keeps its number and its history**; it is
never deleted and never reused.

<!-- This file exists in every project and is never folded into the tracker, whatever the
     project chose for `08`, `09` and `12`. It is the one register that would be folded on size
     alone, and the one that must not be: it is the only thing standing between a
     knowingly-skipped item and a forgotten one, and folding it into a 1500-line file is how it
     stops being read. -->

---

## Classes

<!-- Ships filled in. The class is not a severity label - it is what decides which rule the
     entry must obey, so editing this table changes what the register enforces. -->

| Class | Meaning | Rule it triggers |
|---|---|---|
| `silent-wrong` | Produces wrong output with no exception and no log line. | **Must** ship a detection mechanism. Highest severity, always. |
| `loud-fail` | Raises, errors, or trips a guard. | Acceptable to defer. Name the guard. |
| `absent` | The capability is simply not there. | Must appear in the public surface as unimplemented, never silently missing. |
| `perf` | Works to N, degrades past it. | **Must state N.** A `perf` deferral without a number is not a deferral, it is a hope. |
| `security` | A control is weaker than the plan claims. | Forces an inline annotation in the permission matrix. |
| `data-shape` | What is stored now cannot reconstruct what will be needed. | **The irreversible class.** Almost always `irreversible-after: first real data`. |
| `doc-drift` | A doc currently states something untrue. | **Must** be annotated inline, at the point of the lie. |

**Reversibility** is `cheap-later` · `costly-later: <cost>` · `irreversible-after: <event>`.
**A `costly-later` with no cost named is a `cheap-later` in everyone's head.**

**Expiry is an event, never a date** — `PROJECT_PHASE = production` · `first real data` ·
`first external consumer` · `milestone sign-off` · `public API published`. A date arrives while
the condition that mattered has not, so it gets pushed; **an event cannot be pushed without
somebody noticing.**

---

## Open

### DEF-1 — <what was skipped, in five words> {#def-1} · opened <YYYY-MM-DD> by task <id>

**Skipped.** <what specifically was not built — the behaviour, not the file>.

**Why.** <the dependency, the unanswered question, the scope tag, the absent hardware, the time>.

**Class.** `<class>` · **Reversibility.** <cheap-later | costly-later: `<cost>` |
irreversible-after: `<event>`>

**Expires.** <the event — or `never`, said out loud. Never a date.>

<!-- The expiry gate reads this field and nothing else. An entry without it is invisible to the
     one check that can block a release, which is why `never` is a legitimate value and a blank
     is not: they behave identically in every tool and mean opposite things to every reader. -->

**Blast radius.** <which tasks, modules or surfaces behave differently because of this — the
question a reader actually arrives with is *does this affect me?*>

**Detection.** <the tagged test · the guard that raises · the metric to watch>.

<!-- Mandatory for `silent-wrong`, `data-shape` and `security`, and mandatory as a shipped
     artifact rather than an intention: a tagged test, a guard, or a metric that exists. An
     entry whose Detection names work that is itself deferred is a circular mitigation, and the
     register is supposed to catch that. -->

**Carrier.** task `<id>` | **unscheduled** · **Status.** open | scheduled | accepted (`<D-#>`) |
closed (task `<id>`)

---

### DEF-2 — <…> {#def-2} · opened <YYYY-MM-DD> by task <id>

<!-- Same shape, every field present. A missing field is not a shorter entry, it is an
     unanswered question that nobody will come back to. -->

---

### DEF-3 — <…> {#def-3} · opened <YYYY-MM-DD> **by: inherited**

<!-- ADOPTED SYSTEMS ONLY. Something already known to be wrong when this plan was adopted. The
     originator is `inherited`, never a task id - attributing it to the adopting task would make
     the register assert a decision nobody took. The date is the adoption date, Why. reads
     "inherited at adoption", and Carrier starts `unscheduled` and gets triaged.

     EVERY OTHER FIELD IS FILLED IN AS USUAL. The class and the expiry are decided now, by
     whoever adopts: "we don't know what this breaks" is not a class. A `silent-wrong`,
     `data-shape` or `security` entry still owes a detection mechanism, and here it has to be
     BUILT - which is ordinary first-phase work.

     Only what is KNOWN bad is inherited. Everything else the system does is `observed` in
     00's authority register, not deferred here. A greenfield plan deletes this entry. -->

---

## Closed

<!-- Moved here on closure, keeping the number, the history and every original field, with:

**Status.** **closed <YYYY-MM-DD> by task <id>.**
**What closed it.** <what was built, and what remains true that the entry claimed>

A closed entry is not deleted and its number is never reused. "Why did we stop worrying about
this?" is as valuable as "why did we worry?" -->

*None yet.*

---

## Analyses

Three questions this register exists to make answerable:

1. **Compounding pairs** — two open deferrals touching the same invariant are **one combined
   exposure, not two small ones**.
2. **Circular mitigation** — a deferral whose stated *Detection* depends on work that is itself
   deferred. **This class of hole is invisible in prose and obvious in a register.**
3. **Expiry gates** — before an expiry event arrives, every entry expiring at it must be closed
   or explicitly **accepted** with a decision record.

<!-- State the current position in plain words underneath, and keep it honest: how many entries
     are open, how many are `silent-wrong`, and whether any analysis currently finds something.
     A register summary that only ever says "all clear" is one nobody believes. -->

> **Current state, stated plainly:** <N> open entries, <N> carried by a scheduled task, <N> of
> class `silent-wrong`. <What the three analyses currently find, or that they find nothing.>
