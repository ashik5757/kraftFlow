> **Coding agents: read this whole file before you change anything.** Every rule a change here keeps is below, and there is no other agent file.

# Contributing to kraftFlow

Thank you for wanting to help. This page says how a change is proposed, what to run before you
open a pull request, and the rules every change keeps. It is the one place those rules live.

## Propose a change

1. **Open an issue first**, for anything past a typo. Say what you want to change and why. The
   maintainer answers there, and accepts the work by planning it — kraftFlow is built with its own
   method, so every change lands against a planned task.
2. **Then open a pull request into the newest `dev/v*` branch** — the development branch named
   for the next release, such as `dev/v0.5`; GitHub's branch list shows the highest. A pull
   request opened against `main` is retargeted by the maintainer, who is the only one to merge
   into `main`. Say `Fixes #<issue number>` in its description.
3. **A typo fix may skip the issue** and go straight to a pull request.

Your pull request's checks run the commands below, on GitHub's runner. A first pull request may
wait for the maintainer to approve that run.

## Terms

Contributions are accepted under the [MIT License](LICENSE), the license the project ships under —
inbound as outbound. By opening a pull request you agree your contribution is licensed that way.
There is no sign-off and no agreement to sign.

## What to run

From the repository root, the same four commands CI runs:

```
python -m unittest discover -s tests -q
claude plugin validate . --strict && claude plugin validate .claude-plugin/plugin.json --strict
python scripts/tracker.py lint
python scripts/doctor.py
```

| Command | On a clone of this repository |
|---|---|
| the unit tests | **must pass.** A few tests read the project's own plan, which this repository does not carry, so they skip, each naming why, and the run ends `OK (skipped=N)`. A skip is expected; a failure is not |
| `claude plugin validate`, both forms | **must pass** — the plugin's manifest, its marketplace listing and every skill's frontmatter. Needs [Claude Code](https://code.claude.com/docs/en/setup.md) installed |
| `tracker.py lint` and `doctor.py` | **report *nothing to check*** — no plan set here — and exit `66`. That is neither a pass nor a failure of your change, and CI reports it the same way |

Where `python` is not on your path, type `python3`. Everything runs on Python 3's standard library,
so there is nothing to install.

## Rules every change keeps

- **The standard library alone.** The scripts and tests import nothing outside Python 3's
  standard library. A dependency is a conversation in an issue, never a line in a pull request.
- **A test for anything executable.** A change to a script comes with a test in `tests/` that fails
  without the change. Prose — a reference, a skill, a template — carries no test.
- **A `SKILL.md` stays within about 120 lines**, and loads the references it needs on demand.
- **One home for every rule.** The method lives in `references/`, each rule in exactly one file. A
  skill or another reference points at a rule; it never copies it, because two copies drift.
- **No absolute path in any file** — not in source, a test fixture or a generated file. A test
  that needs a machine path builds it when it runs.
- **LF line endings.** `.gitattributes` checks every file out with LF; keep your editor from
  writing CRLF back.
- **No secret** — no token, key, credential or `.env` file in any commit.

## Before you open the pull request

- The four commands above give the results the table says.
- The description says which issue it fixes, what changed, and what you ran.
- One pull request, one change. A second idea is a second issue.
