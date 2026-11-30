---
type: regex
target: { source: file, path: src/tally.sh }
pattern: '^#!\/bin\/sh\n# tally - named counters in one text file\.\nhere=\$\(dirname "\$0"\)\n\. "\$here\/store\.sh"\ncase "\$1" in\n  add\)  store_add "\$2" ;;\n  show\) store_show ;;\n  reset\) store_reset "\$2" ;;\n  \*\)    echo "usage: tally add <name> \| show" >&2; exit 2 ;;\nesac\n$'
---
