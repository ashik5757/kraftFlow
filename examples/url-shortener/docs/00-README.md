# 00 — README

**How do I read this plan, and what is authoritative?**

**This directory is the authoritative build plan for `shrt`.** Where anything else disagrees
with it, this plan wins, and the disagreement is a defect fixed in the same change.

> **Baseline.** No upstream spec. [`01-OVERVIEW.md`](01-OVERVIEW.md) **is** the spec of record —
> this plan came out of a conversation.

**Not authoritative:** the host's documentation. It says what the host accepts; it has no opinion
about what `shrt` should emit.

---

## The source-of-truth ladder

```
1. docs/ (this plan)        <- wins over everything below
2. the code in this repo    <- where it disagrees with the plan, the plan wins
3. the host's redirect-file documentation
```

`temp/` is scratch and is **never** authoritative — nothing in it may appear in a `Read:` list.

<!-- No authority register: this plan was written before the code, so the ladder is already true
     on day one. A register whose every row reads "not applicable" teaches readers to skip the
     one table that would have mattered on a live system. -->

---

## Legends {#legends}

**The five states are locked; their glyphs are a preference.** This block is both the human
legend and the parser's configuration — **there is no second place a mark is defined.**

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
layout: 1.2             # the shape this plan set is written in — doctor reads it
```

| State | Glyph | Means |
|---|:---:|---|
| `todo` | `[ ]` | not started |
| `active` | `[~]` | in progress |
| `unverified` | `[?]` | implemented; one or more gates still outstanding |
| `done` | `[x]` | verified complete |
| `cancelled` | `[-]` | withdrawn; **the number stays burned** |

**There is no blocked state** — blocked is computed from `Deps:`, so it can never be stale.
**Question statuses:** ⭐ default · ⏳ confirm · ✅ resolved — **three, not seven**, because *a
mark this plan does not use is not a mark of this plan.* **Scope tags:** `v1` only.

---

## How to read this plan {#the-set}

**Numbers are identity. A number never renumbers.** Six files exist; the other ten are listed
because *the table is the contract for what belongs where* — each names the section it is folded
into, the trigger it waits for, or why it never will, so a reader never wonders whether a concern
was dismissed or forgotten.

| # | File | The one question it answers | Here? |
|---|---|---|---|
| 00 | `README.md` | How do I read this plan, and what is authoritative? | ● this file |
| 01 | [`OVERVIEW.md`](01-OVERVIEW.md) | What are we building, at what scope, in whose words? | ● |
| 02 | `ARCHITECTURE.md` | What are the parts and which way do dependencies flow? | — n/a: one binary, one file, one map |
| 03 | `MODULES.md` | Which requirement lives in which module, and who owns each table? | — n/a: no tables, so no owners |
| 04 | `CONFIG-AND-STATE.md` | What is stored, field by field, and *why that shape*? | ○ on first need; the store is three fields today |
| 05 | `COMMANDS-AND-FLAGS.md` | What can the outside world call, and what does it get back? | ○ on first need; four commands today |
| 06 | `SUBPROCESSES-AND-IO.md` | What happens off the main path, and what invariants hold? | ○ on first need; its first invariant is the store's whole-file rewrite — no write leaves it half-written |
| 07 | `PERMISSIONS-AND-SAFETY.md` | Who may do what, and what is audited? | — n/a: no actors; the host token is the only secret |
| 08 | `TRACEABILITY.md` | Why does this exist? | ▸ folded into [10](10-PROGRESS-TRACKER.md#decision-register) |
| 09 | `OPEN-QUESTIONS.md` | What is undecided, and what do we do meanwhile? | ▸ folded into [10](10-PROGRESS-TRACKER.md#open-questions) |
| 10 | [`PROGRESS-TRACKER.md`](10-PROGRESS-TRACKER.md) | **★** What is the build order, what is done, what is next? | ● |
| 11 | [`EXTERNAL-CONTRACTS.md`](11-EXTERNAL-CONTRACTS.md) | What is the contract with the thing we do not control? | ● |
| 12 | `AMENDMENTS.md` | How has the plan changed since it was written? | ▸ folded into [10](10-PROGRESS-TRACKER.md#amendments) |
| 13 | [`DEFERRALS.md`](13-DEFERRALS.md) | What did we knowingly not do, and what does that cost? | ● |
| 14 | `ROLES.md` | Who reads this plan, and what does each need? | ○ past about four reader-roles; one today, [below](#roles) |
| 15 | [`DEPLOYMENT.md`](15-DEPLOYMENT.md) | Where does this run, and how does it get there? | ● |

● created · ○ created when its trigger fires · ▸ folded into `10` by choice · — not applicable

**04–07 take their titles from the CLI column** of the retitling table, not the backend one.
*The number is fixed; the title is not.*

`08`, `09` and `12` are folded into `10` by choice — [D-3](10-PROGRESS-TRACKER.md#decision-register)
says why — and `13` is never folded. Creating a file when its trigger fires is ordinary work
under a task; **moving anything that already has an anchor — unfolding a register, or lifting the
role table into `14` — is an amendment.** One exception: a section `/kf:bootstrap --restructure`
moves out of a numbered file it reshapes, whose old address that file still forwards.

---

## Who reads this plan {#roles}

### Role: `maintainer` {#role-maintainer}
**Owns.** `shrt`, the store, the published map.
**Consumes.** The static host — its redirect syntax and its upload call, distilled in [11](11-EXTERNAL-CONTRACTS.md).
**Reads, in order.** [01 §4.1](01-OVERVIEW.md#vocabulary-lock) → [10](10-PROGRESS-TRACKER.md) →
[15](15-DEPLOYMENT.md) before any publish.
**Never needs.** The host's build plugins, edge functions or DNS guide — `shrt` touches none.
**Vocabulary.** Says *short link* in conversation for the lock's **link**; the lock wins in writing.
**Cares about.** Whether a code can point at the wrong target, and whether a bad publish undoes.

---

## Guiding principles — hard rules {#principles}

1. **The store is the only truth about links** — a hand-edited map is overwritten without
   warning on the next publish.
2. **A code is never reused** — freeing one makes every old link silently point somewhere new.
3. **Never publish without rendering** — a stale `build/` ships yesterday's store, silently.
4. **Secrets never enter the repository** — the token comes from the environment.
5. **Never flip a box without an as-built note**: what was built, the test count, and in bold
   what was left out with its `DEF-#`.
6. **Never answer a design question silently** — it becomes a `D-#`, or a ⭐-defaulted question.
7. **Never fix a past task by editing its line** — `Fix (corrects N.M)` for a defect,
   `Revise (supersedes N.M)` for a moved requirement.
8. **Every task carries a `Read:` list** — one that cannot be picked up cold has to be explained,
   and the explanation is written down nowhere.

---

**Status.** Build order and every task: [10-PROGRESS-TRACKER.md](10-PROGRESS-TRACKER.md).
Known gaps and what they cost: [13-DEFERRALS.md](13-DEFERRALS.md).
