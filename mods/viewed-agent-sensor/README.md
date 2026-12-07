# viewed-agent-sensor

Makes the Claude Code status line follow the transcript on screen: open a
subagent or teammate from the tasks list and `~/.claude/statusline.py` shows
that agent (`↳ <name> · <model> | 91k / 200k | [bar] 45%`); press Escape and it
returns to the main session.

## How it works

1. Claude Code always pipes the MAIN session to the statusLine command, and a
   view switch reaches no command hook.
2. This mod hooks the `AbovePrompt` render site, which carries
   `e.props.view.agentId` and re-runs on every switch. It draws nothing and
   writes `<config dir>/statusline-state/viewed-agent-<session id>.json`.
3. `statusline.py` runs every 2 s (`refreshInterval`), reads that file, and
   reads the agent's context from
   `projects/<proj>/<session>/subagents/agent-<id>.jsonl`. If no transcript is
   found (e.g. some teammates), it uses the mod's live `tokenCount`, marked `~`.

## Install (per machine)

Copy two things into the machine's Claude config dir (`~/.claude`, or
`%USERPROFILE%\.claude` on Windows):

- `statusline.py`
- `mods/viewed-agent-sensor/` (this folder)

Merge into `~/.claude/settings.json` (keep the existing keys):

```json
{
  "statusLine": {
    "type": "command",
    "command": "<python3 path> <home>/.claude/statusline.py",
    "refreshInterval": 2
  },
  "env": {
    "CLAUDE_CODE_PLUGIN_DIRS": "~/.claude/mods/viewed-agent-sensor"
  }
}
```

If `CLAUDE_CODE_PLUGIN_DIRS` is already set, append this folder with the
platform's path-list separator (`:` on Linux/macOS, `;` on Windows).

Check it:

- `claude plugin validate ~/.claude/mods/viewed-agent-sensor` should pass. The
  README, LICENSE and icon warnings only apply to the plugin directory.
- `claude -p "Reply with exactly: ok" --model haiku` should leave
  `~/.claude/statusline-state/viewed-agent-<id>.json` containing
  `{"agentId":null}`. That file means the mod loaded.
- Live: start a background agent, open it from the tasks list. The status line
  switches within about 2 s, and switches back on Escape.

Tested on Claude Code 2.1.332 (Linux/WSL). On a build without the `view` prop
the line just stays on the main session. Python 3, stdlib only.
Test: `claude plugin test ~/.claude/mods/viewed-agent-sensor`.
