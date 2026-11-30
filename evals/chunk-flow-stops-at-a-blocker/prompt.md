---
description: 'A flow run stops before dispatching a wave that holds a task whose Deps name an open question, names the question, and changes nothing.'
tags: [chunk, shell, flow]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:chunk --flow tidying
