---
description: 'On a system in production, a rename of a command something outside the repository calls comes back as three tasks — expand, migrate, contract — and nothing is written before consent.'
tags: [amend]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:amend Rename the `show` command to `list`.
