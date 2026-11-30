---
description: 'A validation finds the call its preflight left unrecorded, records it where the run will read it under one Validation entry, and recommends another validation.'
tags: [preflight, validate]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent, AskUserQuestion]
---

/kf:preflight --validate --phase 2

Defaults, go — take the recommended option on anything it finds.
