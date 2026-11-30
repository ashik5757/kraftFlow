# The store: one `name count` per line, in $TALLY_STORE or tally.txt.
STORE=${TALLY_STORE:-tally.txt}
MAX_COUNTERS=100

store_show() {
  [ -f "$STORE" ] && cat "$STORE"
  return 0
}

store_add() {
  [ -n "$1" ] || { echo "tally: a counter needs a name" >&2; return 2; }
  touch "$STORE"
  if grep -q "^$1 " "$STORE"; then
    awk -v n="$1" '$1 == n { $2 = $2 + 1 } { print }' "$STORE" > "$STORE.tmp"
  else
    if [ "$(wc -l < "$STORE" | tr -d ' ')" -ge "$MAX_COUNTERS" ]; then
      echo "tally: the store holds $MAX_COUNTERS counters already" >&2
      return 1
    fi
    { cat "$STORE"; echo "$1 1"; } > "$STORE.tmp"
  fi
  mv "$STORE.tmp" "$STORE"
}
