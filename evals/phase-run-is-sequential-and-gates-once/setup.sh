#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md 'One entry per chunk, newest at top. **Dates are absolute (UTC).**' '
### 2026-11-21 — **Validation** of `--phase 2`: clean

- **2.1, 2.2** read as their workers will: nothing a worker would stop on.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.

### 2026-11-21 — **Preflight** of `--phase 2`: nothing open

- **2.1, 2.2** — nothing open: each line and its `Read:` section settle every call.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.'
replace_line docs/10-PROGRESS-TRACKER.md '| `smoke` | `sh tests/smoke.sh` | phase | **user** | yes |' '| `smoke` | `sh tests/smoke.sh` | phase | agent | yes |'
delete_line docs/10-PROGRESS-TRACKER.md '> **`smoke` is `runs: user`.** The agent reports it as *awaiting your run* and never runs it.'
commit_all
