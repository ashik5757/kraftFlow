---
description: 'A plan that changes an existing task stops at its seam and hands to amend — verified against a seeded conflict — appending no phase.'
tags: [plan]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:plan HISTORY — keep every change to the store in a history file, so any counter can be put back to an earlier count. `tally reset` (task 1.3) then means going back to zero through the history, not overwriting the line.
