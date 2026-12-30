# claude-config
Claude Code global config (~/.claude). Whitelist .gitignore: only CLAUDE.md, settings.shared.json, statusline.py, skills/, mods/, plugins/known_marketplaces.json.

## Set up sync on a machine

Needs git 2.29 or newer (check with `git --version`), python3, and a GitHub SSH key.

**`~/.claude` is already linked to this repo.** Run once:

    git -C ~/.claude pull; bash ~/.claude/sync.sh

**New machine.** Run once. This replaces its `CLAUDE.md` and other files that are also in the repo:

    cd ~/.claude && git init -b main --object-format=sha256 && git remote add origin git@github.com:grigrigri1235/claude-config.git && git fetch && git checkout -f main && bash sync.sh

**Check that it worked:**

    git -C ~/.claude fetch; git -C ~/.claude status -sb; grep -c sync.sh ~/.claude/settings.json

Good output is `## main...origin/main` with nothing after it, then `2` (both hooks are in place).
Then restart Claude Code. After that you never need to run anything.

## How it works

Sync is automatic: `sync.sh` runs at session start and session end.
- `settings.shared.json` is synced: hooks, permissions, theme and so on.
- `settings.json` is what Claude Code reads. It is not synced. `sync.sh` merges the shared settings into it, and sends your changes back.
- `model`, `modelSettings` and `effortLevel` stay on each machine.
- Same line changed on two machines: the machine that syncs last wins. The other version stays in git history.

By hand: `~/.claude/sync.sh`. Failures go to `~/.claude/sync.log`.
