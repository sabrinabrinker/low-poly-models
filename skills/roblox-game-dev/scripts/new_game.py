#!/usr/bin/env python3
"""Scaffold a Roblox game project from this skill's template.

    new_game.py <folder> --name "My Game" [--git]

Creates the folder with:
  default.project.json  Rojo project (also used for type-check sourcemaps)
  src/shared            ReplicatedStorage.Shared: Loader, Tags, Cleanup, PlayerScope, Remotes, RateLimit
  src/server            ServerScriptService.Server: entry script + Systems/
  src/client            ReplicatedStorage.Client: client entry script + Systems/
  tests/                Lune tests for pure modules (lune run tests/run.luau)
  GAME.md               the game brief to fill in
  selene.toml, stylua.toml, .luaurc, .gitignore

Refuses to write into a folder that already has files. Prints JSON.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
TEMPLATE = SKILL / "template"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--name", required=True)
    ap.add_argument("--git", action="store_true", help="run git init")
    a = ap.parse_args()

    dest = Path(a.folder).expanduser().resolve()
    if dest.exists() and any(dest.iterdir()):
        print(json.dumps({"ok": False, "error": f"{dest} is not empty"}))
        return 1
    if not re.fullmatch(r"[\w .'\-]{1,50}", a.name):
        print(json.dumps({"ok": False, "error": "name: use letters, digits, spaces, . ' - (max 50)"}))
        return 1

    shutil.copytree(TEMPLATE, dest, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("sourcemap.json", "*.rbxl", ".DS_Store"))
    (dest / "gitignore.txt").rename(dest / ".gitignore")
    proj = dest / "default.project.json"
    proj.write_text(proj.read_text().replace("{{NAME}}", a.name.replace('"', "")))
    brief = (SKILL / "brief-template.md").read_text()
    brief = brief.replace("# <Game name>", f"# {a.name}", 1)
    brief = re.sub(r"\nCopy this file .*?\n", "\n", brief, count=1)
    (dest / "GAME.md").write_text(brief)

    result = {"ok": True, "folder": str(dest), "files": sorted(
        str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file())}
    if a.git:
        r = subprocess.run(["git", "init", "-q"], cwd=dest)
        result["git"] = r.returncode == 0
    result["next"] = [
        "Fill in GAME.md with the user",
        "Sync: Script Sync (map src/shared, src/client, src/server to the services above) or `rojo serve`",
        f"Check: bash {HERE / 'check.sh'} {dest}",
        f"Tests: (cd {dest} && lune run tests/run.luau)",
    ]
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
