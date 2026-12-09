#!/usr/bin/env bash
# Commit local changes, pull (rebase), push. On conflict: abort rebase, leave local commit for manual fix.
cd "$HOME/.claude" || exit 0
# the model filter is retired: it left settings.json always "modified" on machines without jq
git config --unset filter.localmodel.clean 2>/dev/null
git config --unset filter.localmodel.smudge 2>/dev/null
git add -A
# settings.json is per-machine: never commit it
git reset -q -- settings.json 2>/dev/null
git diff --cached --quiet || git commit -qm "sync $(hostname) $(date +%F_%T)"
# set this machine's settings.json aside during the pull, then put it back
rm -f .settings.json.bak
[ -f settings.json ] && cp -p settings.json .settings.json.bak
git checkout -q -- settings.json 2>/dev/null
restore() { [ -f .settings.json.bak ] && cp -p .settings.json.bak settings.json; }
if ! git pull --rebase -q; then
  git rebase --abort 2>/dev/null
  restore
  echo "$(date +%F_%T) sync: pull failed (conflict?)" >> "$HOME/.claude/sync.log"
  exit 0
fi
restore
git push -q || echo "$(date +%F_%T) sync: push failed" >> "$HOME/.claude/sync.log"
exit 0
