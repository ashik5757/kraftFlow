# 02 — Architecture

**What are the parts, and which way do dependencies flow?**

---

## 1. The tiers

```
<ASCII box diagram. Draw the latency budget on each arrow:

   [ client ] --- <= 200 ms ---> [ surface ] --- <= 2 s ---> [ store ]
>
```

> **Golden rule.** <One sentence that, if followed, keeps this architecture intact.>

---

## 2. Module inventory

<!-- Grouped by layer, not alphabetically. The grouping is the information. -->

### <Layer: foundation / configuration / domain / consumers>

| Module | Owns | Responsibilities | Tag |
|---|---|---|---|
| `<module>` | <the capability **and** its stored data> | <one line> | <scope tag> |

### 2.1 Dependency direction

```
<A stack diagram, lowest layer at the bottom, with arrows pointing the one legal way:

   consumers      ^
   domain         |  may import downward only
   configuration  |
   foundation     |
>
```

**<A prose sentence naming exactly who may import whom>**, because a diagram alone is
interpreted and a sentence is not.

---

## 3. Files within each module

<!-- The fixed per-module file list. Keeping it fixed is what makes a module navigable without
     opening it. -->

```
<module>/
├── <file>        # <what belongs here, and what does not>
└── <file>        # <...>
```

---

## 4. Service-layer conventions

- <naming convention that makes the read/write split visible in the name>
- <signature convention>
- <transaction rule: where a transaction begins and ends>
- <the rule about where writes may and may not happen>

---

## 5. The hot path {#hot-path}

<!-- Pseudo-code as NUMBERED STEPS in a fenced block, then say which steps are inside the
     budget. A latency budget with no step boundary is a number nobody can act on. -->

```
1. <step>
2. <step>
...
n. <step>
```

**Steps 1–<n> are inside the <X> budget.** Steps <n+1>+ are deferred past the response and
<how they are carried — a queue, a job, a later request>.

---

## 6. The inverse path

<The path back out: how a result, an update or a notification reaches the consumer.>

<!-- If an entry point changes but the pipeline does not, SAY SO:
     "every rule below is unchanged; only the entry point differs."
     Readers assume a new entry point means new rules and will re-derive all of them. -->

---

## 7. Deployment shape

<The exact list of things that run, and what each one is. Kept consistent with 15-DEPLOYMENT.>
