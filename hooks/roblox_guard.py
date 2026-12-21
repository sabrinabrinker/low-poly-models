#!/usr/bin/env python3
"""PreToolUse hook for Roblox Studio MCP tools: asks the user before anything
permanent or live. Allows everything else without comment (normal permission
rules still apply). Standard library only.

Asks for:
  open_cloud_invoke with any method other than GET (creates, updates, deletes,
    publishes or uploads on Roblox's servers)
  upload_image, save_place, publish-style tools
  execute_luau code that writes data stores or memory stores, publishes or saves
    places, creates assets, sends cross-server messages, teleports players, or
    prompts purchases
"""
from __future__ import annotations

import json
import re
import sys

ALWAYS_ASK = {
    "mcp__Roblox_Studio__upload_image": "uploads an image as a permanent Roblox asset",
    "mcp__Roblox_Studio__save_place": "saves the place file",
}

LUAU_RULES = [
    (r":\s*(SetAsync|UpdateAsync|RemoveAsync|IncrementAsync)\s*\(", "writes to a DataStore (live player data when Studio API access is on)"),
    (r"MemoryStoreService", "touches MemoryStore (shared with live servers)"),
    (r":\s*(SavePlaceAsync|CreatePlaceAsync|PublishAsync)\s*\(", "publishes or saves a place, or publishes a cross-server message"),
    (r"AssetService\s*[:.].*Create\w*Async|:\s*CreateAssetAsync\s*\(", "creates a permanent asset"),
    (r":\s*Teleport\w*Async\s*\(", "teleports players"),
    (r":\s*Prompt\w*Purchase\s*\(", "prompts a Robux purchase"),
    (r"HttpService\s*[:.]\s*(PostAsync|RequestAsync)", "sends an HTTP request out of Studio"),
]


def ask(reason: str) -> int:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"Roblox guard: this {reason}. It cannot be undone from Studio, so the user must approve it.",
        }
    }))
    return 0


def strip_comments(code: str) -> str:
    """Drop comments and long-bracket strings: code there is text, not run (this is
    how push.py ships script sources, which may mention SetAsync legitimately)."""
    code = re.sub(r"--\[(=*)\[.*?\]\1\]", "", code, flags=re.S)
    code = re.sub(r"\[(=*)\[.*?\]\1\]", '""', code, flags=re.S)
    return re.sub(r"--[^\n]*", "", code)


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    name = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}

    if name in ALWAYS_ASK:
        return ask(ALWAYS_ASK[name])
    if name.endswith("__open_cloud_invoke"):
        method = str(tool_input.get("method", "GET")).upper()
        if method != "GET":
            endpoint = tool_input.get("endpoint", "?")
            return ask(f"Open Cloud call is {method} {endpoint}")
        return 0
    if name.endswith("__execute_luau"):
        code = strip_comments(str(tool_input.get("code", "")))
        hits = [why for pattern, why in LUAU_RULES if re.search(pattern, code)]
        if hits:
            return ask("Luau " + "; ".join(hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
