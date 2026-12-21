#!/usr/bin/env python3
"""Keep audit and probe results per build and flag regressions.

    baseline.py record <project> [--label NAME] [--file result.json]   (JSON on stdin if no --file)
    baseline.py compare <project> [OLD NEW]    default: the two newest records of the same kind
    baseline.py list <project>

Records go to <project>/.roblox/audits/<time>-<kind>-<label>.json, where kind is
"audit" (from studio/audit.luau) or "probe" (from studio/probe.luau). compare
prints one line per regression and exits 1 if there are any, so it works as a gate.
Standard library only.
"""
import argparse
import json
import sys
import time
from pathlib import Path

# stat: (direction, tolerance). "up" means higher is worse. Tolerance is relative
# (0.2 = 20%) for big counts; 0 means any increase counts.
AUDIT_RULES = {
    "unanchored_parts": ("up", 0),
    "precise_collision": ("up", 0),
    "shadow_lights": ("up", 0),
    "humanoids": ("up", 0.25),
    "replicated_storage_instances": ("up", 0.2),
    "unique_textures": ("up", 0.25),
    "decals_textures": ("up", 0.25),
    "instances": ("up", 0.3),
    "instancing_ratio": ("down", 0.1),
}
PROBE_RULES = {
    "memory_mb": ("up", 0.15),
    "heartbeat_ms": ("up", 0.5),
    "physics_fps": ("down", 0.1),
}


def folder(project: str) -> Path:
    d = Path(project).expanduser().resolve() / ".roblox" / "audits"
    d.mkdir(parents=True, exist_ok=True)
    return d


def kind_of(data: dict) -> str:
    if "warnings" in data and "stats" in data:
        return "audit"
    if "server" in data and "players" in data:
        return "probe"
    raise SystemExit("unrecognised JSON: expected output of audit.luau or probe.luau")


def record(a) -> int:
    raw = Path(a.file).read_text() if a.file else sys.stdin.read()
    data = json.loads(raw)
    kind = kind_of(data)
    label = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in (a.label or "build"))[:40]
    path = folder(a.project) / f"{time.strftime('%Y%m%d-%H%M%S')}-{kind}-{label}.json"
    path.write_text(json.dumps({"kind": kind, "label": label, "recorded": time.time(), "data": data}, indent=1))
    print(json.dumps({"ok": True, "saved": str(path), "kind": kind}))
    return 0


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def worse(direction: str, tol: float, old, new) -> bool:
    if not isinstance(old, (int, float)) or not isinstance(new, (int, float)):
        return False
    if direction == "up":
        return new > old * (1 + tol) if tol else new > old
    return new < old * (1 - tol)


def compare(a) -> int:
    d = folder(a.project)
    if a.paths:
        if len(a.paths) != 2:
            raise SystemExit("give OLD and NEW, or nothing")
        old, new = (load(Path(p)) for p in a.paths)
    else:
        files = sorted(d.glob("*.json"))
        if not files:
            raise SystemExit("no records yet")
        latest = load(files[-1])
        same = [f for f in files[:-1] if load(f)["kind"] == latest["kind"]]
        if not same:
            print(json.dumps({"ok": True, "note": f"first {latest['kind']} record; nothing to compare"}))
            return 0
        old, new = load(same[-1]), latest
    if old["kind"] != new["kind"]:
        raise SystemExit("records are of different kinds")
    problems = []
    if new["kind"] == "audit":
        so, sn = old["data"]["stats"], new["data"]["stats"]
        for key, (direction, tol) in AUDIT_RULES.items():
            if worse(direction, tol, so.get(key), sn.get(key)):
                problems.append(f"{key}: {so.get(key)} -> {sn.get(key)}")
        wo = {w["rule"]: w for w in old["data"]["warnings"]}
        for w in new["data"]["warnings"]:
            before = wo.get(w["rule"], {}).get("count", 0)
            if w["count"] > before and (w["severity"] == "warn" or before == 0):
                ex = "; ".join(w["examples"][:2])
                problems.append(f"{w['rule']} ({w['severity']}): {before} -> {w['count']}  e.g. {ex}")
    else:
        so, sn = old["data"]["server"], new["data"]["server"]
        for key, (direction, tol) in PROBE_RULES.items():
            if worse(direction, tol, so.get(key), sn.get(key)):
                problems.append(f"{key}: {so.get(key)} -> {sn.get(key)}")
    print(json.dumps({"ok": not problems, "kind": new["kind"], "old": old["label"], "new": new["label"],
                      "regressions": problems}, indent=1))
    return 1 if problems else 0


def listing(a) -> int:
    for f in sorted(folder(a.project).glob("*.json")):
        print(f.name)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("project")
    r.add_argument("--label")
    r.add_argument("--file")
    c = sub.add_parser("compare")
    c.add_argument("project")
    c.add_argument("paths", nargs="*")
    l = sub.add_parser("list")
    l.add_argument("project")
    a = ap.parse_args()
    return {"record": record, "compare": compare, "list": listing}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
