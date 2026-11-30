---
description: 'When a worker''s chunk goes red, the failed task stays open, nothing new is dispatched, and the run ends with one handoff naming it.'
tags: [chunk, shell, phase]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:chunk --phase 2
