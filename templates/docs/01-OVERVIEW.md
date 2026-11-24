# 01 — Overview

**What are we building, at what scope, in whose words?**

---

## 1. What we are building

<One paragraph. What it is, who it is for, and what it replaces or enables.>

```
<An ASCII diagram of the end-to-end chain: where work enters, what it passes
 through, where it comes out. One screen, no more.>
```

---

## 2. Milestones

| Milestone | Scope | Acceptance |
|---|---|---|
| **<MS-1>** | <what is in it> | <how we know it is met — a condition, not a date> |

<!-- The one question that decides everything downstream: is there a signed scope boundary?
     If yes  -> two scope tags, one spec, no fork.
     If no   -> one tag, and say so plainly right here. -->

**Scope boundary:** <signed / none>. <If none, say what that means for the tags.>

---

## 3. Scope adjustments

<!-- Only versus a previous plan or a previous spec version. Delete if this is the first. -->

| Area | Was | Now |
|---|---|---|
| <area> | <the old intent> | <the new intent> |

---

## 4. Terminology

| Term | Meaning |
|---|---|
| <term> | <meaning in this project> |

### 4.1 Vocabulary lock — <N> nouns {#vocabulary-lock}

<!-- 5-9 nouns. The interview refuses to proceed past 12: a lock nobody can hold in their head
     is not a lock. The third column is the one that earns its keep — it names the RETIRED
     meaning and the task id that retires it. -->

These meanings are **locked**. Where one of these words appears in this plan it means exactly
this and nothing else.

| Term | Locked meaning | What it is **not** |
|---|---|---|
| **<Term>** | <the single locked meaning> | **<the retired meaning>**; <retired in task N.M> |

<A paragraph resolving any remaining collisions between similarly named things — including any
case where a reader-role and a system actor share a word.>

---

## 5. Technology stack

| Layer | Technology | Why |
|---|---|---|
| <layer> | <technology> | <the reason it was chosen over the obvious alternative> |

---

## 6. Non-functional requirements

<!-- "Where enforced" is the column that matters. A requirement with no named enforcement
     point is a wish. -->

| ID | Requirement | Where enforced |
|---|---|---|
| **NFR-1** | <the requirement, with a number in it wherever one exists> | <the task, gate or module that enforces it> |

---

## 7. Design targets and assumptions

<!-- Real numbers. Peak load, budgets, data volumes, concurrency. An adjective cannot be
     checked, argued with, or noticed when it moves. -->

- **<target>:** <the number that matters, and what happens past it>
- **<assumption>:** <what we are assuming, and what breaks if it is wrong>
