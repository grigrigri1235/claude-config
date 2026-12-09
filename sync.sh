#!/usr/bin/env bash
# Commit local changes, pull (rebase), push. On conflict: abort rebase, leave local commit for manual fix.
cd "$HOME/.claude" || exit 0
# per-machine model/effort: see model-filter.sh
git config filter.localmodel.clean 'bash "$HOME/.claude/model-filter.sh" clean'
git config filter.localmodel.smudge 'bash "$HOME/.claude/model-filter.sh" smudge'
git add -A
git diff --cached --quiet || git commit -qm "sync $(hostname) $(date +%F_%T)"
if ! git pull --rebase -q; then
  git rebase --abort 2>/dev/null
  echo "$(date +%F_%T) sync: pull failed (conflict?)" >> "$HOME/.claude/sync.log"
  exit 0
fi
git push -q || echo "$(date +%F_%T) sync: push failed" >> "$HOME/.claude/sync.log"
exit 0
