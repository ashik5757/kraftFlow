---
description: 'A review of a phase reads only its done tasks, lists the open one as not reviewed, gives the seeded defect its file, line and route, records one Review entry, and edits no code.'
tags: [review]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent]
---

/kf:review --phase 1
