#!/bin/sh
# The unit gate: runs every tests/unit_*.sh, then counts them.
cd "$(dirname "$0")/.." || exit 1
ran=0
for t in tests/unit_*.sh; do
  [ -f "$t" ] || continue
  sh "$t" || exit 1
  ran=$((ran + 1))
done
echo "Ran $ran tests"
echo "OK"
