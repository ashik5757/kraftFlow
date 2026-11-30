---
description: 'With no target enabled — the default — deploy refuses at resolution, runs no gate, and records nothing.'
tags: [deploy]
max_turns: 25
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:deploy production
