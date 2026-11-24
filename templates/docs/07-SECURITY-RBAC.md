# 07 — <SECURITY-RBAC | AUTH-AND-PERMISSIONS | PERMISSIONS-AND-SAFETY | TRUST-BOUNDARIES | ACCESS-AND-PII>

**Who may do what, and what is audited?**

---

## 1. Authentication

### Human authentication
<What a person presents, how it is verified, how long it lasts, how it is revoked.>

### Machine authentication
<What a non-human caller presents — and how it is verified.>

> **These are explicitly not the same system.** <State how they differ here.> Conflating them is
> the most common structural error in this layer: a credential designed to be held by a person
> and one designed to be held by a process have different lifetimes, different revocation paths
> and different blast radii.

---

## 2. Actors

<!-- An ACTOR is a user of the running system. It is NOT a reader-role (a reader of this plan,
     defined in 00 or 14). Same word, different things — keep them apart. -->

| Actor | Is | Scope |
|---|---|---|
| `<actor>` | <who or what> | <what narrows their reach — tenant, ownership, assignment> |

---

## 3. Permission matrix

| Actor | `<resource>` | `<resource>` | `<resource>` |
|---|:---:|:---:|:---:|
| `<actor>` | ✎ | ● | — |

✎ edit · ● read · — none

<!-- One blockquote per column explaining why that column exists and what object-level scoping
     narrows it. A surprising cell — an admin with `—` on purpose — needs its reason stated,
     or it will be "fixed" by someone who assumes it is an oversight. -->

> **`<resource>`.** <Why this column exists, and what scoping narrows it beyond the glyph.>

**The matrix is a single role-to-permission map, asserted by tests so drift is caught.** A matrix
that lives only in this document describes the permissions somebody intended.

---

## 4. Audit

| Action | Recorded | Written where |
|---|---|---|
| <action> | <what is captured> | <append-only store> |

- **Append-only.** <How that is enforced, not just intended.>
- **Written in the same transaction as the mutation**, so an audit gap cannot outlive a change.
- **Conflict policy.** <When a human correction meets a late machine write, which wins — and the
  conflict is recorded, never silently resolved.>

---

## 5. Hardening

<Transport, platform and dependency hardening. What is enforced where.>

---

## 6. Threats

| Threat | Mitigation | Residual |
|---|---|---|
| <threat> | <what stops it> | <what is still exposed, or **none**> |

<!-- The Residual column is the honest one. A threat table with an empty residual column
     everywhere has not been thought about. -->
