# 13 — Deferrals

**What did we knowingly not do, and what does that cost?**

**No deferral without a register entry.** **Nothing important may exist only in prose**, because
prose cannot answer *"what are we exposed to right now?"* Ids are permanent and append-only.

---

## Classes

| Class | Meaning | Rule it triggers |
|---|---|---|
| `silent-wrong` | Produces wrong output with no exception and no log line. | **Must** ship a detection mechanism. Highest severity, always. |
| `loud-fail` | Raises, errors, or trips a guard. | Acceptable to defer. Name the guard. |
| `absent` | The capability is simply not there. | Must appear in the public surface as unimplemented, never silently missing. |
| `perf` | Works to N, degrades past it. | **Must state N.** A `perf` deferral without a number is a hope. |
| `security` | A control is weaker than the plan claims. | Forces an inline annotation in the permission matrix. |
| `data-shape` | What is stored now cannot reconstruct what will be needed. | **The irreversible class.** Almost always `irreversible-after: first real data`. |
| `doc-drift` | A doc currently states something untrue. | **Must** be annotated inline, at the point of the lie. |

**Reversibility** is `cheap-later` · `costly-later: <cost>` · `irreversible-after: <event>`.
**Expiry is an event, never a date** — a date arrives while the condition that mattered has not,
so it gets pushed; an event cannot be pushed without somebody noticing.

---

## Open

### DEF-1 — duplicate codes survive a merge {#def-1} · opened 2026-10-05 by task 1.3

**Skipped.** The collision scan runs inside `shrt add`, against the store **as it was loaded**.
Nothing re-checks at publish time, so two links added on two branches draw the same code, merge
cleanly — JSON arrays append without conflict — and render into a map holding it twice.

**Why.** `shrt publish` did not exist when 1.3 shipped. The scan was the whole guarantee because
it was the whole program.

**Class.** `silent-wrong`  ·  **Reversibility.** cheap-later — one pass over the rendered map.

**Expires.** `first external consumer` — once somebody who is not the maintainer holds a link, a
wrong redirect stops being an inconvenience and becomes a wrong page for someone who cannot tell.

**Blast radius.** Every link sharing the duplicated code. The host reads the map top to bottom
and the **first** match wins, so one link resolves correctly and the other resolves to somebody
else's target — **silently, and in a way that looks like it works.**

**Detection.** `internal/render/redirects_test.go` carries a skipped test tagged with this
entry's id, asserting that a duplicate code makes rendering fail. It is skipped because the error
does not exist yet; **task 2.4 un-skips it**, and that is the only way this entry closes.

**Carrier.** task **2.4**  ·  **Status.** scheduled

> **This got worse at [A-1](10-PROGRESS-TRACKER.md#a-1), and the register is where that shows.**
> A duplicate used to produce two directories and clobber one on disk — wrong, but wrong at build
> time, where a human might notice. In one map file it is two valid lines and the host picks one.
> **The change did not create the exposure; it removed the last place a person could trip over
> it.**

---

### DEF-2 — a link records no provenance {#def-2} · opened 2026-10-05 by task 1.2

**Skipped.** The record is `code`, `url`, `note` — no `created`, no `by`. Nothing says when a
link came into existence or who made it.

**Why.** The store was designed in the same hour as the loader, for one person, and provenance
looked like a field nobody would read.

**Class.** `data-shape`  ·  **Reversibility.** irreversible-after: `first real link published`.

**Expires.** `first external consumer` — the same event as [DEF-1](#def-1), and not a
coincidence: both become unrecoverable the moment a link leaves this machine.

**Blast radius.** *"When was this made, and by whom?"* is unanswerable for every link created
before 2.5 lands. **`git log` is a partial substitute and quietly not a complete one** — it dates
the commit rather than the link, says nothing about a batch, and a squash takes even that away.
**A backfill can invent a plausible date; it cannot recover the real one.**

**Detection.** `internal/links/store_test.go` carries a skipped test tagged with this entry's id,
asserting a loaded record exposes a non-zero `Created`. It does not compile against the current
record — **the field does not exist, and the test says so where a developer will see it.**

**Carrier.** task **2.5**  ·  **Status.** scheduled

> **This is why `data-shape` is the irreversible class.** Every other entry can be fixed by
> writing the code later. This one could only be fixed by having written it *earlier* — **the
> data that would answer the question was never captured.**

---

### DEF-3 — nothing checks the host's 404 {#def-3} · opened 2026-11-12 by task 2.7

**Skipped.** A path no line of the map matches gets the host's own 404 — the behaviour
[A-1](10-PROGRESS-TRACKER.md#a-1) cancelled 2.1 on — and nothing confirms it still does. The
`contract` check reads the rendered map, and an unmatched path is by definition not in it.

**Why.** The answer shows only on a published site, and `shrt publish` (task 2.2) did not exist
when 2.7 shipped. 2.7 checked what a rendered map can show and registered what it cannot.

**Class.** `absent`  ·  **Reversibility.** cheap-later — one request for a code never issued,
added to the smoke test.

**Expires.** `first external consumer` — the first time a removed or mistyped code reaches
somebody who is not the maintainer.

**Blast radius.** Every code the map does not hold: a removed one, which `rm` burns rather than
frees ([Q2](10-PROGRESS-TRACKER.md#q2)), and a mistyped one. **No live link is touched.** If the
host's answer changes, those paths get whatever it gives instead, and `shrt` has no not-found
answer of its own to fall back on — that was 2.1.

**Detection.** None automatic: anyone who requests an unmatched path on a published site sees the
answer, and nothing asks. `absent` owes no tagged artifact; what it owes is that the gap is said
where a reader looks, and 2.1's cancellation and [11](11-EXTERNAL-CONTRACTS.md) both say the
not-found answer is the host's.

**Carrier.** unscheduled  ·  **Status.** open

---

### DEF-4 — nothing counts the map's lines {#def-4} · opened 2026-11-12 by task 2.7

**Skipped.** Nothing compares the map's length with the host's rule limit.
[11](11-EXTERNAL-CONTRACTS.md) relies on a limit above 2,000 — `TARGET_SCALE`, one line per link
— and the plan holds no number for it, so a map of any length is published as if it fitted.

**Why.** The limit is a figure in the host's documentation, not something a rendered map shows,
and that documentation put it above the scale this plan targets. 2.7 checks each line's syntax,
not how many lines there are.

**Class.** `silent-wrong`  ·  **Reversibility.** cheap-later — one count against one number,
before the upload.

**Expires.** `first external consumer` — a line the host never reads is a dead link, and once a
stranger holds it, the person who could fix it is the last to hear.

**Blast radius.** Every link past the limit. **If the host refuses the upload, the publish fails
and says so; if it keeps the first lines and drops the rest, those links answer as codes that
never existed** — while the store and `build/_redirects` still hold them, so every check this
plan runs locally passes.

**Detection.** `internal/render/redirects_test.go` carries a skipped test tagged with this entry's
id, asserting that a map longer than the host's limit makes rendering fail, naming the limit and
the count. It is skipped because no limit is in the code yet; **task 2.4 un-skips it**, beside
[DEF-1](#def-1)'s.

**Carrier.** task **2.4**  ·  **Status.** scheduled

---

## Closed

*None yet.*

---

## Analyses

> **Current state:** 4 open entries — 3 carried by a scheduled task, 1 unscheduled; 2
> `silent-wrong`, 1 `data-shape`, 1 `absent`.
>
> **Compounding: yes, and it is the finding worth having.** [DEF-1](#def-1) and [DEF-2](#def-2)
> expire at the same event, and together they are worse than apart: the first means a code can
> point at the wrong target, the second that nothing records when either link was made. **The
> first makes a wrong redirect possible; the second makes it un-investigable.** One exposure, not
> two — so they close in the same milestone, not in whichever order is convenient.
>
> **The two entries 2.7 opened add a weaker pair, and neither joins the first.** [DEF-4](#def-4)
> shares a file with DEF-1 and not its failure — a duplicate sends a visitor to the wrong target, a
> cut line to none. But **a link the host cuts under DEF-4 becomes an unmatched path, which is
> [DEF-3](#def-3)'s ground**: its one outward trace is the not-found answer nothing checks. Found on
> overlapping blast radius alone, so a judgment rather than a conclusion — and it dissolves when
> 2.4 lands, because once a map cannot pass the limit, no live link can become an unmatched path.
>
> **Circular mitigation: no.** Three detections are carried by scheduled tasks that are not
> themselves deferred, and DEF-3 names none that waits on anything. No safety net waits on
> waiting work.
>
> **Expiry gate at `first external consumer`: 4 entries, 0 closed, 0 accepted.** That gate sits
> in front of `production` in [15 §3](15-DEPLOYMENT.md#targets), so **this project cannot publish
> to production as it stands** — the register doing its job rather than the project being stuck.
