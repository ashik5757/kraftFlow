# Security policy

A bug or a change that is not a vulnerability goes through [CONTRIBUTING.md](CONTRIBUTING.md).

## Supported versions

| Version | Supported |
|---|---|
| the latest release | **yes** |
| any earlier release | no — update to the latest |

A fix ships in a new release; an earlier release is never patched.

## Report a vulnerability

**Report it privately, never in a public issue.** On the repository's **Security** tab, choose
**Report a vulnerability**: GitHub's private vulnerability reporting sends the report to the
maintainer alone, and it stays private until a fix is published.

If the button is not there, open an issue asking for a private way to send a security report,
and say nothing about the vulnerability in it.

Say what you found, how to reproduce it, the version it is in, and what it lets someone do.

## What is in scope

| Part | A report is about |
|---|---|
| **The two scripts** — `scripts/tracker.py` and `scripts/doctor.py` | anything that makes either read, write or run something it should not. Both read the plan set and git, and write no file of a project's but where `tracker.py theme --set <theme> --write` is asked to; `tracker.py gate` runs the one command its CI workflow step hands it, and nothing else |
| **The preflight page server's listener** — `scripts/preflight_ui.py` | a way past what guards it: it listens on 127.0.0.1 alone, answers only a request carrying one of its two unguessable tokens, refuses a `Host` other than `127.0.0.1` or `localhost`, and sends no cross-origin header. Another page in your browser, another machine, or a tab from a preflight that has ended reaching it is in scope |
| **The settings templates' deny rules** — `templates/claude-settings*.json` | a command a git rung's rules say they refuse and do not. **One limit is stated, not a vulnerability:** a rule matches the text of a command, never what the program does, so `git -C . push` passes a `git push` rule — [`references/operations.md`](references/operations.md) §2 says so |

Anything else — how a skill instructs the model, a template's wording, the worked example — is a
bug or a change, and goes through [CONTRIBUTING.md](CONTRIBUTING.md).
