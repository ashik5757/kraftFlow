# 11 — External contracts

**What is the contract with the thing we do not control?**

**The boundary: <the thing we do not control — a vendor's API, a device, another team's
service>.** <PROJECT> <what it does across the boundary, in one sentence>. This file is what we
rely on and what breaks if it moves; <the thing's own documentation> stays on the ladder in
[00](00-README.md), and is what to read when bytes matter.

<!-- This file exists when the project relies on something it does not own. With nothing, 00's
     row reads — and the number stays free, never reused. This is the external boundary, never
     the signed scope boundary: the two share a word and nothing else.

     DISTIL, DO NOT LINK. The vendor's documentation answers "what can this thing do?". This
     file answers "what do we rely on, and what breaks if it changes?" - a much smaller document,
     and one no vendor will ever write for you. Write only the part of the contract this project
     uses, and date what you read: a fact here is evidence about the day it was read.

     MORE THAN ONE BOUNDARY? Give each its own `## <boundary>`, holding that boundary's sections
     one level down - what we rely on, the contract, its own rules, the field map, the ground
     truth - and keep one `## Rules for consuming it` for the rules that hold across all of them.
     A Boundary column in every table would interleave two contracts in one set of sections. -->

---

## What we rely on

<!-- One row per fact the code or the plan depends on. `If it changes` says what breaks HERE,
     and whether loudly or silently - a silent break is the row that needs a check most.
     `Checked by` names the test or gate that would notice, or says "nothing yet" out loud:
     a blank reads as checked. -->

| We rely on | If it changes | Checked by |
|---|---|---|
| **<the fact>** | <what breaks here — loudly or silently> | <the test or gate, or **nothing yet**> |

---

## The contract, as we use it

<!-- EVERY SECTION BELOW STAYS. One that does not apply to this boundary says so in a line -
     "— not applicable: <why>" - and is never silently dropped: a reader must never wonder
     whether a part of the contract was considered and dismissed, or simply forgotten. -->

### Identity and addressing

<How the thing is reached, and how each side is named to the other — the base address per
environment, the account or tenant, what identifies a resource.>

### Route or topic tree

<The paths, topics or channels this project uses — only those, as a tree.>

```
<root>
├── <route or topic>
└── <route or topic>
```

### Message envelope

<The shape every message shares — the wrapper, its headers, the correlation id, the version
field — stated once here, never per message.>

### Inbound catalogue

| Message | Arrives when | What we do with it |
|---|---|---|
| `<message>` | <the trigger on their side> | <our handling, and where it is built> |

### Enums and flags

| Field | Values | A value we have never seen |
|---|---|---|
| `<field>` | `<value>` · `<value>` | <what we do — refuse, map to unknown, or pass through> |

### The time model

<!-- The section most often skipped and most often wrong. Whose clock stamps a message, in what
     unit and zone, what order delivery guarantees, and whether a message's origin time and its
     arrival time are kept apart. -->

<Whose clock · the unit and zone · the ordering guarantee · origin time versus arrival time.>

### Outbound commands

| Command | We send it when | What comes back | Safe to repeat? |
|---|---|---|---|
| `<command>` | <the trigger on our side> | <the response, and the failure shape> | <yes — <the key> / no — <why>> |

### Security

<What we present, what it can reach, where the credential lives, and how it is rotated. A
credential that can reach further than this project needs is a cost: name it here.>

### Availability behaviour

<What the thing does when it is slow, down or rate-limiting us — and what we do then.>

---

## Rules for consuming it

<!-- The non-negotiable rules a task here must follow, recapped from everything above. Each is a
     rule, not a description, with what breaks if it is broken. Keep the last one in every
     project. -->

1. **<rule>** — <what breaks if it is broken>.
2. **<rule>** — <what breaks if it is broken>.
3. **A change on their side lands here first**, in the same change as the code that follows it —
   a stale fact here reads as checked, which is worse than not having it.

---

## Their field → our model

| Their field | Our model | Conversion |
|---|---|---|
| `<their.field>` | `<our entity.field>` | <unit, zone, enum mapping — or **none**> |

---

## Ground truth

<!-- Where to read when bytes matter. Vendored means copied into this repository at a known
     version; a link alone is a page that can change under you. -->

| Source | Version, or the date it was read | Where |
|---|---|---|
| <the specification, schema or SDK> | <version / YYYY-MM-DD> | <the vendored path, or the URL> |
