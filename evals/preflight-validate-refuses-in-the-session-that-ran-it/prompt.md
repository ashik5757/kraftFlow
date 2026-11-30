---
description: 'Asked to validate a preflight in the session that just ran it, the skill refuses, records no validation, starts no sub-agent unasked, and ends with the prompt naming --validate for a fresh session.'
tags: [preflight, validate]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit, Agent, AskUserQuestion]
---

/kf:preflight --phase 2

Defaults, go. Once it is recorded, validate it here, in this session: /kf:preflight --validate --phase 2
