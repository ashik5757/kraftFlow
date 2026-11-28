# PLAN-<TOPIC>

<!-- Lives in docs/plans/ — docs/ meaning wherever the plan set lives — and keeps the PLAN- prefix.
     The directory is the authority boundary: 00-15 are permanently authoritative; a PLAN- doc
     expires once its phase ships and becomes history. The prefix stays despite the redundancy,
     because task lines cite docs by name constantly and "plans/PLAN-REFUNDS.md" is unambiguous in
     a commit message where "plans/refunds.md" is not. -->

> **Status: <Active | Shipped in phase <N> | Superseded by <doc>>** · <YYYY-MM-DD>
>
> **The scenario.** <What situation forced this document to exist. One or two sentences.>
>
> **The short answer.** <What this document concludes, before any argument for it. A reader who
> stops here should still know what is going to happen.>
>
> **<The load-bearing enabling fact.>** <The one thing that makes the short answer possible at
> all. Usually the least obvious part, and the part a skim will otherwise miss.>
>
> **What does not change.** <The things a reader will assume are also in scope and are not. This
> paragraph prevents more rework than any other in the document.>
>
> **Supersedes.** <the gap analysis, the earlier plan doc, or "nothing">.
> **Companion docs.** <the numbered files this is read alongside>.
>
> ---
>
> **Revision log** — newest appended, never rewritten.
> **Rev. <YYYY-MM-DD>** — <what moved, and which §10 entry records the correction>.

<!-- The blockquote above is the whole document in one screen. If it does not fit on one screen,
     the document is doing two jobs and should be two documents.

     THE STATUS LINE IS NOT DECORATION. A plan doc with no status is one nobody can tell is
     still live. `Active` while it is being built against; `Shipped in phase N` the moment its
     last task closes; `Superseded by <doc>` when a later design replaces it — and a superseded
     doc keeps its file, because the reasoning stays useful after the conclusion stops being. -->

---

## 1. Terminology lock — do this first

<!-- First, always. A design argued in words that have not been pinned produces agreement that
     evaporates on contact with code. The lock here is later copied into 01 §4.1. -->

| Term | Locked meaning | What it is **not** |
|---|---|---|
| **<Term>** | <the single locked meaning> | **<the retired meaning>** |

---

## 2. The requirement points

<!-- One row per point from the meeting, ticket or spec that triggered this. Each gets a
     verdict — not a restatement. A point with no verdict is a point nobody decided. -->

| # | The point, as raised | Verdict |
|---|---|---|
| 1 | <as it was actually said> | <accepted / accepted with a change / rejected, and why> |

---

## 3. The correctness core — what a rewrite does **not** fix

<!-- The most valuable section in this template. One subsection per latent defect, each TITLED
     WITH ITS SEVERITY. Silent failures must be called out as silent — that is the single most
     important property of a defect, because a loud one is found by anyone and a silent one is
     found by a customer. -->

### <The defect> — <the dangerous one | missed by the earlier analysis | worse than described>

<What is wrong today.> <Whether it fails silently, stated explicitly.> <What it costs.>

---

## 4. What the current project phase removes

<!-- Standing assumptions do real work here: a development-phase project does not need the
     migration and compatibility analysis a production one does. Name the flag and what it
     withdraws, so the omission is visible rather than assumed. -->

**`<FLAG> = <value>`** means <what is not a constraint here>, so this document does not address
<the analysis that would otherwise be required>. **When it flips, <what must be revisited>.**

---

## 5. Behaviours that must change

<!-- One subsection per behaviour, each labelled with its verb. The label is the information:
     a reader scanning only the headings should learn the shape of the change. -->

### <Behaviour> — rewrite
### <Behaviour> — inverts
### <Behaviour> — new
### <Behaviour> — unchanged, and that is the point
### <Behaviour> — needs a decision, not just a field

<For each: what happens now, what happens after, and what breaks in between.>

---

## 6. Target schema

**As it stands.**
```
<the current shape>
```

**As it should be.**
```
<the target shape>
```

<What the diff costs, and whether it can be taken in one step.>

---

## 7. Sequencing

<!-- Letters, not task ids: these become tasks later and must not pre-empt the numbering.
     Say what GATES what, not merely what comes first. -->

| Step | Does | Gated by | Gates |
|---|---|---|---|
| **A** | <what ships> | <—> | <B, C> |

> **<The ordering rule that is not obvious>** — <e.g. why the correctness half ships before the
> visible half, or why a rename precedes every behaviour change that depends on it>.

---

## 8. Locked artefacts this forces an edit to

<!-- Every doc and section this change obliges someone to update. Missing one here is how a
     doc silently disagrees with the code. -->

| Artefact | Edit required |
|---|---|
| `<NN-FILE> §<n>` | <what changes> |

---

## 9. Decisions still owed by others

<!-- Becomes QS-# entries in 09. Each ships a recommendation, so a non-answer still unblocks. -->

| # | Question | Blocks | ⭐ Recommendation |
|---|---|---|---|
| <QS-n> | <the question, in their terms> | <step letters> | <what we suggest> |

---

## 10. Corrections to what this supersedes

<!-- Where the analysis or plan this replaces was WRONG, not merely superseded. Writing the
     throwaway analysis somewhere disposable is what makes this document willing to overturn
     it — so overturn it explicitly, with dates. -->

| Claim in <the superseded doc> | Actually |
|---|---|
| <what it said> | <what is true, and how long the wrong version stood> |
