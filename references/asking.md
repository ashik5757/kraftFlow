# Asking

> **What this file is.** How every kraftFlow skill puts something to a person — which of four
> instruments it is using, how each one is asked, and what counts as an answer to it. Load it
> **at the moment a skill is about to ask**: an interview step, an approval, an offer at
> handoff, a stop-and-ask.
>
> **The failure it exists against is silent.** An interview that reads a clarifying question as
> taking the default writes the default into the plan, and the record then says the person chose
> what they had only asked about. Nothing goes red, and the plan carries a decision nobody made.

---

## 1. Four instruments, and only three of them are questions

| Instrument | What it puts to the person | Default | Asked through |
|---|---|---|---|
| **Choice** | a pick among options the skill can enumerate | one ⭐, first and labelled | the picker — or the page, opt-in and a preflight's only (§3) |
| **Free answer** | something only the person has — a sentence, a number, a reason, the roadmap | none | plain text |
| **Consent** | the last thing between the agent and an act it cannot take back | **never** | plain text, typed, naming the thing |
| **Correction pass** | the agent's reading of evidence, shown so a wrong line gets caught | the reading itself | plain text, never behind a picker |

**Pick the instrument before writing the question**, by four tests in this order — the first
that holds decides:

1. **Is the answer the last thing between the agent and something the skill cannot take back?**
   An act that leaves the repository, a known defect turned into a permanent position, a harness
   guarantee withdrawn while it is in force, a reviewed blend whose ids become permanent once
   applied. → **consent.**
2. **Would the options have to be invented?** A reason, a sentence, a number nobody may default.
   → **free answer.**
3. **Does every line come from something the agent read?** → **correction pass.** A line that
   needs a preference, a permission or an appetite for risk is pulled out and asked as a question
   of its own.
4. Otherwise → **choice**: the options are enumerable, each sets something a later answer can set
   back, and the ⭐ is the safe one.

> **Why four and not two.** *Question* and *answer* are one shape in conversation and four here,
> because reading silence wrongly costs four different things. Silence on a choice taken as its
> ⭐ records a decision nobody made. Silence on a consent taken as yes performs an act nobody
> agreed to. A free answer has nothing to default to. And a correction pass that waited for an
> answer would turn a reading the evidence already supports into a form somebody has to fill in
> — the interview it exists to avoid.

**A widening is a choice until something is in force.** Bootstrap's git rung and deploy targets
are choices: the ⭐ is `none` on both, so the cheap answer grants nothing, and the honesty table
reports what binds before the interview ends. Enabling a target is never consent to a deploy —
production asks every time (`references/operations.md` §3). **Removing a deny pattern that is
already in force is consent**: somebody may be relying on it without knowing it moved, and the
deny list is the one bucket nobody can audit by reading prose.

---

## 2. The picker — what it can carry, verified

The picker is Claude Code's `AskUserQuestion` tool. **Its limits were read on 2026-11-21**, from
the Claude Code documentation where it states them and from the tool's own definition where it
does not; the last column says which. **A limit that moves is corrected here, once**, and every
skill citing this file inherits the correction.

| Limit | What it is | Source |
|---|---|---|
| Questions per call | 1–4 | docs |
| Options per question | 2–4, each a `label` and a `description` | docs |
| Label length | 1–5 words | tool definition |
| Header chip | at most 12 characters | docs |
| Several picks | `multiSelect`, per question | docs |
| Free text | an **Other** row and a notes field on every question; the person may also dismiss the questions and reply in their own words | docs |
| Removing **Other** | not possible — any question can come back as free text, a question included | tool definition |
| The recommended option | placed first, its label ending `(Recommended)` | tool definition |
| Option previews | a monospace box per option, single-select questions only | tool definition; the Agent SDK documents previews as opt-in |
| What is on screen | **possibly only the dialog** — text and tool results from earlier in the turn may be hidden while it is open | tool definition |
| Declining | the person can dismiss the dialog; the call returns an error and no answer | tool definition |
| Idle timeout | off unless the person sets one; when it fires, the dialog submits whatever was already selected and tells the agent the person may be away | docs |
| Where it cannot be used | a sub-agent · a `-p` run with no permission host · `dontAsk` mode, which denies it · a run with permission prompts turned off · a skill that lists it in `disallowed-tools`, until the person's next message | docs |

Read from `https://code.claude.com/docs/en/` — the pages `agent-sdk/user-input`,
`tools-reference`, `headless`, `hooks` and `skills`.

---

## 3. A choice

**Through the picker, whenever the picker exists.** It costs the person one keystroke a question,
and it hands back an answer the skill can read without interpreting.

**The page is the second surface for a choice, and only a preflight's** — opt-in, through
`/kf:preflight --ui` (`references/preflight.md` §8), never a default. **Every rule in this section
holds there unchanged**; what moves is the mechanism. A question in return goes into the call's
thread and the call never closes, so asking the same item again is structure rather than
discipline; and **only the call's own controls answer it** — a pick, *Other*, the note — never a
sentence in its thread.

### How it is written

- **The ⭐ option goes first, its label ending `(Recommended)`**, and its description says why —
  a ⭐ never appears without its reason. The platform's own mark is used rather than a second one,
  because the person reading the dialog already knows what it means.
- **Every question stands on its own.** The dialog may be all the person can see, so the question
  names its subject, the header chip names it again in twelve characters or fewer, and each
  description says what that option does. A question that leans on the text above it is answered
  by somebody who cannot see that text.
- **Up to four in one call, and only when they are independent.** A question whose options depend
  on another's answer waits for that answer.
- **More than four options is not a picker question.** Split it, or ask it in plain text with
  every option listed.
- **A choice with no ⭐ is asked in plain text.** The picker's first option is the reflex answer,
  so a question that must not have a default must not have a first option.

> ✗ *"Which of these?"* — `The first` · `The second`
>
> ✓ *"Where do the decision register, the open questions and the amendment records live?"* —
> `Separate files (Recommended)`: *`08`, `09` and `12` as files of their own* · `Folded into 10`:
> *three sections of the tracker, between the definition of done and the changelog*

### What counts as an answer

- **A pick.**
- **Free text that names an option, or settles the item in other words.** Free text that maps to
  no option is read back — what it would mean, as written — and the same item asked again. **It
  is never rounded to the nearest option.**
- **A pick is read with its note.** A note that asks something or attaches a condition makes the
  pick not yet an answer: the note is the reply.
- ***"Defaults, go."*** Every choice still open takes its ⭐, and the record says the person took
  it. It answers nothing that has no ⭐ — a consent, a free answer, a choice deliberately left
  without one — and those are still asked.

### What is not an answer — and never becomes the ⭐

**A question answered with a question is not an answer.** Explain, then ask **the same item
again** — the same options, the same ⭐ — with the substance of the explanation written into the
question and its descriptions, since the dialog may hide the explanation itself. If explaining
shows the options were wrong, say so: the corrected question is a new item, not the old one
quietly rewritten.

> *"Which git rung?"* → *"what would `worktree` let you do?"* → explain: commit, branch and stash
> locally, never push → ask the same four rungs again, ⭐ still `none`, with that sentence now in
> `worktree`'s description. **Recording `none` because the reply was not a pick is the failure
> this rule exists for:** the record says the person chose the strictest rung, when what they did
> was ask what the next one meant — and nothing afterwards shows the difference.

| Reply | What it is | What happens |
|---|---|---|
| about something else, or only carrying on the conversation | silence on this item | it stays open |
| a dismissed dialog | **not an answer, and not the default** | end the turn naming the item as open, in plain text; never reopen the same dialog in the same turn |
| a dialog closed by the idle timeout | silence — **including any selection it submitted**, made and never sent | ask again, saying what had been selected |

**The timeout's own instruction is overridden here.** The platform tells the agent to proceed on
its own judgment; in a kraftFlow skill that judgment is already fixed, and a selection the person
never sent is not something they said.

### An unanswered choice stays a question

**The work may run on the ⭐; the record never says it was chosen.** Where the answer was going
to be written into the plan — a design question, an interview answer bootstrap records — the item
goes into the open-questions register as a `Q-#` carrying that ⭐: a default on the record as
provisional, which is *never answer a design question silently* (`references/method.md` §3) at
work rather than an exception to this file. Every other unanswered choice — an offer, a
stop-and-ask, a question before an act — leaves its act waiting.

**When the ⭐ is to do nothing, an unanswered item and the ⭐ leave the same files** — no rule
written, nothing applied — which is what makes a do-nothing default the safest kind. It is still
not an answer, and nothing records it as one.

---

## 4. A free answer

**In plain text, even where the picker exists.** Options for an answer only the person has would
be the agent's words offered back to them, and the cheapest reply is to accept one.

- **A reason is always a free answer** — the reason a gate was skipped, the reason a deferral is
  accepted. Both are quoted verbatim afterwards, and **a reason picked from options the agent
  wrote is the agent's sentence with the person's name under it.**
- **A number nobody may default is a free answer** — a concurrency cap, the target scale — for the
  same reason a choice with no ⭐ is (§3): a first option is a default in all but name.
- Everything else in §3 holds: a question in return is explained and the same item asked again,
  and silence leaves it open.

---

## 5. A consent

**Typed, naming what is consented to, so the answer contains something only the prompt could
supply.** Never a picker button, never defaulted, never answered by *"defaults, go"*.

> **A question somebody can answer `yes` to without reading is not consent.** A button is a `yes`
> with a border round it: answerable by reflex, and — because the dialog may hide what came before
> — answerable without the thing being consented to even on screen. **The appearance of consent
> is worse than its absence**, because it closes the question of whether anybody looked with an
> answer nobody checked. A name or an id copied out of the prompt cannot be produced without
> reading the prompt, and costs seconds.

**The prompt names the thing first; the answer names it back; consent is spent on what it named.**
A different commit, a changed blend, another pattern is a new ask — and an answer approving
something the prompt did not say, *"yes, but skip that gate"*, is a request for a different act.

**A question in return is not a miss.** Answer it, then ask again with the same content — §3's
explain-and-ask-again. A miss is a reply that tries to answer without naming the thing: `yes`,
`go`, `do it`.

| Consent | The answer names | Its procedure |
|---|---|---|
| a deploy, wherever the target's `Consent` column asks — and always where real users or real data are on the other end | the target and the short sha | `references/operations.md` §3 |
| applying an amendment | the `A-#` its preview proposes | `references/amend.md` §4 |
| accepting a deferral | the entry, in the command itself — and the reason, as a free answer | `references/deferrals.md` §8 |
| accepting an inherited deferral at adoption | each entry, one at a time — never ticked from a list | `references/bootstrap.md` §6 |
| a refresh — the plan catching up with work done outside it | the last commit it read, as *I consent to the refresh through `<sha>`* | `references/bootstrap.md` §8 |
| a restructure — to a newer layout, or of a target | the layout, as *I consent to the restructure to layout `1.2`*, ending *as A-`<n>`* where its preview proposes one; or the target, as *I consent to the restructure of `<target>`* | `references/restructure.md` §4, §6 |
| removing a deny pattern in force | each pattern that moves | `references/guardrails.md` §4 |
| opting out of the git floor | the floor rule, in those words | `references/operations.md` §2 |
| loading a supplied copy of a server's data into a lab | the file and the lab | `references/lab.md` §7 |
| a lab's session override | the default set aside | `references/lab.md` §10 |
| a lab's teardown — `down` in any form, a worktree holding changes | the lab | `references/lab.md` §9 |

**Two of these are never offered.** Accepting a deferral through `deferrals` and opting out of
the floor happen only when the person asks in words. A skill may say the exit exists — a deploy
refusal says *living with it costs a decision record* — and never offers to take it. Adoption is
the one place acceptance is asked, because sorting inherited defects is the residue no code can
answer; the person names the entries they accept, and every entry not named stays open.

**Where a skill can make the cheap shape unavailable, it does.** `deploy`, `amend` and
`deferrals` list `AskUserQuestion` in `disallowed-tools`, so a consent cannot be offered as
something to click. Each asks nothing but its consent (§8), so no choice loses the picker, and the
removal holds only while the skill is active. In `rules`, which also asks choices through the
picker, the same rule is discipline rather than structure, and is stated here as exactly that.

---

## 6. A correction pass is not a question

**A correction pass shows the agent's reading of evidence and proceeds on it unless corrected.**
Bootstrap's derived doc set, the gate commands proposed from presets, Path D's inferences about a
running system and `explain`'s two-field proposal for an undefined role are all passes. Correction
is the better instrument wherever evidence exists: people reliably spot a wrong sentence about
their own system, and reliably fail to recite it.

**Silence lets a pass stand and never takes a question's default — two rules, not one rule
broken.** What a pass proceeds on came from evidence the agent read, and the record attributes it
there. What a choice's ⭐ would record is a decision, and only the person can make one.
Proceeding on a pass after silence acts on what the repository already says; taking a ⭐ after
silence writes the person's name under something they never said.

Three rules keep a pass from becoming a way to ask a question without asking it:

1. **It carries only what the evidence answers.** Anything evidence cannot settle — a preference,
   a permission, an appetite for risk — is pulled out and asked as a question of its own.
   Bootstrap's doc-set step is the model: the external boundary is inferred and shown in the pass;
   where `08`, `09` and `12` live is a choice, asked separately. The gate table makes the same
   split inside one row — the command is detected and proposed; scope, `runs` and `required` are
   never presets.
2. **It is never shown behind a picker.** The dialog may hide everything before it, and a pass
   nobody saw has corrected nothing while reading as checked. **A pass and a picker on the same
   step never share a turn:** the pass goes out, the reply comes back, then the question opens.
3. **It lands where a correction is an edit** — a row, a field, a mark in `00` — and never on
   anything a consent would be needed to undo. A correction changes the evidence, and the line
   follows it.

| Pass | Proceeds | A correction |
|---|---|---|
| bootstrap's derived doc set | on the reply to it, which may correct nothing | changes the answer a trigger reads; the mark follows |
| `explain`'s lazy role definition | **in the same turn** — written, then answered from; never through the picker, whose dialog would make the turn wait | arrives later, as an edit to the role's row |
| the gate commands proposed from presets | on the reply | edits the row |
| Path D's inferred modules, stack and boundary | on the reply, area by area | edits the map |
| the documents the project already has, on Paths B and D | on the reply — nothing is copied before it | moves a document between `_reference/`, `_prior/` and *left in place* |
| the open tasks a restructure reads for local checks | on the reply — nothing is previewed before it | moves a task between *local check* and *task* |
| what a restructure found in its target, and what happens to each original | on the reply — the preview as corrected is the one the consent is given against | moves a finding between a doc update and a task, drops it, or names a section it missed |
| a goal's targets and flows, from `plan --goal` | on the reply — nothing is written before it; a reply that moved the targets brings the new grouping back once more | edits the targets, or a row of the authored table |

**A question in reply to a pass is answered, and the pass still stands open for correction.** No
item was asked, so there is nothing to ask again.

---

## 7. Where the picker cannot be used

| Where | Instead |
|---|---|
| `deploy`, `amend` and `deferrals`, which remove it | nothing changes — each asks only a consent, typed anyway; the reason `deferrals` takes with one is a free answer, in plain text anyway |
| a sub-agent — a worker under a conductor | **it asks nobody.** The question goes back in its result, unanswered, and the conductor asks it |
| `dontAsk` mode, a run with permission prompts off, a `-p` run with no permission host | plain text, under every rule above. The question ends the turn — in a `-p` run, the run — with the item open, and the result says so |

**The page is refused wherever nobody can read it** — a sub-agent, `dontAsk` mode, a run with
permission prompts off, and any `-p` run — and the refusal names the route in this table
(`references/preflight.md` §8).

**Plain text keeps every rule the picker carried.** The questions are numbered, each standing on
its own; the ⭐ option comes first, marked ⭐ with its reason; one reply may answer all of them, by
number or in words. **A missing picker never turns silence into the default** — a worker that
answers its own question with the ⭐ has written a decision with nobody's name on it, which is
§3's failure arriving by way of the conductor.

---

## 8. Every question the fifteen skills ask

| Skill | Question | Instrument | Asked |
|---|---|---|---|
| `bootstrap` | where the plan set goes, when `docs/` holds anything but dot-files and the lab's records, `_lab/` | choice — ⭐ a new directory, `docs-kf/`, then `dev-docs/`, each offered only while free, the next moving up to ⭐ — both taken, the first free of `docs-kf-2/`, `docs-kf-3/`, …; or the same `docs/`, beside what is there. A clash on the same `docs/` puts it back | picker, before the interview |
| | a new directory's name of the person's own — or another, after one is refused as taken | free answer | the picker's **Other** row, or text |
| | which path, when the input is ambiguous | choice — ⭐ the path the evidence supports, and D wherever real data is possible | picker |
| | absorb or replace a prior rule file | choice — ⭐ absorb, which loses nothing | picker |
| | Paths B and D: the documents the project already has | correction pass — each document found with the place proposed for it: `_reference/`, `_prior/`, or left in place; `_prior/` wherever superseded or in force cannot be told | text, ending the turn; nothing is copied before the reply |
| | Path B: is there real data anywhere? | choice — ⭐ *yes, or not sure*, which switches to Path D | picker |
| | the vocabulary lock | correction pass where the path has evidence; free answer on Path C | text |
| | the scope boundary | choice — ⭐ *no*, written plainly in `01 §2`, so a wrong *no* is loud | picker |
| | the reader-roles | correction pass over a proposed subset; a custom role is a free answer | text |
| | the derived doc set | correction pass | text, ending the turn |
| | where `08`, `09` and `12` live | choice — ⭐ separate | picker, after the pass's reply |
| | the guardrails interview | choices, each ⭐ in `references/guardrails.md` §1 — among them where a phase's chunks run, ⭐ each in its own worker — except a parallel cap and the target scale, which are free answers | picker |
| | runner, linter and gate commands | correction pass; each gate's scope, `runs` and `required` are choices | text, then picker |
| | Paths B and D: what the first tracker covers | choice — ⭐ the work the person means to do next, and the parts of the system it touches; the whole system; or one area they name. On the ⭐, the work is a free answer and the parts it touches a correction pass; the area is a free answer | picker, once the system is inferred; the pass after the reply |
| | the per-path interviews, and the rest of Path D's residue | free answers — except a spec contradicting itself, a choice whose ⭐ becomes the `Q-#`'s default if unanswered | text |
| | Path D: which inherited deferrals are accepted | **consent**, per entry | typed |
| | `--refresh`: the work found outside the plan | correction pass over the preview — a doc update or a reconcile task per row — then **consent**, naming the last commit read: *I consent to the refresh through `<sha>`* | text, ending the turn; then typed, against the preview as corrected |
| | `--restructure`, called bare: what to restructure | choice — ⭐ the layout upgrade, offered only where `00` declares an older layout; then each document its scan found, a row each, saying in one line what it left out and why; then a target of the person's own, a free answer. At the current layout with nothing found, it says so and asks for a target | picker where the upgrade is offered and the rows number two to four, the free answer its **Other** row; text otherwise |
| | `--restructure`, the layout upgrade | correction pass over the open tasks, each a local check or a task — then **consent**, naming the layout: *I consent to the restructure to layout `1.2`*, ending *as A-`<n>`* where the preview proposes one | text, ending the turn; then typed, against the preview |
| | `--restructure <target>`: what was found, and each original's fate | correction pass over the one preview, then **consent**, naming the target: *I consent to the restructure of `<target>`* | text, ending the turn; then typed, against the preview as corrected |
| | `--restructure` naming the `CLAUDE.md` that holds the plan's rules, or a document already brought in | not asked: the first stops and names `/kf:rules`; the second is left alone while unchanged, and handed to `/kf:amend` once changed | — |
| | `--restructure` on a layout newer than the newest known, on a value naming no layout, or beside a snapshot no run finished | not asked: stopped, naming the plugin to update, the line to correct, or the snapshot and its restore list | — |
| `rules` | scope; bucket | choices — ⭐ the narrowest scope that covers the case; ⭐ the strongest bucket the rule can be expressed in | picker |
| | does it supersede a standing rule? | choice with no ⭐ — only a clear *no* proceeds; anything else is the refusal | text |
| | the refusal: supersede · rewrite · withdraw | choice with no ⭐ — one would be a precedence rule of the agent's own | text |
| | removing a deny pattern in force | **consent** | typed |
| | `lab <lab root>`: a lab root's denies | not asked — the template's patterns written with the path filled in, each named; a path inside the repository refused | — |
| `amend` | approve the preview | **consent** | typed; the picker is removed |
| `deferrals` | `accept` | **consent**, given by the command naming the entry | typed; the reason is a free answer; the picker is removed |
| | `close` | not a question — the command names the entry and the task that closed it | — |
| `deploy` | this commit, to this target | **consent** | typed; the picker is removed |
| `lab` | the lab root, on a project's first run | free answer, with nothing offered first; a path inside the repository refused and asked again | text |
| | which lab, when called with none | choice — each lab on record, or a new one | picker |
| | the kind, and a new lab's name | choice — a replica of a named server, or a dev lab; the name a free answer, in lowercase letters, digits and dashes | picker; the name in text |
| | a replica's commit and its server's shape | correction pass — the commit with its source and date, the shape read from the repository beside the person's description | text, ending the turn |
| | a dev lab's source | choice — ⭐ a `lab/<lab>` branch in a worktree of its own; or the project's working tree | picker |
| | the runtime | choice — ⭐ docker, where the project starts in it as it stands; the native runtime, isolated; the person's own steps | picker |
| | the data | choice — ⭐ fresh; seeded from what the repository holds; a copy the person supplies | picker |
| | where a fix is made | choice — ⭐ a lab branch; or the project's working tree | picker |
| | loading a supplied copy of a server's data | **consent**, naming the file and the lab | typed |
| | a session override | **consent**, naming the default set aside | typed |
| | a teardown that removes — `down` in any form, a worktree holding changes | **consent**, naming the lab | typed |
| `chunk` | more than three ids | choice — ⭐ the first three named | picker |
| | something outside the task seems necessary | choice — ⭐ stay inside the task and report it | picker |
| | a parallel cap | free answer | text |
| | `--phase` or `--flow` with no preflight of the run newer than a change to its tasks, or no clean validation after it | choice — ⭐ *preflight first*, or *validate first*: nothing dispatched, ending with the next-session prompt; *run now*. Never a refusal | picker, once, before the first dispatch |
| | `--no-verify` with no reason | not asked: refused. A reason volunteered is a free answer | — |
| | keep a correction as a rule | choice — ⭐ *no*, first: *no · global · this phase only* | picker, once, at handoff |
| `plan` | a design question put to the person | choice — ⭐ the recommendation; unanswered, it is the `Q-#` carrying it | picker |
| | `--goal`: the goal's targets, its file's name and event, and the flows proposed | correction pass — the flows shown with their block, or, for a goal with a file, the table as it would change and its block | text, ending the turn; nothing is written before the reply, and a reply that moved the targets brings the new grouping back once |
| | `--goal`, a goal with a file: a new row placed above a kept one | choice — ⭐ *keep the letters*, flows running in row order out of letter order; *re-letter in row order*, which renames kept flows, so a prompt naming a flow's letter would mean another | in the correction pass, as an item the reply may change |
| | `--goal`, a goal with a file: no place holds a joined task without changing a row the person made | choice — ⭐ the first change the command prints that holds: the later flow moved above the earlier, the earlier below the later, or the joined task taken into the flow that waits on it. None holding, the person reorders the rows | text, ending the turn; nothing is written, and no grouping is shown until a change is picked |
| `preflight` | each call a run's tasks would stop on — an open `Q-#` a task names, a choice a task leaves to whoever implements it | choices — ⭐ the register's own for an open `Q-#`, the recommendation for a new choice; unanswered when the preflight ends, a `Q-#` carrying it | picker, four a round, after the `Read:` pass's reply |
| | an open task with no `Read:` | correction pass — a list proposed from the docs the task and its phase brief name | text, ending the turn; written into the open line on the reply |
| | a consent the run will need; a `runs: user` gate | not asked — each named, with the task that meets it, since neither can be settled before the run | — |
| | `--validate`: each finding | as a preflight's call — a choice, its ⭐, unanswered a `Q-#` carrying it. A sub-agent asks nobody and returns its findings; the session asks them | picker, four a round |
| | `--validate` in the session that ran the preflight | not asked: refused, ending with the next-session prompt. A sub-agent runs it only on the person's word, never offered as the default | — |
| | `--ui`: each call, and with `--validate` each finding | choices, as without it — two to four options, the ⭐ first with its reason; unanswered when the preflight ends, a `Q-#` carrying it | the page, every independent call a round, after the `Read:` pass's reply in the terminal |
| | `--ui`: a question about a call | not an answer — answered in the call's thread; a reply that would settle the call is read back there, and the call stays open until its own controls move | the call's thread |
| | `--ui`: a drawing of a call's options | not asked — drawn only when the person asks in words: `draw` and the calls after the run, holding for the whole preflight, or in the call's own thread, which draws that call alone. Every option a card, drawn from the call's cited sections or left out in fixed words — at least two drawn — and no other; nothing on the page draws. The words without `--ui` are answered in the terminal, and the picker asks as it would have | the page, each option's drawing on its card |
| | `--ui`: a consent the run will need; a `runs: user` gate | not asked — each named, in the menu under *Named, never asked* | the page, read-only |
| | `--ui`: the approvals its commands and hand-over files may need | not asked by the skill — named before the page opens; the person's permission mode asks | the terminal |
| | `--ui` where nobody can read the page, or no Python runs | not asked: refused, naming the picker or plain text instead | — |
| | the next-session prompt as a file | not asked — the prompt is given in the reply, and written to `temp/handoff/` only on request | — |
| `review` | a design doc or words: the tasks they resolve to, and which are reviewed and which are not | correction pass | text, ending the turn; no code is read before the reply. Ids, a phase or a flow file need none |
| | invoked in a session that wrote any of the target's code | not asked: refused, ending with the next-session prompt. A sub-agent runs it only on the person's word, never offered as the default | — |
| | each finding's route | not asked — each finding carries one, a proposal the person takes, or turns into a deferral they write | — |
| | the next-session prompt as a file | not asked — the prompt is given in the reply, and written to `temp/handoff/` only on request | — |
| `explain` | an undefined reader-role | correction pass — `Owns` and `Never needs` proposed | text, never waiting |
| | a role named after an actor | choice with no ⭐ — which is meant | text |
| `challenge` | adopt the alternative, or keep the decision — on an *Overturned* verdict | choice — ⭐ the verdict's side, adopt | picker, once, after the verdict |
| | an *Undecided* call | choice — ⭐ the recommendation; kept, the rejected alternative is recorded; unanswered, the `Q-#` carrying it | picker, after the verdict |
| | the questions an adopted or forced alternative leaves open | choices, each ⭐ the recommendation; unanswered, a `Q-#` carrying it | picker, four a round, before its record is written |
| | an *Upheld* verdict | not asked — the person forces the alternative, or asks for the record, by saying so | — |
| `method` | a stop-and-ask, in ordinary work | choice — ⭐ stay inside the task | picker |

**Two skills ask nothing.** `verify` reports a `runs: user` gate as awaiting rather than asking
anybody to run it. `doctor` reports, and a finding worth accepting becomes a deferral written by
whoever decided.

---

## 9. What this file does not cover

| For | Read |
|---|---|
| The deploy prompt, its blast radius and the refusal | `references/operations.md` §3 |
| The guardrails interview's groups and each ⭐ | `references/guardrails.md` §1 |
| How bootstrap derives the doc set | `references/bootstrap.md` §2 |
| The lazy role definition, step by step | `references/interrogate.md` §2 |
| The preview an amendment approval is given against | `references/amend.md` §4 |
| The `Q-#` register and what ⭐ means in it | `references/notation.md` |
