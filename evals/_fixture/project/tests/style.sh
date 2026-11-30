#!/bin/sh
# The style gate, advisory: no line under src/ longer than 100 characters.
cd "$(dirname "$0")/.." || exit 1
long=$(awk 'length > 100 { print FILENAME ":" FNR }' src/*.sh)
if [ -z "$long" ]; then echo "style: clean"; exit 0; fi
echo "style: lines over 100 characters:"
echo "$long"
exit 1
