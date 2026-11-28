# Worked example — `shrt`, a URL shortener

**A complete kraftFlow plan set for a small real project.** Seven files, ~10,000 words.

**Follow the reading order below and it is about ten minutes.** Reading every word is nearer
thirty-three — the difference is the "what to look for" column, which is the point of having it.
Both numbers are measurable, which is why they are here rather than a claim that it is short.

This directory is **an illustration, never a rule.** Where it and the references disagree, the
references win and this example is the defect.

---

## The project

`shrt` is a command-line tool. It keeps short links in one committed JSON file and renders them
into a redirect map a static host serves. **No server, no database, no request path** — what
answers the request is the host's own redirect engine.

> **It is deliberately not a backend.** The method reads as backend-only unless an example says
> otherwise, so this one is a CLI producing a static artifact: `04` and `05` take their titles
> from the **CLI column** of the retitling table, the gates are `go test` and `golangci-lint`,
> and `migrations` is `— n/a` because the store is a file versioned by git. **If the notation
> works here, *the number is fixed and the title is not* is demonstrated rather than asserted.**

## Read it in this order

| # | File | Min | What to look for |
|---|---|---|---|
| 1 | [`docs/00-README.md`](docs/00-README.md) | 2 | The ladder, the glyph block **both the legend and the parser read**, and a file table where ten of sixteen rows are files that do not exist — **each saying where it went, what it waits for, or why it never will**. |
| 2 | [`docs/01-OVERVIEW.md`](docs/01-OVERVIEW.md) | 2 | The **vocabulary lock** — six nouns, and the third column is the one that earns its keep. |
| 3 | [`docs/10-PROGRESS-TRACKER.md`](docs/10-PROGRESS-TRACKER.md) | 4 | Thirteen tasks, two phases, the gate table, the registers and the changelog. The whole method is visible in this one file. |
| 4 | [`docs/13-DEFERRALS.md`](docs/13-DEFERRALS.md) | 1 | Four entries, and an analysis that finds a real compounding pair rather than reporting all clear. |
| 5 | [`docs/15-DEPLOYMENT.md`](docs/15-DEPLOYMENT.md) | 1 | Three targets and one `— n/a`; a smoke test that gates `production` from `preview`, not from itself; a rollback row and a deploy record, both **honestly empty**. |

[`docs/11-EXTERNAL-CONTRACTS.md`](docs/11-EXTERNAL-CONTRACTS.md) is off this path on purpose: it
is the static host's contract, about three minutes on its own, and none of the six things below needs
it read first.

## The six things it exists to show

| # | Mechanism | Where |
|---|---|---|
| 1 | **Two phases**, with execution order stated rather than inferred | [`10` §Build order](docs/10-PROGRESS-TRACKER.md#build-order) |
| 2 | **One amendment** — all four blend columns used, with the schedule delta | [`10` §A-1](docs/10-PROGRESS-TRACKER.md#a-1) |
| 3 | **Four deferrals** — two `silent-wrong`, one `data-shape`, one `absent` | [`13`](docs/13-DEFERRALS.md) |
| 4 | **An upheld `challenge`**, with its rejected alternative in four fields | [`10` §D-2](docs/10-PROGRESS-TRACKER.md#d-2) |
| 5 | **A filled-in gate table** — universal names, this project's commands, four `— n/a` rows | [`10` §Gate table](docs/10-PROGRESS-TRACKER.md#gate-table) |
| 6 | **A deploy target table**, where `production` asks every time | [`15` §3](docs/15-DEPLOYMENT.md#targets) |

### Four moments worth slowing down for

- **`1.6` is still `done`, and `2.6` supersedes it.** The old renderer shipped and worked; the
  requirement moved. That makes 2.6 a `Revise`, not a `Fix` — **writing it as a `Fix` would put
  a defect on the record that never existed.**
- **`2.1` is `[-]`, and the number stays burned.** Nothing will ever be 2.1 again.
- **`2.7` is `[?]`, not `[x]`.** Its `contract` gate needed a network call and did not run. **A
  gate that did not run is not a gate that passed** — visible in a box rather than argued in prose.
- **The amendment added two tasks and the startable set shrank, 3 → 2.** That is the number the
  schedule delta exists to surface, and it is invisible in *"+2 tasks"*.

## Check it yourself

A real plan set, so the real tools run on it. From the repository root:

```
python scripts/tracker.py --docs examples/url-shortener/docs lint
python scripts/tracker.py --docs examples/url-shortener/docs next
python scripts/tracker.py --docs examples/url-shortener/docs graph
python scripts/tracker.py --docs examples/url-shortener/docs wave
python scripts/doctor.py   --docs examples/url-shortener/docs --root examples/url-shortener
```

`lint` is clean — **0 errors and 0 warnings**, because every task here carries a `Read:` list.
`wave` lists two chunks: `2.2` with the two tasks that wait on it, `2.3` and `2.4`, which runs
alone because neither of those declares `Writes:`; and `2.5`, which may run together — its scope
is declared and intersects nothing.

**`doctor` reports three `deferral-untagged` warnings, and that is the check working.** Three of
the four open entries are classes that owe a detection mechanism, and the program is not in this
directory; the fourth is `absent`, which owes none. On a real repository those warnings mean an
exposure you wrote down is currently unmonitored.

## What is not here

**The Go program is not shipped.** This directory holds the plan set, because the example exists
to be read — and a second working shortener would be the longest thing in it.

So every code path named here — `internal/links/store.go`, `scripts/check-redirects.sh` — is **a
path in the project being planned, not a path in this repository.** That is the normal
relationship between a register and the code it points at; here the code happens to be elsewhere,
and the honest consequence is the `doctor` warning above.
