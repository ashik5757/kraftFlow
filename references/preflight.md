# Preflight

> **What this file is.** How a run's open calls are settled before it starts — what a preflight
> reads, the five kinds of call it finds, how each is put to the person and recorded, why the run
> then belongs to another session — how a preflight is validated from a context that never saw
> it, and how either asks on a page under `--ui`. Load it for `/kf:preflight`, in either mode.
>
> It owns the *procedure*. How a question is asked belongs to `references/asking.md`; what a
> worker returns, and why it never talks to the person, to `references/orchestration.md` §4; the
> next-session prompt a preflight ends with to `references/execute.md` §8. **Restating any of
> them here is how a procedure drifts from the thing it is procedure for.**

---

## 1. What a preflight is for

**A worker never talks to the person.** A call it meets mid-chunk — a choice its task leaves
open, a question the plan never answered — goes back in its result unanswered, and the conductor
asks it (`references/asking.md` §7). By then the chunk has been dispatched, the worker has
stopped, and the run waits on somebody who may have walked away. **Every call met that way costs
a stopped chunk; a run of eight chunks can meet eight.**

**A preflight moves those calls to before the run**: it reads the run's tasks as their workers
will, finds every call a worker would return to ask, puts each to the person, and records each
where those workers read. **It never starts the run and never writes code.**

| A preflight is not | Because |
|---|---|
| a review of whether a decision is right | that is `/kf:challenge`, which weighs one decision against an alternative; a preflight asks only what is still open |
| a gate run | gates belong to the run and to `/kf:verify`; a preflight runs none over the code |
| a change to what a task does | a task's intent changes through `/kf:amend`'s preview and consent (§3) |
| a flow's *Resolve first* | that block reports what would stop a flow; a preflight settles what can be settled and records it |

---

## 2. The run, and what is read

**The run is named as `/kf:chunk` takes it** — `--phase N`, `--flow <file> [<flow>]`, or task
ids — so the preflight and the run it prepares can never mean two different sets of tasks.

| Run | Its tasks |
|---|---|
| `--phase N` | the phase's open tasks |
| `--flow <file> [<flow>]` | the open tasks of the flow named, or of every flow in row order — as `python "<the plugin's folder>/scripts/tracker.py" flow <file>` lists them, its *Resolve first* included |
| `<ids>` | the tasks named |

**Done and cancelled tasks are not in the run**, and are said to be left out. A task blocked by
open work outside the run stays in it — its calls are still the run's, met later.

**Each task is read as its worker will read it: its line, the sections its `Read:` names, and the
files those sections and the line name. Nothing wider.** A call found by reading what the worker
never reads is a call the worker never meets, and asking it spends the person's attention on a
question nobody would have stopped on.

### Stop before starting

| Check | If so |
|---|---|
| **No plan set found, or two** | Stop, as `/kf:chunk` does: none means nothing to settle; two are named, and the person says which is live. |
| **The run holds no open task** | Stop, and say so. There is nothing a worker could stop on. |
| **A flow's generated block is stale** | Stop before asking anything, naming `/kf:plan --goal <goal>`. The run would refuse the block too, and a preflight against a grouping about to move settles the wrong run. |

---

## 3. The five calls

| Call | Found in | Put to the person as | Recorded as |
|---|---|---|---|
| **An open `Q-#` a task names** — in its `Deps:` or its `Read:` | the task's line, and the question's register | a choice, its ⭐ the register's own | answered: a `D-#`, and the question resolved where it stands, citing it. Unanswered: it stays open — **and where the task's `Deps:` names it, the run still stops there**, which the preflight says |
| **A choice a task leaves to whoever implements it** | the line and its `Read:` sections | a choice, its ⭐ the preflight's recommendation with its reason | answered: a `D-#`. Unanswered: a `Q-#` carrying the ⭐ — named in no `Deps:`, so it blocks nothing and the worker takes the ⭐ |
| **A consent the run will need** — a deploy, an amendment's approval, a deferral accepted, any act in `references/asking.md` §5 | a task whose work ends in one | **not asked — named** | the entry names it and the task that meets it |
| **A gate the person runs** — `runs: user`, scoped to a task, opted into by a task's `Gates:`, or scoped to a phase the run closes | the gate table | **not asked — named** | the entry names it, and that its task lands `unverified` until the person runs it |
| **An open task with no `Read:`** | its line | a correction pass — a list proposed from the docs the task and its phase brief name | written into the open line on the reply |

**A choice is one a worker would stop on rather than pick** — where picking would write a design
decision with nobody's name on it. The signs: the line or a section names options without taking
one; a value the task needs — a limit, a name, a format, a default — that no doc sets; two
sections that say different things about one behaviour. **A preference the code will settle
either way, and nobody would notice which, is not a call.**

**Consents and user gates are named, never asked, because neither can be settled before the
run.** A consent is spent on what it names — a commit, a preview's amendment — and before the run
that thing does not exist, so a *yes* given now names nothing (`references/asking.md` §5). A user
gate never stops a run: its task lands `unverified` and `/kf:verify` flips it once the person runs
the gate. **Asking either would record an answer that settles nothing** — the consent is still
asked at the act — so the preflight names both, and the person meets neither unannounced.

**A missing `Read:` is a correction pass, not a question** (`references/asking.md` §6): every
entry comes from a doc the agent read, and the person catches a wrong one faster than they could
write the list. It goes out as text and never shares a turn with a picker. **An open line may gain
a `Read:`; a closed line never does** — a reading list added to finished work claims a reading
that work never had.

> **A call whose answer changes what a task does is not a preflight's.** The line says what the
> task does; a decision inside it — which of two shapes, what limit — is a preflight's to record.
> An answer that would add to the line, remove from it or contradict it is an amendment, and
> recording it as a decision would change a task without the preview and consent an amendment
> owes. **The preflight names it, hands it to `/kf:amend`, and records nothing for it.**

---

## 4. Asking

**Every rule in `references/asking.md` holds**, and four matter most here:

- **Choices through the picker, up to four a round, the ⭐ first** with its reason, each question
  standing on its own — the dialog may be all the person can see. A question whose options depend
  on another's answer waits for it.
- **The correction pass for a missing `Read:` goes out first, as text that ends the turn.** The
  questions open after its reply.
- ***"Defaults, go"*** answers every choice still open with its ⭐, and the record says the person
  took it.
- **Silence, a dismissed dialog or a question in return is not an answer.** A question in return
  is explained and the same item asked again. **A choice still open when the person ends the
  preflight is recorded as a `Q-#` carrying its ⭐** — the work may run on the ⭐; the record never
  says it was chosen.

**Under `--ui` the calls are asked on a page instead of through the picker, and every rule above
holds there** — §8.

---

## 5. Recording — where the run will read it

**Every call is recorded before the preflight ends**, in the plan set's own registers: a `D-#` in
the decision register for each answer, a `Q-#` in the open-questions register for each choice left
open, and an existing question resolved where it stands — its text struck through, the answer and
the date appended (`references/notation.md` §5).

**Each record is then cited in the `Read:` of every open task whose call it settles**, because
**a fresh worker reads its task's `Read:` and nothing else** (`references/execute.md` §3). A
decision recorded only in its register is a decision the worker never meets, and it stops on the
same call the preflight settled. The citation links **the register as a whole**, the record named
in the parenthesis:

```markdown
  - **Deps:** 4.1 · **Read:** [05 §Billing](05-PUBLIC-SURFACE.md#billing) (the refund endpoint), [08 §Decisions](08-TRACEABILITY.md#decision-register) (D-<n> — refunds round to the cent)
```

**Never the record's own anchor.** A link to one record is shared context, and two tasks citing it
are cut into one chunk (`references/orchestration.md` §4, *Computing the wave*) — so a citation
meant only to be read would move the run's cuts, and leave a flow's generated block stale. A
register linked as a whole joins nothing.

### The entry

**One changelog entry, appended last**, after every record it names, headed exactly:

```markdown
### <YYYY-MM-DD> — **Preflight** of `<run>`: <what is now settled>
```

`<run>` is the run's argument as `/kf:chunk` takes it — `--phase 4`, `--flow release B`,
`4.2 4.3`. **The heading's words are fixed so the run can find it**: a conductor looking for the
preflight of its run reads the newest entry headed so, and nothing else. Its bullets name each
record with the tasks it settles; each `Q-#` left open, and whether a task's `Deps:` names it; each
consent and user gate, with its task; each call handed to `/kf:amend`; and any task left out of
the run. **A preflight that found nothing open still writes the entry** — *nothing open* — so
the record shows the run was read, rather than that nobody looked.

It ends in a `Checks:` line: `tracker.py lint` and `doctor.py`, from the plugin's `scripts/`,
over the plan set the preflight just wrote — a `Read:` written into a line that no longer parses
is a broken line the run meets first. Where Python is absent, the line says neither ran.

---

## 6. The run starts in another session

**A preflight never starts its run, and says why when it ends**: a fresh session reads only what
was written, so whatever the interview settled and did not record is lost there. **That is the
test a preflight exists to pass.** The session that ran the interview holds every answer in its
context, so a run started there would succeed whether the record was complete or not — and prove
nothing about the record the next run, or the next person, will read.

**It ends with what it recorded and the next-session prompt** (`references/execute.md` §8), which
names the validation first and the run after it:

```
/kf:preflight --validate --phase 4
/kf:chunk --phase 4
```

---

## 7. Validation — `/kf:preflight --validate <run>`

**Validation checks that a preflight's record leaves nothing a worker would stop on, from a
context that took no part in it.** It takes the same run, reads the newest preflight entry of
that run and the records it names, and reads each task as §2 does — its line, its `Read:`
sections, now citing the records, and the files they name. **Per task, it finds four things:**

| Finding | Means |
|---|---|
| **A call left unrecorded** | something a worker would still stop on — missed, or settled aloud and never written |
| **A decision that opens a new choice** | the answer is recorded, and carrying it out needs a call nobody made |
| **Two decisions that disagree** | each recorded, and a worker cannot follow both |
| **A decision naming something that does not exist** | a task, a section, a file or a record the plan set does not hold |

**It never asks whether a decision is right.** A recorded answer is the person's; weighing it
against an alternative is `/kf:challenge`. The validation reads the way a worker would and asks
only what that reading raises.

**No preflight entry for the run is a stop**, naming `/kf:preflight <run>`: there is no record to
check.

### It refuses in the session that ran the preflight

**A context holding the interview's answers cannot see what the record lacks** — it fills each gap
from memory without noticing it did. So invoked in the session that ran this run's preflight, or
one that was shown its interview, the validation refuses, and ends with the next-session prompt
naming `/kf:preflight --validate <run>`. **On the person's word — never offered as the default —
it starts a sub-agent instead, briefed with only the run and the command**: a brief carrying the
interview's answers, or a summary of them, carries the context the check exists to be without.

**A sub-agent asks nobody** (`references/asking.md` §7). It returns its findings unasked, and the
session asks them.

### Its findings are asked and recorded as a preflight's are

Each finding is a call: asked as §4 asks, recorded and cited as §5 records. The entry is headed
exactly:

```markdown
### <YYYY-MM-DD> — **Validation** of `<run>`: clean
### <YYYY-MM-DD> — **Validation** of `<run>`: <n> recorded
```

**A clean pass is recorded as clean** — the one heading the run can read as *checked, and nothing
found*. **A validation that recorded anything recommends one more**, because recording made it a
writer, and nothing has checked what it wrote; its prompt names `--validate` again, for yet
another fresh session. A clean one's prompt names the run.

---

## 8. Asking on the page — `--ui`

**`/kf:preflight --ui <run>` asks the run's calls on a page in the browser instead of through the
picker, and records exactly what §5 records**; `/kf:preflight --validate --ui <run>` asks a
validation's findings there, after §7's refusal has had its say. **It is opt-in and never the
default** — the picker stays that — and it is the same question on a second surface: **every rule
in `references/asking.md` holds on the page**, and a run cannot tell which surface asked its calls,
because it must never need to.

**Drawings are asked for in words, after the run, starting with `draw`** —
`/kf:preflight --ui --phase 4 draw all`, or `… draw the rounding questions`. No run form holds the
word `draw`, so the words part from the run after task ids and after a flow's name. **Without
`--ui`, the words are answered in the terminal** — drawings need `--ui` — and the preflight asks
through the picker as it would have; nothing is refused.

| Word | Means | Never |
|---|---|---|
| **the page** | the browser view of one preflight: three panels at the window's height, each scrolling on its own, under a fixed bar — the menu, the call chosen from it with its options as cards, and that call's thread. The menu and the thread each fold to a slim rail at their edge with one button, and open again from it, the call taking the room; a reply that lands while the thread is folded marks its button and opens nothing. The bar holds the run's name and state, the round's summary — *N of M picked; sending leaves K open* — *Send the round* and *Take every ⭐*. Below about 860 px the menu becomes a drop-down at the top, and the call and its thread stack in one panel, the thread folding to a row under the call; nothing scrolls sideways | a record — it holds nothing once the preflight ends; the registers are the record |
| **the menu** | the page's left panel: the round's calls by header, each marked *open*, *picked*, *sent* or *recorded*, and marked while its thread holds a reply not yet seen; *Named, never asked* and *Sent* last, each opening in the middle as a call does | a control that answers anything — choosing from it changes only the call shown |
| **a card** | one option of a call as the control that picks it: its label, its description and, on the ⭐, its reason, as text — with its drawing once the call is drawn, or the fixed words saying the cited sections gave it nothing to draw. Clicking it picks the option; the keyboard and a screen reader meet a radio button or a checkbox | a picture alone — the text on the card is the option, and the drawing illustrates it |
| **the page server** | `python "<the plugin's folder>/scripts/preflight_ui.py" serve` — one process for one preflight, on 127.0.0.1 at a port the OS assigns, holding the interview in memory | a writer of anything; it is given no path into the project |
| **a round** | every open call whose options depend on no other open call | four calls — four is the picker's limit, not the page's |
| **a thread** | one call's conversation: the person's questions about it, and the session's answers | an answer to the call |
| **a drawing** | one option's SVG, on its card, drawn by the page server from a spec of the whole call that the session writes, in the one shape the session chose for the call — **only when the person asks in words** | an option, a recommendation, or authoritative — the options' text is; and never drawn unasked |
| **a kind** | what a thing in a drawing is — a step, a decision, data, an outcome, a risk or a person, and a state diagram's start and end — given by the spec and drawn in its own colour, shape and icon, the same on every option | an option — nothing in a drawing is coloured by the option it belongs to, the ⭐'s included |
| **the overview** · **the key** | one drawing of the whole call, above its cards — a quadrant placing the drawn options on two axes, or a free drawing; and, once a call under the cards, what each kind, line and mark its drawings use means | a control — the cards alone pick, and neither is ever clicked |
| **a free drawing** | an SVG the session writes itself, for an option or the overview — **only when the person asks for one in clear words** — checked against an allow-list, refused whole at anything outside it, and captioned as the session's | a drawing the page server vouches for: it checks the markup, never what the drawing says |

### The procedure

1. **The `Read:` pass goes out first, in the terminal, as text that ends the turn** (§4) — never
   on the page, where a pass beside a form of options is a pass nobody corrects
   (`references/asking.md` §6).
2. **Before the page opens, say in the terminal what may ask there**: writing the hand-over files
   and running the page server's commands may each ask for approval, under the person's own
   permission mode, and approving them for the session keeps the page from waiting on a terminal
   nobody is watching. **Nothing is pre-approved** — the plugin grants itself no permission.
   Words asking for drawings that name no call found are said here too (*A drawing*, below).
3. **Start the page server in the background.** `serve` prints the page's URL and, on a line of
   its own, the session's address, `http://127.0.0.1:<port>/<session token>`. **Give the person
   the URL, always** — the server also opens it in the default browser, and a printed URL is what
   reaches a page the browser did not open. The address stays in the session's commands: it is
   what lets a request post as the session.
4. **Post the first round, then wait** — *How the session waits*, below. A call the person's
   words named arrives drawn, its spec in the round (*A drawing*, below).
5. **Handle every event `wait` returned, together**, then wait again.
6. **On a submission, record as §5 says, then post the ids back with `recorded`.** Then post the
   next round, its calls drawn as *A drawing* says, or, when no call is left, `stop` the server —
   the page then says the preflight has ended.
7. **Write the entry (§5) with one bullet more — *asked on the page* — and end with the
   next-session prompt in the terminal (§6).** A thread is not recorded: the picker records no
   conversation either, and a `D-#` holds the pick, its note and the ⭐'s reason, as it always has.

| Event `wait` returns | What the session does |
|---|---|
| `ask` — a question in a call's thread | answers it with `reply`. **The call stays open**, its options, picks and ⭐ where they were — the question in return that closes a picker's dialog closes nothing here. A question asking to see its call drawn is carried out with `draw` before the `reply` — *A drawing*, below |
| `submit` — the round sent | reads each answer as a picker's is read, then step 6 — *Only a call's own controls answer it*, below |
| `idle` — nobody on the page | says in the terminal that the page seems closed, prints the URL again, and keeps waiting |

### The commands

```
python "<the plugin's folder>/scripts/preflight_ui.py" serve
python "<the plugin's folder>/scripts/preflight_ui.py" --server <address> round <file>
python "<the plugin's folder>/scripts/preflight_ui.py" --server <address> wait
python "<the plugin's folder>/scripts/preflight_ui.py" --server <address> reply <call> <file>
python "<the plugin's folder>/scripts/preflight_ui.py" --server <address> draw <call> <file>
python "<the plugin's folder>/scripts/preflight_ui.py" --server <address> recorded <call> <id> [<call> <id> …]
python "<the plugin's folder>/scripts/preflight_ui.py" --server <address> stop
```

**The address goes before the command, spelled the same on both shells**, and nothing is written
to carry it between commands.

**Every file the session hands over — a round with the drawings it carries, a drawing spec, a
thread reply — is UTF-8, written in the system's temporary directory, never in the project or the
plan set.** Not standard input, which Windows PowerShell 5.1 re-encodes, and not an argument,
whose quotes, newlines and backticks each shell mangles its own way: both turn a ⭐ or a dash into
`?` in the text the person reads, and say nothing. **The page server writes no file, and the
session writes only the plan set.**

### How the session waits

**`wait` runs in the background, and the session is re-invoked when it exits.** It returns every
pending event at once, one JSON object per line. Between events the session is idle, costs
nothing, and leaves the terminal free.

**Where the session has no background command** — background tasks turned off, or a `--bare`
session — **it runs `wait --within 540` in the foreground, passing a `timeout` of 600000 ms, and
runs it again whenever it returns with no event.** 540 s sits under the shell's ten-minute ceiling
on a foreground command; at the two-minute default, the command is stopped before the server
answers.

**`idle` fires once per absence**: when no tab has polled the page for 5 minutes, and again only
after a tab has polled and then gone quiet for another 5. A `wait` run while the absence lasts
waits for other events — so the URL is reprinted once, not a turn every five minutes. **A pending
`wait` is the session's contact**, so the page server's own 30-minute limit ends only a server
whose session is gone.

### Only a call's own controls answer it

**An answer reaches the registers only from a submission, and a submission carries only what the
call's own controls hold** — the picked options, the *Other* field and the note. **Nothing said in
a thread is recorded as an answer, and nothing said there moves a pick**; nor does anything typed
in the terminal while the page is open. A thread reply that would settle the call is read back in
the thread — *that would be `<option>`; pick it on the call to answer* — and the call stays open
until its controls move.

> **Why it is structural.** A person writes *"go with the second one, but cap it at 50"* in a
> thread. Read as the answer, it writes a `D-#` saying they chose what they only discussed — and
> the record looks correct, so nobody can tell it came from a sentence rather than a pick. That is
> the failure `references/asking.md` exists against, arriving through a second channel.

**A submission is read as a picker's answer is** (`references/asking.md` §3): a pick whose note
asks something or attaches a condition is not yet an answer, and *Other* that names no option is
read back in the thread — either way the same item goes into the next round. ***Take every ⭐***
is *"defaults, go"*, and the record says the person took it. **A call submitted as left open is a
`Q-#` carrying its ⭐** (§4).

### A round

- **Every open call whose options depend on no other open call.** A call that does waits for the
  next round, as it waits under the picker.
- **Two to four options each, exactly one ⭐, first, with its reason** — its label ending
  `(Recommended)`, each question standing on its own — so a call reads the same on either surface.
  **The page server refuses a round with a call that has no ⭐, two, a ⭐ not first or one without
  its reason, fewer than two options or more than four, a shape past its limits, or a `drawing`
  it would refuse (*A drawing*, below) — naming the call — and a refused round is never shown**;
  the session corrects it and posts again.
- **A call the person asked to see drawn carries its spec as its `drawing`**, checked with the
  round, so it arrives drawn.
- **Consents and `runs: user` gates go in its `named` list** — shown in the menu under *Named,
  never asked*, read-only, and never asked (§3), so the person meets them before the run as well
  as in the entry.

### A drawing — asked for in words, and never more than the options

**A call is drawn only when the person asks in words, and nothing on the page draws**, because
every drawing costs a turn. There are two places to ask:

- **The words `--ui` is invoked with** — `draw`, then one call, several or all, by what it is
  about or by the task it stops. **Those calls arrive drawn**: the session writes each one's spec
  and carries it in the round as the call's `drawing`, the page server checks it with the round,
  and a refused spec refuses the round, naming the call. **The words hold for the whole
  preflight** — *all* draws every round's calls, a call asked again included. Words that name no
  call found are said in the terminal before the page opens. A call they name whose cited
  sections say nothing a drawing could show arrives with plain cards, and the session says why
  in that call's thread with `reply` as it posts the round, so the menu marks the reply unseen.
- **The call's own thread**, later. **The session writes the spec, posts it with `draw`, and only
  then answers with `reply`**, so the thread says *drawn* once the cards hold the drawing — `draw`
  answers no request. A request there draws that call and no other; **one naming other calls is
  answered by pointing at their threads**, or at the words `--ui` is invoked with. Where the
  call's cited sections say nothing a drawing could show, the session says so in the thread and
  draws nothing. **`draw` on a call already drawn replaces its drawing**, so *show it as a grid
  instead* is carried out. A call drawn on its thread's request and asked again in a later round
  arrives drawn again — its spec written fresh from its new options and carried in the round.

**A free drawing is drawn only when the person asks for one, in any clear words** — *draw the
rounding however you like*, *sketch it freely* — in either place. The session judges the words;
the page server cannot, since it never sees the terminal, and the caption marks every free drawing
as one. Asked only to draw, the session draws in one of the shapes (*Which shape*, below).

**Every option is a card, drawn or not** — its label, its description and the ⭐'s reason as
text, picked by clicking it — so the control never changes under the person. A drawn call's
cards each carry their option's drawing, all in the call's one shape. The overview, where the spec
gives one, sits above the cards; the key, the spec's notes and the caption — *drawn from <sources>
— the options' text is authoritative*, or, where any of the call's drawings is free, *drawn freely
by the session from <sources> — the options' text is authoritative* — sit once, under them. **A
drawing moves nothing the controls hold**: no pick, no *Other*, no note and no ⭐. So *"draw it,
and go with the second"* draws the call, and its second half is read back as any other. A call
asked again keeps no drawing of options it no longer has.

**The session writes the spec from the call's own options and the sections the call cites, and
draws only what those sections say: no option added, renamed or reordered, the ⭐ never moved,
and no number a cited section does not state.** An option those sections give nothing to draw is
**left out**, and its card says, in words the session cannot vary, *Nothing in the cited sections
to draw for this option*. **At least two options are drawn**, or the call is not drawn at all and
its thread says why. The page server refuses a spec that draws an option the call does not have,
draws fewer than two, or names a source not among its `cites`; the session says so in the thread
rather than drawing something else.

> **A drawing persuades in a way a line of text does not, and on a card it sits on the thing
> clicked.** One that draws a consequence no cited section states, colours the option it favours,
> or quietly leaves an option out, steers the pick and leaves no trace in the record. So the card
> keeps its option's own text, set by the page and never left to the SVG, and the drawing only
> illustrates it; colour follows a thing's kind, never its option; and a card left out says so in
> words nobody can soften. The page server holds the options, the sources and the limits; drawing
> only what the sources say is this paragraph's.

### Which shape — one a call, for what its options differ on

**A drawn call is drawn in one shape, so its cards compare** — every option's drawing in the same
shape, on the same measures, marks or zones. The session chooses it for what the options differ
on, and nothing else:

| The options differ in | Shape | Each option draws |
|---|---|---|
| what happens, in what order — branching, merging, looping | `flow` | its nodes and the edges between them |
| the states one thing passes through | `state` | its states, a start and an end, and the transitions between them — a loop back to the same state included |
| where each part happens, or who owns it | `zones` | its nodes, each in one of the zones every option shares, and the edges, crossing between them |
| who tells whom what, in what order | `sequence` | its messages between the actors every option shares, numbered as sent |
| how much, on measures every option shares | `bars` | a value on each measure (*Bars*, below) |
| when, on marks every option shares | `timeline` | its items on the tracks, each at a mark or running from one mark to a later one |
| what each gains and costs, with no mechanism to draw | `facts` | its facts alone |
| none of these — and only where the person asked for a free drawing | `svg` | an SVG the session writes (*A free drawing*, below) |

**Facts may sit under any option's drawing** — up to five, each a gain (`+`), a cost (`-`) or a
fact (`=`). **An overview is worth adding where two measures place every drawn option** — a
quadrant, so the options are seen side by side before their cards are read.

**`lanes` and `grid`, the shapes before these, are still read**, so a spec written for them still
draws: a lane as a flow of steps joined in order, and a grid as bars, each axis a measure and each
cell a level with its words. They may leave an option out as the others may. **The session writes
the shapes above**, never these two.

### What a drawing shows

**Colour follows a thing's kind, given by the spec, the same on every option and in both themes —
never an option, and the ⭐'s drawing is drawn as every other is.** Each kind has a shape and an
icon too, so colour never carries the meaning alone. A drawing carries the kind as a class; the
page holds the colours.

| Kind | Shape | Icon | Colour |
|---|---|---|---|
| `step` — the default | a rounded box | a play triangle | blue |
| `decision` | a box with pointed ends | a question mark | amber |
| `data` | a cylinder | a small cylinder | teal |
| `outcome` | a pill | a tick | green |
| `risk` | a box with its corners cut | a warning triangle | red |
| `person` | a rounded box, as a step's | a head and shoulders | violet |
| `start` · `end` — a state diagram's alone | a filled dot · a dot in a ring | — | the page's text colour |

**A line says how often** — `solid`, the default, *always*; `dashed`, *only sometimes*; `dotted`,
*later* — on the edges of a flow, zones or a state diagram, and on a sequence's messages. An edge
may carry a short label.

- **Every node carries its kind's icon and a soft shadow.** **`numbered`**, on a flow, zones or a
  state diagram, puts a badge on each node in reading order — top to bottom, left to right. A
  sequence's messages are always numbered.
- **A node's `note`**, in a flow or a state diagram alone, is a callout pinned beside it where a
  side has room. A layout with no room beside the node leaves the callout out, so a note never
  holds what the option's text must say.
- ***Bars.*** **A bar is a level from 0 to 3 — none, a third, two thirds, the whole track — with
  its `text`, the words that say what the level means; or, where a cited section states the
  number, that number with its `unit`.** One or the other for every option on a measure, and a
  measure of numbers runs from 0 to the largest any option gives it. **Never a number the session
  worked out**: a bar looks measured, and the caption's sources are what it claims to be measured
  from.
- **An option left out** shows the fixed words on its card in place of a drawing.
- **The overview**, one a call, sits above the cards, and nothing on it is clicked: a quadrant —
  two named axes, each with a low and a high end, placing **exactly the options the cards draw**,
  each at a level from 0 to 3 on both — or a free drawing. An option left out of the cards is left
  out of the quadrant; a session that cannot place every drawn option chooses other axes, or adds
  no overview.
- **Two layouts.** Every card, the overview and the key are laid out at 600 px for a wide window
  and at 296 px for a narrow one, and the page shows the one its width takes, switching at 860 px
  — nothing scaled past reading, nothing scrolling sideways. At 296 px, zones are drawn as a flow
  whose every node names its zone, and a sequence as its numbered messages. A free drawing is laid
  out once (*A free drawing*, below).
- **The key** sits once under the cards: every kind, every fact mark and — once any line is not
  solid — every line style the call's drawings use, each drawn beside its word. A call with nothing
  to explain has none.

### A free drawing — only when asked for, checked and never trusted

**A free drawing is an SVG the session writes itself — an option's drawing in the `svg` shape, or
an overview of kind `svg` — drawn only where the person asked for one** (*A drawing*, above).
Everything else *A drawing* says holds: the call's options and no other, at least two drawn, only
what the cited sections say, and its sources among the call's `cites`. **The page server checks
its markup and nothing else**, which is why its caption names it as the session's.

| A free drawing may hold | Exactly |
|---|---|
| its root | one `<svg>` holding the rest: its `viewBox` `0 0 <width> <height>`, at most 2,000 by 3,000; `xmlns`, `width` and `height` beside it, and nothing else |
| elements | `g`, `rect`, `circle`, `ellipse`, `line`, `polyline`, `polygon`, `path`, `text`, `tspan`, `title`, `desc`, `defs`, `linearGradient`, `radialGradient`, `stop`, `marker` — a `tspan` inside a `text`, a `stop` inside a gradient |
| attributes | geometry and presentation alone: numbers for `x`, `y`, `x1`, `y1`, `x2`, `y2`, `cx`, `cy`, `r`, `rx`, `ry`, `width`, `height`, `dx`, `dy`, `offset`, `fx`, `fy`, `markerWidth`, `markerHeight`, `refX`, `refY`, `stroke-width`, `stroke-opacity`, `fill-opacity`, `opacity`, `stop-opacity`, `font-size`, `letter-spacing`, `points`, `stroke-dasharray` and a marker's `viewBox`; a path's `d`; `transform` and `gradientTransform`, of `translate`, `rotate`, `scale`, `matrix`, `skewX` and `skewY`; a plain word for `stroke-linecap`, `stroke-linejoin`, `text-anchor`, `dominant-baseline`, `font-weight`, `font-style`, `orient`, `gradientUnits`, `markerUnits` and `preserveAspectRatio`; `marker-start`, `marker-mid` and `marker-end`, each a `url(#<id>)` |
| colour | **only through the page's classes**: `kf-fill-<kind>`, `kf-solid-<kind>`, `kf-stroke-<kind>`, `kf-text-<kind>`, `kf-stop-<kind>` and `kf-stop-soft-<kind>`, for the six kinds; `kf-panel`, `kf-line`, `kf-text`, `kf-muted`, `kf-shadow` and `kf-bold`. `fill` and `stroke` may be `none`, `currentColor` or a `url(#<id>)`, and `stop-color` only `currentColor`. **Its text reads on the card's own ground, a `kf-panel` or a `kf-fill-<kind>`, in both themes — never on a `kf-solid-<kind>`, which is for marks, not words** |
| ids | on a gradient or a marker alone, each referred to from the same drawing |
| text | inside `text`, `tspan`, `title` and `desc` alone, at most 200 characters a run |
| size | at most 100,000 characters and 800 elements |

**It is refused whole at the first thing outside that list, naming it** — a script, an event
attribute, a link, `use`, `style` as an attribute or an element, a colour of its own, a `url()`
leaving the drawing, `javascript:`, `foreignObject`, `image`, a nested `<svg>`, a comment, a
declaration, stray text, an unclosed element, an id it refers to and does not define. **Nothing is
stripped and kept**: a sanitiser that strips is one attribute it misses away from running script,
so a miss refuses. What passes is written out again from what was parsed — never from what was
given — its ids renamed for its card; the page's content-security policy is the second wall.

**It is laid out once, and scaled to its card** — the page server cannot lay out again markup it
did not write — at most 600 px wide, and to the card's width on a narrow window, about half on a
phone. So the session draws it on a `viewBox` 600 wide, its text 24 or larger, so that half of it
still reads, and keeps its detail to what a phone holds. Facts under it are laid out twice, as
every card's are.

### *Recorded* only after the registers hold it

**A submitted call reads *sent*. It reads *recorded*, with its `D-#` or `Q-#`, only once the
registers are written and `recorded` has posted the ids.** A page that said *saved* on submission
would leave a person whose session died before writing believing their answers were kept — and
the next session would find nothing, and only if somebody looked.

### The three shapes

**The session writes them and the page server reads them, so they live here and nowhere else.**
A shape past a limit is refused, never cut.

```jsonc
// A round — posted with `round <file>`
{
  "run": "--phase 4", "round": 1,
  "calls": [{
    "id": "c1",                                 // the session's handle, unique within the run
    "header": "Rounding",                       // at most 12 characters, as the picker's chip
    "question": "How do refunds round?",        // stands on its own
    "tasks": ["4.2", "4.3"],                    // whose worker would stop on it
    "found": "a choice 4.2 leaves open",        // or "open question Q-<n>"
    "cites": ["05 §Billing", "08 §Decisions"],  // where it was found; a drawing's sources come from here
    "multi": false,
    "options": [                                // 2–4; exactly one ⭐, and it is first
      { "label": "To the cent (Recommended)", "description": "…", "star": true, "why": "…" },
      { "label": "To the unit", "description": "…" }
    ],
    "drawing": { "call": "c1", "shape": "lanes", … }  // only where the person asked, in words, to
                                                      // see this call drawn — a spec as below
  }],
  "named": [                                    // shown, never asked
    { "kind": "consent",   "text": "the deploy to staging", "task": "4.6" },
    { "kind": "user-gate", "text": "e2e",                    "task": "4.5" }
  ]
}

// An event — what `wait` returns: one JSON object per line, every pending one
{ "seq": 7, "kind": "ask",    "call": "c1", "text": "What does option 2 cost a reader?" }
{ "seq": 8, "kind": "submit", "took_stars": false,
  "answers": [ { "call": "c1", "picked": ["To the cent (Recommended)"], "other": null, "note": "" },
               { "call": "c2", "picked": [], "other": null, "note": "", "open": true } ] }
{ "seq": 9, "kind": "idle" }                    // no tab has polled for 5 minutes
// No event asks for a drawing: the person asks in words, and a thread's request is an "ask"

// A drawing spec — carried in the round as a call's "drawing", or posted with `draw c2 <file>`;
// it is drawn a card at a time, each option's drawing on its card
{ "call": "c2", "shape": "state",               // flow, state, zones, sequence, bars, timeline, facts or svg
  "sources": ["06 §Payouts"],                   // must be among the call's cites
  "numbered": false,                            // flow, zones and state: a badge on every node
  "options": {                                  // keyed by the call's labels; one left out is not drawn
    "Three times, backing off (Recommended)": {
      "nodes": [ { "id": "fail", "text": "Payout fails", "kind": "start" },   // start and end: a state's only
                 { "id": "wait", "text": "Waiting", "note": "1 min, then 10 min, then 1 h" },
                 { "id": "try",  "text": "Retrying" },                          // kind defaults to step
                 { "id": "paid", "text": "Paid", "kind": "outcome" } ],
      "edges": [ { "from": "fail", "to": "wait" },
                 { "from": "wait", "to": "try" },
                 { "from": "try",  "to": "wait", "text": "fails", "line": "dashed" },
                 { "from": "try",  "to": "paid" } ],
      "facts": [ { "mark": "+", "text": "A person hears the same day" } ] },   // + gain, - cost, = fact
    "Once, then a person": { "nodes": […], "edges": […] } },
  "notes": ["Every payout is logged either way."] }
// flow:     as state, without start and end, and no edge from a node to itself
// zones:    "zones": [names] beside "options", and each node's "zone"; no "note"
// sequence: "actors": [{ "name", "kind" }] beside "options"; an option's
//           "messages": [{ "from", "to", "text", "line" }], from and to actors' names
// bars:     "measures": [names] beside "options"; an option's "values", one a measure:
//           { "level": 0-3, "text" }, or, where a cited section states it, { "value": n, "unit", "text" }
// timeline: "marks": [names], "tracks": [names] beside "options"; an option's
//           "items": [{ "track", "at", "to", "text", "kind" }], at and to a mark's place from 0
// facts:    an option's "facts" alone
// svg:      an option's "svg": "<svg viewBox=\"0 0 600 400\">…</svg>", a free drawing
// Any of them may add, beside "options", one overview — a quadrant placing exactly the options drawn:
//   "overview": { "kind": "quadrant", "x": { "name", "low", "high" }, "y": { "name", "low", "high" },
//                 "points": { "<label>": { "x": 0-3, "y": 0-3 } } }
// or a free drawing:
//   "overview": { "kind": "svg", "svg": "…" }

// The shapes before these, still read, and drawn as a flow and as bars
{ "call": "c1", "shape": "lanes", "sources": ["05 §Billing"],
  "lanes": [                                    // an option's lane, by label; one left out is not drawn
    { "option": "To the cent (Recommended)", "steps": ["refund requested", "rounded to 0.01", "paid"] },
    { "option": "To the unit",               "steps": ["refund requested", "rounded to 1", "paid", "remainder kept"] } ],
  "notes": ["The ledger stores cents either way."] }
{ "call": "c1", "shape": "grid", "sources": ["05 §Billing"],
  "axes": ["what the customer sees", "reversible later"],
  "columns": { "To the cent (Recommended)": [ {"text": "exact", "level": 3}, {"text": "yes", "level": 3} ],
               "To the unit":               [ {"text": "off by < 1", "level": 1}, {"text": "no", "level": 0} ] } }
```

| Limit | Value | Why that number |
|---|---|---|
| Options per call | 2–4, exactly one ⭐, first, with its `why` | the picker's, so a call is the same on either surface |
| Header | 12 characters | the picker's chip |
| Shapes | `flow`, `state`, `zones`, `sequence`, `bars`, `timeline`, `facts`, `svg`; and `lanes` and `grid`, still read | one a call, so its cards compare |
| Kinds | `step`, `decision`, `data`, `outcome`, `risk`, `person`; a state diagram's `start` and `end` | enough to tell a mechanism's parts apart; a seventh colour starts to need its key to read |
| Lines · fact marks | `solid`, `dashed`, `dotted` · `+`, `-`, `=` | always, only sometimes, later · a gain, a cost, a fact |
| Options drawn | at least two; the rest left out, each card saying so in fixed words | a drawn card beside a bare one reads as the fuller choice |
| Nodes · edges, per option | 10 · 14 | past these a flow reads worse than the text it replaces |
| Zones · actors · messages | 2–4 · 2–5 · 10 an option | what fits side by side at 600 px |
| Measures · marks · tracks · items | 6 · 2–7 · 4 · 10 an option | as a grid's six axes |
| Facts, per option | 5 | a card's worth |
| Steps per lane · axes per grid | 8 · 6 | past these a drawing reads worse than the text it replaces |
| Characters per string in a spec — a label, id, step, cell, node, edge, message, measure, mark, track, zone, actor, fact, unit or note; a free drawing aside | 60 | one line at the page's width |
| Notes per drawing | 3 | past three, the notes are the text the drawing was meant to replace |
| A grid cell's `level` | an integer, 0–3 — none, low, some, full | drawn as the cell's fill strength, **its text always shown**, so colour never carries the meaning alone |
| A bar's value | a `level`, 0–3, with its `text`; or a number from 0, with its `unit`, only where a cited section states it — one or the other for every option on a measure | a bar looks measured, so it is measured only where a section measured it |
| A quadrant's points | exactly the options drawn, each at a level from 0 to 3 on both axes | an option missing from the one picture that compares them reads as no contender |
| A card's drawing | laid out at 600 px and at 296 px, the page showing the one its width takes and switching at 860 px; a string wrapped at a word, **never cut** — a word longer than a line broken across it, every character shown, so a spec within the 60-character limits is never refused for it | a card large enough to read on a wide window, and one a phone holds with nothing scaled past reading and nothing scrolling sideways |
| A free drawing | one `<svg>`, its `viewBox` at most 2,000 by 3,000; at most 100,000 characters, 800 elements and 200 characters a run of text; nothing outside *A free drawing*'s list; laid out once, and scaled | a drawing nobody but the session laid out, checked for what it may hold |
| Thread message from the page · reply from the session | 2,000 · 8,000 characters | a question, not a document; an answer that fits a screen |
| Request body | 64 KiB | the largest round of twelve calls is under 20 KiB |
| Page long-poll | 25 s | under the 30 s many proxies cut idle connections at |
| `idle` | no tab polling for 5 minutes, once per absence | far past the long-poll, so a reload or a throttled background tab never reads as gone |
| Page server, no session contact | 30 minutes, then it exits and the page says so | longer than any one answer takes, shorter than a forgotten afternoon |

### Where `--ui` is refused

**Wherever nobody can read the page, and where the page server cannot run.** The refusal names
the route that works instead, and nothing else about the preflight changes.

| Where | Because | Instead |
|---|---|---|
| a sub-agent | it asks nobody (`references/asking.md` §7) | its calls go back in its result, unasked |
| a `-p` run | it executes one prompt and exits, and nobody is at a page | plain text, as `references/asking.md` §7 says |
| `dontAsk` mode, or a run with permission prompts off | nobody is there to answer | plain text, likewise |
| a machine with no Python | the page server cannot run | the picker, which still works |

**A page nobody can reach is reported, not refused.** In a session on another machine — a
container, SSH, a cloud session — or one driven through Remote Control from another device,
127.0.0.1 is not where the person is. The URL is always printed, so an editor that forwards the
port can open it; where nothing does, the person says so, the session stops the page server, and
the calls still open go through the picker.

---

## 9. What a preflight never does

| Never | Because |
|---|---|
| Start the run | the run's session must read only what is written (§6) |
| Write code | it settles calls; the code is the run's |
| Change what a task does | that is an amendment, with its preview and consent (§3) |
| Edit a closed task's line | a closed line is never edited; a `Read:` is written into open lines only |
| Ask a consent ahead of its act | the thing it would name does not exist yet (§3) |
| Record a ⭐ as chosen when nobody chose it | an unanswered choice is a `Q-#` carrying its ⭐ (§4) |
| Validate in the session that ran it | that context cannot see what the record lacks (§7) |
| Record anything said in a thread as an answer | only a call's own controls answer it (§8) |
| Weigh whether a decision is right | that is `/kf:challenge` |

---

## 10. What this file does not cover

| For | Read |
|---|---|
| The four instruments, the picker's limits, and what counts as an answer | `references/asking.md` §1–§6 |
| What a worker returns, and the loop a run follows | `references/orchestration.md` §4 |
| A flow's *Resolve first*, and running a flow | `references/orchestration.md` §7 |
| The next-session prompt, its two forms and what it may carry | `references/execute.md` §8 |
| The `Q-#` register, its statuses and what ⭐ means in it | `references/notation.md` §5 |
| Changing what a task does | `references/amend.md` |
