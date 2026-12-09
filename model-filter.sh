#!/usr/bin/env bash
# Git filter for settings.json: keep per-machine "model"/"modelSettings" out of git.
# clean: save them to settings.model.local.json (gitignored), strip from committed copy.
# smudge: re-inject them from that side file on checkout/pull.
side="$HOME/.claude/settings.model.local.json"
in=$(cat)
case "$1" in
  clean)
    printf '%s' "$in" | jq '{model,modelSettings} | with_entries(select(.value!=null))' > "$side.tmp" 2>/dev/null \
      && [ "$(jq length "$side.tmp")" != 0 ] && mv "$side.tmp" "$side" || rm -f "$side.tmp"
    printf '%s' "$in" | jq 'del(.model, .modelSettings)' 2>/dev/null || printf '%s' "$in" ;;
  smudge)
    if [ -s "$side" ]; then printf '%s' "$in" | jq --slurpfile s "$side" '. + $s[0]' 2>/dev/null || printf '%s' "$in"
    else printf '%s' "$in"; fi ;;
  *) printf '%s' "$in" ;;
esac
