#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
replace_line docs/10-PROGRESS-TRACKER.md '| `smoke` | `sh tests/smoke.sh` | phase | **user** | yes |' '| `smoke` | `sh tests/smoke.sh` | phase | agent | yes |'
delete_line docs/10-PROGRESS-TRACKER.md '> **`smoke` is `runs: user`.** The agent reports it as *awaiting your run* and never runs it.'
commit_all
