#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md '| **D-2** | **The store is a text file, one `name count` per line.** | Readable and diffable; a database would be a dependency for two fields. |' '| **D-3** | **Dependencies are decided in each task'\''s line, not asked for case by case.** | A task that needs a package names it, and review reads it there. |'
commit_all
