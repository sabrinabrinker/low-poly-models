"""lowpoly: build palette-colored low-poly props in Blender for Roblox.

Load it inside Blender (through the Blender MCP's execute_blender_code):

    import sys; sys.path.insert(0, "<repo root>")
    import lowpoly as lp; lp = lp.reload()

Then build from a recipe or from building blocks:

    lp.recipe("pine_tree", seed=3, height=14)     # -> check report
    p = lp.Prop("Mailbox"); p.box(...); p.finish()   # sheet="plush" picks a game's second palette
    lp.export("PineTree_3")                         # -> GLB + sidecar
"""

import importlib
import importlib.util
import os
import sys

from . import checks, config, exporter, food, palette, plush, pod, prop, rig, velvet

Prop = prop.Prop
Palette = palette.Palette
new_game = config.new_game
check = checks.check
export = exporter.export


def reload():
    """Reload every lowpoly module (after editing the library) and return the package."""
    for mod in [m for m in sys.modules if m == __name__ or m.startswith(__name__ + ".")]:
        del sys.modules[mod]
    return importlib.import_module(__name__)


def recipes():
    """Names of saved recipes."""
    return sorted(f[:-3] for f in os.listdir(config.RECIPES_DIR) if f.endswith(".py") and not f.startswith("_"))


def recipe(name, seed=0, game="default", obj_name=None, **params):
    """Build a saved recipe. Returns its check report.

    Each recipes/<name>.py defines build(lp, prop, seed, **params) that adds
    pieces to `prop`; this function creates the Prop and finishes it."""
    path = os.path.join(config.RECIPES_DIR, f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"lowpoly_recipe_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    default_name = "".join(w.capitalize() for w in name.split("_")) + f"_{seed}"
    p = Prop(obj_name or default_name, game=game, sheet=getattr(mod, "SHEET", None))
    mod.build(sys.modules[__name__], p, seed, **params)
    return p.finish(recipe=name, seed=seed, params=params)


def palette_colors(game="default"):
    return Palette(game).names
