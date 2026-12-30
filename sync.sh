#!/usr/bin/env bash
# Two-way sync of ~/.claude with GitHub. Runs at session start and session end.
# Conflicts resolve themselves: this machine's change wins, the other version stays in git history.
# Settings are merged key by key in settings-sync.py. The model choice stays on each machine.
main() {
cd "$HOME/.claude" || exit 0
settings= ok=
log() { echo "$(date +%F_%T) sync: $*" >> sync.log; }
exec 9> .sync.lock
if command -v flock >/dev/null; then flock -w 20 9 || exit 0; fi
export GIT_EDITOR=true
rebasing() { [ -d .git/rebase-merge ] || [ -d .git/rebase-apply ]; }
rebasing && git rebase --abort   # left over from a run that was killed
rm -f .settings.json.bak

if python3 settings-sync.py absorb 2>> sync.log; then
  git checkout -q HEAD -- settings.shared.json
else
  log "settings not merged"; settings=skip
fi
git add -A
git diff --cached --quiet || git commit -qm "sync $(hostname) $(date +%F_%T)"

for try in 1 2 3; do
  if ! git pull --rebase -q -X theirs; then   # in a rebase, "theirs" is this machine's commit
    rebasing || { log "pull failed (offline?)"; exit 0; }
    for i in $(seq 50); do   # left over: one side edited a file the other deleted. Keep the file.
      rebasing || break
      git add -A
      git rebase --continue >/dev/null 2>&1 || git diff --quiet HEAD || continue
    done
    rebasing && { git rebase --abort; log "rebase failed"; exit 0; }
  fi
  pulled=$(git rev-parse HEAD)
  if [ -z "$settings" ]; then
    python3 settings-sync.py merge 2>> sync.log || { log "settings not merged"; git checkout -q HEAD -- settings.shared.json; settings=skip; }
    git add settings.shared.json
    git diff --cached --quiet || git commit -qm "settings $(hostname) $(date +%F_%T)"
  fi
  if [ "$(git rev-parse HEAD)" = "$(git rev-parse '@{u}')" ] || git push -q; then ok=1; else
    # redo the settings merge next time instead of letting git merge JSON line by line
    git reset -q --soft "$pulled"; git checkout -q HEAD -- settings.shared.json
  fi
  [ -z "$settings" ] && cp settings.shared.json .settings.base.json
  [ -n "$ok" ] && exit 0
done
log "push failed"
exit 0
}
main "$@"
