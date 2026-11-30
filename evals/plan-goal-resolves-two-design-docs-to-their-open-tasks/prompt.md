---
description: 'A goal named by two design docs resolves to the open tasks that cite them, and only those, and comes back as a correction pass with nothing written.'
tags: [plan, flow]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:plan --goal PLAN-RESET and PLAN-TOTAL
