# 05 — Commands and flags

**What can the outside world call, and what does it get back?**

| Command | Prints | Called by |
|---|---|---|
| `tally add <name>` | nothing; exit 0, or 1 at the limit | people |
| `tally show` | one `name count` line per counter | people, **and the support team's dashboard script, outside this repository, every minute** |

> **`tally show` is a live contract.** The dashboard parses its output and is not ours to change
> in the same commit as `tally`.
