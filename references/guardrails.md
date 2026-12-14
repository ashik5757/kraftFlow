# Guardrails

> **What this file is.** The opening interview that establishes a project's agent rules, the
> three places its answers land, and **which of those three actually bind.** Load it when
> bootstrapping a project or when adding a rule.
>
> It carries both halves: **where the starting set comes from** (§1–§3) and **how that set
> changes for the life of the project** (§4–§5). The chunk-level mechanics — loading the rules in
> force, the ad-hoc `RULES:` block, and the offer to turn a mid-chunk correction into a durable
> rule — happen inside the execution loop and are named here, never restated: they are
> `references/execute.md` §4.

**Every choice ships a ⭐ default, so a user who answers "defaults, go" gets a safe, opinionated
setup in one keystroke — all but target scale, the one question it never answers.** Target scale
is *asked, never defaulted*, on purpose: a default number would shape the design while reading as
a decision nobody made. (The parallel cap has no ⭐ either, but it is asked only once `parallel`
is chosen, which the defaults never do.) The defaults are chosen to be *safe*, never convenient:
every expensive or surprising capability starts off and is opted into. How each question is put —
the picker, the ⭐ first, what counts as an answer, and why the two below with no ⭐ are free
answers — is `references/asking.md`; **silence and a question in return never take a default.**

---

## 1. The interview

Eight groups. Ask them in this order — authority before evidence, evidence before process —
because a user who has just been asked what the agent may destroy answers the later questions
more carefully.

### Write authority

| Question | ⭐ Default |
|---|---|
| Which rung of the git ladder — `none`, `read`, `worktree`, `remote`? | **`none`** — no git command at all |
| May the agent edit files outside the current chunk? | No |
| May it add a dependency? | **Ask first, every time** |
| May it write schema migrations? | Yes, within the chunk |
| May it delete files? | Ask first |

> **Why git defaults to `none` rather than `read`.** Read-only is correct *for one trusted
> operator who has already decided*. A public methodology is installed by people who have not.
> `none` costs a single interview answer for anyone who wants more, costs nothing to anyone who
> does not, and **the question "may this agent touch my git?" is better asked than assumed in
> either direction.**

### Execution authority

| Question | ⭐ Default |
|---|---|
| Which deploy targets are enabled? | **None** |
| May the agent run the application? | No — **author the run config; the user runs it** |
| May it build images or artifacts? | No |
| May it touch a real datastore? | No |
| May it make network calls? | Only to install declared packages |
| May it run the validation gates? | **Yes, every gate marked `runs: agent`** |

### Evidence

| Question | ⭐ Default |
|---|---|
| Is a test required per task? | **Yes, for anything testable** — and when a task genuinely is not, **say so plainly at handoff** rather than silently shipping none |
| Which runner, linter and type checker? | Detected from the project manifest, confirmed row by row |
| What does "green" mean here? | Every required gate passes; an unrunnable gate is **red** |

### Scope discipline

| Question | ⭐ Default |
|---|---|
| Chunk-only, or may the agent range? | **Chunk-only** |
| May it refactor adjacent code it touches? | No |
| What triggers stop-and-ask? | **Anything outside the chunk**, without exception |

### Secrets

| Question | ⭐ Default |
|---|---|
| Where do environment values live? | Outside the repository |
| May the agent read a secrets file? | **Never read, never echo** |
| What is maintained instead? | An example file carrying keys with no values |

### Communication

| Question | ⭐ Default |
|---|---|
| Handoff in the four-part format? | **On** |
| A changelog entry per chunk? | **On** |
| Docs updated in the same change as the code? | **On** — *a doc that disagrees with the code is a defect, not a chore* |

### Concurrency

| Question | ⭐ Default |
|---|---|
| A phase's chunks — each in its own worker, or all in the session that started the run? | **Each chunk in its own worker** — one at a time under `sequential` |
| `sequential`, `parallel N`, or `wave`? | **`sequential`** |
| If `parallel`, what is N? | **asked, never defaulted** |
| Isolation by declared write scope, or by separate worktree? | Declared write scope |

> **Sequential is the default for the same reason git is `none`: the expensive, surprising option
> is the one you opt into.** A dozen concurrent agents is a real cost, and a thirty-task phase
> must not become thirty agents at once because nobody set a cap.

**A worker per chunk is the ⭐ because it is not that option.** One worker at a time is still one
at a time: it changes where a chunk runs, not how many run. The session that started the run
keeps the conductor's context — the tracker, the dispatch list, the boxes — so a long run does
not exhaust it, and every chunk starts from what is written. **Keeping chunks in the session** is
for a project that will not pay for sub-agents; it runs `sequential` whatever the next answer
says, and a bare `/kf:chunk <ids>` runs in the session either way (`references/orchestration.md`
§1).

**`N` is the one answer in this group with no ⭐ default**, and that is deliberate. A cap that
arrives by default is a cap nobody chose, which is the same thing as no cap with a number
written beside it. **`wave` is the uncapped mode** — every chunk that may run together, at once —
and it is offered last rather than first, because on a wide phase that can be fifteen chunks.

**Worktree isolation trades scope declaration for merge conflicts**, and the trade is not
symmetric: a scope collision is caught *before* the work by `wave`, where a merge conflict is
discovered *after* it. It earns its place only where tasks genuinely must touch shared files.

### Standing assumptions

| Question | ⭐ Default |
|---|---|
| `PROJECT_PHASE`? | `development`, **with its written revocation clause** |
| Are breaking changes allowed? | Yes, while `development` |
| Data policy? | Wipe-and-reseed while `development` |
| Target scale — the number that matters? | Asked, never defaulted |

**A project adopting this against a system already running starts at `PROJECT_PHASE = production`
instead**, so every allowance is withdrawn from its first task rather than withdrawn later by
someone's memory.

---

## 2. Three outputs, and only one of them binds

The interview's answers are sorted into three destinations by **how they are enforced**:

| Output | Lands in | Enforcement |
|---|---|---|
| Numbered **`R-#` rules** | `CLAUDE.md` | **Honour system.** The agent is asked, and may fail. |
| **Deny patterns** | `.claude/settings.json` under `permissions.deny` — and a lab root's in `.claude/settings.local.json`, below | **Harness-enforced.** The agent *cannot* do it, regardless of intent. |
| The **definition-of-done block** and the chunk prompt | `10-PROGRESS-TRACKER.md`, `prompts/chunk.md` | **Doctor-checked.** A violation is reported after the fact. |

### What can actually be denied

Only rules expressible as a command or path pattern reach the harness bucket. These do:

```
Bash(git *)              Bash(git push *)          Bash(git push *--force*)
PowerShell(git *)        Bash(git commit *)        Bash(git add *.env*)
Read(./**/.env)          Read(./**/*.pem)          Edit(./**/.env)
```

A shell pattern is written for `Bash` and again for `PowerShell`, since each tool has its own
rules. A secret file is denied to `Read` and to `Edit` — a `Read` deny also stops it being
written, and a `Write(<path>)` rule is accepted and never matched.

These do not, and must live as `R-#` rules instead: *"implement only what the chunk names"*,
*"ask before adding a dependency"*, *"write a test for anything testable"*, *"never leave a box
flipped without an as-built note"*. **Intent cannot be pattern-matched.**

### The templates

| Template | Copied to | Holds |
|---|---|---|
| `templates/CLAUDE.md` | `<project>/CLAUDE.md` | the numbered `R-#` rules and the definition-of-done block |
| `templates/claude-settings.json`, or `claude-settings-read.json`, `-worktree.json`, `-remote.json` | `<project>/.claude/settings.json` — **one of the four**, for the rung the interview chose | the `permissions.deny` list for that rung, the floor included |
| `templates/claude-settings-lab.json` | **added to** `<project>/.claude/settings.local.json`, `<lab-root>` filled in, by `rules lab <lab root>` on a lab root's first build | the same secret denies written for the lab root, and a deny on pushing a `lab/` branch on both shells |

**A lab root's denies go to the local settings file, never the tracked one.** The project's
secret denies are written relative to where a session starts, so they stop at the repository, and
a lab root beside it holds a replica's environment file. Its rules must name the lab root by its
absolute path — `//<lab-root>/**/.env`, the platform's absolute form — and **an absolute path in
`.claude/settings.json` would publish the machine's layout with the repository.** The local file
is this clone's alone, and the platform merges its denies with the project's rather than replacing
them. It is kept out of git by an anchored line in `.git/info/exclude`, written first wherever git
does not already ignore it: the platform keeps the file out of git only when it writes the file
itself.

> **The settings template is deliberately *not* stored at `templates/.claude/settings.json`.** A
> settings file sitting at that path inside this repository risks being read as configuration
> *for* this repository rather than as content to copy — and the file it would be applying is a
> deny list. **A template that can accidentally execute is not a template**, so the destination
> is documented here and the stored path is inert.

The deny list is the **`none`** rung's unless the interview chose another — `none` is its
default. What each rung denies, the floor every one of them carries, and what that floor's
patterns cannot see are the git ladder's — `references/operations.md` §2.

---

## 3. The honesty table

**The interview must tell the user which of their own rules actually bind.** It reports back in
exactly this shape, and it does not round up:

| Your rule | Bucket | What that means |
|---|---|---|
| *"Never write to git history"* | **harness** | The command is blocked. This one holds even if the agent is confused, context-starved or wrong. |
| *"Run the tests before handing off"* | **doctor** | Not prevented. Detected afterwards, when someone runs the check. |
| *"Don't refactor adjacent code"* | **honour** | Asked for. Not detectable mechanically, not prevented. **This one depends on good behaviour.** |

> **A rule the harness enforces beats a rule the agent remembers.** Not because the agent is
> untrustworthy, but because the harness is *indifferent* — it does not get tired, does not
> misread a long context, and does not decide the rule probably does not apply this once.
>
> **Pretending all three buckets are equal is how people end up surprised.** A user who believes
> their no-commits rule is enforced, when it is a sentence in a markdown file, has a false model
> of their own safety — and will discover it at the worst possible moment. Say which is which,
> every time, even when the honest answer is *"that one is a request."*

**Where a rule could be moved to a stronger bucket, say so and offer.** *"You asked that I never
touch the datastore. That is currently an honour rule; it can be a harness rule if I add a deny
pattern for the client command — shall I?"* Most users say yes, and nobody who is not asked ever
discovers the option existed.

---

## 4. The lifecycle

**The interview produces the starting set, never the final one.** Every project discovers rules it
could not have anticipated on day one, and most of them are narrower than *global, forever*.

### Three scopes

| Scope | Written to | Lives for | Example |
|---|---|---|---|
| **Global** — `R-7` | `CLAUDE.md` | until retired | *"Never write to git history."* |
| **Phase** — `R-14@4` | that phase's opening brief in `10` | that phase only | *"Phase 4 is rename-only — no new endpoints, no behaviour change."* |
| **Chunk** — unnumbered | the `RULES:` block of the chunk prompt | one chunk | *"Don't touch the serializer, I have it open."* |

A phase rule takes its number from **the same sequence as a global one** and qualifies it with
`@<phase>`. The scope is an address, not a second id space: promoting `R-14@4` to global strikes
the `@4` and changes nothing else, and two rules can never collide across scopes.

> **A chunk rule is deliberately unnumbered.** A number is a promise that something can cite it
> later, and a rule that expires at handoff has no later. Numbering them would also hand the
> project's id sequence to whoever is typing a prompt. **If it deserves a number it deserves a
> scope** — which is what promotion is for.

### Adding a rule — three questions, in this order

1. **What scope?** Default to the narrowest that covers the case. A rule written global because
   nobody asked is the rule that blocks unrelated work in month four.
2. **Which bucket — harness, doctor or honour?** (§2–§3.) **Offer the stronger bucket** wherever
   the rule could be expressed as a deny pattern.
3. **Does it supersede a standing rule?** If the answer is anything but a clear no, the next
   section applies.

### A contradicting rule is refused, not merged

**Two live rules giving opposite instructions is worse than either rule alone.** The agent
follows whichever it read last, the user believes both are in force, and the disagreement
surfaces as unpredictable behaviour rather than as a conflict anybody can see.

Read the standing set before adding. A contradiction is **the same subject carrying opposite
permission**, and narrowing is not contradicting:

| | Example | Verdict |
|---|---|---|
| ✗ | `R-6` *Never run a git command.* + `R-14` *Commit after each chunk.* | Opposite permission, same subject. **Refused.** |
| ✓ | `R-2` *Implement only what the task names.* + `R-14@4` *Phase 4 is rename-only.* | Same direction, narrower. Allowed — **this is what phase scope is for.** |

When a contradiction is found, say so and offer exactly three routes. **Never a merge, and never
a silent precedence rule** — *"the narrower one wins"* sounds principled and means the user's own
rules are being adjudicated by something they were never shown:

| Route | What happens |
|---|---|
| **Supersede** | The new rule cites the old, and the old is retired **in the same edit**. Exactly one of them is live at the end of the turn. |
| **Rewrite** | Narrow one of the two until they no longer overlap — usually by giving the new rule a phase or chunk scope. |
| **Withdraw** | The new rule is not written. Name the standing rule that prevented it, by number. |

> **This detection is a reading, not a proof.** Contradiction between natural-language rules is
> not mechanically decidable, so the honest statement is that the agent re-reads the set before
> adding and asks when it is unsure. That is affordable only because the set is small — **a rule
> set too large to re-read before an addition has already stopped working**, and that is worth
> noticing when it happens rather than engineering around.

### Retiring

A rule is never deleted. It is struck through in place with its date, its reason and the record
that retired it, in the form `references/notation.md` defines for every register. What is
specific to `R-#` is *which record gets cited*: an `A-#` where the plan moved under the rule, a
task id where the work did.

```markdown
- ~~**R-7.** Never touch the staging datastore.~~
  **Retired 2026-10-14 (A-6):** staging became ephemeral and is rebuilt per run; the rule now
  blocks work it was never written to prevent.
```

**Ids are append-only** — a retired `R-7` never becomes a new `R-7` — under the same allocation
rule as every other register. A rule file whose numbers have been tidied is a rule file whose
citations, across six months of handoffs, now point at the wrong rules.

### Promotion — the rule nobody wrote down

**A chunk rule restated three chunks running is a global rule in disguise.** Each statement feels
cheap, and the pattern is invisible from inside any one chunk — which is exactly why it needs a
detector rather than attentiveness: something that reads the handoffs side by side, reports the
repetition and offers the promotion. `doctor` carries no such check, so the repetition is noticed
by a person or not at all. The promoted rule takes a **new id at the moment it becomes durable**,
because that is when it starts being something work can cite.

The other origin is *a correction made mid-chunk* — **the more common of the two by a wide
margin.** It is handled where corrections happen, at handoff, and belongs to the chunk loop —
`references/execute.md` §4, *the correction offer*. A methodology that grows rules only through
an opening interview grows none at all after day one.

---

## 5. Rules are citable

Every `R-#` is numbered so that work can **point at it**:

```markdown
**Not completed** — the integration test is not written: **R-7** forbids touching the live
datastore.
```

> **A rule that keeps appearing in *Not completed* is a rule costing more than it saves — and
> because it is numbered, that is visible rather than merely felt.** Citation is what turns a
> rule set from a list of good intentions into something a project can measure and revise.
