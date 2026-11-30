# Tests for `tally reset`: sourced by tests/run.sh, which supplies `check`.
sh src/tally.sh add plums
sh src/tally.sh add plums
sh src/tally.sh reset plums
check "reset sets a counter to zero" '[ "$(sh src/tally.sh show)" = "plums 0" ]'
check "reset refuses a name the store does not hold" '! sh src/tally.sh reset figs 2> /dev/null'
