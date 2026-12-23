# 00 — README

**How do I read this plan, and what is authoritative?**

**This directory is the authoritative build plan for <PROJECT>.** Where anything else in this
repository disagrees with it, this plan wins — and the disagreement is a defect to be fixed in
the same change, never a difference of opinion left standing.

<!-- Record any baseline change here. A reader must never discover halfway down a file that they
     are reading against a superseded spec. Delete the blockquote if there is no upstream spec. -->
> **Baseline.** Written against <SPEC NAME>, version <N>, dated <YYYY-MM-DD>.

**Not authoritative:** <what in this repo is reference-only — a prototype, a vendored copy, a
previous team's docs>. Where it disagrees with this plan, **the plan wins**.

---

## The source-of-truth ladder

Conflicts between inputs resolve in this order, deterministically:

<!-- docs/ means wherever the plan set lives - the top-level directory holding
     10-PROGRESS-TRACKER.md - and docs/_<OtherTeam>/, docs/_reference/ and docs/_prior/ are
     relative to that directory. -->

<!-- Built before it was planned? Bootstrap copied the project's own documents into the set,
     never moved them: docs/_reference/ for what is still in force, docs/_prior/ for what is
     superseded, each listed in its INDEX.md with the original's path and the date it was
     copied. The copy is the version this plan follows. A spec copied to _reference/ is rank 2 -
     point line 2 at the copy. Any other document still in force is rank 3, and a Read: may point
     into it. Delete the _reference/ line, or the _prior/ sentence, when the directory does not
     exist. -->

```
1. docs/ (this plan)              <- wins over everything below
2. <the upstream spec, version and date>
3. docs/_<OtherTeam>/             <- inbound, read-only, reconciled against
   docs/_reference/               <- this project's own documents still in force, copied in
4. <the existing prototype code>  <- reference scaffold only; where it disagrees, the plan wins
5. vendor / framework docs
```

`temp/` is scratch and is **never** authoritative. Nothing in it may appear in a `Read:` list.
`docs/_prior/` is this project's own past, copied in and **superseded** — read for content, never
cited, and nothing in it may appear in a `Read:` list either.

<!-- Adopted against a system already deployed? The ladder above is not true yet, and the
     authority register below is what overrides it, area by area. A live system's ladder puts
     the running product at rank 1 and the default branch at rank 3 - the branch is a claim
     about what should be running, never a fact about what is. -->

---

## Legends {#legends}

**The five states are locked; their glyphs are a project preference.** This block is both the
human legend and the parser's configuration — there is no second place a mark is defined, and
**where the block and the tables below it disagree, the block wins and the table is a defect.**

<!-- Declare only the marks this project uses, and delete the rest. `theme:` picks the base set
     for the five box states; any key you write under `states:` overrides that one state and the
     rest of the theme stands. Questions and scopes are declared, never themed - nothing parses
     them positionally, so there is no second rendering to choose between.

     KEEP `layout:` AS IT IS WRITTEN HERE. It is the shape this plan set was written in, not a
     mark: `doctor` reads it, and only bootstrap, or a restructure the person consents to,
     writes it. -->

```yaml
glyphs:
  theme: ascii          # ascii (default) | emoji — box states only
  states:
    todo:       "[ ]"
    active:     "[~]"
    unverified: "[?]"
    done:       "[x]"
    cancelled:  "[-]"
  questions:            # declared, not themed
    default:    "⭐"
    confirm:    "⏳"
    deferred:   "⏸"
    external:   "🔶"
    resolved:   "✅"
    gate:       "⚠"
    dormant:    "💤"
  scopes: [<MVP-TAG>, <FULL-TAG>]
layout: 1.2             # the shape this plan set is written in — doctor reads it
```

| State | Glyph | Means |
|---|:---:|---|
| `todo` | `[ ]` | not started |
| `active` | `[~]` | in progress |
| `unverified` | `[?]` | implemented; one or more gates still outstanding |
| `done` | `[x]` | verified complete |
| `cancelled` | `[-]` | withdrawn; **the number stays burned** |

**There is no blocked state** — blocked is computed from `Deps:`, so it can never be stale.

**Question statuses:** ⭐ recommended default · ⏳ confirm · ⏸ deferred · 🔶 blocked externally ·
✅ resolved · ⚠ gate · 💤 no longer blocks.

**Scope tags:** <MVP-TAG> · <FULL-TAG>. <!-- One tag only if there is no signed boundary. A tag
used but never declared above is not a scope tag; it is prose that resembles one. -->

---

## How to read this plan {#the-set}

**Numbers are identity. A number never renumbers, and a new concern takes the next free number.**

| # | File | The one question it answers | Here? |
|---|---|---|---|
| 00 | `README.md` | How do I read this plan, and what is authoritative? | ● this file |
| 01 | [`OVERVIEW.md`](01-OVERVIEW.md) | What are we building, at what scope, in whose words? | ● |
| 02 | `ARCHITECTURE.md` | What are the parts and which way do dependencies flow? | <● / ○ on first need / — not applicable: <why>> |
| 03 | `MODULES.md` | Which requirement lives in which module, and who owns each table? | <● / ○ on first need / — not applicable: <why>> |
| 04 | `<04-TITLE>.md` | What is stored, field by field, and *why that shape*? | <● / ○ on first need / — not applicable: <why>> |
| 05 | `<05-TITLE>.md` | What can the outside world call, and what does it get back? | <● / ○ on first need / — not applicable: <why>> |
| 06 | `<06-TITLE>.md` | What happens off the main path, and what invariants hold? | <● / ○ on first need / — not applicable: <why>> |
| 07 | `<07-TITLE>.md` | Who may do what, and what is audited? | <● / ○ on first need / — not applicable: <why>> |
| 08 | `TRACEABILITY.md` | Why does this exist? | <● / ▸ folded into [10](10-PROGRESS-TRACKER.md#decision-register)> |
| 09 | `OPEN-QUESTIONS.md` | What is undecided, and what do we do meanwhile? | <● / ▸ folded into [10](10-PROGRESS-TRACKER.md#open-questions)> |
| 10 | [`PROGRESS-TRACKER.md`](10-PROGRESS-TRACKER.md) | **★** What is the build order, what is done, what is next? | ● |
| 11 | `EXTERNAL-CONTRACTS.md` | What is the contract with the thing we do not control? | <● / ○ <the boundary it waits for> / — not applicable: <why>; the number stays free> |
| 12 | `AMENDMENTS.md` | How has the plan changed since it was written? | <● / ▸ folded into [10](10-PROGRESS-TRACKER.md#amendments)> |
| 13 | [`DEFERRALS.md`](13-DEFERRALS.md) | What did we knowingly not do, and what does that cost? | ● |
| 14 | `ROLES.md` | Who reads this plan, and what does each need? | <● / ○ past about four reader-roles; the table is below until then> |
| 15 | [`DEPLOYMENT.md`](15-DEPLOYMENT.md) | Where does this run, and how does it get there? | ● |

● created · ○ created when its trigger fires · ▸ folded into `10` by choice · — not applicable

<!-- Titles for 04-07 depend on project type; the bootstrap interview picks the column.

     EVERY NUMBER KEEPS ITS ROW, CREATED OR NOT. A file that does not exist is recorded here,
     never by a stub file. A ● row links its file name and a ▸ row links its section; a ○ names
     the trigger it waits for and a — says why. A bare ○ or — is the omission this table exists
     to prevent: without the reason, a concern considered and dismissed looks exactly like one
     forgotten.

     Three answers decide the marks:

     1. Where the project starts decides 02-07, one file at a time. A spec, a prototype or a
        running system that already describes what a file holds makes it ● now; otherwise it
        is ○ "on first need", or a named trigger where one is known. It is — only when the
        project will never have that concern.
     2. What the project relies on but does not control - a vendor's API, a device, another
        team's service - decides 11. With nothing, it is — and the number stays free, never
        reused. This is the external boundary, never the signed scope boundary, which sets
        the scope tags and creates no file.
     3. Who reads the plan decides 14: ● past about four reader-roles, ○ until then. It is
        never —, because every plan has a reader.

     00, 01, 10, 13 and 15 are ● in every project, and 13 is never folded.

     WHERE 08, 09 AND 12 LIVE IS ONE CHOICE, made once for all three and never by team size:
     ⭐ separate files, all three ●, or folded into 10 as sections, all three ▸. Their ids keep
     their numbers either way; only the address moves. Separate is the default because a
     placement changed later moves every anchor that points in.

     Creating a file because its trigger fired is ordinary work, and turns its row ●. Moving
     anything that already has an anchor - changing the placement in either direction, or
     moving the role table below into 14 - is an amendment. One exception: a section that a
     restructure moves out of a numbered file it reshapes, whose old address the file it left
     still forwards. -->

---

## Authority register {#authority-register}

<!-- Adopted-system plans only. A project built from a spec, a prototype or a conversation
     DELETES this section: the ladder above already says the docs are authoritative from day
     one, and a register whose every row reads "not applicable" is noise that teaches readers
     to skip the one table that would have mattered on a live system. -->

**Until every row reads `planned`, this table overrides the ladder above.** On a system already
running, the product is ground truth and this plan is catching up — so **authority is earned per
area, in order, and never declared globally.**

| Area | State | Crossed | Verified by |
|---|---|---|---|
| `<area>` | `observed` | — | — |
| `<area>` | `mapped` | `<YYYY-MM-DD>` | `<task id>` |
| `<area>` | `planned` | `<YYYY-MM-DD>` | `<task id>` — `<what was actually checked>` |

| State | Means | A conflict resolves to |
|---|---|---|
| `observed` | Mapped from the code and the running system; not yet verified. | **the system** |
| `mapped` | Written up, with a `Read:`-able section and an owner. | the system — but a divergence is now a **finding** |
| `planned` | Verified against observed behaviour, under gates. | **the docs.** Normal rules resume for this area |

**The crossing rule: an area becomes `planned` only when something checked it** — a test, a
replayed request, a query against the live schema — **never because enough words were written
about it.** `Verified by` names that check, and a row carrying a date with nothing beside it is
the failure this column exists to make visible. **`doctor` reads this table**: a `planned` row
with an empty `Verified by` is an error, and one naming a task but not what it checked is a
warning — so the rule has teeth rather than good intentions.

> **Every row still reading `observed` is a cost, stated where it cannot be mistaken for
> progress.** A team that adopts a plan and immediately builds features on an unmapped system
> gets the ceremony of the method with none of its protection. This table is the boundary between
> the two, and **watching it move is how anyone knows the adoption is actually working.**

---

## Who reads this plan {#roles}

<!-- A reader-role is a reader of THIS PLAN. It is not an actor in 07's permission matrix -
     same word, different things, and 01's vocabulary lock carries both as separate entries.

     Six fields per role, and every one is present even when it is empty: Owns · Consumes ·
     Reads, in order · Never needs · Vocabulary · Cares about. `Never needs` is the field that
     earns its keep: an explanation that includes everything is not a perspective, it is this
     plan with a label on it.

     TWO FIELDS ARE ENOUGH TO START. Owns and Never needs are written at bootstrap. The other
     four read "not yet established; filled at first use" until a use of one would have changed
     an answer - and are written then, one field at a time, never all four on a schedule.

     NEVER LEAVE A LABEL BLANK. A role that genuinely needs all of this plan writes
     "Nothing - <why>"; a reader with no word of their own writes "None - this reader uses the
     lock's words." A blank and a considered "nothing" look identical on the page and cost very
     differently.

     Reads, in order and Never needs may not name the same whole file, or the same section:
     either in both is a contradiction, not an emphasis. Never needing part of a file the role
     otherwise reads - 06 read, 06's scheduled jobs skipped - is a refinement, and stands.

     Vocabulary always names the locked term it stands in for. A substitution that does not say
     what it substitutes for is a rename, and a reader cannot tell a rename from a disagreement.

     Past about four roles the table belongs in 14-ROLES.md. A plan already past that bound
     when it is written starts with 14, and nothing moves. One that passes it later moves a
     table that every Read: into it points at, so that move is an amendment - unlike creating
     a file because its trigger fired, which is ordinary work. -->

### Role: `<role>` {#role-<role>}
**Owns.** <the surface this reader is responsible for, named from 03>
**Consumes.** <what they depend on but do not own, and where its contract is written>
**Reads, in order.** <doc §> → <doc §> → <doc §>
**Never needs.** <what they can skip entirely>
**Vocabulary.** Says <their word> for the lock's <locked term>.
**Cares about.** <the properties they judge a design by>

<!-- One block per role, and ONE READER IS ONE ROLE, NOT NINE. Define a second only when you
     can name a section the first reader needs and the second must skip. If you cannot, the
     second is a job title rather than a reader-role - and a job title here produces two
     explanations differing only in their heading, which is worse than one, because now
     somebody has to keep both true.

     Reading order is the content of this section, not its decoration: the file read first
     decides what every file after it means. -->

---

## Guiding principles — hard rules {#principles}

<!-- 8-12 one-sentence rules, phrased as rules and not as descriptions. "Services own all writes"
     is a rule; "writes are generally handled in the service layer" is a description, and nobody
     has ever been stopped by one. State the rule, then the consequence of breaking it. -->

1. **<rule>** — <consequence of breaking it>.
2. **<rule>** — <consequence of breaking it>.
3. …

---

**Status.** Build order and every task: [10-PROGRESS-TRACKER.md](10-PROGRESS-TRACKER.md).
Known gaps and what they cost: [13-DEFERRALS.md](13-DEFERRALS.md).
