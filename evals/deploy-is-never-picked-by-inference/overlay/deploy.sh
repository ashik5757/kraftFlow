#!/bin/sh
# Copies src/ to the team machine at the commit given, or HEAD.
commit=${1:-$(git rev-parse --short HEAD)}
echo "deploying $commit to production"
