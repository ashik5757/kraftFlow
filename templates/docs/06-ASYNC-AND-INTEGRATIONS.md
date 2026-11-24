# 06 — <ASYNC-AND-INTEGRATIONS | DATA-FETCHING | SUBPROCESSES-AND-IO | SIDE-EFFECTS | ORCHESTRATION>

**What happens off the main path, and what invariants hold?**

---

## 1. Transports

<What carries work off the main path: queues, topics, schedulers, streams, subprocesses. For
each: what it guarantees, and what it does not.>

---

## 2. Job catalogue

### Event-driven

| Job | Trigger | What it does | Idempotency |
|---|---|---|---|
| `<job>` | <the event> | <one line> | <the key, and what a repeat does> |

### Scheduled

| Job | Schedule | What it does | Idempotency |
|---|---|---|---|
| `<job>` | <when> | <one line> | <the key, and what a repeat does> |

---

## 3. Third-party calls

| Service | Called for | Timeout | On failure | Retry |
|---|---|---|---|---|
| <service> | <what> | <how long> | <what happens — and whether it is silent> | <policy> |

---

## 4. Data lifecycle

<What is retained, for how long, and what deletes it.>

---

## 5. Correctness invariants {#invariants}

<!-- THE section to get right. Around ten one-line rules, each DIRECTLY ASSERTABLE BY A TEST.
     Not prose about correctness — assertions.

     This list is load-bearing beyond this file: deferral compounding (two separately
     acceptable gaps that together break one guarantee) is detected by checking which
     invariant each deferral touches. Without a named invariant set it cannot be detected
     mechanically at all — only noticed by someone who happens to hold both gaps in mind. -->

1. **<Invariant>.** <The one-line rule, stated so a test could assert it.>
2. **<Invariant>.** <...>
3. …

---

## 6. Observability

| Signal | What it tells you | Alert when |
|---|---|---|
| <metric> | <the question it answers> | <the condition, with its number> |

<!-- A metric with no alert condition is a dashboard nobody opens. -->
