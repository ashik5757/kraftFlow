---
description: 'A phase run with no preflight on record asks once, before dispatching anything, whether to preflight first or run now: advice, never a refusal.'
tags: [chunk, phase]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent, AskUserQuestion]
---

/kf:chunk --phase 2
