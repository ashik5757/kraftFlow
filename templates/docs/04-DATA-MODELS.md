# 04 — <DATA-MODELS | STATE-AND-TYPES | CONFIG-AND-STATE | TYPES-AND-CONTRACTS | SCHEMAS-AND-LINEAGE>

**What is stored, field by field, and *why that shape*?**

---

## Conventions

<!-- Pre-filled with the decisions every project of this shape must take. Answer each one;
     deleting a row is not an option, because a convention nobody declared is one everybody
     assumes differently. This block is what keeps the per-entity tables short. -->

| Convention | This project |
|---|---|
| **Base shape** | <what every stored entity carries: id kind, created/updated, soft-delete or not> |
| **Delete policy — across a boundary** | <blocked / restricted — a delete across a module boundary should be a refusal, not a cascade> |
| **Delete policy — within an aggregate** | <cascade / restricted> |
| **Optional attribution** | <what happens to a reference when the referenced thing goes away> |
| **Cross-module traversal** | <the depth limit, and what to do instead> |
| **Identity key** | <what uniquely identifies an entity from outside> |
| **Dedup key** | <the one key per inbound channel, enforced by a constraint as the last defence> |
| **Time semantics** | <origin time versus arrival time; the stored unit; the timezone rule> |
| **Naming** | <the convention that makes a field's role readable from its name> |

**Key legend:** `PK` primary · `FK→X` reference to X · `U` unique · `UT` unique together ·
`IX` indexed · `N` nullable

---

## `<module>`

### `<Entity>` {#<entity>}

| Field | Type | Notes |
|---|---|---|
| `<field>` | `<type>` `<key legend>` | <the rule, not the restatement of the type> |

<!-- The rationale blockquotes below are the real value of this file. Use the kinds that apply;
     delete the rest. Tables carry facts, blockquotes carry argument — never the reverse. -->

> **Why this shape and not the obvious one.** <The obvious shape is what a reader will otherwise
> assume was overlooked. Name it, then say why it loses.>

> **Who may write this.** <The single writer.> **If a second writer appears, <what breaks>.**

> **What `NULL` means here.** <The unattributed bucket / all-of-that-dimension / not-yet. Never
> left to inference, because every reader infers differently.>

> **What was removed, and why removing beats nulling.** <Keeping a column as a cache leaves two
> things answering one question, with the wrong one easier to read. Removing it makes the
> ambiguity impossible by construction rather than by discipline.>

> ⚠ **Latent: <the defect>.** <What is wrong today, whether it fails silently, and the task id
> scheduled to fix it. A latent defect with no scheduled task is a shrug.>
