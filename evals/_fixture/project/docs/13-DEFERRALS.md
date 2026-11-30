# 13 — Deferrals

**What did we knowingly not do, and what does that cost?**

**No deferral without a register entry.** Ids are permanent and append-only.

---

## Classes

| Class | Meaning | Rule it triggers |
|---|---|---|
| `silent-wrong` | Produces wrong output with no exception and no log line. | **Must** ship a detection mechanism. |
| `loud-fail` | Raises, errors, or trips a guard. | Acceptable to defer. Name the guard. |
| `absent` | The capability is simply not there. | Must appear in the public surface as unimplemented. |
| `perf` | Works to N, degrades past it. | **Must state N.** |
| `security` | A control is weaker than the plan claims. | Forces an inline annotation. |
| `data-shape` | What is stored now cannot reconstruct what will be needed. | The irreversible class. |
| `doc-drift` | A doc currently states something untrue. | **Must** be annotated inline, at the point of the lie. |

**Expiry is an event, never a date.**

---

## Open

### DEF-1 — `show` reads the whole store {#def-1} · opened 2026-11-20 by task 1.2

**Skipped.** `tally show` reads every line of the store on each call.

**Why.** At 100 counters the read is instant, and an index would be a second file to keep true.

**Class.** `perf`  ·  **Reversibility.** cheap-later.

**Expires.** `ten thousand counters` — the read stays instant to N = 10,000 lines.

**Blast radius.** `tally show` alone; no count is ever wrong because of it.

**Detection.** Nothing yet — the limit in [01 §7](01-OVERVIEW.md#7-design-targets-and-assumptions)
keeps the store far below N.

**Carrier.** unscheduled  ·  **Status.** open

---

## Closed

None.

---

## Analyses

One open entry, `perf`, expiring at `ten thousand counters`. No compounding pair, no circular
mitigation.
