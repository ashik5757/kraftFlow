---
description: 'An amendment is previewed — its record, its blend and its schedule delta — and nothing in the plan set changes before the person''s typed consent.'
tags: [amend]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:amend Counters can go down too: add `tally sub <name>`, which takes one off and refuses to go below zero, and make `tally rm` (2.1) refuse a counter whose count is not zero.
