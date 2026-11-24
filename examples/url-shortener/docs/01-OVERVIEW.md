# 01 — Overview

**What are we building, at what scope, in whose words?**

---

## 1. What we are building

`shrt` keeps short links in one committed file and renders them into a redirect map a static
host serves. **There is no server and no database.** A link is created at a terminal, reviewed in
a diff, and published as a file. What answers the request is the host's redirect engine, which we
neither write nor run.

```
  you ──▶ shrt add <url> ──▶ links.json ──▶ shrt build ──▶ build/_redirects
                             (the store)     (render)        (the map)
                                  │                              │
                            git history                   shrt publish
                       (every link, reviewed)                    │
                                                                 ▼
                                                        static host ──▶ visitor
```

**Where the work is:** a code that cannot collide, and never publishing a map that disagrees
with the store. Everything else is file I/O.

---

## 2. Milestones {#2-milestones}

| Milestone | Scope | Acceptance |
|---|---|---|
| **MS-1** | A link can be created, listed and removed; the store round-trips. | `shrt add` twice on one URL yields two codes, and `shrt list` shows both. |
| **MS-2** | A map is published to a real host and a short link resolves. | A code added at a terminal resolves in a browser inside one publish. |

**Scope boundary:** none signed. One tag, `v1` — saying so is cheaper than two tags meaning the
same thing.

---

## 3. Scope adjustments

| Area | Was | Now |
|---|---|---|
| Serving redirects | One `<code>/index.html` per link, meta refresh | The host's native redirect map ([A-1](10-PROGRESS-TRACKER.md#a-1)) |

---

## 4. Terminology

The lock below is the whole of it. *Render* always means `shrt build`, never a hand edit.

### 4.1 Vocabulary lock — 6 nouns {#vocabulary-lock}

These meanings are **locked**. Where one of these words appears in this plan it means exactly
this and nothing else.

| Term | Locked meaning | What it is **not** |
|---|---|---|
| **Link** | One target URL plus the code that points at it — a record in the store. | **Not** a redirect: a redirect is what the host serves, and exists only after a publish. |
| **Code** | The opaque token in the short path, `/x7k2p`. | **Not** a slug. A slug is readable and chosen; a code is generated and meaningless — that difference is the whole of [D-2](10-PROGRESS-TRACKER.md#d-2). |
| **Store** | `links.json` — the one file every link lives in, committed. | **Not** a database. Nothing queries it at request time; the host never reads it. |
| **Map** | `build/_redirects` — the rendered file the host reads. | **Not** the store, and **not** the tree of pages it meant before [A-1](10-PROGRESS-TRACKER.md#a-1). An edited map is a change to nothing. |
| **Target** | A destination a map can be published to, plus the conditions for reaching it. | **Not** an environment. An environment is a place; a target is a place *and* the gates in front of it. |
| **Publish** | Render the store, then upload the map to a target. | **Not** a deploy of code. No program is shipped; `shrt` runs only on your machine. |

**One collision worth naming.** The host's docs use *target* for a build output directory. It
does not mean that here, and a sentence mixing the two **reads as correct to everybody while
being wrong for one of them.**

---

## 5. Technology stack

| Layer | Technology | Why |
|---|---|---|
| CLI | Go, one static binary | Nothing to install on the machine that publishes, and the compiler is the type check. |
| Store | JSON, committed | A link's history is `git log`, free. The hosted key-value alternative is argued against in [D-1](10-PROGRESS-TRACKER.md#decision-register). |
| Serving | The host's redirect map | We write no request path, so there is no request path to get wrong. |

---

## 6. Non-functional requirements {#6-non-functional-requirements}

| ID | Requirement | Where enforced |
|---|---|---|
| **NFR-1** | **No code ever points at two targets.** | The collision scan in task 1.3; the publish-time check is task 2.4, and until it lands the exposure is [DEF-1](13-DEFERRALS.md#def-1). |
| **NFR-2** | A publish is reversible from git alone, with no backup of its own. | The store is committed; [15 §5](15-DEPLOYMENT.md#rollback) names the command. |
| **NFR-3** | No secret is ever written to the repository. | The token is read from the environment; `.env.example` names it and holds nothing. |
| **NFR-4** | The map is always a rendering of the current store, never an edited file. | `shrt publish` renders before it uploads (task 2.2). |

---

## 7. Design targets and assumptions {#7-design-targets-and-assumptions}

- **Store size: 2,000 links.** The scan is linear — free here, and the first thing to look at
  past ~10,000 ([Q1](10-PROGRESS-TRACKER.md#q1)).
- **Code space: 5 base62 characters ≈ 916 million.** At 2,000 links a new code collides with
  probability under one in 450,000 — small, **not zero**, which is why there is a scan.
- **One person publishes at a time.** When that stops being true, two branches merge into a store
  holding one code twice — [DEF-1](13-DEFERRALS.md#def-1) exactly.
