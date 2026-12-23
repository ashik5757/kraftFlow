# State — each lab as it stands, and the local checks

## Labs as they stand

<!-- One section per lab, rewritten when the lab changes. The history is CHANGELOG.md's. -->

### `<lab>` — <replica of `<server>` · dev lab>

- **Commit:** `<sha>` — <its source and date>
- **Worktree:** `<lab root>/<lab>/src/` — <detached · on `lab/<lab>` · none: the project's working tree>
- **Runtime:** <docker · native, isolated · the person's steps> · **Project:** `<repo>-lab-<lab>` · **Ports:** <host ports>
- **Data:** <fresh · seeded · a copy: `<file>`, loaded `<YYYY-MM-DD>`>
- **Outbound:** <mail to a local catcher · payments stubbed · webhooks stubbed> — a replica's, before it starts
- **State:** <running · stopped · removed> since `<YYYY-MM-DD>`

## Local checks

**A local check is a check run on one machine that decides no box.** Each is a dated entry: what
was checked, on which lab, at which commit, and what was seen. **No id, no `Deps:`, and it blocks
nothing in the plan.** A check that decides a box is that box's gate instead, and its record is the
task's as-built note — never here.

<!-- Newest first. A check a restructure moved out of the tracker arrives before it has been run:
     one entry, titled in the task's own words with no plan id, dated the day it moved, its Lab
     and Seen both reading *not yet run*. When it runs, the same entry is filled in: the heading
     takes the date it ran, the entry moves to the top, and *Left the tracker* keeps the day it
     moved. Every other check leaves that line out. -->

### `<YYYY-MM-DD>` — <what was checked>

- **Lab:** `<lab>` at `<sha>`
- **Seen:** <what was seen>
- **Left the tracker:** `<YYYY-MM-DD>`
- **Sent to the plan:** <the proposed task, in words — or *nothing*>

### `<YYYY-MM-DD>` — <a check moved out of the tracker, not yet run>

- **Lab:** *not yet run*
- **Seen:** *not yet run*
- **Sent to the plan:** *nothing*
