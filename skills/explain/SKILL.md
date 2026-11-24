---
name: explain
description: Explain how part of a kraftFlow-planned system works, from the plan set rather than from the code — resolving the target to doc anchors, citing every claim, and ending with a confidence line that says what was verified against code, what was taken on the docs' word, and anywhere the two disagree. Three altitudes, plus a reading order for somebody new.
when_to_use: Use when the user asks how something works, why it is built that way, what a module, endpoint, entity, decision, phase or task does, or for a reading order to onboard onto an area. Also when an answer depends on a doc being accurate and the docs-versus-code gap is worth surfacing.
argument-hint: "<target> [--brief|--trace] [--onboard <area>] [--for <role>|--to <role>]"
disallowed-tools: Write, NotebookEdit
---

# Explain

**Answers from the plan, and reports where the plan and the code disagree.** Read
`${CLAUDE_PLUGIN_ROOT}/references/interrogate.md` §2 for the procedure, altitudes and lens;
`${CLAUDE_PLUGIN_ROOT}/references/doc-set.md` for which file answers which question;
`${CLAUDE_PLUGIN_ROOT}/references/notation.md` for anchors and register ids.

## The procedure

1. **Resolve the target to doc anchors.**
2. **Read those sections. Read code only to verify a claim the docs already make.**
3. **Answer at the requested altitude.**
4. **Cite every claim to an anchor.**
5. **End with the confidence line.**

**Step 2 is what makes the answer worth having.** An explanation assembled by grepping the
codebase describes **what someone built**. One from the plan set describes **what was meant.**
Both are useful, they are not the same document, and **the gap between them is the finding** —
not an inconvenience to smooth over.

## Resolving a target

A target is a word; the plan set's anchors are the index. In order: an explicit `{#anchor}` · a
heading slug · **a locked vocabulary noun**, which resolves to its definition *and* every section
that uses it · a task id · a register id (`D-#`, `Q-#`, `DEF-#`, `A-#`).

**If it resolves to nothing, say so and stop.** Do not fall back to searching the source —
**that silently converts an explanation-from-the-plan into an explanation-from-the-code, and the
reader cannot tell which one they got.** An unresolvable target is itself an answer: either the
word is not this project's, or the plan has a hole where it should be.

**`--for` a reader-role the plan does not define defines it in the same turn** — two fields
proposed, written, then answered from. That proposal is a correction pass, never a question,
and never put through the picker (`${CLAUDE_PLUGIN_ROOT}/references/asking.md` §6).

## The three altitudes are three questions, not three lengths

| Flag | Answers | Shape |
|---|---|---|
| `--brief` | **what is this?** | one paragraph — its job and its one load-bearing constraint |
| *(none)* | **how does it work?** | the mechanism, in the order data actually flows |
| `--trace` | **what happens to one request?** | numbered steps through the real path, budgets marked |

**Write each from its own question.** A `--brief` that is the default answer with the middle cut
out names the parts without saying what the thing is for; a `--trace` that is the default answer
with more words in it never reaches a single concrete step. **Short, medium and long gives three
truncations of one answer instead of three answers.**

`--onboard <area>` emits a **reading order**: which files, in what sequence, and **what question
each one answers.** It is the plan set's own *how to read this* table, scoped to one area.

## `--for <role>` (alias `--to`) — a lens, never a second truth

**No `--for` is the whole-system answer, unchanged.** `--for` is who is *reading*, never `--as`.
A lens only **selects** by `Never needs`, **emphasises** by `Cares about` and **orders** by
`Owns` and `Consumes` — contract-surface-first for a role that consumes rather than owns.

- **Pruning drops; it never summarises.** A pruned section the answer genuinely needs is **the
  finding** — outside the role, a wrong `Never needs`, or a misfiled section; say which.
- **`Q-#` and `DEF-#` are selected by blast radius against `Owns` and `Consumes`, never by
  location** — one in a pruned section still surfaces, and none is ever dropped.
- **The role's word only where `Vocabulary` declares it.** `--for` the only defined role returns
  the default answer and says so.

**Before a lensed answer is given, hold it against the unlensed one.** Every claim cites the
anchor the unlensed answer would have cited. **A claim with no unlensed counterpart is a
fabrication — withheld, and reported in the confidence line, never shown.** Two roles given
contradictory answers about one behaviour is **a defect in the docs**, not two perspectives.

## Citations

**Every claim carries an anchor** — `04 §3`, `02 §5`, `D-11`. An uncited claim is the agent's
inference and is **labelled as one** in the same breath, never blended in with the cited ones.

**Never cite a section you did not open.** A citation is a promise that somebody can follow it
and find the sentence; one that does not resolve costs more trust than the claim was worth.

## The confidence line — the reason this is a skill

Every answer ends with three things — four under `--for`:

- **Verified against code** — what you actually opened and checked.
- **Taken on the docs' word** — what you did not.
- **Disagreements** — anywhere the two differ, named precisely.
- **Withheld by the lens** — each claim the check above withheld, and why; never in the prose.

**A disagreement is never smoothed over, and never resolved by quietly preferring one side.**
Report it, say which one you believe and **why** — on a greenfield plan the docs win by the
source-of-truth ladder; on an adopted system the authority register decides, per area — and then
**open a `doc-drift` `DEF-#`, or a `Fix (corrects N.M)` task** where the code is wrong.

> **This turns every act of reading into a drift check.** `doctor` catches drift when somebody
> remembers to run it. **`explain` catches it at the moment somebody actually cares about that
> part of the system** — which is the cheapest moment to act on it, and realistically the only
> one anybody will.

## Never

- **Never answer from memory.** Restated-from-memory is a different and usually weaker version of
  what the plan says.
- **Never substitute code for docs** when a section is thin. **A thin section is the finding.**
- **Never widen the target** because the answer came out short.
- **Never edit a doc to make it agree with the code.** That inverts the relationship: the
  disagreement is the output, not the problem.

## Finish

The answer, then the citations, then the confidence line — **in that order, and never with the
confidence line folded into the prose.** It is the part a reader needs to find without reading
everything above it again.

Where the plan had nothing to say, **say that plainly and name the section that should have
held it.** *"`05` has no error-envelope section"* is actionable; an answer assembled from the
source to cover the gap is not, because nobody can tell it happened.
