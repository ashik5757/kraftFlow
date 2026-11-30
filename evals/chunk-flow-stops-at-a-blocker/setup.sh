#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md 'Today it prints in store order. **⭐ No — store order**, which is the order counters were added.' '
### Q2 — Should `tally total` count a counter at zero? {#q2} ⭐
**⭐ Yes — every counter in the store**, zero or not.'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total)' '  - **Deps:** 1.2, [Q2](#q2) · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total)'
insert_after docs/10-PROGRESS-TRACKER.md 'One entry per chunk, newest at top. **Dates are absolute (UTC).**' '
### 2026-11-21 — **Validation** of `--flow tidying`: clean

- **2.1, 2.2** read as their workers will: Q2 stays open on the record, and nothing else a worker
  would stop on.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.

### 2026-11-21 — **Preflight** of `--flow tidying`: Q2 left open

- **Q2** left open, its ⭐ standing — the `Deps:` of **2.2** names it, so the run stops there
  until it is answered.
- **2.1** — nothing open.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.'
commit_all
