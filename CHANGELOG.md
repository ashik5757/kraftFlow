# Changelog

All notable changes to kraftFlow are recorded here. Dates are absolute (UTC).

This file is the **release-facing** log. A project built with kraftFlow keeps its per-task
build log — what shipped in each chunk, with its checks — in its tracker's changelog; the
worked example shows one:
[examples/url-shortener/docs/10-PROGRESS-TRACKER.md](examples/url-shortener/docs/10-PROGRESS-TRACKER.md#changelog).

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **`/kf:lab`, a fifteenth skill, builds a running copy of the project on your machine.** Called
  with a lab's name it builds that lab, or brings it up where it stands; `stop` stops it,
  `teardown` asks you to type a consent naming the lab before anything is removed, and `check`
  records a check run on it. Called bare, it lists the labs on record. It asks for the lab's
  directory, its kind, its runtime and its data, records each lab beside the plan, and hands any
  fix to the plan as a task it proposes — it never pushes, merges or writes the plan.
- **How a lab is built, and where it is recorded.** A new reference sets out how a running copy
  of a project is built on one machine — a replica of a named server, at the commit that server
  runs, or a dev lab for work in progress — in a directory outside the repository that you name,
  from a git worktree there. Docker comes first, then the project's own runtime in an isolated
  environment, then your own steps. A server's data arrives only as a copy you supply, loaded on
  a typed consent and never opened; a replica never connects to a live server, and its outbound
  mail, payments and webhooks are caught or stubbed. Each lab has a Compose project name and
  ports of its own, and nothing that removes runs without your consent. Its records — seven
  files, every entry dated — sit in `_lab/` beside the plan, local to one clone, and the plan
  never cites them.
- **A lab's directory gets secret protections of its own.** The project's deny rules for
  environment files and keys stop at the repository, so a lab's directory beside it was outside
  them. `/kf:rules lab <directory>` adds the same rules for that directory, and a rule refusing
  a push of a `lab/` branch, to your local settings file — never the shared one, which would
  publish your machine's paths — and keeps that file out of git first.
- **`/kf:bootstrap --restructure` brings an older plan set up to the current layout.** It reads
  your open tasks and proposes which are checks run on one machine; those move to the lab's
  records, and a closed task never moves. You see one preview, and nothing is written before you
  type a consent naming the layout. Every plan file it changes is copied first, beside a list that
  puts everything back, and a run that stops half-way is found by the next one, which hands you
  that list rather than carrying on.
- **`/kf:bootstrap --restructure <target>` brings documents written outside the plan into it.**
  Name a directory, files, or one of the plan's own numbered files. What it finds becomes plan
  sections, decisions and tasks of a new phase; what contradicts the plan becomes a task to settle
  it, and an open task it makes wrong goes to `/kf:amend`. A numbered file is reshaped with every
  old link still resolving. Each original is copied first; one that anything outside the plan
  cites stays where it is, and so does a repository's own policy or front-page file. Called with
  no target, it asks, offering what it found. Nothing is written before you type a consent naming
  the target.

### Changed

- **A check run on one machine is no longer a task.** A task now changes what the repository
  holds — code, configuration, tests, docs, the plan, a release. A check that decides a task's box
  is that box's gate, run by a person where a person runs it; one that decides nothing is a local
  check, kept with its date in the lab's records beside the plan, never a line in the tracker. A
  tracker that already holds such lines stays valid.
- **`doctor` keeps the plan and the lab's records apart.** A plan file that links into `_lab/`
  is an error, and so is a task whose reading list names it, as one pointing into scratch or
  superseded history is; nothing under `_lab/` is read as part of the plan, so a machine path or
  a broken link there reports nothing. `/kf:bootstrap` treats a `docs/` that holds only the
  lab's records as empty, and leaves them where they are.
- **A plan set says which layout it is written in.** `00`'s declaration block gains one line,
  `layout: 1.2`, numbered by the release that defined the layout. `/kf:bootstrap` writes it, and
  `doctor` reads it: an older layout is a warning naming the command that brings the set up to
  date, a newer one a warning that a newer kraftFlow wrote it, and a value naming no layout an
  error. A plan set with no such line reads as `1.0` and stays valid.
- **`/kf:bootstrap` no longer offers a repository's own policies as plan inputs.** It already left
  `README`, `LICENSE`, `CHANGELOG` and `CONTRIBUTING` alone; the community files, such as
  `SECURITY` and `CODE_OF_CONDUCT`, the changelog's other names, and the credits files now stay
  where they are too, read for content and never copied.

### Fixed

- **A chunk prompt no longer drops a task's amendments.** `tracker.py chunk` printed each task
  under *The tasks, as written* without the note where an amendment is recorded, so an amended
  task read as it stood before the change, with nothing to say so, and work done from the prompt
  alone built the old version. Each task's lines are now printed exactly as the tracker has them.
  If you ran an amended task from a prompt that 1.1.0 or earlier generated, check what it built
  against its line in the tracker.

## [1.1.0] - 2026-12-13

### Added

- **The preflight page draws a call's options richer.** A drawn call was a lane of steps or a
  grid; asked to draw one, the session now picks a shape for what its options differ on — a
  flow, a state diagram, zones, a sequence, bars, a timeline or a card of facts — or, when you
  ask for one, draws it freely in an SVG of its own, which the page checks against an allow-list,
  refuses whole at anything outside it, and captions as the session's. Everything drawn is
  coloured by what kind of thing it is, never by option, with a key under the cards and, where
  two measures place the options, an overview above them. An option the cited sections give
  nothing to draw says so on its card, and each card has a wide layout and a narrow one, shown by
  the room it has. Lanes and grids still draw, as a flow and as bars.

### Changed

- **The preflight page's thread widens on a wide window.** It stopped at 380 px however wide the
  window, and the room past that went to empty margins beside the call; it now takes that room,
  up to 560 px. At a laptop's width it is as wide as before.
- **A call's options run top to bottom on the preflight page.** Its cards sat in a grid, two or
  three to a row, read left to right and then down; they now stack one to a row at every width,
  drawn or not, a drawn card's picture still under its text.
- **The preflight page's question menu and thread fold away.** Each has one button that folds it
  to a slim rail at its edge, so the call takes the room, and opens it again; a reply that lands
  while the thread is folded marks its button rather than opening it. Below 860 px the thread
  folds to a row under the call.

### Fixed

- **A changelog entry that quotes the changelog's own heading no longer hides the entries above
  it.** The tracker's changelog was read from the last `## Changelog` anywhere in the file, so an
  entry mentioning that heading cut off every newer entry: `chart` dropped their points and drew
  their amendments as applied from the start, `lint` stopped checking their dates and ids, and
  `unplanned` could miss the newest refresh. The changelog is now read from its heading's own
  line.

## [1.0.0] - 2026-12-07

### Changed

- **The notation stops changing without a migration path.** From this release on, a change to
  the task line, the glyph declaration, the register prefixes or the file numbering is
  backward-compatible with the plans already written in it, or ships with a conversion. Until
  now any of them could change shape between releases.

### Removed

- **The skills-CLI install, `npx skills add`, from the README.** It copied each skill's
  instructions without the references and scripts every skill reads, so no skill installed that
  way could follow its own procedure. Install from the marketplace, or load a clone with
  `claude --plugin-dir`.

### Fixed

- **`tracker.py lint` checks the date on every changelog heading, within its own line.** A
  heading whose date was left out — `### — **1.1** done: …` — was never read as an entry, so it
  passed `lint` and `chart` drew no point for it; an amendment's or a planned phase's heading had
  no date check at all, though `chart` steps the scope at each; and a closing heading with no date
  and no dash was read on into the next entry's, so the error named that entry's date. Every
  heading in a changelog now opens with an absolute `YYYY-MM-DD` date, or `lint` fails it there,
  once.

## [0.5.0] - 2026-12-06

### Added

- **`tracker.py pipeline` prints a GitHub Actions workflow from your plan set**, for you to save
  under `.github/workflows/`. It carries your gate table's agent-run, task-scope gates and its
  `doctor` row, copied in as the table writes them, so CI runs exactly what the table calls green
  — even on a checkout that has no plan set to read. It runs on every pull request, a fork's
  included, with a read-only token and no secret, and never under `pull_request_target`; on a
  push, only to the branches your deploy targets name; and it deploys nothing — a push whose
  gates pass says in the run's summary which target's deploy gate it opened, and names
  `/kf:deploy`. Every action is pinned by its full commit, the runner by a versioned image and
  Python by an exact version; where your gate commands use the installed plugin, kraftFlow is
  fetched at the commit your release's tag names. Your own setup steps go between two markers
  and are printed back as they stand. It prints and never writes, and where a gate's command
  cannot be copied without guessing, it refuses and names the row.
- **`tracker.py gate`, which each workflow step calls**, runs one gate and tells a pass from a
  failure from *nothing to check* — `lint` or `doctor` on a checkout with no plan set — which it
  names in the run's summary as neither a pass nor a failure of the change. `tracker.py
  gate-open` says, after a push, which deploy targets' gates it opened.
- **`doctor` reports a printed workflow stale**, as an error, where its gate commands differ from
  the gate table's or its push filter from the branches your deploy targets name, so the copy
  cannot drift from the plan. Only the setup block is never compared.
- **A contribution guide, `CONTRIBUTING.md`.** It says how to propose a change — an issue first,
  for anything past a typo, then a pull request into the newest `dev/v*` branch — that
  contributions are taken under MIT, inbound as outbound, what to run and what a clone reports,
  and the rules every change keeps. Its first line tells a coding agent to read it whole. A test
  holds its commands equal to the CI workflow's, and keeps register ids out of every community
  file. `README.md` points at it.
- **A security policy, and templates for issues and pull requests.** `SECURITY.md` asks for
  vulnerabilities through GitHub's private vulnerability reporting, supports the latest release,
  and says what is in scope: the two scripts, the preflight page server's listener and the
  settings templates' deny rules. Issues open from a bug-report or a change-request template,
  never blank, and the chooser links the security policy; a pull request opens on a template
  asking for the issue it fixes, what changed and what was run. Each points at the contribution
  guide rather than repeating it.
- **A public roadmap, `ROADMAP.md`.** *Next* lists the work accepted from an issue, each item
  linking its issue — empty for now, and saying the next plan is being written — and *Later* the
  milestones past 1.0.0, v1.2 and v2. It says what is planned, never in what order, and what
  1.0.0 promises: the notation stops changing without a migration path. A test holds it equal to
  the project's own plan. `README.md` points at it.

### Changed

- **The gate-table template and the worked example's table gain a `doctor` row**, which runs the
  installed plugin's `doctor.py`; `/kf:verify` and `/kf:deploy` fill in the plugin's folder before
  they run it, and the workflow fetches the release you installed. It carries no strict flag, so
  warnings are counted and do not fail — in CI as locally, since both run the one cell.
- **A deploy target's `Trigger` names its branches as backticked patterns**, in GitHub's
  branch-filter form — `` `release/*` ``, or `` `!main` `` for every branch but `main` — so the
  workflow runs on exactly those. The worked example's `preview` does, and a push now opens
  `preview`'s deploy gate rather than publishing it.
- `/kf:verify` no longer calls itself CI's entry point, nor `doctor --strict` the CI mode: CI
  runs the gate table's own rows, as written.

### Removed

- **The eval suite, `evals/`, and the tests that checked it.** Its 51 cases ran one turn of a
  skill each through `claude plugin eval`, and its rung check ran each git rung's deny list in
  the harness; every run of either was a billed model call. A check a contributor cannot afford
  to run is no check for a contributor, so every check that remains is free and none calls a
  model: `claude plugin validate`, the unit tests, and the two scripts' own checks. **The cost is
  stated rather than hidden:** nothing now runs a skill end to end, so whether a skill fires, asks
  before writing or leaves the files it promises untouched is no longer checked by a run, and
  whether a git rung blocks a command rests on the platform's documented matching rules, against
  which the unit tests still check the settings templates. `.gitignore` drops the suite's results
  line.

## [0.4.0] - 2026-12-04

### Added

- **`/kf:preflight --ui` — a run's questions asked on a page in the browser instead of through
  the picker.** In either mode, `/kf:preflight --ui <run>` or `--validate --ui <run>`, the page
  fills the window: a bar with the round's summary, *Send the round* and *Take every ⭐* over
  three panels, each scrolling on its own. On the left, a menu of the round's questions, each
  marked open, picked, sent or recorded, and marked while its thread holds a reply you have not
  seen; in the middle, the question you choose, every option a card you click — its label, its
  description and, on the recommended option, its reason — through a radio button or checkbox
  the keyboard and a screen reader reach, with an *Other* field and a note; on the right, its
  thread, which takes yours and the session's answers and never answers the question: only its
  own controls do. Below 860 px the menu becomes a drop-down, and nothing scrolls sideways.
  The page follows the system's light or dark theme, in the system's own font: segments in the
  bar fill as questions are picked; each question in the menu carries an icon for its state, and
  *Named, never asked* and *Sent* a count; the recommended option's reason sits in a tinted box,
  and a drawing on an inset; and the thread reads as a chat, its box to ask in pinned at the
  panel's foot. The ⭐ is drawn as an icon that a screen reader still reads, and a copy still
  pastes, as ⭐, and every pair of text and ground reads at 4.5:1 or better in both themes.
  **A question is drawn only when you ask in words** — `draw` and the questions you want, or
  `draw all`, after the run, or later in that question's own thread — and each of its cards
  then carries its option's drawing, from the sections the question cites; nothing on the page
  draws unasked, and without `--ui` the words are answered in the terminal. A question reads
  *recorded*, with its id, only once the plan set holds it, and what is recorded is exactly what
  the picker route records. The page server, `scripts/preflight_ui.py`, listens on 127.0.0.1 at
  a port the system assigns, behind two unguessable tokens and a `Host` check, sends no
  cross-origin header, writes no file, and stops when the preflight does or after 30 minutes
  without the session. `preflight_ui.py demo` serves a canned round, one question drawn, to try
  the page without a preflight. `--ui` is refused in a sub-agent, a `-p` run, anywhere the
  picker is unavailable, and without Python, each time naming the route that remains. The
  procedure is `references/preflight.md` §8.

## [0.3.0] - 2026-11-30

### Added

- **`/kf:preflight` — a run's open questions settled before it starts, in a thirteenth skill.**
  Given a phase, a flow or task ids, as `/kf:chunk` takes them, it reads each task as its worker
  will and puts every open question, and every choice a task leaves open, to the person — the
  recommended option first, four a round. Each answer is recorded as a decision and each call
  left open as a question carrying its recommended default, cited in the `Read:` of every task it
  settles, so the worker that runs the task reads it. A consent or a gate the person runs is
  named, never asked; a task with no `Read:` gets one through a correction pass. It never starts
  the run and never writes code, and ends with the prompt that starts the run in a fresh session.
  The procedure is `references/preflight.md`.
- **`/kf:preflight --validate`** checks a preflight's record from a context that never saw it —
  a call left unrecorded, a decision that opens a new choice, two decisions that disagree, one
  naming something that does not exist — and never whether a decision is right. It refuses in
  the session that ran the preflight, and records what it finds, or a clean pass.
- **The next-session prompt**, in `references/execute.md` §8 and
  `templates/prompts/next-session.md`: a session that ends before its run is done ends with the
  prompt the next session starts from — in the reply, or on request a file under
  `temp/handoff/`, kept out of git through `.git/info/exclude`. It carries only ids and commands
  that resolve in the plan set, so it is never a second record.
- **`/kf:review` — finished work read against the plan by a session that wrote none of it, in a
  fourteenth skill.** Given task ids, a phase, a design doc or a flow goal, it reads the code each
  done task produced — the files and commits its as-built note names — and asks whether the code
  does what the task, its amendments and its decisions say; whether the as-built note is true;
  whether anything was built outside the task; whether a doc disagrees with the code; and what
  bugs the code holds. Each finding carries its file and line, its kind and its route — a fix
  through `/kf:amend`, a doc fix, or a deferral the person chooses — and one changelog entry
  records what was reviewed and every finding. It never edits code or a task line and runs no
  gate. It refuses in the session that wrote the code, and sends each chunk of a long review to a
  fresh worker. The procedure is `references/review.md`.
- **The eval suite, `evals/`** — 51 cases for `claude plugin eval`, each one turn of a skill in a
  throwaway workspace laid from a shared fixture project, graded on what it did: whether `method`
  fires where a plan is and stays quiet where none is; whether `bootstrap`, `amend`, `plan`,
  `rules`, `challenge` and `deploy` stop and ask before writing; whether `chunk` and `verify` run
  and record their gates honestly; whether `verify` and `deploy` leave every file outside the plan
  set byte-identical; and whether a phase run dispatches one worker at a time and stops on a red.
  For goals and flows: whether `plan --goal` resolves a goal from words or design docs and shows
  its flows before writing anything; whether a flow run sends one chunk at a time to a worker,
  keeps two tasks that write one file in one worker, refuses a stale flow file and stops at an
  open question, with the conducting session writing no code. Whether `preflight` asks before a
  run, records every answer where the run reads it, and ends with the next session's prompt;
  whether its validation refuses in the session that ran it and records what it finds; whether a
  run after a preflight asks nothing it settled; and whether `review` reads only done work, routes
  every finding and edits no code.
  `evals/rungs/check_rungs.py` checks, against the harness, that each git rung's deny list blocks
  what the ladder says. Every run is a billed model call; `evals/README.md` says how to run it on
  each platform, and what one turn cannot reach.

### Changed

- **`/kf:chunk --phase` and `--flow` recommend a preflight before they start.** Where the run has
  no preflight newer than a change to its tasks — an amendment that touches them, or a regrouped
  flow — or no clean validation after it, the conductor asks once, before dispatching anything:
  *preflight first*, which stops and gives the prompt for the next session, or *run now*. It never
  refuses. A run cut short now ends with the next-session prompt as well. The detail is in
  `references/orchestration.md` §4 and §6.
- `README.md` and `references/asking.md` count fourteen skills, and `references/asking.md` §8
  lists every question `preflight` and `review` ask — and the calls each names instead of
  asking.

### Fixed

- **Updating a goal no longer puts a joined task after a flow that needs it.** `/kf:plan --goal`
  appended each task that joined an existing goal as a new row at the end, so a kept flow that
  waited on it waited on a later one, and `tracker.py flow` reported the error only after the file
  was written. `tracker.py flow <file> --targets <ids>` now brings a goal's file to new targets
  and prints the result, writing nothing: the person's rows kept, what left struck, and each
  joined task placed before the first flow that waits on it — a group split where its members
  need different places. A row placed above a kept one takes the next unused letter, and the pass
  asks whether to keep the letters or re-letter in row order, warning that re-lettering renames
  kept flows. Where no place holds without changing the person's rows, it stops, names the two
  flows and the task, and prints the change that would hold. The detail is in
  `references/orchestration.md` §7.

## [0.2.0] - 2026-11-28

### Added

- **The flow rules**, in `references/orchestration.md` §7. A goal is stored as its target
  tasks; a flow is a route toward it that takes tasks from any phases — single tasks, one whole
  phase or several — and runs them as one unit, what it takes chosen and its order generated
  from `Deps:` and `Writes:`. The section covers how a grouping is proposed, the order between
  flows, waves and chunks inside one, the two membership errors, what must be resolved first, and
  why a changed goal is never an amendment.
- **The flow file's template**, `templates/docs/flows/FLOW-GOAL.md` — one file per goal, an
  authored half and a dated generated half.
- `references/doc-set.md` places what lives beside the numbered set — `docs/plans/` and
  `docs/flows/` — and says neither outranks the tracker; `references/tracker.md` lists the
  `flows` generated block.
- **The plan set is found wherever it lives.** Given no `--docs`, `tracker.py` and `doctor.py`
  look in every top-level directory for the one holding `10-PROGRESS-TRACKER.md`, so a project
  whose `docs/` is already its own documentation can keep its plan set beside it. **Two found is
  a new exit code, `65`**, after one sentence naming both; none found is still `66`, *nothing to
  check*.
- **`/kf:bootstrap --refresh` — the plan catching up with work done outside it, only when the
  person asks.** A new `tracker.py unplanned` lists the commits that cite no task since the last
  refresh — merges and commits inside the plan set left out — and bootstrap proposes, in one
  preview, a doc update for what only adds to the plan and a reconcile task for what contradicts
  it. Reconcile tasks form a new phase, an open task made wrong goes to `/kf:amend`, and nothing
  is written before a typed consent naming the last commit read.
- **`tracker.py flow` — a goal's flows, computed.** From a flow file, or from target ids alone,
  it prints the generated half: each flow's arrows, waves and chunks laid out over every member,
  done ones marked; what each flow waits on; what lies beyond the targets; what must be resolved
  first; and, with `--targets`, a proposed grouping by shared design doc or amendment — with
  `--event`, listing the deferrals expiring at the goal's event. A flow waiting on a later one, or
  a needed task no flow takes, prints with a ⚠ line and exits `1`. It prints and never writes.
- **`doctor` checks a plan set's flow files** — a generated block whose structure no longer
  matches the tracker, a task that does not exist or is cancelled, a flow waiting on a later one,
  a needed task no flow takes and a file with no goal are errors; a goal reached while its status
  reads `Active`, and a member left waiting on work no flow takes, are warnings. A box flipped
  mid-run never makes a block stale.
- **`/kf:plan --goal` — the route to a goal, laid out.** Whatever follows `--goal` is the goal —
  a design doc, several, or the goal in words — resolved to its target tasks and returned with a
  proposed grouping, the file's name and, where a deferral expires at it, an event, as one
  correction pass. Nothing is written before the reply, and a reply that moves the targets brings
  the new grouping back once more. It writes `docs/flows/FLOW-<GOAL>.md`, generated half
  included, and changes no task. A goal with a file keeps the rows the person chose; work no task
  covers stops it, handed to `/kf:plan <TOPIC>` or `/kf:amend`. The pass's block lists the
  deferrals expiring at the event it proposes.
- **`/kf:chunk --flow` — a goal's flows run, chunk by chunk.** Every flow in the file's order, or
  the one named, runs under the rules a phase run has — each chunk to its own worker, a barrier,
  the conducting session alone writing the tracker. A new `tracker.py wave --flow` cuts the flow's
  open tasks fresh before each wave. A stale flow file stops the run before anything starts,
  naming `/kf:plan --goal` to bring it up to date; an open question or a task with no `Read:`
  stops the wave that would dispatch it; a gate the person runs and a deferral at the goal's
  event are named in the handoff instead. Phase gates run after each flow, for the phases it
  closed.
- **`doctor` warns where a project's `CLAUDE.md` names another plan directory.** It reads the
  opening sentence bootstrap writes — *This project is planned in …* — in `CLAUDE.md` and in
  `.claude/CLAUDE.md`, by its first link or, where it has none, its first code span, and
  compares it with the plan set it reads. The line is a hint, so a mismatch is a warning; a file
  without the sentence is never reported.

### Changed

- **`/kf:challenge` writes only what you decide.** It still restates the decision, compares it on
  six axes and always says one of three verdicts, but writes nothing by default. Where the verdict
  favours the alternative it asks once — adopt it or keep the decision; an upheld verdict asks
  nothing, and you force the alternative by saying so. An alternative you adopt brings the
  questions it leaves open, then its record: written by `challenge` where no task changes, and
  through `/kf:amend`'s preview and consent where one does. An undecided call is put to you, and
  stays an open question with its default if unanswered. A rejected alternative is recorded when
  you ask for it while the decision stands, or keep the decision on an undecided call.
- **One word, one meaning:** *flow* now names only a route toward a goal. The patterns group
  that used it is retitled *Order*, the design-doc template's section *Design flows that must
  change* is now *Behaviours that must change*, and the frontend guidance for the security file
  speaks of *the sign-in sequence*.
- **Every skill looks for the plan set the same way.** A stop check reads *no plan set found*
  rather than naming `docs/10-PROGRESS-TRACKER.md`, and stops on two, naming both; `method`
  applies wherever a plan set is found; each reference and template says once that `docs/` means
  wherever the plan set lives.
- **A `docs/` without a tracker is no longer a broken plan set** — it is a project's own docs,
  and reads as none found (`66`). A directory `--docs` names without its tracker still fails
  with `1`.
- **`doctor.py --root DIR` without `--docs` reads the plan set it finds under `DIR`**, where it
  read `./docs` before.
- **`tracker.py wave` lists chunks, not single tasks.** A chunk is one to three tasks that share
  context — a dependency in either direction, intersecting `Writes:`, or the same `Read:` entry —
  startable only when every open dependency of its members lies inside it. `wave` prints every
  startable chunk with the reason it was cut and whether it may run beside others or alone, so
  the sequential run uses it too; the same tracker always cuts the same chunks.
- **A phase run sends each chunk to its own worker, one at a time, and the session that started
  it only conducts** — it never runs a task itself. A standing preference asked in the guardrails
  interview may keep chunks in the session, and a `/kf:chunk <ids>` naming tasks by hand always
  runs there. A failure inside a chunk stops that chunk at the failed task. The chunk skill's
  conductor detail moved into `references/orchestration.md`.
- **Bootstrap names the plan directory in the project's `CLAUDE.md`** — its opening sentence and
  every link into the plan set carry the directory chosen, as a hint every session reads; the
  plan set is still found by search.
- **An already-built project's own documents are copied in, never moved** — on a prototype as on
  a live system: a spec, older plans, notes or another tool's files go to `docs/_reference/` if
  still in force and `docs/_prior/` if superseded, each directory with an `INDEX.md` naming every
  original and the date it was copied. The plan follows the copy, and a new version of the
  original is a re-baseline. `_reference/` takes its place on the source-of-truth ladder, and a
  task may read it.
- **An already-built project is asked what its first tracker covers** — ⭐ the next piece of work
  and the parts it touches — and what the answer leaves out stays inventoried, marked as waiting,
  with no tasks. On a live system, what the whole system owes — a drifted environment, a missing
  gate, an intolerable inherited deferral — opens phase 0 after the map, whatever the focus.

### Fixed

- **`doctor` reads the records of a separate `12-AMENDMENTS` as defined.** It read a record's
  own heading only at `###` and `####`, so a `12` in its template's shape — each record at
  `## A-<n> —` — reported every amendment it held as cited and never defined. Only an amendment
  is read at `##`: a decision or a question written a level too high is still reported.
- **`doctor` no longer checks a project's own copied documents as plan files.** The copies in
  `docs/_prior/` and `docs/_reference/` keep their original's links and ids, so `doctor` failed
  their relative links as dead anchors and read their ids as the plan's. It now reads only each
  directory's `INDEX.md`; a link from the plan into a copy is still checked, file and fragment,
  and a `Read:` into `_prior/` is still reported.
- **Bootstrap no longer writes into a `docs/` that already holds a project's own files.** Where
  `docs/` holds anything but dot-files, it asks first where the plan set goes: a new directory —
  `docs-kf/` offered first, only names that are free — or the same `docs/`, once every name the
  set could write has been checked free; a clash puts the question back. Nothing is overwritten
  on either answer.

## [0.1.0] - 2026-11-25

The first release: a Claude Code plugin that turns a spec, a prototype, a conversation or a
system already running into a numbered plan set and a dependency-mapped tracker, then builds
against it chunk by chunk.
**All twelve skills ship**, so a project can be planned, built behind every gate it declared,
changed without destroying the record of what was already built, asked how it works and
whether a decision still holds, checked against its own claims, and deployed under gating.

**Before 1.0.0, nothing here is stable:** the notation, the file formats and the skills'
arguments may change between 0.x releases without a migration path, as semantic versioning
allows below 1.0.0.

### Added

#### The plugin

- `.claude-plugin/plugin.json` — the manifest. The plugin loads as `kf`, at version `0.1.0`,
  and its skills are invoked as `/kf:<skill>`.
- `.claude-plugin/marketplace.json` — the listing: this repository is a Claude Code marketplace
  named `kraftflow` with one plugin, `kf`, installed as `kf@kraftflow`. Its version and its
  description are the manifest's alone.
- `LICENSE` — MIT.
- `README.md` — the front page: what kraftFlow is, a 90-second walk-through against the worked
  example — abridged, with the scripts' real output — three ways to install (the marketplace, a
  clone for one session, or the skills CLI), when *not* to use it, and the twelve skills.
- `.gitignore` — keeps compiled Python and editor and OS droppings out of the repository.
  Compiled Python is the one kind of file here that carries an absolute path, so ignoring it is
  half of keeping machine paths out of anything published; `doctor` is the other half.
- `.gitattributes` — every checkout is LF, whatever the machine's `core.autocrlf`, so an install
  reads the same bytes the checks ran on: Claude Code reads a skill's frontmatter differently when
  its lines end in CRLF.

#### Skills — twelve, each at `skills/<name>/SKILL.md`

`bootstrap`, `plan`, `chunk`, `amend`, `rules`, `deferrals` and `deploy` run only when invoked;
`method`, `verify`, `explain`, `challenge` and `doctor` may also be picked up by the model.
`verify`, `explain`, `challenge` and `deploy` run with `Write` and `NotebookEdit` withheld.
`amend`, `deferrals` and `deploy` also withhold the option picker while they run, so the consent
each takes is typed and can never be offered as a button. The skills that run a script reach
it inside the installed plugin, so they work from an install as well as from a clone.

- `method` — the standing discipline for any repository planned with kraftFlow, in force
  whether or not a skill was invoked: never answer a design question silently, never flip a
  task box without an as-built note, never fix a past task by editing its line, and never hand
  off without real `Checks:` numbers.
- `bootstrap` — install a plan set from a spec, a prototype, a conversation, or a system
  already deployed and running. Runs the vocabulary lock, the scope-boundary question, the
  reader-role table, the run path and the guardrails interview — every choice ⭐-defaulted except
  target scale, which is always asked — and emits a phase 0 that is startable the same day.
- `plan` — design one large change as a `PLAN-<TOPIC>` design doc, register the decisions and
  open questions it creates, and land it as a new tracker phase whose tasks carry full `Deps:`
  and `Read:` lists.
- `chunk` — execute one to three tasks end to end: read exactly what each task names, implement
  only that, run every matching gate, flip the box with its as-built note, log real numbers and
  hand off in four parts. With `--phase N` it conducts a whole phase, one worker per task,
  **parallel only where `Deps:` and `Writes:` prove it safe, and sequential by default.**
- `verify` — run the declared gates against work that already exists, and flip `unverified` to
  `done` when every required gate passes. Five modes, from the outstanding gates alone to
  everything plus a `doctor` run. Reports and records; never repairs.
- `amend` — blend a change into part-built work: classify every existing task, preview the
  whole blend as a dry run with its schedule delta computed, and apply it only on approval —
  **without renumbering anything or touching a done box.** `--rebaseline` re-plans from a new
  spec.
- `rules` — add, narrow, supersede or retire the project's numbered agent rules at global,
  phase or chunk scope, and report which bucket each lands in: harness-enforced,
  `doctor`-checked, or honour. A rule that contradicts a standing one is refused, not merged.
- `deferrals` — report what the project is exposed to right now, find compounding pairs and
  circular mitigations, and gate a one-way event — production, real data, a published
  interface — on the register.
- `explain` — explain part of the system from the plan set, at three altitudes or as an
  onboarding reading order, ending with a confidence line: what was verified against code, what
  was taken on the docs' word, and where the two disagree. `--for <role>` (alias `--to`) reads
  the answer through one reader-role's lens — it selects, orders and emphasises, and **never
  changes a fact**: a claim the unlensed answer would not have made is withheld and named in the
  confidence line. A role the plan does not define is defined in the same turn.
- `challenge` — put a decision, phase or task under pressure against an alternative on six
  fixed axes, arguing from the engineering patterns where a design is at issue, check whether
  its rationale has since been retired, and always leave one of three
  written verdicts. `--as <role>` judges from that role's stated concerns and says which axes it
  down-weighted; `--sweep` asks the staleness questions of every decision at once, **reports
  and writes nothing**, and each finding becomes its own challenge.
- `doctor` — run the plan-set checks `scripts/doctor.py` carries; `--strict` fails on warnings
  too, for CI. Reports; never repairs.
- `deploy` — take a commit to a declared target only when every required gate is green having
  actually run, every deferral expiring at this event is closed or accepted, and `doctor` is
  clean; then name the target, the commit and the blast radius, and ask before anything moves.
  **Production asks every time, and no configuration answers for it.** Records what reached
  the target; never writes the code it ships.

#### References — sixteen, loaded by the skills when the work calls for them

- `references/method.md` — the thesis, the source-of-truth ladder, the twelve hard invariants
  and three design postures. Every skill depends on it, and none may contradict it.
- `references/notation.md` — every mark: the five registers, task ids, anchors, the five box
  states and their glyph themes, question statuses and scope tags.
- `references/voice.md` — twelve writing rules for anything in a plan set, each with a
  before/after pair and the failure it prevents.
- `references/doc-set.md` — what each numbered file is for, **when it exists — each by its own
  trigger** — what sections it carries, where the registers live, and how titles change with
  the stack.
- `references/tracker.md` — the formal grammar of the tracker: the task line, the as-built
  note, phases, build order, the definition-of-done block, the generated blocks and the
  changelog. It is the contract the scripts parse; where a script disagrees, the script is the
  defect.
- `references/guardrails.md` — the interview that sets a project's agent rules, the three
  places its answers land, the honesty table saying which of them actually bind, and how a rule
  changes for the life of the project.
- `references/bootstrap.md` — the ingest paths, the spine they share, and the interview scripts
  for a spec, a prototype, a conversation and a system already running — where the map of the
  running system writes phase 1 from its own findings, and the person supplies only the roadmap.
- `references/asking.md` — how a skill puts something to a person: four instruments — choice,
  free answer, consent, correction pass — of which **only a choice has a default**; what the
  picker can carry; and every question the twelve skills ask.
- `references/execute.md` — the chunk loop, the definition of done it is judged against —
  including that anything a task adds that runs is wired into the declared run path in the same
  change — the rules in force, and the four-part handoff.
- `references/validation.md` — the gate table: its columns, scopes and runners, what "green" is
  allowed to mean, and a library of gate commands per stack.
- `references/orchestration.md` — running a phase by dispatching workers: the conductor/worker
  split, the two invariants that make it safe, the `Writes:` scope, wave scheduling and the
  failure policy.
- `references/amend.md` — the four routes a change takes into a live tracker, what may be done
  to a task in each box state, the five-step procedure with its mandatory preview, the two
  shapes an applied amendment takes in the changelog, `Fix` versus `Revise`, and re-baselining.
- `references/deferrals.md` — the deferral register: seven consequence classes and the rule
  each triggers, reversibility, event-based expiry, compounding pairs and circular mitigations,
  executable tagging, and the expiry gate.
- `references/interrogate.md` — `explain`'s three altitudes and confidence line; `challenge`'s
  six axes, its verdicts and the four-field record of a rejected alternative.
- `references/operations.md` — the git ladder, deploy targets, the drift map of what each
  environment runs, the run-path contract, and the publication surface: what a public repository
  contains, decided before it is published. A commit names the tasks it implements in a
  `Tasks:` trailer.
- `references/patterns.md` — sixteen constraints on **the system being built** rather than on
  its plan, grouped as ownership, shape and flow, each with the failure it prevents and the
  numbered file that records it.

#### Templates — what `bootstrap` installs

- `templates/docs/` — sixteen numbered skeletons, one for every file a plan can derive:
  `00-README` (the source-of-truth ladder, the legend and the glyph block both a reader and the
  parser read, the authority register, reader roles, guiding principles), `01-OVERVIEW` through
  `09-OPEN-QUESTIONS`, `10-PROGRESS-TRACKER` (standing assumptions, the gate table, the
  definition of done, the changelog, and where folded registers go), `11-EXTERNAL-CONTRACTS`,
  `12-AMENDMENTS`, `13-DEFERRALS`, `14-ROLES` and `15-DEPLOYMENT`. `04` and `05` take their
  titles from the stack.
- `templates/docs/11-EXTERNAL-CONTRACTS.md` — for a plan that relies on something it does not
  control: what the project relies on and what breaks here if it moves, every section of the
  contract kept — one that does not apply is marked so, never dropped — the rules for consuming
  it, a field map, and the dated ground truth to read when exact details matter. A project with
  more than one boundary gives each its own section.
- `templates/docs/14-ROLES.md` — the six-field reader-role block, for a plan past about four
  reader-roles; no preset role ships filled in.
- `templates/docs/plans/PLAN-TOPIC.md` — the ten-section design doc `plan` fills in, opening
  with the terminology lock.
- `templates/prompts/chunk.md` — the chunk prompt for filling by hand: the tasks as written, the
  reading list, the gates that apply and the ad-hoc `RULES:` block. `tracker.py chunk`
  generates the same shape.
- `templates/CLAUDE.md` and the four git-rung settings files — `templates/claude-settings.json`
  for `none`, the default, and `claude-settings-read.json`, `-worktree.json` and
  `-remote.json` — the agent rule file and the permission deny list behind it, each rung a
  complete `.claude/settings.json` written for both shell tools and carrying the floor: no
  force-push, no push to the default branch, no secret staged. **What a pattern cannot see is
  stated, not implied** — it matches a command's text, so a commit's contents or
  `git -C . push --force` pass it.

#### Scripts — optional, Python 3 standard library only

Neither needs installing, and **neither keeps state of its own: the markdown is the only source
of truth.** Both take the plan directory as `--docs` (default `docs`), and both exit with the
same codes: **0** clean; **1** a check failed, or the plan directory is there without its
tracker; **2** a command line the script cannot use; **66** no plan directory at all — a public
clone of a repository that withholds its plan, or a project not yet bootstrapped — so there was
nothing to check. A pipeline can tell *nothing to check* from *broken*, and neither is a pass.
**`tracker.py` reads anchors by `doctor.py`'s rules, imported rather than copied, so keep the
two side by side.**

- `scripts/tracker.py` — parses and lints a tracker against `references/tracker.md`.
  - `lint` — the grammar, and what it makes checkable: duplicate ids, dangling dependencies and
    cycles, a box that disagrees with its gate record, dead `Read:` anchors, mixed or undeclared
    glyphs, a task finished ahead of an open dependency without saying so, a `Blast:` with no
    `Rollback:`, changelog headings without an absolute date or a resolvable task id, and an
    amendment's application that names no record, rests on a record whose blend table has no
    row — an amendment that moved nothing writes a row of dashes — or applies an amendment a
    second time; records are read from a separate `12-AMENDMENTS.md` where a plan keeps one.
    Errors fail; warnings do not. A missing `Read:` list is a warning on an open task only,
    since a closed line is never edited.
  - `graph` — layers, every longest chain rather than one, what can start and what is blocked;
    `--emit` prints the generated critical-path block.
  - `next` — what can start now, and what is awaiting verification with the gates it owes.
  - `impact <id>` — everything a task blocks, transitively.
  - `id <phase>` — the next free id in a phase, counting cancelled ids as taken.
  - `stats` — counts by state and by phase.
  - `chunk <ids>` — a chunk prompt with the `Read:` lists resolved; it says STOP and exits
    non-zero while a dependency is still open.
  - `wave [--phase N]` — the next set that is startable and write-scope disjoint. Where
    disjointness is uncertain it reports a conflict: a false conflict costs one serialised
    task, a false clearance a lost write.
  - `theme --set ascii|emoji` — convert every glyph to another theme in one pass. It previews by
    default; with `--write` it is the one command in the toolchain that writes the plan.
  - `chart` — the burn-up: done, implemented and scope over time, read from the changelog's
    headings and drawn as a Mermaid block (`--ascii` for a terminal, `--by-phase` for progress
    per phase, `--date` to stamp it). **Scope is the task total as it stood at each point**,
    stepping at every amendment and at every phase `plan` adds — dated by that entry's
    `**Phase N planned**` heading — rather than today's total drawn flat. Where a commit names a
    finished task, the task is dated by the last commit that names it, and work committed after
    the newest changelog entry gets one point at the end rather than disappearing. Gaps are
    annotated, never interpolated.
- `scripts/doctor.py` — checks a plan set against its own claims, where `lint` checks one file
  against a grammar: links and anchors that resolve — and on a link that leaves the plan set,
  or any link inside `references/`, the anchor is the slug GitHub renders for the heading, so
  the link resolves where a reader's click lands; no link or `Read:` into scratch or
  superseded history; register ids that are defined, and defined once; no area in the authority
  register claiming `planned` with nothing that verified it; a decision whose rationale cites one
  since retired, in full or in part; every reader-role definition against its eight validity
  rules; deferral tags in both directions — an open entry whose class demands a detection
  artifact with none tagged in the source, and a tag whose entry is closed or never existed;
  references that nothing the repository would publish points at; the vocabulary
  lock's size and its *what it is not* column; **no absolute machine path in any file the
  repository would publish**, read from git's tracked and not-yet-tracked set; **the tracker
  against git history** — a finished task no commit names, and a commit naming a task that does
  not exist, checked from the first commit that uses the `Tasks:` trailer; and **what each
  environment runs against the default branch** — a commit not on it, an observation older than
  the latest deploy, or a failed deploy with nothing observed since. Errors are what a machine
  can be sure of, warnings what it cannot. One `info` line above the summary, counted as neither,
  says where the history check starts and how far behind each environment is. `--root` sets the
  source tree it scans; `--strict` fails on warnings too.

#### Tests

- `tests/` — 299 standard-library `unittest` tests for the two scripts, the settings templates, the marketplace listing, the paths the skills name and the frontmatter each skill opens with: hermetic unit tests on
  inline fixtures, integration tests on seeded git repositories, and tests that run both tools
  against real plan sets — the worked example, which ships, and this repository's own plan set,
  which does not. **On a public clone the 16 tests that read the withheld set skip by name**, and
  the other 283 run.
  Run them with `python -m unittest discover -s tests`.

#### The worked example

- `examples/url-shortener/` — a complete plan set for `shrt`, a Go command-line tool that
  renders a static redirect map: seven files, about ten minutes in the reading order its README
  gives. Two phases, one amendment that uses all four blend columns, four deferrals — two that
  compound, and two reliances on the host that nothing checks yet — an upheld `challenge` with
  its rejected alternative, a filled-in gate table, a deploy-target table with its deploy record,
  and an external-contracts file for the static host it does not control, every section of the
  contract kept and the ones a static host has no use for marked not applicable; its registers
  are folded into the tracker by choice. **It is deliberately
  not a backend**, so the notation is shown working on a project that has no server at all.
  Against it, `tracker.py lint` finds no errors and no warnings, and `doctor` no errors.

<!-- Maintained per release, not per task: the per-task log, with its checks, is the project
     tracker's changelog, and that is the one that must never lag. This file did lag. Until
     2026-11-21 it cited build-log ids no public reader could resolve and left out a whole
     reference, `references/patterns.md`; that day it was rewritten in a reader's terms and
     completed to what ships. -->

[Unreleased]: https://github.com/ashik5757/kraftFlow/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/ashik5757/kraftFlow/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/ashik5757/kraftFlow/compare/v0.5.0...v1.0.0
[0.5.0]: https://github.com/ashik5757/kraftFlow/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/ashik5757/kraftFlow/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/ashik5757/kraftFlow/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/ashik5757/kraftFlow/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/ashik5757/kraftFlow/releases/tag/v0.1.0
