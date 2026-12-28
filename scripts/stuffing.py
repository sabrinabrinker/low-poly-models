"""Stuffing Central's stall alone: draw it, or export it without the rest of the market.

    scripts/blender_queue.sh --python scripts/stuffing.py -- --out PREFIX [everything scripts/market.py takes]
    scripts/blender_queue.sh --python scripts/stuffing.py -- --export

--export writes exports/glb/cozy_bakery/StuffingCentral.glb and .json and puts the stall's new
sizes into MarketGarden.json. scripts/market.py does the work.
"""
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "architecture"), ROOT, os.path.join(ROOT, "scripts")]  # both folders have a market.py
with open(os.path.join(ROOT, "scripts", "market.py"), encoding="utf-8") as f:
    code = compile(f.read(), os.path.join(ROOT, "scripts", "market.py"), "exec")
alone = "--export" in sys.argv
space = {"__name__": "market_script" if alone else "__main__", "__file__": os.path.join(ROOT, "scripts", "market.py")}


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


exec(code, space)  # draws in its own main()
if alone:
    real = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
    with tempfile.TemporaryDirectory() as box:
        os.makedirs(os.path.join(box, "exports", "glb", "cozy_bakery"))
        space["ROOT"], space["GROUPS"] = box, {"Cotton": space["GROUPS"]["Cotton"]}
        wrong = space["export"]()
        out = os.path.join(box, "exports", "glb", "cozy_bakery", "MarketGarden")
        side = read(out + ".json")
        shutil.copyfile(out + ".glb", os.path.join(real, "StuffingCentral.glb"))
    write(os.path.join(real, "StuffingCentral.json"), {"name": "StuffingCentral", "game": "cozy_bakery", "sheet": "furniture", "groups": side["groups"], "meshes": side["meshes"]})
    whole = read(os.path.join(real, "MarketGarden.json"))
    whole["meshes"] = {n: m for n, m in whole["meshes"].items() if not n.startswith("Cotton_")} | side["meshes"]
    whole["groups"].update(side["groups"])
    write(os.path.join(real, "MarketGarden.json"), whole)
    print("PART", {n: (m["tris"], m["size"]) for n, m in side["meshes"].items()})
    sys.exit(1 if wrong else 0)
