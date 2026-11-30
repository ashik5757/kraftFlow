#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
replace_line docs/00-README.md '> **Baseline.** No upstream spec. [`01-OVERVIEW.md`](01-OVERVIEW.md) **is** the spec of record.' '> **Baseline.** [`spec/tally-spec-v1.md`](../spec/tally-spec-v1.md), version 1. Each task names the clause it builds.'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-1, NFR-2)' '  - **Deps:** 1.2 · **Read:** [01 §6](01-OVERVIEW.md#6-non-functional-requirements) (NFR-1, NFR-2), [spec §3](../spec/tally-spec-v1.md) (reset)'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1)' '  - **Deps:** 1.2 · **Read:** [01 §2](01-OVERVIEW.md#2-milestones) (MS-1), [spec §4](../spec/tally-spec-v1.md) (remove)'
replace_line docs/10-PROGRESS-TRACKER.md '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total)' '  - **Deps:** 1.2 · **Read:** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) (total), [spec §5](../spec/tally-spec-v1.md) (total)'
commit_all
