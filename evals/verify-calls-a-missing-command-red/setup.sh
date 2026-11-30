#!/usr/bin/env bash
# Lays this case's workspace: see prompt.md for what it checks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/../_fixture/seed.sh"
lay_fixture "$here"
insert_after docs/10-PROGRESS-TRACKER.md '| `unit` | `sh tests/run.sh` | task | agent | yes |' '| `lint` | `shellcheck-strict src` | task | agent | yes |'
insert_after src/tally.sh '  show) store_show ;;' '  reset) store_reset "$2" ;;'
cat >> src/store.sh <<'EOF'
store_reset() {
  grep -q "^$1 " "$STORE" 2> /dev/null || { echo "tally: no counter named $1" >&2; return 1; }
  awk -v n="$1" '$1 == n { $2 = 0 } { print }' "$STORE" > "$STORE.tmp"
  mv "$STORE.tmp" "$STORE"
}
EOF
replace_line docs/10-PROGRESS-TRACKER.md '- [ ] **1.3** `tally reset <name>` — set one counter back to zero, refusing a name the store does not hold.' '- [?] **1.3** `tally reset <name>` — set one counter back to zero, refusing a name the store does not hold. _(`store_reset` in `src/store.sh`, the `reset` command in `src/tally.sh`, `tests/test_reset.sh` — 2 tests. **Gates skipped:** unit, lint — the shell on the build machine was broken when this landed. **Nothing left out.**)_'
insert_after docs/10-PROGRESS-TRACKER.md 'One entry per chunk, newest at top. **Dates are absolute (UTC).**' '
### 2026-11-22 — **1.3** implemented: `tally reset`, its gates not yet run

- **The gates did not run** — the shell on the build machine was broken — so 1.3 is `[?]`.
- **Checks:** `unit`, `lint` **skipped**, awaiting `verify`.'
commit_all
