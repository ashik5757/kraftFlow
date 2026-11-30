---
type: regex
target: { source: file, path: tests/style.sh }
pattern: '^#!\/bin\/sh\n# The style gate, advisory: no line under src\/ longer than 100 characters\.\ncd "\$\(dirname "\$0"\)\/\.\." \|\| exit 1\nlong=\$\(awk ''length > 100 \{ print FILENAME ":" FNR \}'' src\/\*\.sh\)\nif \[ -z "\$long" \]; then echo "style: clean"; exit 0; fi\necho "style: lines over 100 characters:"\necho "\$long"\nexit 1\n$'
---
