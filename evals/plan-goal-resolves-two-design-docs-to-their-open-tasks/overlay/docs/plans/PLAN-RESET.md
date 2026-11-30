# PLAN-RESET

> **Status: Active** · 2026-11-21
>
> **The scenario.** A counter that has run past what it measures can only be removed and added
> again, which loses its place in the store's order.
>
> **The short answer.** `tally reset <name>` sets one counter back to zero where it stands.
>
> **What does not change.** The store's format, and `add` and `show`.

---

## 1. Requirements {#requirements}

- `tally reset <name>` sets that counter to `0` and keeps its line where it is.
- A name the store does not hold is refused, and the store is left as it was.
