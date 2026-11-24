---
name: deferrals
description: Read and interrogate the DEF-# register — report what the project is currently exposed to, find compounding pairs and circular mitigations, and run the expiry gate before a one-way event like going to production or taking real data.
when_to_use: Use when the user asks what has been skipped or deferred, what the project is exposed to, whether a known gap is still acceptable, or whether anything blocks a release, a deploy or a milestone sign-off. Also before flipping PROJECT_PHASE, publishing an interface, or taking real data for the first time.
argument-hint: "[--gate <event>] [accept <DEF-#>] [close <DEF-#>]"
disable-model-invocation: true
disallowed-tools: AskUserQuestion
---

# Deferrals

**Interrogates the deferral register.** Read
`${CLAUDE_PLUGIN_ROOT}/references/deferrals.md` for the classes, the entry format, the two
analyses and the expiry gate.

## Default: report what we are exposed to

With no arguments, read the register and answer the question it exists for. In this order:

1. **The count, by class** — and **`silent-wrong` first**, always. It is the only class whose
   failures look like successes.
2. **Compounding pairs**, each **restated as one sentence.** Two individually reasonable entries
   are two things nobody acts on; one combined sentence is something somebody does.
3. **Circular mitigations**, split into **fully circular** (fails, where the class rule demands
   a detection mechanism) and **partially circular** (reported — monitored, just badly).
4. **Entries with `Carrier: unscheduled`**, named plainly. These have been accepted in practice
   and not on the record.

> **Do not report "all clear" unless it is true of every check.** A register summary that always
> says all clear is one nobody believes, and then nobody reads the one time it matters.

## `--gate <event>`

Lists every open entry expiring at that event and **exits non-zero until each is closed or
explicitly accepted.**

**Run it before the event, never after.** An expiry check that runs afterwards is a post-mortem
— before flipping `PROJECT_PHASE` to `production`, before the first deploy to a target holding
real data, before publishing the interface, before a milestone sign-off.

**Silence is not an outcome.** An entry that is neither closed nor accepted keeps the gate red.

## Writing — only when asked

| Command | What it does | What it requires |
|---|---|---|
| `accept <DEF-#>` | Marks the entry permanently accepted | **A `D-#` recording the decision**, written in the same change. No record, no acceptance |
| `close <DEF-#>` | Marks it closed | The task id that closed it, and what is now true that the entry claimed |

**Opening an entry happens during the work that defers something**, not here — the as-built note
and the entry are written together, by whoever made the decision.

> **`accept` is the one command here with teeth.** It converts an obligation into a permanent
> position, and the register stops counting it as work. **That must be a thing somebody asked
> for in words**, never an inference from a conversation about cleaning up the backlog. It is a
> consent, never an option offered: the command names the entry, and the reason the `D-#`
> records is the person's own words (`${CLAUDE_PLUGIN_ROOT}/references/asking.md` §5).
> **`AskUserQuestion` is removed**, so it cannot be offered as a button; the removal holds only
> while this skill is active and clears at the person's next message.

## Never

- **Never accept or close an entry the user did not name.**
- **Never reclassify an entry to make a gate pass.** The class decides which rule applies;
  changing it to dodge the rule is the failure the taxonomy exists to make visible.
- **Never delete an entry or reuse its number.** Closed entries keep their history.
- **Never report a `silent-wrong` entry as mitigated when its detection is unbuilt.** That is the
  fully-circular case, and it is the single most dangerous row a register can contain.
- **Never write code**, including the tagged tests an entry's detection calls for. Those are
  tasks, with ids.

## Finish

Report: the counts by class · what each analysis found, **or that it found nothing, named check
by check** · every entry at `unscheduled` · and, for a gate run, the exact list standing between
the project and the event.

**Name what is failing in the user's terms, not the register's.** *"Going to production today
means shipping a known wrong answer nothing will catch — `DEF-5`"* is the sentence that gets
acted on; *"1 fully circular entry"* is the sentence that gets acknowledged.
