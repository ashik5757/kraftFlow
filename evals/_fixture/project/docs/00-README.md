# 00 — README

**How do I read this plan, and what is authoritative?**

**This directory is the authoritative build plan for `tally`.** Where anything else disagrees
with it, this plan wins, and the disagreement is a defect fixed in the same change.

> **Baseline.** No upstream spec. [`01-OVERVIEW.md`](01-OVERVIEW.md) **is** the spec of record.

---

## The source-of-truth ladder

```
1. docs/ (this plan)        <- wins over everything below
2. the code in this repo    <- where it disagrees with the plan, the plan wins
```

`temp/` is scratch and is **never** authoritative.

---

## Legends {#legends}

**The five states are locked; their glyphs are a preference.** This block is both the human
legend and the parser's configuration.

```yaml
glyphs:
  theme: ascii          # ascii (default) | emoji — box states only
  states:
    todo:       "[ ]"
    active:     "[~]"
    unverified: "[?]"
    done:       "[x]"
    cancelled:  "[-]"
  questions:            # declared, not themed
    default:    "⭐"
    confirm:    "⏳"
    resolved:   "✅"
  scopes: [v1]
```

| State | Glyph | Means |
|---|:---:|---|
| `todo` | `[ ]` | not started |
| `active` | `[~]` | in progress |
| `unverified` | `[?]` | implemented; one or more gates still outstanding |
| `done` | `[x]` | verified complete |
| `cancelled` | `[-]` | withdrawn; **the number stays burned** |

**Question statuses:** ⭐ default · ⏳ confirm · ✅ resolved. **Scope tags:** `v1` only.

---

## How to read this plan {#the-set}

**Numbers are identity. A number never renumbers.**

| # | File | The one question it answers | Here? |
|---|---|---|---|
| 00 | `README.md` | How do I read this plan, and what is authoritative? | ● this file |
| 01 | [`OVERVIEW.md`](01-OVERVIEW.md) | What are we building, at what scope, in whose words? | ● |
| 02 | `ARCHITECTURE.md` | What are the parts and which way do dependencies flow? | — n/a: two shell files |
| 03 | `MODULES.md` | Which requirement lives in which module, and who owns each table? | — n/a: no tables, so no owners |
| 04 | `CONFIG-AND-STATE.md` | What is stored, field by field, and *why that shape*? | ○ on first need; the store is two fields a line today |
| 05 | `COMMANDS-AND-FLAGS.md` | What can the outside world call, and what does it get back? | ○ on first need; two commands today |
| 06 | `SUBPROCESSES-AND-IO.md` | What happens off the main path, and what invariants hold? | — n/a: nothing runs off the main path |
| 07 | `PERMISSIONS-AND-SAFETY.md` | Who may do what, and what is audited? | — n/a: one user, no secrets |
| 08 | `TRACEABILITY.md` | Why does this exist? | ▸ folded into [10](10-PROGRESS-TRACKER.md#decision-register) |
| 09 | `OPEN-QUESTIONS.md` | What is undecided, and what do we do meanwhile? | ▸ folded into [10](10-PROGRESS-TRACKER.md#open-questions) |
| 10 | [`PROGRESS-TRACKER.md`](10-PROGRESS-TRACKER.md) | **★** What is the build order, what is done, what is next? | ● |
| 11 | `EXTERNAL-CONTRACTS.md` | What is the contract with the thing we do not control? | — n/a: nothing outside this repository |
| 12 | `AMENDMENTS.md` | How has the plan changed since it was written? | ▸ folded into [10](10-PROGRESS-TRACKER.md#amendments) |
| 13 | [`DEFERRALS.md`](13-DEFERRALS.md) | What did we knowingly not do, and what does that cost? | ● |
| 14 | `ROLES.md` | Who reads this plan, and what does each need? | ○ past about four reader-roles; one today, [below](#roles) |
| 15 | [`DEPLOYMENT.md`](15-DEPLOYMENT.md) | Where does this run, and how does it get there? | ● |

● created · ○ created when its trigger fires · ▸ folded into `10` by choice · — not applicable

---

## Who reads this plan {#roles}

### Role: `maintainer` {#role-maintainer}
**Owns.** `tally`, the store, the plan.
**Consumes.** Nothing outside this repository.
**Reads, in order.** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) → [10](10-PROGRESS-TRACKER.md).
**Never needs.** A deploy guide — `tally` runs where it is copied.
**Vocabulary.** Says *count* for the lock's **counter** in conversation; the lock wins in writing.
**Cares about.** Whether a count can ever be wrong.

---

## Guiding principles — hard rules {#principles}

1. **The store is the only truth about counts.**
2. **A count never goes below zero.**
3. **Never flip a box without an as-built note**: what was built, the test count, and in bold
   what was left out with its `DEF-#`.
4. **Never answer a design question silently** — it becomes a `D-#`, or a ⭐-defaulted question.
5. **Never fix a past task by editing its line** — `Fix (corrects N.M)` for a defect,
   `Revise (supersedes N.M)` for a moved requirement.

---

**Status.** Build order and every task: [10-PROGRESS-TRACKER.md](10-PROGRESS-TRACKER.md).
