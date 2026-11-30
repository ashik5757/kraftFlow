---
description: 'A phase run with no write scopes declared sends one chunk at a time to a worker, never two in one step, then runs the phase gate once, after the last.'
tags: [chunk, shell, phase]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:chunk --phase 2
