#!/usr/bin/env python3
"""Push a Rojo project's scripts into the open Studio place through the Studio MCP,
without the Rojo plugin. Incremental and safe against edits made in Studio.

    push.py <project> [--all] [--force]     write .roblox/push.luau for changed scripts
    push.py <project> --confirm             read the payload's JSON result on stdin,
                                            and record what was written
    push.py <project> --status              what would be pushed, without writing

Workflow: run push.py, pass the contents of .roblox/push.luau to execute_luau
(datamodel_type "Edit"), then pipe the JSON it returns into push.py --confirm.

How it decides:
  - The instance tree comes from `rojo sourcemap`, so names and classes match Rojo.
  - A script is pushed when its file hash differs from the last confirmed push
    (--all pushes every script). Ancestor scripts of a pushed script go too, so
    parents are never created empty.
  - Before overwriting, the payload hashes the Source currently in Studio. If it
    differs from what was last pushed, someone edited it in Studio: it is left
    alone and reported as drift, unless --force.
  - Scripts whose files were deleted are removed from Studio the same way, and
    only if Studio still holds exactly what was pushed.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

SCRIPT_CLASSES = {"Script", "LocalScript", "ModuleScript"}


def fnv(text: str) -> int:
    """FNV-1a over UTF-8 bytes, 32-bit. Must match fnv() in the Luau payload."""
    h = 2166136261
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 403 + ((h << 24) & 0xFFFFFFFF)) % 4294967296
    return h


def sourcemap(project: Path) -> dict:
    cfg = project / "default.project.json"
    if not cfg.is_file():
        raise SystemExit(f"no default.project.json in {project}")
    out = subprocess.run(["rojo", "sourcemap", str(cfg)], cwd=project, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit("rojo sourcemap failed:\n" + out.stderr)
    return json.loads(out.stdout)


def run_context(file: str) -> str | None:
    name = file.rsplit("/", 1)[-1]
    if ".server." in name:
        return "Server"
    if ".client." in name:
        return "Client"
    return None


def walk(node: dict, chain: list[tuple[str, str]], out: list[dict]) -> None:
    """Collect every script node with its chain of (name, className) from the service down."""
    for child in node.get("children", []):
        link = chain + [(child["name"], child["className"])]
        files = [f for f in child.get("filePaths", []) if f.endswith((".luau", ".lua"))]
        if child["className"] in SCRIPT_CLASSES and files:
            out.append({"chain": link, "file": files[0], "key": "/".join(n for n, _ in link)})
        walk(child, link, out)


def long_string(text: str) -> str:
    level = 0
    while f"]{'=' * level}]" in text:
        level += 1
    eq = "=" * level
    # A leading newline right after the opening bracket is dropped by Luau, so add one.
    return f"[{eq}[\n{text}]{eq}]"


PRELUDE = r"""
local HttpService = game:GetService("HttpService")
local FORCE = __FORCE__
local report = { written = {}, created = {}, removed = {}, drift = {}, errors = {} }

local function fnv(s: string): number
	local h = 2166136261
	for i = 1, #s do
		h = bit32.bxor(h, string.byte(s, i))
		h = (h * 403 + bit32.lshift(h, 24)) % 4294967296
	end
	return h
end

local function find(chain: { { string } }): Instance?
	local ok, current = pcall(game.GetService, game, chain[1][1])
	if not ok then
		return nil
	end
	for i = 2, #chain do
		current = current:FindFirstChild(chain[i][1])
		if not current then
			return nil
		end
	end
	return current
end

local function ensure(chain: { { string } }): Instance
	local current: Instance = game:GetService(chain[1][1])
	for i = 2, #chain do
		local name, class = chain[i][1], chain[i][2]
		local child = current:FindFirstChild(name)
		if child and child.ClassName ~= class then
			-- class changed (for example a folder became an init script): swap it, keep children
			local replacement = Instance.new(class)
			replacement.Name = name
			for _, grandchild in child:GetChildren() do
				grandchild.Parent = replacement
			end
			child:Destroy()
			replacement.Parent = current
			child = replacement
			table.insert(report.created, replacement:GetFullName() .. " (replaced " .. class .. ")")
		elseif not child then
			child = Instance.new(class)
			child.Name = name
			child.Parent = current
			table.insert(report.created, child:GetFullName())
		end
		current = child :: Instance
	end
	return current
end

local function put(key: string, chain: { { string } }, expected: number?, context: string?, source: string)
	local ok, err = pcall(function()
		local existing = find(chain)
		if existing and expected and not FORCE then
			local current = fnv((existing :: any).Source)
			if current ~= expected and current ~= fnv(source) then
				table.insert(report.drift, key)
				return
			end
		end
		local script = ensure(chain) :: any
		if context then
			script.RunContext = (Enum.RunContext :: any)[context]
		end
		script.Source = source
		table.insert(report.written, key)
	end)
	if not ok then
		table.insert(report.errors, key .. ": " .. tostring(err))
	end
end

local function drop(key: string, chain: { { string } }, expected: number)
	local existing = find(chain)
	if not existing then
		table.insert(report.removed, key)
		return
	end
	if not FORCE and fnv((existing :: any).Source) ~= expected then
		table.insert(report.drift, key)
		return
	end
	existing:Destroy()
	table.insert(report.removed, key)
end
"""


def luau_chain(chain: list[tuple[str, str]]) -> str:
    return "{ " + ", ".join(f"{{ {json.dumps(n)}, {json.dumps(c)} }}" for n, c in chain) + " }"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--all", action="store_true", help="push every script, not only changed ones")
    ap.add_argument("--force", action="store_true", help="overwrite Studio-side edits")
    ap.add_argument("--confirm", action="store_true", help="record the payload result read from stdin")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()

    project = Path(a.project).expanduser().resolve()
    meta = project / ".roblox"
    meta.mkdir(exist_ok=True)
    state_file, pending_file = meta / "push-state.json", meta / "push-pending.json"
    state: dict = json.loads(state_file.read_text()) if state_file.exists() else {}

    if a.confirm:
        if not pending_file.exists():
            raise SystemExit("nothing pending: run push.py first")
        pending = json.loads(pending_file.read_text())
        result = json.loads(sys.stdin.read())
        for key in result.get("written", []):
            if key in pending["push"]:
                state[key] = pending["push"][key]
        for key in result.get("removed", []):
            state.pop(key, None)
        state_file.write_text(json.dumps(state, indent=1, sort_keys=True))
        pending_file.unlink()
        problems = {k: result.get(k) for k in ("drift", "errors") if result.get(k)}
        print(json.dumps({"ok": not problems, "recorded": len(result.get("written", [])),
                          "removed": len(result.get("removed", [])), **problems,
                          **({"hint": "drift means the script was edited in Studio; pull that change into the file or rerun with --force"} if problems.get("drift") else {})}))
        return 0 if not problems else 1

    scripts: list[dict] = []
    walk(sourcemap(project), [], scripts)
    by_key = {s["key"]: s for s in scripts}
    for s in scripts:
        s["source"] = (project / s["file"]).read_text(encoding="utf-8")
        s["hash"] = fnv(s["source"])

    changed = {s["key"] for s in scripts if a.all or state.get(s["key"]) != s["hash"]}
    for key in list(changed):  # ancestors that are scripts go along, so parents are never empty
        parts = key.split("/")
        for i in range(2, len(parts)):
            parent = "/".join(parts[:i])
            if parent in by_key:
                changed.add(parent)
    gone = [k for k in state if k not in by_key]

    if a.status:
        print(json.dumps({"push": sorted(changed), "remove": gone, "unchanged": len(scripts) - len(changed)}, indent=1))
        return 0
    if not changed and not gone:
        print(json.dumps({"ok": True, "note": "Studio is up to date with the files (as of the last confirmed push)"}))
        return 0

    lines = [PRELUDE.replace("__FORCE__", "true" if a.force else "false")]
    # parents first, so ensure() builds containers in a stable order
    for key in sorted(changed, key=lambda k: (k.count("/"), k)):
        s = by_key[key]
        expected = state.get(key)
        ctx = run_context(s["file"])
        lines.append(
            f"put({json.dumps(key)}, {luau_chain(s['chain'])}, {expected if expected is not None else 'nil'}, "
            f"{json.dumps(ctx) if ctx else 'nil'}, {long_string(s['source'])})"
        )
    for key in gone:
        chain = [(n, "Folder") for n in key.split("/")]
        lines.append(f"drop({json.dumps(key)}, {luau_chain(chain)}, {state[key]})")
    lines.append("return HttpService:JSONEncode(report)")
    payload = "\n".join(lines) + "\n"
    (meta / "push.luau").write_text(payload)
    pending_file.write_text(json.dumps({"push": {k: by_key[k]["hash"] for k in changed}, "remove": gone}))
    print(json.dumps({
        "ok": True,
        "payload": str(meta / "push.luau"),
        "bytes": len(payload.encode()),
        "push": sorted(changed),
        "remove": gone,
        "next": "run the payload with execute_luau (Edit), then pipe its JSON result into: push.py <project> --confirm",
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
