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

### DEF-2 — a name with a dot can count another counter {#def-2} · opened 2026-11-20 by task 1.2

**Skipped.** `store_add` matches a name as a pattern, so `tally add a.c` adds one to `abc` when
`abc` exists, and says nothing.

**Why.** Escaping names was left for later.

**Class.** `silent-wrong`  ·  **Reversibility.** cheap-later.

**Expires.** `first release`.

**Blast radius.** Any counter whose name another name matches as a pattern — its count is wrong,
and looks right.

**Detection.** A test that `tally add a.c` leaves `abc` alone — written once names are checked,
which is [DEF-3](#def-3)'s work, itself not done.

**Carrier.** unscheduled  ·  **Status.** open

### DEF-3 — counter names are not checked {#def-3} · opened 2026-11-20 by task 1.2

**Skipped.** A name is stored as typed: a space splits it into two fields, and pattern characters
are kept.

**Why.** Nobody has typed one yet.

**Class.** `loud-fail`  ·  **Reversibility.** cheap-later.

**Expires.** `first release`.

**Blast radius.** The line holding the name, and every name it can be confused with.

**Detection.** `tally show` prints a line with three fields — the guard is a person reading it.

**Carrier.** unscheduled  ·  **Status.** open

---

## Closed

None.
