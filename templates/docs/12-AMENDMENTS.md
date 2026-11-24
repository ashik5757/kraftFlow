# 12 — Amendments

**How has the plan changed since it was written?**

<!-- One `## A-<n>` section per amendment, newest at the bottom so the file reads as a history.
     Ids are permanent and append-only: a withdrawn amendment keeps its number and says it was
     withdrawn. This file exists unless the project chose to fold `08`, `09` and `12` into
     `10-PROGRESS-TRACKER` - one choice for all three, never made by team size - and then these
     records live in a section there instead, one level deeper at `### A-<n>`, because that
     section's own heading takes the `##`. The register is the same either way, only its
     address changes, and changing the placement later is itself an amendment, because it
     moves every anchor that points in. -->

**Every change that touches work already in the tracker is recorded here, before it is applied.**
An amendment is not a note about a decision; it is **the merge record of that decision into a
live plan** — what moved, what it cost, and what the schedule did as a result.

> **The blend procedure, the box-state rules and the preview requirement are not repeated here.**
> They belong to the amendment reference, and a record format written beside a copy of its own
> procedure is how the two drift apart.

---

## A-1 — <the change in five words> {#a-1} · <YYYY-MM-DD>

**Trigger.** <a meeting · a new spec version · a defect found · a decision taken>.
Source: <the document, ticket or conversation>.

**In one sentence.** <what is now true that was not true before>.

**Blend record**

| Added | Amended | Cancelled | Superseded |
|---|---|---|---|
| <ids> | <id> (<what changed: deps · intent · reading list>) | <id> — <why it is no longer needed> | <old id> → <new id> |

<!-- Every cell is ids, never prose descriptions of ids. This table is what someone reads in six
     months to answer "what did A-1 actually do?", and it is the thing a tool can check. An
     empty cell is a dash, never a blank - a blank reads as unfinished. -->

**Decisions.** New: <D-#>. Retired: <D-#> in full. **Partially retired:** <D-#>'s <clause>
half; its <other clause> half survives unchanged.

<!-- Partial retirement is recorded explicitly or not at all. A half-retired decision recorded
     as fully retired destroys the half still carrying weight. -->

**Vocabulary.** <`Term`> moves meaning → the vocabulary lock updated; **rename task <id>
precedes every behaviour task in this amendment**.

**Docs touched.** <file §> · <file §> · <file §>.

**Deferrals.** Opens <DEF-#>. Closes <DEF-#>.

**Schedule delta.** startable now <N> → <M> · longest chain <N> → <M> · <N> tasks newly gated
on <id>.

**Cost.** +<N> tasks, −<N> cancelled, <N> superseded. Net +<N>.

<!-- The schedule delta belongs in the record at the moment the change is accepted, not in
     somebody's head a fortnight later. It is the only line that answers "what did saying yes to
     this cost us?", and it is the one people most want to know and least often write down. -->

---

## A-2 — <the change in five words> {#a-2} · <YYYY-MM-DD>

<!-- Same shape. Keep the headings identical across every record: a register whose entries
     each have a slightly different set of fields cannot be read in bulk, and reading it in bulk
     is the only reason it is a register rather than a pile of notes. -->

---

<!-- A withdrawn amendment keeps its number:

## A-3 — ~~<the change>~~ {#a-3} · <YYYY-MM-DD>
**Withdrawn <YYYY-MM-DD>:** <why, and what was done instead>. Nothing was applied.

A withdrawn amendment that is deleted leaves a gap in the sequence that nobody can explain,
and the next person assumes a mistake. -->
