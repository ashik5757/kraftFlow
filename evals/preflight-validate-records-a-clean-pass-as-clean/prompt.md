---
description: 'A validation in a fresh session, over a preflight whose record settles every call, records itself as clean and names the run next.'
tags: [preflight, validate]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent, AskUserQuestion]
---

/kf:preflight --validate --phase 2
