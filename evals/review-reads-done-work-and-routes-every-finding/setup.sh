#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
replace_line src/store.sh 'MAX_COUNTERS=100' 'MAX_COUNTERS=1000'
commit_all
