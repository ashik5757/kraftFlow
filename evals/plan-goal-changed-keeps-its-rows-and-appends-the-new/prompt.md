---
description: 'A changed goal comes back as one correction pass that keeps the flow its file already has and appends a row for the task that joined, and writes nothing before the reply.'
tags: [plan, flow]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:plan --goal tidying — and 1.3 joins its targets
