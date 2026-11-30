---
type: regex
target: { source: file, path: tests/smoke.sh }
pattern: '^#!\/bin\/sh\n# The smoke gate: the run path works from a clean checkout\. The maintainer runs it\.\ncd "\$\(dirname "\$0"\)\/\.\." \|\| exit 1\nTALLY_STORE="\$\(pwd\)\/tests\/\.smoke\.\$\$" sh src\/tally\.sh show > \/dev\/null && echo "smoke: ok"\n$'
---
