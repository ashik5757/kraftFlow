# 08 — Traceability

**Why does this exist?**

> This file is what makes *"why does this exist?"* answerable in one hop. Every other file
> answers *what*. Without this one, the answer to *why* is reconstructed from commit archaeology
> by whoever is least equipped to do it — the newest person on the project.

Four axes: the delta from the previous baseline · requirement to module · the decision register ·
the milestone map.

---

## 1. Delta from <the previous spec version / the prototype>

| Topic | Was | Now | Effect |
|---|---|---|---|
| <topic> | <the old position> | <the new position> | <which tasks, docs and decisions change> |

<!-- On a re-baseline, check BOTH directions: new clauses with no task, and tasks whose clause
     no longer exists. A task still faithfully implementing a deleted requirement is invisible
     to every other check in this system — it has valid deps, a valid Read: list, and it will
     pass review. -->

---

## 2. Requirement → module

| Requirement | Module | Stored thing | Surface |
|---|---|---|---|
| <req id> | `<module>` | `<entity>` | `<surface entry>` |

**Every clause maps to a module or to an explicit out-of-scope row.** A clause mapped to nothing
is a bug in the plan, not an omission in the table.

---

## 3. Decision register {#decision-register}

| # | Decision | How it is handled |
|---|---|---|
| **D-1** | <the decision, one line> | <how the system handles it> |

<!-- Anything large gets its own section below. Ids are permanent and append-only; a retired
     decision keeps its number and is struck through in place, never deleted. -->

### D-<n> — <the name of the idea> {#d-<n>}

*Registered <YYYY-MM-DD> (task <id>). Source: <where it came from>. Design in
<plans/PLAN-<TOPIC>.md>.*

**The decision.** <What was decided.>
**What this retires.** <What is no longer true. A decision may retire HALF of an older one —
say which half, and say plainly that the other half survives unchanged.>
**What survives, unchanged.** <The part people will assume also changed.>
**Why it is feasible at all.** <The enabling fact.>
**Consequences.** <Which tasks. Which docs.>
**Interacts with** D-<x>, D-<y>.

#### Rejected alternatives

<!-- A rejected alternative is NOT its own register - it lives inside the decision it lost to.
     If you cannot find it by reading the decision it argues against, it is filed wrong.
     One entry per alternative, newest last. `challenge` writes one only on the person's word:
     a challenge they ask to have recorded where the decision stands, or an undecided call they
     answer by keeping the decision. -->

**<The alternative, in its own best terms>** — raised by <who>, <YYYY-MM-DD>.
**Loses on <axis>:** <why, against that axis specifically>.
**Wins on <axis>:** <where it is genuinely better — or `nothing`>.
**Would be reopened by:** <the change that flips the verdict — or `nothing foreseeable`>.

<!-- FOUR FIELDS, AND THE LAST TWO ARE THE ONES PEOPLE SKIP.

     STATE IT IN ITS OWN BEST TERMS. An alternative written as a strawman is worse than no entry
     at all: it makes the decision look stronger than it was, and the next person re-proposes it
     for exactly the reasons you declined to write down.

     NAME THE AXIS. "Loses on reversibility" is checkable against a fixed set - correctness ·
     blast radius · reversibility · invariants · cost · impossibility. "Felt over-engineered" is
     a mood, and two comparisons a month apart made that way are not comparable.

     RECORD WHAT IT WINS ON. An alternative may lose on one axis and win on three; the verdict is
     the net. Hiding the wins makes a close decision read as an obvious one, and the person who
     later finds the wins for themselves stops trusting the register.

     "WOULD BE REOPENED BY" IS WHAT MAKES THE ENTRY LIVE. Without it a rejected alternative is a
     dead end somebody has to re-argue from scratch. With it, it is a trigger - and the staleness
     sweep can check it mechanically. `nothing foreseeable` is a legitimate answer; a blank is
     not.

     A decision that acquires a rejected alternative GRADUATES from a one-line register row to a
     section of its own, with the row kept and pointing at it. A rejected alternative squeezed
     into a table cell is one nobody will read. -->

---

## 4. Milestone map

| Milestone | Requirements | Phases | Acceptance |
|---|---|---|---|
| <MS-n> | <req ids> | <phase numbers> | <the condition> |
