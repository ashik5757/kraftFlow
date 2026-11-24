# 11 — External contracts

**What is the contract with the thing we do not control?**

**One boundary: the static host.** `shrt` writes its map in the host's syntax, uploads it with
the host's token, and leaves every request to the host's engine. This file is what we rely on and
what breaks if it moves; the host's documentation stays rung 3 of the ladder in
[00](00-README.md), and is what to read when bytes matter.

---

## What we rely on

| We rely on | If it changes | Checked by |
|---|---|---|
| **One line per link** — `/<code>`, whitespace, the target URL | every link at once — silently, if the host skips a line it cannot parse | `contract` (2.7), awaiting its first run |
| **First match wins**, top to bottom | a duplicate code serves the other link instead — [DEF-1](13-DEFERRALS.md#def-1)'s exposure either way | nothing, until 2.4 refuses duplicates |
| **An unmatched path gets the host's own 404** | the cancelled 2.1 comes back as new work | nothing yet — [DEF-3](13-DEFERRALS.md#def-3) |
| **The upload takes one file and a token** that writes this site | a changed call fails the publish, loudly; a wider token makes a leak reach further | the publish itself |
| **A rule limit above 2,000** — `TARGET_SCALE`, one line per link | links past it go unserved: loudly if the upload is refused, silently if the map is cut short | nothing yet — [DEF-4](13-DEFERRALS.md#def-4) |

---

## The contract, as we use it

### Identity and addressing

One site per published target, at its own address — `preview` a throwaway one per branch,
`production` the real short domain; `local` never reaches the host
([15 §3](15-DEPLOYMENT.md#targets)). A link is addressed by its path, `/<code>`; `shrt` is known
to the host only by its token.

### Route or topic tree

```
<the target's address>
├── /<code>      one map line each — a redirect to the link's URL
└── any other    the host's own 404
```

### Message envelope

— not applicable: nothing crosses as a message. A visit is a plain request the host answers from
the map, and the upload is one file.

### Inbound catalogue

— not applicable: the host sends `shrt` nothing — no webhook, no callback. A visit never reaches
`shrt`.

### Enums and flags

— not applicable: a map line holds a path and a URL and nothing else `shrt` writes, so there is no
value to meet unseen.

### The time model

— not applicable: nothing that crosses carries a time. The map holds no dates, a publish replaces
it whole, and the order that matters is line order, top to bottom.

### Outbound commands

| Command | We send it when | What comes back | Safe to repeat? |
|---|---|---|---|
| the upload | `shrt publish <target>` (2.2), after rendering | acceptance, or a refusal that fails the publish loudly | yes — the map is a pure function of the store |
| the host's validator | `verify --gate contract` (2.7) | a pass, or the lines it refuses | yes — it changes nothing |

### Security

**One token, which must write this site and nothing more** — a wider one makes a leak reach
further. It comes from the environment, never the repository, and `production` reads it from a
vault ([15 §3](15-DEPLOYMENT.md#targets)). No rotation is scheduled: a leaked token is revoked at
the host and replaced in the environment, and nothing tracked changes.

### Availability behaviour

Slow, down or refusing: `shrt publish` fails and says so, and re-running it is safe. While the
host is down every short link is down with it — nothing of `shrt`'s is on the request path to
fall back to.

---

## Rules for consuming it

1. **The redirect file is the only host feature `shrt` uses** — build plugins, edge functions and
   DNS stay the maintainer's *Never needs*.
2. **Never let the host resolve a duplicate.** First match is the host's behaviour, not our
   guarantee; 2.4 refuses the publish instead.
3. **A host change lands here first**, in the same change as the code that follows it — a stale
   fact here reads as checked, which is worse than not having it.

---

## Their field → our model

| Their field | Our model | Conversion |
|---|---|---|
| a map line's path | link `code` | `/` prefixed — nothing else |
| a map line's target | link `url` | none |
| — | link `note` | never sent; it stays in the store |

---

## Ground truth

| Source | Version, or the date it was read | Where |
|---|---|---|
| The host's redirect-file documentation — syntax, matching order, the 404, the rule limit | read 2026-11-02, at [A-1](10-PROGRESS-TRACKER.md#a-1) | the host's own site, not vendored — rung 3 of the ladder in [00](00-README.md) |
| The host's upload call and token scopes | read 2026-11-02 | the host's own site, not vendored |
