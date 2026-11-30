# FLOW-TIDYING

> **Status: Active** · 2026-11-21
>
> **Goal.** Tidy the commands around the counter.
> **Targets.** 2.1, 2.2 — reached when every one is done.
> **From.** the maintainer's own words.
>
> ---
>
> **Revision log** — newest appended, never rewritten.
> **Rev. 2026-11-21** — written: one flow, taking phase 2 whole.

---

## The flows, as chosen

| Flow | Takes |
|---|---|
| A — Tidying | phase 2 |

---

<!-- kf:generated:flows · tracker.py · 2026-11-21 -->

## Flows

### Flow A — Tidying

```
2.1 → 2.2
```

| Wave | Tasks | Together or in sequence, and why |
|---|---|---|
| 1 | 2.1 · 2.2 | in sequence — no Writes: on 2.1, 2.2 |

| Wave | Chunk | Tasks | Why they share context |
|---|---|---|---|
| 1 | 1 | 2.1 | on its own — shares context with no other open task here |
| 1 | 2 | 2.2 | on its own — shares context with no other open task here |

waits on: —

beyond the targets: —

### Coverage

Every open task the targets need is taken by a flow.

## Resolve first

| Blocker | Blocks | Recorded in |
|---|---|---|
| Q2 — Should `tally total` count a counter at zero? | 2.2 | [the tracker's open questions](../10-PROGRESS-TRACKER.md#q2) |
| `smoke` — a gate the person runs, when a phase closes | phase 2's close — Flow A | [the gate table](../10-PROGRESS-TRACKER.md#gate-table) |

## How the flows were computed

- **The target set** — 2.1, 2.2, and every open task they depends on, transitively: 2 in all.
- **Members** — 2 over 1 flow(s), 0 done and marked ✓. The waves, chunks and arrows are computed over every member as though none were done, so a box flipping changes a mark and never the layout; what a run dispatches is `tracker.py wave`'s, over open tasks.
- **Waves** — 1 layer(s) deep by `Deps:` among the members; each wave is what can start once the waves before it are done, cut into chunks by the one function `wave` uses.
- **Writes:** declared on 0 of 2 member(s); two chunks run together only where every member's is declared and disjoint.
- **No event** — the goal names none, so no deferral is listed to resolve first.

<!-- /kf:generated:flows -->
