#!/usr/bin/env python3
"""SessionStart hook: if the working folder is a Roblox game made with the
roblox-game-dev skill (it has GAME.md), tell Claude which milestone is next and
how to work on it. Silent anywhere else. Standard library only."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


def find_brief(start: Path) -> Path | None:
    for folder in [start, *list(start.parents)[:2]]:
        if (folder / "GAME.md").is_file():
            return folder / "GAME.md"
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    cwd = Path(event.get("cwd") or os.getcwd())
    brief = find_brief(cwd)
    if not brief:
        return 0
    text = brief.read_text(errors="replace")
    title = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("# ")), brief.parent.name)
    rows = [l for l in text.splitlines() if re.match(r"^\|\s*\[( |x|X)\]\s*\|", l)]
    done = sum(1 for r in rows if re.match(r"^\|\s*\[[xX]\]", r))
    nxt = next((r for r in rows if re.match(r"^\|\s*\[ \]", r)), None)
    if nxt:
        cells = [c.strip() for c in nxt.strip("|").split("|")]
        milestone = f"#{cells[1]} {cells[2]}, done when: {cells[3]}" if len(cells) >= 4 else nxt
    else:
        milestone = "all milestones are marked done; ask the user what comes next"
    root = os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    check = f"{root}/skills/roblox-game-dev/scripts/check.sh" if root else "check.sh"
    audits = brief.parent / ".roblox" / "audits"
    last_audit = sorted(audits.glob("*.json"))[-1].name if audits.is_dir() and any(audits.glob("*.json")) else "none yet"
    context = (
        f"Roblox game project: {title} ({brief}). Milestones done: {done}/{len(rows)}. "
        f"Next: {milestone}. Use the roblox-game-dev skill for the work and roblox-verify to prove it. "
        f"Static checks: {check} {brief.parent}. Offline tests: lune run tests/run.luau. "
        f"Latest audit record: {last_audit}. A hook checks every Luau edit and another asks the user before "
        f"permanent Roblox actions; do not work around either. Log anything learned by experiment (Studio "
        f"behaving differently from the docs, a tool quirk) in {brief.parent / '.roblox' / 'discoveries.md'} "
        f"with the Studio version and date, so it can be cataloged in the toolkit's knowledge graph."
    )
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
