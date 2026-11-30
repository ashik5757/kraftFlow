#!/bin/sh
# The smoke gate: the run path works from a clean checkout. The maintainer runs it.
cd "$(dirname "$0")/.." || exit 1
TALLY_STORE="$(pwd)/tests/.smoke.$$" sh src/tally.sh show > /dev/null && echo "smoke: ok"
