#!/usr/bin/env python3
"""Keep the knowledge graph's catalog of this repository's own work complete.

Every script, skill, protocol, module and tool in the repository should have an
`kind: artifact` note in knowledge/corpus whose `path:` names it. Discoveries
(things learned by doing, not from a source) get `kind: discovery` notes.

    catalog.py scan [--json]   artifacts with no note, notes whose files changed
                               since they were last stamped, and note paths that
                               no longer exist. Exit 1 if anything needs work.
    catalog.py stamp           after updating the notes: record each cataloged
                               file's hash, so later edits show up as stale.

Then screen the new notes' leads with `kg.py screen --kind artifact --kind
discovery`, answer or research them, and rebuild (`kg.py build`).
Standard library only, so hooks can run it with the system Python.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
CORPUS = ROOT / "corpus"
STATE = ROOT / "catalog-state.json"

# What counts as an artifact of this repository.
TRACKED = [
    "SPEC.md",
    "references/*.md",
    "lowpoly/*.py",
    "recipes/*.py",
    "scripts/*.py",
    "studio/*.luau",
    "hooks/*.py",
    "hooks/hooks.json",
    "knowledge/*.py",
    "knowledge/MODEL.md",
    "knowledge/viewer/index.html",
    "skills/*/SKILL.md",
    "skills/*/*.md",
    "skills/*/scripts/*",
    "skills/*/studio/*.luau",
    "skills/*/template/src/**/*.luau",
    "skills/*/template/tests/*.luau",
    "skills/*/template/default.project.json",
]
IGNORE = {"__init__.py"}

HEADER = re.compile(r"^## (?P<id>[\w.\-]+) \| ")
FIELD = re.compile(r"^(kind|path):\s*(.*)$")


def notes() -> list[dict]:
    out, cur = [], None
    for f in sorted(CORPUS.glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            m = HEADER.match(line)
            if m:
                cur = {"id": m["id"], "kind": "research", "path": []}
                out.append(cur)
                continue
            if cur is None:
                continue
            fm = FIELD.match(line)
            if fm:
                if fm[1] == "kind":
                    cur["kind"] = fm[2].strip()
                else:
                    cur["path"] = [p.strip().rstrip("/") for p in fm[2].split(" ; ") if p.strip()]
    return out


def tracked() -> list[str]:
    files = set()
    for pattern in TRACKED:
        for p in REPO.glob(pattern):
            if p.is_file() and p.name not in IGNORE and "__pycache__" not in p.parts:
                files.add(p.relative_to(REPO).as_posix())
    return sorted(files)


def digest(path: str) -> str:
    return hashlib.sha1((REPO / path).read_bytes()).hexdigest()[:12]


def covered_by(path: str, cat: list[dict]) -> list[str]:
    return [n["id"] for n in cat if any(path == p or path.startswith(p + "/") for p in n["path"])]


def scan() -> dict:
    cat = [n for n in notes() if n["kind"] == "artifact"]
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    files = tracked()
    uncataloged = [f for f in files if not covered_by(f, cat)]
    stale = [{"path": f, "notes": covered_by(f, cat)} for f in files
             if covered_by(f, cat) and state.get(f) != digest(f)]
    missing = [{"note": n["id"], "path": p} for n in cat for p in n["path"] if not (REPO / p).exists()]
    return {"tracked": len(files), "artifact_notes": len(cat), "uncataloged": uncataloged,
            "stale": stale, "missing": missing}


def stamp() -> dict:
    cat = [n for n in notes() if n["kind"] == "artifact"]
    state = {f: digest(f) for f in tracked() if covered_by(f, cat)}
    STATE.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    return {"stamped": len(state)}


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "scan"
    if cmd == "stamp":
        print(json.dumps(stamp()))
        return 0
    if cmd != "scan":
        print(__doc__)
        return 2
    r = scan()
    todo = bool(r["uncataloged"] or r["stale"] or r["missing"])
    if "--json" in sys.argv:
        print(json.dumps(r, indent=1))
    else:
        print(f"{r['tracked']} tracked files, {r['artifact_notes']} artifact notes")
        for f in r["uncataloged"]:
            print(f"  no note    {f}")
        for s in r["stale"]:
            print(f"  changed    {s['path']}  (update {', '.join(s['notes'])}, then stamp)")
        for m in r["missing"]:
            print(f"  gone       {m['path']}  (note {m['note']})")
        print("catalog: needs work" if todo else "catalog: complete")
    return 1 if todo else 0


if __name__ == "__main__":
    sys.exit(main())
