#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-1, NFR-2)' '  - **Deps:** 1.2 · **Read:** [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-1, NFR-2), [PLAN-RESET §1](plans/PLAN-RESET.md#requirements) (what reset keeps)'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total)' '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total), [PLAN-TOTAL §1](plans/PLAN-TOTAL.md#requirements) (what total prints)'
commit_all
