"""Build (and optionally export) a recipe without opening Blender's window.

    blender -b --python scripts/build_prop.py -- pine_tree --seed 3 --param height=12 --export
    blender -b --python scripts/build_prop.py -- --all --export     # every recipe, seed 0

Prints one JSON report per prop. Exits 1 if any prop fails its checks.
"""

import argparse
import ast
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lowpoly as lp  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--game", default="default")
    ap.add_argument("--param", action="append", default=[], help="key=value, value parsed as Python literal")
    ap.add_argument("--export", action="store_true")
    a = ap.parse_args(argv)

    params = {}
    for kv in a.param:
        k, v = kv.split("=", 1)
        try:
            params[k] = ast.literal_eval(v)
        except (ValueError, SyntaxError):
            params[k] = v

    names = lp.recipes() if a.all else [a.recipe]
    failed = False
    for name in names:
        try:
            report = lp.recipe(name, seed=a.seed, game=a.game, **params)
        except KeyError as e:  # a recipe painted with another game's palette
            if not a.all or "palette" not in str(e):
                raise
            print("LOWPOLY " + json.dumps({"name": name, "skipped": f"needs colours the {a.game} palette lacks"}))
            continue
        if a.export:
            report = lp.export(report["name"])
        failed |= not report["ok"]
        print("LOWPOLY " + json.dumps(report))
    sys.exit(1 if failed else 0)


main()
