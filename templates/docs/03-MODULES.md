# 03 — Modules

**Which requirement lives in which module, and who owns each stored thing?**

---

<!-- One section per module, keyed by the requirement document's own module code where there
     is one. Services: the ACTUAL function names, not a description of them. -->

## `<module>` <scope tag> {#<module>}

**Purpose.** <One line. If the source requirement says something damning about this area, quote
it — the quote is more useful than a paraphrase.>

**Responsibilities.**
- <what this module is accountable for>
- <...>

**Services.**
- `<actual_function_name>(...)` — <what it does>
- `<actual_function_name>(...)` — <...>

**Enforces.** <requirement ids> — <what each means concretely here, not just the id>

**Does not.** <what a reader might reasonably expect here and will not find, and where it lives
instead>

---

## Ownership matrix

<!-- One row per stored entity. This is the thing that stops two modules writing one table.
     A second name appearing in "Written by" is nearly always either a design error or an
     undocumented decision — and it is visible here at a glance. -->

| Stored thing | Owner | Written by | Read by |
|---|---|---|---|
| `<entity>` | `<module>` | `<module>` | `<module>`, `<module>` |

---

## Coverage

<!-- Both directions. A requirement mapped to nothing is a hole; a module enforcing nothing
     is either dead or undocumented. -->

| Requirement | Module | Note |
|---|---|---|
| <req id> | `<module>` | <or **out of scope**, with the reason> |
