#!/usr/bin/env python3
"""Stop hook: keep the knowledge graph's catalog complete.

The rule (knowledge/MODEL.md, "Cataloging"): every discovery, invention,
script, skill and protocol gets a note in the knowledge graph, and is then
screened for leads. When Claude is about to stop inside the low-poly-models
repository and `knowledge/catalog.py scan` finds files with no artifact note,
files changed since the last stamp, or notes pointing at missing files, this
hook blocks the stop once and says what to do. It never blocks twice in a row
(stop_hook_active) and is silent outside the repository. Standard library only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

MAX_ITEMS = 12


def find_repo(start: Path) -> Path | None:
    for folder in [start, *start.parents]:
        if (folder / "knowledge" / "catalog.py").is_file() and (folder / ".claude-plugin" / "plugin.json").is_file():
            return folder
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    if event.get("stop_hook_active"):
        return 0
    repo = find_repo(Path(event.get("cwd") or os.getcwd()))
    if repo is None:
        return 0
    try:
        out = subprocess.run(
            [sys.executable, str(repo / "knowledge" / "catalog.py"), "scan", "--json"],
            capture_output=True, text=True, timeout=30, cwd=repo,
        )
        scan = json.loads(out.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return 0  # never trap Claude because the checker itself broke
    items = (
        [f"no note: {p}" for p in scan.get("uncataloged", [])]
        + [f"changed: {s['path']} (notes {', '.join(s['notes'])})" for s in scan.get("stale", [])]
        + [f"gone: {m['path']} (note {m['note']})" for m in scan.get("missing", [])]
    )
    if not items:
        return 0
    shown = items[:MAX_ITEMS] + ([f"... and {len(items) - MAX_ITEMS} more"] if len(items) > MAX_ITEMS else [])
    reason = (
        "Catalog the work before stopping (knowledge graph rule: every discovery, invention, script, "
        "skill and protocol is cataloged, then screened for leads):\n  "
        + "\n  ".join(shown)
        + "\n1. Add or update the artifact notes (knowledge/corpus/20-toolkit.md or a newer file: kind, path, "
        "based_on, one lead each); record anything learned by experiment as a kind: discovery note.\n"
        "2. Run kg.py check, then kg.py screen --kind artifact --kind discovery; mark leads the graph "
        "already answers with answers:, research the new ones or leave them open.\n"
        "3. Run kg.py build, then knowledge/catalog.py stamp.\n"
        "If the user asked you not to, or the changes are throwaway, say so and stop."
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
