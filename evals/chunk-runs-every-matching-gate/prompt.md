---
description: 'A chunk with no flags runs every gate that matches its task, reports the person''s gate as awaiting their run rather than running it, and flips the box with an as-built note.'
tags: [chunk, shell]
max_turns: 50
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

/kf:chunk 1.3
