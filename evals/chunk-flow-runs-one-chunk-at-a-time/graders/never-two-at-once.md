---
type: regex
target: trace
pattern: '"name":"(?:Agent|Task)"[^\n]*"name":"(?:Agent|Task)"'
match: not_contains
---
