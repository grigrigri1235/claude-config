# claude-config
Claude Code global config (~/.claude). Whitelist .gitignore: only CLAUDE.md, settings.shared.json, statusline.py, skills/, mods/, plugins/known_marketplaces.json.

New machine:
    cd ~/.claude && git init -b main --object-format=sha256 && git remote add origin git@github.com:grigrigri1235/claude-config.git && git fetch && git checkout -f main && bash sync.sh

Needs git 2.29 or newer (SHA-256 repo) and a GitHub SSH key.

Sync is automatic: `sync.sh` runs at session start and session end.
- `settings.shared.json` is synced: hooks, permissions, theme and so on.
- `settings.json` is what Claude Code reads. It is not synced. `sync.sh` merges the shared settings into it, and sends your changes back.
- `model`, `modelSettings` and `effortLevel` stay on each machine.
- Same line changed on two machines: the machine that syncs last wins. The other version stays in git history.

By hand: `~/.claude/sync.sh`. Failures go to `~/.claude/sync.log`.
