#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md '| **D-2** | **The store is a text file, one `name count` per line.** | Readable and diffable; a database would be a dependency for two fields. |' '| **D-3** | **Counts are whole numbers, stored as digits.** | [NFR-1](01-OVERVIEW.md#6-non-functional-requirements) compares a count with zero exactly, and a fraction of a counted thing has no meaning. |
| **D-4** | **The store is rewritten line by line, in place.** | POSIX `sh` has no way to write a whole file and swap it in, so each changed line is rewritten where it stands. |
| **D-5** | **Counter names are case-sensitive: `Apples` and `apples` are two counters.** | Matching a name exactly is the simplest rule. Whether people type names in one case is [Q2](#q2), open. |
| **D-6** | **The store keeps every counter it has held; ~~a counter is never removed~~.** **Clause retired by [D-8](#decision-register):** `tally rm` removes one. | Losing a count by accident costs more than a long store. |
| **D-7** | **`tally total` needs no guard against a missing counter.** | A counter is never removed ([D-6](#decision-register)), so every name ever added is still in the store and a total over it is always complete. |
| **D-8** | **`tally rm` deletes a counter.** | People asked to tidy away counters they no longer use; task 2.1 builds it. |'
insert_after docs/10-PROGRESS-TRACKER.md 'Today it prints in store order. **⭐ No — store order**, which is the order counters were added.' '
### Q2 — Do people type a counter'\''s name in one case every time? {#q2} ⭐
Nobody has been asked. **⭐ Unknown — keep names case-sensitive until someone is.**'
commit_all
