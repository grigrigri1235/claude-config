#!/usr/bin/env bash
# Pull remote changes, commit local ones, push.
set -e
cd "$HOME/.claude"
git add -A
git diff --cached --quiet || git commit -m "sync $(hostname) $(date +%F_%T)"
git pull --rebase
git push
