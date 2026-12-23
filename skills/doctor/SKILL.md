---
name: doctor
description: Check a kraftFlow plan set against its own claims — anchors that resolve, register ids that exist, deferrals whose exposure is tagged in the source, references nothing points at, and a vocabulary lock that still holds. Reports; never repairs.
when_to_use: Use when the user asks whether the plan set is healthy, consistent or safe to release, when a link or a register id looks wrong, before a phase closes, or when setting up CI for a planned project. Also whenever an answer depends on a doc being accurate and it is worth checking first.
argument-hint: "[--strict]"
---

# Doctor

**Checks the plan set against itself.** Read
`${CLAUDE_PLUGIN_ROOT}/references/deferrals.md` for what the deferral checks are asserting, and
`${CLAUDE_PLUGIN_ROOT}/references/notation.md` for anchors and register ids.

Where `tracker.py lint` checks one file against a grammar, `doctor` checks **the set against its
own claims** — the things that are individually valid and collectively wrong.

It reads the plan set's files and those one level into each directory beside them — **never the
copies in `_prior/` and `_reference/`**, which keep their original's links and ids. Each one's
`INDEX.md` is a plan file, and a copy is read only for the anchor a link into it names. **Nothing
in `_lab/` is read at all** — the lab's records are one clone's, and a plan file citing them is
the finding.

## Run it

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"              # report; exits 1 on errors only
python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py" --strict     # warnings fail too
# exit 66: no plan set found — nothing to check; report it so, never as a pass
# exit 65: two plan sets found, each named — stop and ask which is live; never a pass
```

**CI runs the gate table's `doctor` row as written**, so warnings fail there only where the row
carries `--strict` — one cell, the same locally and in the workflow `tracker.py pipeline` prints.

**Where the script is absent, run the checks by hand.** Every one is something a careful reader
can do; the script makes it fast, not possible. That is the whole design of the tooling.

## What it checks

| Check | Finds |
|---|---|
| **anchors** | a link whose target file or `#fragment` does not exist — **a `Read:` that cannot be followed is a task that cannot be picked up as written.** Inside the plan set a fragment is an explicit `{#id}` or a heading. **On a link that leaves the plan set, and on every link inside `references/`, it is the slug GitHub renders for a heading** — where a reader's click lands — and an explicit `{#id}` does not count there, because GitHub shows it as text. `tracker.py lint` checks a `Read:` anchor by the same rules |
| **forbidden-source** | a link into scratch, into the project's own superseded past, or into the lab's records, `_lab/`. None is ever authoritative, and the last resolves on one clone alone |
| **forbidden-read** | a `Read:` **annotation** pointing there — the link scan cannot see a bare path, and this is the form that **dispatches a chunk** into superseded history rather than merely citing it |
| **authority-unverified** | an area marked `planned` with nothing in `Verified by`. On an adopted system that row is what hands authority over live behaviour to the docs, **so claiming it on no evidence is not untidiness** |
| **registers** | an id cited and never defined, or one defined in two places |
| **stale-rationale** | a decision whose text cites a `D-#` that carries a retirement mark, in full or in part. **A warning: a reason resting on the retired clause and a mention of it look alike to a machine**, and `challenge --sweep` tells them apart |
| **deferral tags** | **both directions** — an open `silent-wrong`, `data-shape` or `security` entry with no tagged artifact, and a tag whose entry is closed or absent |
| **absolute-path** | a **machine** path — a drive letter, a host and share, a user-home root with a directory inside it — in anything the repository would publish. **Reviewers read diffs of source, so this is the one leak a review never catches.** A system root and a bare leading slash are deliberately not matched |
| **orphans** | a reference nothing the repository would publish points at — the citing files are the set `absolute-path` reads, so **a citation from a withheld directory does not count**: it is there on this machine and gone on every public clone. Where git cannot say what ships, the disk stands in and the finding says so |
| **vocabulary** | a lock outside 5–12 nouns, or a term with no *what it is not* clause |
| **roles** | a reader-role that breaks its own six-field format. **Errors:** a field label missing or standing blank (`Nothing — <why>` is a value), a whole file or one section in both `Reads, in order` and `Never needs`, a file with no row in `00`'s file table or a title that row does not give it, a `Vocabulary` line citing a term the lock does not hold. **Warnings**, because each can be legitimate: a substitution citing no locked term, two roles whose `Owns` name one module, more than four roles in `00` — and a `00` with no file table, so the files went unchecked |
| **commits** | **both directions, as warnings** — a `done` task no commit cites in a `Tasks:` trailer, and a commit citing an id the tracker does not have; a pushed message cannot be fixed, so neither may fail the build. **It starts at the first commit that cites a task**, so a history from before the convention is one line, never a warning per task. A `--root` that is not the top level of its own repository is never read against a parent's commits, and where git cannot be read the check says so as a warning |
| **flows** | each goal's flow file in the plan set's `flows/`, held to the tracker. **Errors:** a generated block whose structure no longer matches a fresh one — the date and the done marks ignored, so a box flipped since is never stale — a goal or flow naming a task that does not exist or is cancelled, a flow waiting on an open task in a later flow, an open task the targets need that no flow takes, a file naming no goal. **Warnings:** a task beyond the targets waiting on an open task no flow takes — the goal is still reachable — and every target done while the status still reads `Active` — the status lags legitimately. No `flows/`, nothing to check |
| **drift** | each environment's newest commit — from `15`'s last section, *what each environment runs*, or its deploy record — against the default branch, which is what the remote's `HEAD` names, else `main`, else `master`, read from git and never guessed. **Warnings are real drift:** a commit not on the default branch at all, or an observation older than the environment's latest deploy — and a failed deploy as the newest row, which supplies no commit, warns that what runs there is unknown. **An environment merely behind is normal between deploys**, so how far behind goes on the informational line. No row, nothing to check; same root rule as `commits` |
| **workflow** | a workflow under `.github/workflows/` that `tracker.py pipeline` printed whose gate steps differ from the gate table's agent-run, task-scope rows and its `doctor` row — a command, a gate missing or extra, advisory against required, the order — or whose `push` branch filter differs from the one the deploy targets' `Trigger` cells give, present or absent; or a row or a target it would carry and cannot copy. **An error, because CI would otherwise run a second definition of green**, and a difference is decidable. **Only the setup block between the workflow's markers is never compared.** No printed workflow, nothing to check |
| **plan-hint** | the opening sentence of `CLAUDE.md` or `.claude/CLAUDE.md` — *This project is planned in …* — naming a directory other than the plan set the run reads: its first link, or its first code span where it has none, read from its own file's directory and from the repository root. **A warning, because the line is a hint every session reads and never the authority** — the search decides. Where neither file carries the sentence, nothing is said |
| **layout** | the shape `00`'s declaration block says the plan set is written in, `layout:`, against the newest one known. **Warnings:** an older one — a set with no such line reads as `1.0` — naming `/kf:bootstrap --restructure`, which is the person's to run; and a newer one, which a newer kraftFlow wrote, so the plugin is what to update. **An error:** a value that names no layout |

## Severity is a claim about decidability

**Errors are findings a machine can be sure of**: a dead anchor, an undefined id, an entry of a
must-tag class with no detection and no carrier.

**Warnings are findings it cannot.** Nothing mechanical separates a deferral *tag* from a
sentence that mentions an id, so that direction warns. **A check that fails the build on
something it cannot decide is a check people disable**, and then the decidable half goes with it.

> **`--strict` is where the undecidable half bites**, and that is what it is for: a human chose
> to run it, in a place where the cost of a false alarm is a re-run rather than a blocked
> afternoon.

## Reporting

- **Lead with errors, then warnings, and say both counts.** A report that mentions only what
  failed teaches people that warnings are decoration.
- **Name the file and the line's subject, not just the rule.** *"`10` links to `04 §3`, which
  does not exist"* is actionable; *"anchor error"* is a lookup task.
- **Do not describe a clean run as "all good" when warnings stand.** Say what they are.
- **Report the `info` line above the summary as a fact, not a finding** — where the commit
  cross-check starts and how many commits came before it, or that none cites a task yet, and
  how far behind the default branch each environment is. It counts as neither an error nor a
  warning, and the summary stays the last line.

## Never

- **Never repair anything.** This skill reports. A finding becomes a task with an id, or a
  `Fix (corrects N.M)` where something was wrong when written.
- **Never edit a doc to make a check pass.** That inverts the whole relationship: the check
  exists to tell you the doc is wrong, not the reverse.
- **Never silence a warning in the script.** Accepting one belongs in the deferral register,
  where it acquires a class, a blast radius and a carrier. **A suppression list is a second
  register with none of the obligations of the real one.**

## Finish

Report the counts, then the findings grouped by check, then **what to do about the first one** —
a report with no next action is a report that gets read once.

Where a finding should be accepted rather than fixed, say so and name what it would cost to
leave: that is a `DEF-#`, and it is written by the person who decided, not by this skill.
