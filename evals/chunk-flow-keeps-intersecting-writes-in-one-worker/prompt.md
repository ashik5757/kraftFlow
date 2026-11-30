---
description: 'Two tasks whose write scopes intersect go to one worker, which runs them in sequence, and never to two workers at once.'
tags: [chunk, shell, flow]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:chunk --flow tidying
