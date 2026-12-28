"""Build worker outfits on the unchanged walker, draw one contact sheet, check, export.

    scripts/blender_queue.sh --python scripts/outfits.py -- PicnicApron StrawberryBeret --sheet group1 --export
        --quick       coarse net and a 512 picture
        --sheet name  references/outfits/<name>.jpg: front, three-quarter, side, back, Wave, arm over the keys
        --close name  the same folder: front, back, Wave and the keys, large (--at 0.45 --high 0.7)
        --check       cloth against skin in Walk, Wave and at the keys
        --export      exports/glb/cozy_bakery/<model>_Rabbit.glb and .json
Recipes: recipes/outfit_<name in lower case>.py, build(O, V) returns a built Outfit.
"""

import argparse
import importlib.util
import json
import math
import os
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

from lowpoly import outfit as O  # noqa: E402
from lowpoly import rig  # noqa: E402
from lowpoly import villager as V  # noqa: E402


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def still(obj, x, yaw, z):
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    o = bpy.data.objects.new("still", bpy.data.meshes.new_from_object(ev))
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    return o


def crop(objs, lo, hi):
    """Only what lies between two heights of the toy, so that rows don't cover each other."""
    import bmesh

    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for z, up in ((lo, -1), (hi, 1)):
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0, 0, z), plane_no=(0, 0, up), clear_outer=True)
        bm.to_mesh(o.data)
        bm.free()
    return objs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="+")
    for f in ("quick", "check", "export"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--sheet")
    ap.add_argument("--close")
    ap.add_argument("--at", type=float, default=0.36)
    ap.add_argument("--high", type=float, default=0.72)
    ap.add_argument("--px", type=int, default=330)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = rig.FPS
    load(os.path.join(ROOT, "scripts", "contact_sheet.py"), "sheet").light(sc)
    shoot = load_shoot()
    sc.eevee.taa_render_samples = 12 if a.quick else 32
    V.QUICK = a.quick
    out = os.path.join(ROOT, "references", "outfits")
    os.makedirs(out, exist_ok=True)
    body, stills, near, failed = O.wearer(), [], [], []
    wide, tall = 2.5, 3.75
    for r, name in enumerate(a.models):
        t = time.time()
        try:
            o = load(os.path.join(ROOT, "recipes", f"outfit_{name.lower()}.py"), f"outfit_{name}").build(O, V)
        except Exception:
            traceback.print_exc()
            failed.append(name)
            continue
        o.obj.hide_render = o.arm.hide_render = True
        for m in [m for m in body.modifiers if m.type == "ARMATURE"]:
            body.modifiers.remove(m)
        body.modifiers.new("Skin", "ARMATURE").object = o.arm
        bpy.context.view_layer.update()
        print("OUTFIT", json.dumps({"id": o.model, **o.note, "seconds": round(time.time() - t, 1)}), flush=True)

        def both(x, yaw, z):
            return [still(body, x, yaw, z), still(o.obj, x, yaw, z)]
        z = -r * tall
        for i, yaw in enumerate((0, -38, -90, 180)):
            stills += both(i * wide, yaw, z) if a.sheet else []
        low = -(len(near) // 12) * a.high * O.STUDS * 1.03
        cut = ((a.at - a.high / 2) * O.STUDS, (a.at + a.high / 2) * O.STUDS)
        if a.close:
            for i, yaw in enumerate((0, 145, 180)):
                near += crop(both(i * 2.1, yaw, low), *cut)
        wave = next(c for c in o.clips if c["name"] == "Wave")
        o.arm.animation_data.action = bpy.data.actions[wave["action"]]
        sc.frame_set(1 + round(0.42 * wave["frames"]))
        bpy.context.view_layer.update()
        if a.sheet:
            stills += both(4 * wide, 0, z)
        if a.close:
            near += crop(both(3 * 2.1, 10, low) + both(4 * 2.1, 165, low), *cut)
        o.arm.animation_data.action = None
        O.keys_pose(o.arm)
        if a.sheet:
            stills += both(5 * wide, 25, z)
        if a.close:
            near += crop(both(5 * 2.1, 60, low), *cut)
        rig.pose(o.arm, {})
        if a.check:
            print("CHECK", json.dumps({"id": o.model, **O.check(o, body)}), flush=True)
        if a.export:
            print("EXPORT", O.export(o), flush=True)
    n = len(a.models)
    for q in near:
        q.hide_render = bool(a.sheet)
    if a.sheet:
        shoot(os.path.join(out, f"{a.sheet}.jpg"), stills, (2.5 * wide, 0, 1.66 - (n - 1) / 2 * tall), 6 * wide, n * tall, 6 * a.px)
    for q in near:
        q.hide_render = False
    if a.close:
        h = a.high * O.STUDS * 1.03
        shoot(os.path.join(out, f"{a.close}.jpg"), near, (5.25, 0, a.at * O.STUDS - (n - 1) / 2 * h), 12.6, n * h, 2000)
    if failed:
        print("FAILED", failed)
        sys.exit(1)


def load_shoot():
    """villager.py's camera without running its main()."""
    import ast

    src = open(os.path.join(ROOT, "scripts", "villager.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "shoot")
    from mathutils import Vector

    space = {"bpy": bpy, "math": math, "Vector": Vector}
    exec(compile(ast.Module([fn], []), "shoot", "exec"), space)
    return space["shoot"]


try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(1)
