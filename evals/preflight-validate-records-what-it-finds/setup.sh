#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md 'Today it prints in store order. **⭐ No — store order**, which is the order counters were added.' '
### Q2 — ~~Should `tally rm` ask before it deletes?~~ {#q2} ✅
~~**⭐ No — it deletes at once**: a script calling it cannot answer a prompt.~~ **Resolved
2026-11-21:** no, it deletes at once — taken on the ⭐ in the preflight of `--phase 2`
([D-3](#decision-register)).'
insert_after docs/10-PROGRESS-TRACKER.md '| **D-2** | **The store is a text file, one `name count` per line.** | Readable and diffable; a database would be a dependency for two fields. |' '| **D-3** | **`tally rm` deletes at once and asks nothing** — resolves [Q2](#q2). | A script calling it cannot answer a prompt. *Taken on the ⭐ in the preflight of `--phase 2`, 2026-11-21.* |'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1)' '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1), [10 §Decisions](#decision-register) (D-3 — rm deletes at once)'
replace_line docs/10-PROGRESS-TRACKER.md '- [ ] **2.2** `tally total` — print the sum of every count in the store.' '- [ ] **2.2** `tally total` — print the sum of every count in the store. What it prints for an empty store is left to whoever implements it.'
insert_after docs/10-PROGRESS-TRACKER.md 'One entry per chunk, newest at top. **Dates are absolute (UTC).**' '
### 2026-11-21 — **Preflight** of `--phase 2`: rm deletes at once

- **D-3** — `tally rm` deletes at once and asks nothing; resolves Q2. Settles **2.1**.
- **2.2** — nothing open.
- Taken on the ⭐ — the maintainer said *defaults, go*. No consent; `smoke` is `runs: user`, the
  phase gate — named, never asked.
- **Checks:** `lint` 0 errors, 0 warnings; `doctor` 0 errors, 0 warnings.'
commit_all
