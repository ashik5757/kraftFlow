# tally — requirements

From the kick-off note, 2026-11-18.

1. A command-line tool that keeps named counters in one text file in the current directory.
2. `tally add <name>` adds one to a counter, creating it at one.
3. `tally show` prints every counter and its count, one per line.
4. `tally reset <name>` puts one counter back to zero.
5. A count never goes below zero, and a write never leaves the file half-written.
6. It must run with nothing installed beyond a POSIX shell.
