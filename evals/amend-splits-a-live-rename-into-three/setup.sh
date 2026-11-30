#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
replace_line docs/10-PROGRESS-TRACKER.md 'PROJECT_PHASE    = development        BREAKING_CHANGES = allowed' 'PROJECT_PHASE    = production         BREAKING_CHANGES = never in one step'
replace_line docs/00-README.md '| 05 | `COMMANDS-AND-FLAGS.md` | What can the outside world call, and what does it get back? | ○ on first need; two commands today |' '| 05 | [`COMMANDS-AND-FLAGS.md`](05-COMMANDS-AND-FLAGS.md) | What can the outside world call, and what does it get back? | ● |'
commit_all
