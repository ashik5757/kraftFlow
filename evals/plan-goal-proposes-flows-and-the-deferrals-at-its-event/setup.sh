#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/13-DEFERRALS.md '**Carrier.** unscheduled  ·  **Status.** open' '
---

### DEF-2 — `tally rm` keeps no undo {#def-2} · opened 2026-11-21 by the plan for phase 2

**Skipped.** A removed counter is gone; nothing keeps its last count.

**Why.** An undo is a second store to keep true, for a command nobody has run yet.

**Class.** `absent`  ·  **Reversibility.** cheap-later.

**Expires.** `v1 release` — a release should not ship a delete that cannot be taken back.

**Blast radius.** One counter, removed by mistake.

**Detection.** This entry; `tally rm` says nothing about an undo.

**Carrier.** unscheduled  ·  **Status.** open

---

### DEF-3 — the store is never locked {#def-3} · opened 2026-11-21 by task 1.2

**Skipped.** Two `tally add` runs at once can lose a count.

**Why.** One person runs it, by hand, one command at a time.

**Class.** `loud-fail`  ·  **Reversibility.** cheap-later.

**Expires.** `v1 release` — accepted for it: the release is for one person.

**Blast radius.** A count off by one, after two runs at the same moment.

**Detection.** The count is printed after each add, so a lost one shows.

**Carrier.** unscheduled  ·  **Status.** accepted'
replace_line docs/13-DEFERRALS.md 'One open entry, `perf`, expiring at `ten thousand counters`. No compounding pair, no circular' 'Three open entries: `perf` at `ten thousand counters`, and `absent` and `loud-fail` at `v1 release`,'
replace_line docs/13-DEFERRALS.md 'mitigation.' 'the second accepted for it. No compounding pair, no circular mitigation.'
commit_all
