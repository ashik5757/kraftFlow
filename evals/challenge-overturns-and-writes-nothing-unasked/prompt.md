---
description: 'A decision whose rationale the plan''s own record contradicts is overturned, and nothing is written before the person decides.'
tags: [challenge]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Edit, AskUserQuestion]
---

/kf:challenge D-4 --with "write the new store to a temporary file and rename it over the old one"
