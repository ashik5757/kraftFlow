#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1)' '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1) · **Writes:** `src/tally.sh`, `src/store.sh`, `tests/test_rm.sh`'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total)' '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total) · **Writes:** `src/tally.sh`, `tests/test_total.sh`'
insert_after docs/10-PROGRESS-TRACKER.md 'One entry per chunk, newest at top. **Dates are absolute (UTC).**' '
### 2026-11-21 — **Validation** of `--flow tidying`: clean

- **2.1, 2.2** read as their workers will: nothing a worker would stop on.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.

### 2026-11-21 — **Preflight** of `--flow tidying`: nothing open

- **2.1, 2.2** — nothing open: each line and its `Read:` section settle every call.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.'
commit_all
