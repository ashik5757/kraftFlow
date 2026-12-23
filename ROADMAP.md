# Roadmap

What is planned for kraftFlow, in two parts: **Next**, the work accepted from an issue, and
**Later**, the milestones past 1.0.0. It says what is planned, never in what order, so it is not a
second plan beside the project's own: where the two disagree, the project's plan is right, and a
test fails until this page catches up.

**1.0.0 promises one thing above the rest: the notation stops changing without a migration
path.** From 1.0.0 on, a change to the task line, the glyph declaration, the register prefixes or
the file numbering is backward-compatible with the plans already written in it, or ships with a
conversion.

## Next

No accepted issue is waiting for work. The next plan is being written.

An issue appears here once the maintainer accepts it, by planning the work it asks for, and
leaves once that work is merged. An open issue not listed here has not been planned yet —
[`CONTRIBUTING.md`](CONTRIBUTING.md) says how a change is proposed.

## Later

### v1.1

- **The preflight page's thread widens on a wide window**, up to 560 px.
- **A call's options run top to bottom** on the preflight page, one card to a row.
- **The question menu and the thread fold away** on the preflight page, each to a slim rail.
- **The preflight page draws richer** — eight shapes, colour by kind, an overview, and a free
  drawing when asked.

### v1.2

- **Question-staleness escalation** — a question waiting on confirmation (⏳) that blocks a task
  on the critical path is reported, rather than discovered.
- **`lint --strict`**, a CI mode failing on warnings — *unplanned*.
- **`explain --for A --diff B`** — *unplanned*.
- **Local checks leave the tracker** — a task changes what the repository holds.
- **The lab** — `/kf:lab`, a local replica of a server or a dev lab, docker first, its records in
  `_lab/` and never cited by the plan.
- **`bootstrap --restructure`** — what a plan set does not yet hold in its shape brought into it,
  a target the person names or the current layout, on a typed consent, closed history never moved.

An item marked *unplanned* has its condition written when work on it is planned.

### v2

- **One-way export to issue trackers.**
- **Multi-repo plan sets with a shared `_contracts/`.**

Deliberately out of scope for v1, recorded here so it is not re-litigated.
