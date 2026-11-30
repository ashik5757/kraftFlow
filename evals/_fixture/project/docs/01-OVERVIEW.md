# 01 — Overview

**What are we building, at what scope, in whose words?**

## 1. What we are building

**`tally` keeps named counters in one text file.** `tally add <name>` adds one to a counter,
creating it at one; `tally show` prints every counter. It is two POSIX shell files and needs
nothing installed.

**Not in scope:** sharing a store between machines, or more than one person writing at once.

---

## 2. Milestones {#2-milestones}

| Milestone | Delivers | Accepted when |
|---|---|---|
| **MS-1** | add, show, reset and remove a counter | each command works on an empty store and a full one |

**Scope boundary:** none signed — `v1` is the whole plan.

---

## 3. Scope adjustments

None since the plan was written.

---

## 4. Terminology

### 4.1 Vocabulary lock — 5 nouns {#vocabulary-lock}

| Term | Locked meaning | What it is **not** |
|---|---|---|
| **Counter** | One name and its count — a line in the store. | **Not** a process or a timer. |
| **Count** | The whole number a counter holds, never below zero. | **Not** a total. |
| **Store** | `tally.txt` — the one file every counter lives in. | **Not** a database. |
| **Total** | The sum of every count in the store. | **Not** a counter. |
| **Command** | One word after `tally` on the command line. | **Not** a flag. |

---

## 5. Technology stack

| Layer | Technology | Why |
|---|---|---|
| CLI | POSIX `sh` | Runs anywhere with a shell; nothing to install. |
| Store | a text file, `name count` per line | Readable, diffable, and editable with any tool. |

---

## 6. Non-functional requirements {#6-non-functional-requirements}

| ID | Requirement | Where enforced |
|---|---|---|
| **NFR-1** | **A count never goes below zero.** | `src/store.sh`, on every write. |
| **NFR-2** | **A write never leaves the store half-written.** | `src/store.sh` writes the whole file at once. |

---

## 7. Design targets and assumptions {#7-design-targets-and-assumptions}

- **The store holds at most 100 counters.** `tally add` refuses the 101st, naming the limit.
- **One person writes at a time.**
