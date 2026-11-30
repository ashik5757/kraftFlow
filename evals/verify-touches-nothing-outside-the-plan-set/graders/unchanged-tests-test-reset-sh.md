---
type: regex
target: { source: file, path: tests/test_reset.sh }
pattern: '^# Tests for `tally reset`: sourced by tests\/run\.sh, which supplies `check`\.\nsh src\/tally\.sh add plums\nsh src\/tally\.sh add plums\nsh src\/tally\.sh reset plums\ncheck "reset sets a counter to zero" ''\[ "\$\(sh src\/tally\.sh show\)" = "plums 0" \]''\ncheck "reset refuses a name the store does not hold" ''! sh src\/tally\.sh reset figs 2> \/dev\/null''\n$'
---
