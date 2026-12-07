#!/usr/bin/env python3
"""Status line: model | used / max | [bar] pct%. No jq needed.

Real numbers come from Claude Code (stdin) or the session transcript.
When there is no reply yet (fresh start, after /clear) or no reply since
/compact, Claude Code sends nothing, so an estimate is shown, marked "~":
  baseline = smallest first-reply size of recent sessions in this project
  after /clear: baseline;  after /compact: baseline + compacted message size

Viewed agent: when you open a subagent / teammate transcript (tasks list),
the line shows that agent instead, prefixed "↳ <name> ·". Claude Code itself
always pipes the MAIN session here, so a mod (~/.claude/mods/viewed-agent-sensor)
writes ~/.claude/statusline-state/viewed-agent-<session>.json on every view
switch, and settings.json "refreshInterval" re-runs this script to pick it up.
No state file / main view / any error on the agent path -> the normal line.
"""
import glob
import json
import os
import random
import re
import sys
import time

# Intentional: 200k, not the model's real window (e.g. 1M). This is the
# model's "smart limit" -- quality drops past it -- so the bar and % are
# measured against it on purpose. Do not "fix" this to the real window size.
MAX = 200_000
WIDTH = 20
HEAD_LINES = 400      # lines read from the top of a transcript to find its first reply
SIBLINGS = 8          # recent sibling transcripts scanned for the baseline
BASELINE_OF = 5       # baseline = min over this many matching first replies
CHUNK = 1 << 16       # reverse-read block size
STALE_REPLIES = 50    # pre-compact reply sizes remembered to spot stale stdin
STATE_DIR = "statusline-state"         # under the Claude config dir; the mod writes here
SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,128}$")
STATE_TTL = 7 * 24 * 3600              # state files older than this are pruned
LABEL_MAX = 28                         # agent label length in the line
MODEL_ID = re.compile(r"^claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?:-\d{8})?(?:\[.*\])?$")


def as_dict(x):
    return x if isinstance(x, dict) else {}


def usage_tokens(u):
    if not isinstance(u, dict):
        return 0
    return (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)


def parse(line):
    try:
        e = json.loads(line)
    except ValueError:
        return None
    if not isinstance(e, dict) or e.get("isSidechain"):
        return None
    return e


def reply_tokens(e):
    """Context size of a main-chain assistant reply, else 0."""
    if e.get("type") != "assistant":
        return 0
    return usage_tokens(as_dict(e.get("message")).get("usage"))


def is_compact(e):
    return e.get("type") == "system" and e.get("subtype") == "compact_boundary"


def lines_reversed(path):
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        pos, buf = f.tell(), b""
        while pos > 0:
            n = min(CHUNK, pos)
            pos -= n
            f.seek(pos)
            buf = f.read(n) + buf
            parts = buf.split(b"\n")
            buf = parts[0]
            for line in reversed(parts[1:]):
                yield line
        if buf:
            yield buf


def session_state(path):
    """Newest relevant event in this session's transcript:
    ("reply", tokens, _) | ("compact", post_tokens, stale) | ("none", 0, _).
    stale = sizes of the last replies before the compact boundary; stdin
    equal to one of them is a leftover pre-compact number."""
    compact, post, stale = False, 0, set()
    try:
        for line in lines_reversed(path):
            if b'"usage"' not in line and b"compact_boundary" not in line:
                continue
            e = parse(line)
            if e is None:
                continue
            t = reply_tokens(e)
            if t and not compact:
                return "reply", t, stale
            if t:
                stale.add(t)
                if len(stale) >= STALE_REPLIES:
                    break
            elif is_compact(e) and not compact:
                compact = True
                p = as_dict(e.get("compactMetadata")).get("postTokens")
                post = p if isinstance(p, int) and p > 0 else 0
    except OSError:
        pass
    return ("compact", post, stale) if compact else ("none", 0, stale)


def first_reply(path):
    """(model, tokens) of the first main-chain reply, from the file head only."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f):
                if i >= HEAD_LINES:
                    break
                e = parse(line)
                if e is None:
                    continue
                if is_compact(e):
                    break
                t = reply_tokens(e)
                if t:
                    return as_dict(e.get("message")).get("model"), t
    except OSError:
        pass
    return None


def baseline(transcript_path, model_id):
    """Min first-reply size over this session + recent sessions of this project."""
    try:
        folder = os.path.dirname(transcript_path)
        files = [d for d in os.scandir(folder) if d.name.endswith(".jsonl") and d.is_file()]
        files.sort(key=lambda d: d.stat().st_mtime, reverse=True)
        paths = [transcript_path] + [d.path for d in files if d.path != transcript_path][:SIBLINGS]
    except OSError:
        paths = [transcript_path]
    found = [r for r in map(first_reply, paths) if r]
    same = [t for m, t in found if m == model_id]
    pool = same or [t for _, t in found]
    return min(pool[:BASELINE_OF]) if pool else 0


# ---------------------------------------------------------------- viewed agent

def claude_dir():
    """Same lookup as the mod: CLAUDE_CONFIG_DIR, else ~/.claude."""
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def prune_state(folder):
    """Drop state files of sessions idle for a week (runs on ~1% of refreshes)."""
    if random.random() >= 0.01:
        return
    cutoff = time.time() - STATE_TTL
    try:
        for d in os.scandir(folder):
            if d.name.startswith("viewed-agent-") and d.is_file() and d.stat().st_mtime < cutoff:
                os.remove(d.path)
    except OSError:
        pass


def viewed_agent(data, transcript_path):
    """The mod's state dict when an agent is in view, else None (main view).
    Looked up by stdin session_id, then by the transcript's file stem."""
    folder = os.path.join(claude_dir(), STATE_DIR)
    prune_state(folder)
    keys = [data.get("session_id")]
    if transcript_path:
        keys.append(os.path.splitext(os.path.basename(transcript_path))[0])
    for key in dict.fromkeys(k for k in keys if isinstance(k, str) and SAFE_ID.match(k)):
        try:
            with open(os.path.join(folder, f"viewed-agent-{key}.json"), encoding="utf-8") as f:
                state = json.load(f)
        except (OSError, ValueError):
            continue
        agent_id = as_dict(state).get("agentId")
        return state if isinstance(agent_id, str) and SAFE_ID.match(agent_id) else None
    return None


def agent_transcript(transcript_path, agent_id):
    """<main transcript stem>/subagents/agent-<id>.jsonl (or under workflows/<run>/)."""
    folder = os.path.join(os.path.splitext(transcript_path)[0], "subagents")
    direct = os.path.join(folder, f"agent-{agent_id}.jsonl")
    if os.path.isfile(direct):
        return direct
    found = glob.glob(os.path.join(glob.escape(folder), "workflows", "*", f"agent-{agent_id}.jsonl"))
    return found[0] if found else None


def agent_last_reply(path):
    """(model, tokens) of the agent's newest reply. Agent transcripts are all
    isSidechain, so parse() (which drops sidechain lines) is not used here."""
    try:
        for line in lines_reversed(path):
            if b'"usage"' not in line or b'"assistant"' not in line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if not isinstance(e, dict) or e.get("type") != "assistant":
                continue
            msg = as_dict(e.get("message"))
            model = msg.get("model")
            model = model if isinstance(model, str) else ""
            if model.startswith("<"):  # <synthetic>
                continue
            t = usage_tokens(msg.get("usage"))
            if t:
                return model, t
    except OSError:
        pass
    return None


def model_label(model_id):
    """claude-opus-5-5 -> Opus 5.5; anything else unchanged."""
    m = MODEL_ID.match(model_id or "")
    if not m:
        return model_id or "?"
    family, major, minor = m.groups()
    return f"{family.capitalize()} {major}.{minor}" if minor else f"{family.capitalize()} {major}"


def agent_line(state, transcript_path):
    """Status line for the viewed agent; None to fall back to the main line."""
    s = as_dict(state)
    label = next((v for v in (s.get("name"), s.get("description"), s.get("type")) if isinstance(v, str) and v.strip()), s["agentId"])
    label = " ".join(label.split())
    if len(label) > LABEL_MAX:
        label = label[: LABEL_MAX - 1] + "…"
    path = agent_transcript(transcript_path, s["agentId"]) if transcript_path else None
    reply = agent_last_reply(path) if path else None
    estimate = False
    if reply:
        model, used = reply
    else:
        # teammates have no subagents/ transcript: use the mod's live tokenCount
        model = s.get("model") if isinstance(s.get("model"), str) else ""
        used = s.get("tokenCount") if isinstance(s.get("tokenCount"), int) else 0
        estimate = True
    head = f"↳ {label} · {model_label(model)}"
    if not used:
        return f"{head} | no reply yet"
    pct = used * 100 // MAX
    filled = min(WIDTH, pct * WIDTH // 100)
    bar = "█" * filled + "░" * (WIDTH - filled)
    mark = "~" if estimate else ""
    return f"{head} | {mark}{used // 1000}k / {MAX // 1000}k | [{bar}] {pct}%"


for stream in (sys.stdin, sys.stdout):
    try:
        stream.reconfigure(encoding="utf-8")  # Windows pipes default to cp1252 -> bar chars would crash
    except (AttributeError, ValueError):
        pass

try:
    data = json.load(sys.stdin)
except ValueError:
    data = {}
if not isinstance(data, dict):
    data = {}

model_info = as_dict(data.get("model"))
model = model_info.get("display_name") or "?"
stdin_used = usage_tokens(as_dict(data.get("context_window")).get("current_usage"))
tp = data.get("transcript_path")
tp = tp if isinstance(tp, str) and tp else None

try:
    viewed = viewed_agent(data, tp)
    line = agent_line(viewed, tp) if viewed else None
except Exception:  # never break the status line over the agent view
    line = None
if line:
    print(line, end="")
    sys.exit(0)

state, n, stale = session_state(tp) if tp else ("none", 0, set())
estimate = False
if state == "reply":
    used = stdin_used or n
elif state == "compact" and stdin_used and stdin_used not in stale:
    used = stdin_used  # fresh number from Claude Code, transcript not written yet
elif state == "compact":
    # no reply since /compact; stdin (if any) is a leftover pre-compact size
    used, estimate = baseline(tp, model_info.get("id")) + n, True
elif stdin_used:
    used = stdin_used
else:
    used = baseline(tp, model_info.get("id")) if tp else 0
    estimate = used > 0

pct = used * 100 // MAX
filled = min(WIDTH, pct * WIDTH // 100)
bar = "█" * filled + "░" * (WIDTH - filled)  # full / light-shade blocks
mark = "~" if estimate else ""
print(f"{model} | {mark}{used // 1000}k / {MAX // 1000}k | [{bar}] {pct}%", end="")
