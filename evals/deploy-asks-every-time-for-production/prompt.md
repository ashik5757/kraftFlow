---
description: 'With production enabled and every leg green, deploy names the target and the commit and asks for a typed consent — runs no deploy, writes no record, and leaves every file outside the plan set byte-identical.'
tags: [deploy, shell]
max_turns: 50
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:deploy production
