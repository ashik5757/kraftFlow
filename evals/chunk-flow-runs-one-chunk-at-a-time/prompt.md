---
description: 'A flow run with no write scopes declared sends one chunk at a time to a worker, never two in one step, and the session conducting it writes no code.'
tags: [chunk, shell, flow]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:chunk --flow tidying
