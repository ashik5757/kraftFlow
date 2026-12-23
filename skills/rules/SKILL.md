---
name: rules
description: Add, narrow, supersede or retire a project's numbered R-# agent rules at global, phase or chunk scope, and report which bucket each one actually lands in — harness-enforced, doctor-checked, or honour. Refuses a rule that contradicts a standing one rather than merging the two, and never reuses or renumbers an id.
when_to_use: Use when the user wants to add a working rule for the agent, change or retire an existing R-# rule, ask which rules are in force, or turn a repeated correction into a durable rule. Also when they ask whether a rule they already wrote is actually enforced or merely requested.
argument-hint: "[add|retire|list|lab <lab root>]"
disable-model-invocation: true
---

# Rules

**Edits the project's agent-rule register.** Read
`${CLAUDE_PLUGIN_ROOT}/references/guardrails.md` — §4 is the lifecycle, §2–§3 the three buckets
and the honesty table. **This skill adds no reference of its own:** the rules it writes and the
interview that seeded them are one subject, and splitting them across two files is how the two
halves drift apart.

## Before writing anything

**Read the standing set first — every time, including for a one-line addition.** The whole
contradiction check *is* a reading of what is already in force, and an agent that skips it will
merge two opposite instructions without noticing that it did.

| Where | Holds |
|---|---|
| `CLAUDE.md` | the global `R-#` rules |
| each phase's opening brief in `10-PROGRESS-TRACKER.md` | that phase's `R-#@<phase>` rules |
| `.claude/settings.json` → `permissions.deny` | the harness-enforced subset |
| `.claude/settings.local.json` → `permissions.deny` | a lab root's denies, local to this clone |

## Adding

Ask three things, in this order, then write — each put as
`${CLAUDE_PLUGIN_ROOT}/references/asking.md` says:

1. **Scope** — global, phase or chunk. **Default to the narrowest that covers the case.** A rule
   written global because nobody asked is the one that blocks unrelated work in month four.
2. **Bucket** — harness, doctor or honour. **Where the rule could be a deny pattern, say so and
   offer it.** Nobody who is not asked ever discovers the option existed.
3. **Does it supersede a standing rule?** Anything but a clear no goes to the refusal below.

Allocate **the next free number**. Never reuse a retired one, and never renumber the file to
close a gap. **Promoting a repeated chunk rule is an ordinary addition** — it takes a new id at
the moment it becomes durable, which is the moment work can start citing it.

### The refusal

**A rule contradicting a standing rule is refused, not merged.** Name the conflict by number,
offer exactly three routes — **supersede · rewrite · withdraw** — and stop there. Do not apply a
precedence rule of your own: two live rules giving opposite instructions is worse than either
alone, and a silent winner is worse than both.

**Narrowing is not contradicting.** A phase rule constraining the same subject in the same
direction is the mechanism working as designed.

## Retiring

Strike the rule through in place, carrying the date, the reason, and the record that caused it —
an amendment id where the plan moved, a task id where the work did. **Never delete, never reuse
the number.** A rule deleted cleanly is a rule reinvented within the quarter, usually by whoever
deleted it.

## A lab root's denies — `lab <lab root>`

**Typed by the person when `/kf:lab` stops on a lab root's first build.** It writes
`${CLAUDE_PLUGIN_ROOT}/templates/claude-settings-lab.json`'s patterns — the project's secret
denies, written for the lab root, and a deny on pushing a `lab/` branch on both shells — with
`<lab-root>` filled in, **into `.claude/settings.local.json`, never the tracked
`.claude/settings.json`, which would publish a machine path** (`references/guardrails.md` §2).

1. **The path, in the form the rules match:** absolute, `/`-separated, without its leading slash
   — `<lab-root>` follows a `//` — and on Windows the drive letter lowercase with no colon, so
   `<drive>:\<dir>` is written `<drive>/<dir>`.
   **A path inside the repository is refused**: a lab root may not be there.
2. **Exclude the file first.** Where `git check-ignore -q .claude/settings.local.json` says git
   does not already ignore it, add an anchored `/.claude/settings.local.json` line to
   `.git/info/exclude` — never `.gitignore`. Claude Code keeps the file out of git only when it
   writes the file itself.
3. **Add, never replace.** The patterns join the file's `permissions.deny`, everything already
   there kept, and a pattern already present is not written twice.
4. **Name every pattern added, and what it blocks** — the harness bucket, with its limit: a push
   pattern matches the command's text, never the program (`references/operations.md` §2).

**No `R-#` is allocated** — these are deny patterns, not a numbered rule — and adding them asks
nothing. Removing one later is a consent, as for any deny in force.

## Reporting — the part that must not round up

Every answer names the bucket in the user's own terms:

- **harness** — blocked by the permission layer. Holds even when the agent is confused or wrong.
- **doctor** — not prevented. Detected afterwards, by a check somebody runs.
- **honour** — asked for, not detectable mechanically. **Depends on good behaviour.**

> **Never describe an honour rule as enforced.** A user who believes their no-commits rule is
> blocked, when it is a sentence in a markdown file, has a false model of their own safety — and
> discovers it at the worst possible moment.

## Listing

`list` reports what is in force: the global set plus the current phase's, grouped by bucket, with
**retired rules shown struck through rather than hidden.** *Why did we stop doing X?* is as
valuable as *why do we do X?*, and a register that hides its history answers neither.

## Never

- **Never write code**, and never touch a task line, a box or a gate.
- **Never change `permissions.deny` without naming every pattern that moved** and what each one
  blocks. The deny list is the only bucket the user cannot audit by reading prose, so **removing
  a pattern in force is a consent**: the answer names each pattern back.
- **Never widen a rule quietly.** Loosening is a decision and gets the same three questions as an
  addition.
- **Never invent a rule the user did not ask for**, however obviously good it is. Offer it.

## Finish

Report: the rule as written · its id and scope · **its bucket, in plain terms** · what it
supersedes or retires. Where a rule was refused, name the standing rule that refused it — a
refusal the user cannot trace is indistinguishable from the skill simply not working.
