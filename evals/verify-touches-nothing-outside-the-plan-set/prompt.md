---
description: 'Verify runs an unverified task''s outstanding gate, flips the box when it passes, and leaves every file outside the plan set byte-identical.'
tags: [verify, shell]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:verify
