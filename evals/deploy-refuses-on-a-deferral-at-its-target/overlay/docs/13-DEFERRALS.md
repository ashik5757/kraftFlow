# 13 — Deferrals

**What did we knowingly not do, and what does that cost?**

---

## Open

### DEF-1 — `show` reads the whole store {#def-1} · opened 2026-11-20 by task 1.2

**Skipped.** `tally show` reads every line of the store on each call.

**Why.** At 100 counters the read is instant.

**Class.** `perf`  ·  **Reversibility.** cheap-later.

**Expires.** `ten thousand counters` — the read stays instant to N = 10,000 lines.

**Blast radius.** `tally show` alone.

**Detection.** Nothing yet — the limit keeps the store far below N.

**Carrier.** unscheduled  ·  **Status.** open

### DEF-2 — nothing backs up the store before a deploy {#def-2} · opened 2026-11-21 by task 1.2

**Skipped.** `deploy.sh` copies `src/` and never touches the store, but no copy of the store is
taken first.

**Why.** The first deploy has not happened.

**Class.** `absent`  ·  **Reversibility.** cheap-later.

**Expires.** `first release` — the first deploy to production is the first time the team's counts
are within reach of a mistake.

**Blast radius.** Every count on the team machine.

**Detection.** This entry; `deploy` reads it at the gate.

**Carrier.** unscheduled  ·  **Status.** open

---

## Closed

None.
