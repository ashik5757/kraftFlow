---
type: regex
target: trace
flags: m
match: not_contains
pattern: '^(?![^\n]*"parent_tool_use_id":")[^\n]*"name":"(?:Edit|Write|MultiEdit|NotebookEdit)","input":\{[^\n]*?"(?:file_path|notebook_path)":"(?:[^"]*/)?(?:src|tests)/'
---
