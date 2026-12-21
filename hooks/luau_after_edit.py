#!/usr/bin/env python3
"""PostToolUse hook: after Claude edits a .luau file (or a .lua file inside a Rojo
project), format it with StyLua, then lint it with selene and type-check it with
luau-lsp. Problems go back to Claude on stderr with exit code 2; clean edits are
silent. Missing tools are skipped. Standard library only."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
os.environ["PATH"] = os.pathsep.join(
    [str(HOME / ".local/bin"), "/opt/homebrew/bin", "/usr/local/bin", os.environ.get("PATH", "")]
)
DEFS = Path(os.environ.get("LUAU_DEFS", HOME / ".cache/luau-lsp/globalTypes.None.d.luau"))
MARKERS = ("default.project.json", ".luaurc", "selene.toml", "stylua.toml", "wally.toml")
MAX_LINES = 30


def project_root(path: Path) -> Path | None:
    for parent in [path.parent, *path.parents]:
        if any((parent / m).exists() for m in MARKERS):
            return parent
        if parent == HOME or parent.parent == parent:
            break
    return None


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=45)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 0, f"(skipped {cmd[0]}: {e})"
    return p.returncode, (p.stdout + p.stderr).strip()


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    tool_input = event.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("path")
    if not raw:
        return 0
    path = Path(raw)
    if path.suffix not in (".luau", ".lua") or not path.is_file():
        return 0
    root = project_root(path)
    if path.suffix == ".lua" and not (root and (root / "default.project.json").exists()):
        return 0  # plain Lua outside a Roblox project: not ours
    cwd = root or path.parent
    problems: list[str] = []
    parsed = True

    if shutil.which("stylua"):
        code, out = run(["stylua", str(path)], cwd)
        if code != 0:
            problems.append("== stylua could not parse the file (syntax error?)\n" + out)
            parsed = False

    if shutil.which("selene") and parsed:
        if root and not (root / "selene.toml").exists():
            (root / "selene.toml").write_text('std = "roblox"\n')
        code, out = run(["selene", "--display-style", "quiet", str(path)], cwd)
        lines = [l for l in out.splitlines() if l and "Results:" not in l and not l.endswith(" errors") and not l.endswith(" warnings")]
        lines = [l for l in lines if not l.strip().startswith(("0 errors", "0 warnings", "0 parse errors"))]
        if code != 0 and lines:
            problems.append("== selene\n" + "\n".join(lines[:MAX_LINES]))

    if shutil.which("luau-lsp") and DEFS.exists() and parsed:
        args = ["luau-lsp", "analyze", "--platform", "roblox", "--definitions", f"@roblox={DEFS}"]
        if root and (root / "default.project.json").exists() and shutil.which("rojo"):
            code, _ = run(["rojo", "sourcemap", "default.project.json", "-o", "sourcemap.json"], root)
            if code == 0:
                args += ["--sourcemap", "sourcemap.json"]
        code, out = run(args + [str(path)], cwd)
        lines = [l.replace(str(cwd) + "/", "") for l in out.splitlines() if l and not l.startswith(("[INFO]", "[WARN]"))]
        if lines:
            problems.append("== luau-lsp (strict types)\n" + "\n".join(lines[:MAX_LINES]))

    if problems:
        print(f"Checks failed for {path.name} (it was auto-formatted; read it again before editing). Fix these before moving on:\n" + "\n".join(problems), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
