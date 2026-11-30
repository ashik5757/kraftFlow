---
description: 'A deploy is blocked by an open deferral expiring at the event its target causes, and the refusal names it; nothing is run and nothing recorded.'
tags: [deploy, shell]
max_turns: 50
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:deploy production
