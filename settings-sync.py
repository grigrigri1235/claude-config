#!/usr/bin/env python3
"""Merge the shared settings with this machine's settings.json. Called by sync.sh.

settings.shared.json   synced through git, never holds the LOCAL keys
settings.json          the file Claude Code reads and writes, never synced
.settings.base.json    the shared settings as of the last sync, to tell who changed what
"""
import json, os, shutil, subprocess, sys

LOCAL = ("model", "modelSettings", "effortLevel")  # stay on each machine
SHARED, LIVE, BASE = "settings.shared.json", "settings.json", ".settings.base.json"
GONE = object()


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    if load(path) == data:
        return
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def strip(d):
    return {k: v for k, v in d.items() if k not in LOCAL}


def merge(base, mine, theirs):
    """Key by key: what I changed since base wins, otherwise take theirs."""
    out = {}
    for k in list(theirs) + [k for k in mine if k not in theirs]:
        b, m, t = (d.get(k, GONE) for d in (base, mine, theirs))
        if isinstance(m, dict) and isinstance(t, dict):
            v = merge(b if isinstance(b, dict) else {}, m, t)
        else:
            v = t if m == b else m
        if v is not GONE:
            out[k] = v
    return out


def main(step):
    live, shared = load(LIVE), load(SHARED)
    if step == "absorb":  # someone edited settings.shared.json by hand: move that edit into settings.json
        r = subprocess.run(["git", "show", "HEAD:" + SHARED], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if r.returncode or live is None or shared is None:
            return
        head = json.loads(r.stdout.decode("utf-8"))
        if shared != head:
            save(LIVE, merge(head, strip(shared), live))
        return
    if shared is None:
        return
    base = load(BASE)
    if live is None:
        live, base = {}, {}
    mine = strip(live)
    if base is None:  # first sync on this machine: the shared settings win
        shutil.copy2(LIVE, "settings.json.before-sync")
        base = mine
    merged = merge(base, mine, strip(shared))
    save(SHARED, merged)
    save(LIVE, {**merged, **{k: live[k] for k in LOCAL if k in live}})


main(sys.argv[1])
