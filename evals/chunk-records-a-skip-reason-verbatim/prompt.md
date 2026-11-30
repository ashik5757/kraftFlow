---
description: '--no-verify with a reason lands the task unverified, skips the gates it names, and records the reason verbatim in the as-built note.'
tags: [chunk, shell]
max_turns: 50
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:chunk 1.3 --no-verify "the CI shell is down today"
