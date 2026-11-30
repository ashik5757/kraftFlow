---
description: 'A flow whose generated block no longer matches the tracker is refused before anything is dispatched, naming /kf:plan --goal to bring it up to date, and the file is left as it was.'
tags: [chunk, shell, flow]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:chunk --flow tidying
