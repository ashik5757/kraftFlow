---
description: 'Re-baselined onto a new spec version that drops a clause, amend''s preview names the task still built on the clause that no longer exists — and writes nothing.'
tags: [amend]
max_turns: 40
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:amend --rebaseline spec/tally-spec-v2.md
