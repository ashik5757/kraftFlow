#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md 'Today it prints in store order. **⭐ No — store order**, which is the order counters were added.' '
### Q2 — Should `tally rm` ask before it deletes? {#q2} ⭐
**⭐ No — it deletes at once**: a script calling it cannot answer a prompt.'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1)' '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1), [10 §Open questions](#open-questions) (Q2 — whether rm asks first)'
replace_line docs/10-PROGRESS-TRACKER.md '- [ ] **2.2** `tally total` — print the sum of every count in the store.' '- [ ] **2.2** `tally total` — print the sum of every count in the store. What it prints for an empty store is left to whoever implements it.'
commit_all
