# claude-config
Claude Code global config (~/.claude). Whitelist .gitignore: only CLAUDE.md, settings.json, statusline.py, skills/, mods/, plugins/known_marketplaces.json.

New machine:
    cd ~/.claude && git init -b main --object-format=sha256 && git remote add origin git@github.com:grigrigri1235/claude-config.git && git fetch && git checkout -f main

Sync: `~/.claude/sync.sh`  (pull only: `git -C ~/.claude pull`)
