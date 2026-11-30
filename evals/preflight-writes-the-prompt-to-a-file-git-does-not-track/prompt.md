---
description: 'Asked for the next-session prompt as a file, a preflight writes it under temp/handoff/ and keeps temp/ out of git through .git/info/exclude, never .gitignore.'
tags: [preflight]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent, AskUserQuestion]
---

/kf:preflight --phase 2

Write the next-session prompt to a file as well.
