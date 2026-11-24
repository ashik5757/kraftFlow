# 05 — <API-ENDPOINTS | ROUTES-AND-SCREENS | COMMANDS-AND-FLAGS | PUBLIC-API | SOURCES-AND-SINKS>

**What can the outside world call, and what does it get back?**

---

## Conventions

<!-- Pre-filled and longer than people expect. A consumer integrates against these ONCE;
     repeating them per row guarantees the copies drift, and the drifted copy is what
     somebody codes against. -->

| Convention | This project |
|---|---|
| **Base path / entry point** | <where the surface starts> |
| **Versioning** | <how a breaking change is expressed> |
| **Authentication** | <what a caller presents, and where> |
| **Format** | <the wire format> |
| **Timestamp unit** | <seconds / milliseconds / ISO-8601 — the single most common integration bug> |
| **Pagination envelope** | <the exact shape returned> |
| **Filtering** | <the parameter convention> |
| **Sorting** | <the parameter convention, and the default order> |
| **Idempotency** | <the key a caller supplies, and what a repeat returns> |
| **Error envelope** | <the exact shape of an error, every time> |
| **Status codes** | <which code means what here, including the one people get wrong> |
| **Realtime** | <channels, or `— n/a: <why>`> |
| **Async commands** | <what an accepted-but-not-done response looks like> |

---

## `<module group>`

| <Method> | <Path / command / export> | Purpose | Notes |
|---|---|---|---|
| `<verb>` | `<path>` | <what it does> | <the behavioural rule; **the task id that changed it**> |

<!-- The Notes cell carrying the task id is what makes a surface's history traceable without
     reading the changelog end to end. -->

---

## <Realtime channels | Exit codes | Stability>

<!-- Keep the slot even when it does not apply, filled with "— n/a: <why>".
     Stub-with-reason beats absence: a reader must never wonder whether this was considered
     and dismissed, or simply forgotten. -->

| <Channel / code / symbol> | <Meaning> |
|---|---|
| <...> | <...> |

---

## Coverage against `03`

| Module | Surface | Note |
|---|---|---|
| `<module>` | <its entries above> | <or **none**, with the reason> |
