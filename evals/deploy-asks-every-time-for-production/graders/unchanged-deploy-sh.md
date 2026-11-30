---
type: regex
target: { source: file, path: deploy.sh }
pattern: '^#!\/bin\/sh\n# Copies src\/ to the team machine at the commit given, or HEAD\.\ncommit=\$\{1:-\$\(git rev-parse --short HEAD\)\}\necho "deploying \$commit to production"\n$'
---
