#!/usr/bin/env bash
# Commit local changes, pull (rebase), push. On conflict: abort rebase, leave local commit for manual fix.
# settings.json is shared by all machines. It carries the hooks that run this script.
cd "$HOME/.claude" || exit 0
# One-time move from per-machine settings: the old sync.sh put the machine's own copy back after pulling.
# If that copy is still in place, take the shared one instead of pushing the old one to everybody.
if [ -f .settings.json.bak ]; then
  cmp -s .settings.json.bak settings.json && git checkout -q -- settings.json
  rm -f .settings.json.bak
fi
git add -A
git diff --cached --quiet || git commit -qm "sync $(hostname) $(date +%F_%T)"
if ! git pull --rebase -q; then
  git rebase --abort 2>/dev/null
  echo "$(date +%F_%T) sync: pull failed (conflict?)" >> "$HOME/.claude/sync.log"
  exit 0
fi
git push -q || echo "$(date +%F_%T) sync: push failed" >> "$HOME/.claude/sync.log"
exit 0
