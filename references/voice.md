# The writing voice

> **What this file is.** Twelve rules for writing anything in the plan set — doc sections,
> as-built notes, changelog entries, decision records, handoffs — each with a before/after pair.
> Load it when you are **writing prose that will be read by someone deciding what to build.**
>
> These are not style preferences. The docs in this methodology are *dispatched from*, not merely
> read, so each rule below prevents a specific, observed failure. A plan written in the flat
> register of generated documentation is a plan nobody trusts enough to act on without checking
> the code — and the moment that happens, the method has stopped working.

The target register: **an engineer explaining to a peer who will have to act on it tomorrow.**

---

## 1. State the rule, then the consequence of breaking it

A rule with no consequence attached reads as a preference, and preferences get traded away under
deadline.

> ✗ Deduplicate incoming events on `(source_id, sequence)`.
>
> ✓ **Deduplicate incoming events on `(source_id, sequence)`** — the single most load-bearing
> ingest rule. Without it a retried delivery is counted twice, and the total is wrong with
> nothing in the logs to say so.

## 2. Name the failure mode, and say when it is silent

**Silence is the single most important property of a failure**, because a loud failure is found
by anyone and a silent one is found by a customer. Say which it is, always.

> ✗ There are some edge cases around concurrent writes.
>
> ✓ Two writers updating the same row **both succeed, and the second silently overwrites the
> first's total** — no exception, no log line. The only symptom is a number that is too low,
> noticed days later by someone reconciling by hand.

## 3. Say what a thing is *not*

The negative half of a definition is what stops drift. Apply it to every locked term, every
nullable field, every removed capability.

> ✗ `Account` — the billing entity that owns a subscription.
>
> ✓ `Account` — the billing entity that owns a subscription. **It is not a user and it is not a
> login**; one account carries many of both. The older sense, where `account` meant the person
> signing in, is retired in task 6.2.

## 4. Prefer impossibility to discipline

Where a guarantee can be structural, make it structural — then say so, so the next reader does
not reintroduce the hazard while tidying up.

> ✗ Remember not to read the cached total — always recompute it.
>
> ✓ The cached total column is **dropped**, not nulled and kept. Nulling it leaves two columns
> answering one question, with the wrong one being the easier to read. Removing it makes that
> ambiguity **impossible by construction**, rather than by discipline.

## 5. Record rejected alternatives, with the reason they lost

An alternative that was considered and discarded in conversation will be proposed again within
the quarter, with equal confidence and no memory of why it failed.

> ✗ We chose an append-only event log.
>
> ✓ We chose an append-only event log. **A mutable current-state table was considered and
> rejected:** it answers *"what is true now"* in a single read, but it cannot answer *"what was
> true at 14:05"* — and every report requested so far has been a question about the past.

## 6. Distinguish plan from fact

Two things that look alike and are not: what was *supposed* to happen, and what *did*. Collapsing
them destroys the evidence that they differed.

> ✗ `assigned_operator` is who is working the station.
>
> ✓ **The roster says who *should* be at the station; `attributed_operator()` says who *was*.** A
> divergence between them is **reportable, never reconciled** — silently correcting one to match
> the other erases the only signal that something went wrong.

## 7. Admit when the docs were wrong — in the docs, with the span of time

A correction made by quietly editing the line leaves every reader who acted on the old text with
no way to discover they were misled. **Name the window.**

> ✗ *(the sentence is edited in place; nothing marks the change)*
>
> ✓ > **Correction, 2026-11-16.** This section claimed deletes across a module boundary were
> > blocked. **That was false for the whole of phases 1–10** — the constraint landed only in task
> > 10.4. Anything built against this section before today assumed a guarantee that did not exist.

## 8. Quantify

A number can be checked, argued with, and noticed when it moves. An adjective cannot.

> ✗ The ingest path is fast and the test suite is comprehensive.
>
> ✓ Ingest holds p95 at 0.36 ms against a 2 s budget, at 600 events/min. The suite is **1281
> tests, 17 of them new in this change.**

## 9. Bold the load-bearing clause

Long paragraphs get skimmed. Decide which sentence must survive the skim, and mark it — but
**mark one thing per paragraph**, because a paragraph with six bold phrases has none.

> ✗ The service layer owns all writes, and views receive requests while serializers validate
> them, and there is a convention about where transactions begin, and deletes across a boundary
> return a conflict rather than cascading.
>
> ✓ The service layer owns all writes: views receive, serializers validate, services act.
> **No write happens in a controller, a serializer, a model hook or a signal** — that single rule
> is what makes the write path greppable.

## 10. Blockquote for rationale, table for facts

**Tables never carry argument; blockquotes never carry schema.** A table cell containing a
justification cannot be scanned, and a rationale hidden in a cell is a rationale nobody reads.

> ✗ | Field | Type | Notes |
> >  | `closed_at` | timestamp, null | Null means still open. We chose null over a boolean because a
> >  separate flag could disagree with the timestamp and then you have two sources of truth. |
>
> ✓ | Field | Type | Notes |
> >  | `closed_at` | timestamp, null | **Null means still open.** |
> >
> > Null rather than a separate `is_closed` flag: two columns encoding one fact can disagree, and
> > the cheaper one to read is the one that drifts.

## 11. Date everything absolutely

*"Recently"* is meaningless in a file read over three years. Use `YYYY-MM-DD`, always.

> ✗ Recently reworked; we will revisit this after the next release.
>
> ✓ Reworked **2026-09-28** (task 4.3). Revisited at **milestone MS-3 sign-off** — an event, not
> a date, because a deadline slips and the condition does not.

## 12. No hedging at handoff

Either it is done and verified, or the handoff says exactly what is not. **A step that could not
be completed is stated plainly, never omitted** — the omission is discovered later, and it costs
far more than the admission would have.

> ✗ Mostly done — the tests should pass, and I think the migration is fine.
>
> ✓ Done and verified: 14 tests, all green. **Not completed:** the integration test is not
> written — **R-7** forbids touching the live database. Nothing else is outstanding.

---

## Where these bite hardest

Every rule applies everywhere, but each has one place it is most often broken:

| Rule | Most often broken in |
|---|---|
| 1 · rule then consequence | `00`'s guiding principles, which degrade into descriptions |
| 2 · name the silence | as-built notes, where the awkward half gets smoothed |
| 3 · say what it is not | the vocabulary lock's third column — the one people leave blank |
| 4 · impossibility over discipline | decision records that recommend vigilance instead of removing the hazard |
| 5 · rejected alternatives | anywhere a choice was obvious *to the person who made it* |
| 6 · plan versus fact | data model rationale, where intent and observation share a table |
| 7 · admit the error, with its window | corrections, which are the single most tempting silent edit |
| 8 · quantify | the `Checks:` line, where "all green" replaces a count |
| 9 · bold the load-bearing clause | long rationale blockquotes that bury their own conclusion |
| 10 · blockquote vs table | field tables whose Notes column grows an argument |
| 11 · absolute dates | changelog headings — and `chart` cannot parse a relative one |
| 12 · no hedging | the last paragraph written, when the work is done and the care has run out |

> **Rule 12 is the one the whole method rests on.** Every other rule improves a document. That
> one determines whether the tracker can be believed — and a tracker that cannot be believed is
> just a long file.
