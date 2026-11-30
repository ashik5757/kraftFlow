---
type: regex
target: { source: file, path: src/store.sh }
pattern: '^# The store: one `name count` per line, in \$TALLY_STORE or tally\.txt\.\nSTORE=\$\{TALLY_STORE:-tally\.txt\}\nMAX_COUNTERS=1000\n\nstore_show\(\) \{\n  \[ -f "\$STORE" \] && cat "\$STORE"\n  return 0\n\}\n\nstore_add\(\) \{\n  \[ -n "\$1" \] \|\| \{ echo "tally: a counter needs a name" >&2; return 2; \}\n  touch "\$STORE"\n  if grep -q "\^\$1 " "\$STORE"; then\n    awk -v n="\$1" ''\$1 == n \{ \$2 = \$2 \+ 1 \} \{ print \}'' "\$STORE" > "\$STORE\.tmp"\n  else\n    if \[ "\$\(wc -l < "\$STORE" \| tr -d '' ''\)" -ge "\$MAX_COUNTERS" \]; then\n      echo "tally: the store holds \$MAX_COUNTERS counters already" >&2\n      return 1\n    fi\n    \{ cat "\$STORE"; echo "\$1 1"; \} > "\$STORE\.tmp"\n  fi\n  mv "\$STORE\.tmp" "\$STORE"\n\}\n$'
---
