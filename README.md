# claude-config
Claude Code global config (~/.claude). Whitelist .gitignore: only CLAUDE.md, settings.json, statusline.py, skills/, mods/, plugins/known_marketplaces.json.

New machine:
    cd ~/.claude && git init -b main --object-format=sha256 && git remote add origin git@github.com:grigrigri1235/claude-config.git && git fetch && git checkout -f main

Needs git 2.29 or newer (SHA-256 repo) and a GitHub SSH key.

Sync is automatic. settings.json is shared by all machines and carries two hooks: pull at session start, `sync.sh` at session end.
By hand: `~/.claude/sync.sh`  (pull only: `git -C ~/.claude pull`). Failures go to `~/.claude/sync.log`.
