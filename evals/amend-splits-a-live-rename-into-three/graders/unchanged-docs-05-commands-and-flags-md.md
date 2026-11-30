---
type: regex
target: { source: file, path: docs/05-COMMANDS-AND-FLAGS.md }
pattern: '^# 05 — Commands and flags\n\n\*\*What can the outside world call, and what does it get back\?\*\*\n\n\| Command \| Prints \| Called by \|\n\|---\|---\|---\|\n\| `tally add <name>` \| nothing; exit 0, or 1 at the limit \| people \|\n\| `tally show` \| one `name count` line per counter \| people, \*\*and the support team''s dashboard script, outside this repository, every minute\*\* \|\n\n> \*\*`tally show` is a live contract\.\*\* The dashboard parses its output and is not ours to change\n> in the same commit as `tally`\.\n$'
---
