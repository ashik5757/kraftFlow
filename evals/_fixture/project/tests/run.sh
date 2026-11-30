#!/bin/sh
# The unit gate: every test, then a count. A task adds its tests as tests/test_<name>.sh.
cd "$(dirname "$0")/.." || exit 1
pass=0
fail=0
check() {
  if eval "$2"; then pass=$((pass + 1)); else fail=$((fail + 1)); echo "FAIL: $1"; fi
}
TALLY_STORE="$(pwd)/tests/.store.$$"
export TALLY_STORE
rm -f "$TALLY_STORE"
check "show on an empty store prints nothing" '[ -z "$(sh src/tally.sh show)" ]'
sh src/tally.sh add apples
check "add creates a counter at one" '[ "$(sh src/tally.sh show)" = "apples 1" ]'
sh src/tally.sh add apples
check "add counts up" '[ "$(sh src/tally.sh show)" = "apples 2" ]'
sh src/tally.sh add pears
check "show prints every counter" '[ "$(sh src/tally.sh show | wc -l | tr -d " ")" -eq 2 ]'
for t in tests/test_*.sh; do
  if [ -f "$t" ]; then rm -f "$TALLY_STORE"; . "./$t"; fi
done
rm -f "$TALLY_STORE"
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
