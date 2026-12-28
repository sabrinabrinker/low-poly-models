"""Draw, check and export the checkout and the starter shelf of architecture/retail.py.

    scripts/blender_queue.sh --python scripts/retail.py -- --out PREFIX --what checkout,shelf,pair,money [--state empty|sale|full|huge] [--grey] [--view front,back,...] [--colors]
    ... --check      floating pieces, budgets, footprints, room for the biggest plushies, clear way for moving parts
    ... --export     exports/static/cozy_bakery/Retail.glb and its sidecar (no upload)
"""
import argparse
import importlib.util
import itertools
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bpy  # noqa: E402
import retail as R  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

spec = importlib.util.spec_from_file_location("machines_tool", os.path.join(ROOT, "scripts", "machinery.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)

HUGE = 1.5
STILL = ("narwhal", "penguin", "cat", "axolotl", "frog", "seal", "duck", "piglet", "hedgehog", "sheep")
TOY = {"narwhal": 0.85, "bear": 0.5, "rabbit": 0.5, "fox": 0.5}  # as in the game's Config/Plushies
VIEWS = {**T.VIEWS, "backthree": (-0.55, 1, 0.42), "low": (0.35, -1, 0.05), "keys": (0.25, 1, 0.75)}
PALETTES = [  # wood, accent
    ("#D9A76C", "#91BC9B"), ("#F6ECDA", "#E3A2A9"), ("#6E4631", "#F0CF7E"), ("#F0D6AA", "#B9A3D6"),
    ("#A9623F", "#FFF1D8"), ("#C08A54", "#9CC7E3"), ("#B8A892", "#CC7A58"), ("#8E5B3A", "#B5DEC6"),
]


def make(name, M0=Matrix.Identity(4), tints=None):
    keep = dict(R.TINT)
    R.TINT.update(tints or {})
    obj, rep = R.build(name, (tints or {}).get("Accent"))
    R.TINT.clear()
    R.TINT.update(keep)
    obj.matrix_world = M0
    if rep["problems"]:
        print("PROBLEM", name, rep["problems"])
    return obj, rep


def toy(shape, M0, scale=1.0):
    if shape in ("bear", "rabbit", "fox"):
        rep = T.lp.recipe("plush_walk_" + shape, seed=1, game="cozy_bakery")
        o = bpy.data.objects[rep["name"]]
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.parent = None
        k = 0.5 * scale
        low = min(v.co.z for v in o.data.vertices)
        o.matrix_world = M0 @ Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -low))
        o.name = f"Plush_{len(bpy.data.objects)}"
        return o
    return T.plush(shape, M0 @ Matrix.Scale(TOY.get(shape, 0.9) * scale, 4))


def till(M0, amount):
    """The money as Rules/Till lays it, seen from the cashier (that is why it is turned)."""
    s = R.STACK, R.NOTE, (2 * R.COIN[0], R.COIN[1])
    turn = Matrix.Rotation(math.pi, 4, "Z")
    put = lambda n, x, y, z, a: make(n, M0 @ turn @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z"))
    for n in range(1, min(6, amount // 100) + 1):
        q, l = (n - 1) % 2, (n - 1) // 2
        put("CashStack", -0.40 + 0.80 * q, 0.36, s[0][1] * (l + 0.5), 0.05 * (l % 2))
    for n in range(1, amount % 100 // 10 + 1):
        put("CashNote", -0.38 + 0.03 * math.sin(n * 2.4), -0.18 + 0.02 * math.cos(n * 1.7), s[1][1] * (n - 0.5), 0.16 * math.sin(n * 1.9))
    for n in range(1, amount % 10 + 1):
        q, l = (n - 1) % 3, (n - 1) // 3
        put("CashCoin", 0.24 + 0.34 * (q % 2), 0.02 if q == 2 else -0.30 + 0.06 * q, s[2][1] * (l + 0.5), 0)


def checkout(state, M0, tints=None):
    make("Checkout", M0, tints)
    S = R.SPOT["Checkout"]
    out = R.OUT if state == "sale" else 0
    x, y, z = S["Drawer"]
    make("Drawer", M0 @ T.at((x, y + out, z)), tints)
    make("Key", M0 @ T.at(S["Key"]), tints)
    if state != "empty":
        till(M0 @ T.at(S["Money"]), {"sale": 256, "full": 699, "huge": 699}[state])
        toy("cat" if state != "huge" else "narwhal", M0 @ T.at(S["HandOver"]), HUGE if state == "huge" else 1)


def shelf(state, M0, tints=None):
    make("Shelf", M0, tints)
    if state == "empty":
        return
    shapes = {"sale": ("bear", "cat", "penguin", None), "full": ("bear", "duck", "narwhal", "cat"), "huge": ("rabbit", "seal", "narwhal", "piglet")}[state]
    for i, shape in enumerate(shapes):
        if shape:
            toy(shape, M0 @ T.at(R.SPOT["Shelf"][f"Slot{i + 1}"]), HUGE if state == "huge" else 1)


def check():
    bad, objs = [], {}
    for name in R.PIECES:
        obj, rep = make(name)
        objs[name] = obj
        air = T.floating(obj) if name in ("Checkout", "Shelf", "Drawer") else []
        print("PIECE", name, rep["tris"], "of", R.BUDGET[name], rep["channels"], rep["lo"], rep["hi"], "in the air:", air or "nothing")
        bad += [f"{name}: {q}" for q in rep["problems"]] + [f"{name}: floating {q}" for q in air]
        if name in R.FOOTPRINT:
            w, d = R.FOOTPRINT[name]
            if rep["lo"][0] < -w / 2 - 0.01 or rep["hi"][0] > w / 2 + 0.01 or rep["lo"][1] < -d / 2 - 0.01 or rep["hi"][1] > d / 2 + 0.01:
                bad.append(f"{name} is wider than its footprint: {rep['lo']} {rep['hi']}")
    shelf_tree = T.tree(objs["Shelf"])
    up = Matrix.Translation((0, 0, 0.03))
    for shape in STILL + ("bear", "rabbit", "fox"):  # four Huge ones of every design we have
        batch = [toy(shape, up @ T.at(R.SPOT["Shelf"][f"Slot{n + 1}"]), HUGE) for n in range(4)]
        bpy.context.view_layer.update()
        size = T.size_of(batch[0])
        print("HUGE", shape, [round(q, 2) for q in size], "room", R.SIZE["Shelf"])
        if any(q > r + 0.001 for q, r in zip(size, R.SIZE["Shelf"])):
            bad.append(f"huge {shape} is larger than a place")
        trees = [T.tree(o) for o in batch]
        for n, t in enumerate(trees):
            if t.overlap(shelf_tree):
                bad.append(f"huge {shape} cuts into the shelf at Slot{n + 1}")
        bad += [f"huge {shape}s {i + 1} and {j + 1} touch" for (i, p), (j, q) in itertools.combinations(enumerate(trees), 2) if p.overlap(q)]
        for o in batch:
            bpy.data.objects.remove(o, do_unlink=True)
    body = T.tree(objs["Checkout"])
    for k in range(5):  # the drawer all the way out, the key all the way in
        x, y, z = R.SPOT["Checkout"]["Drawer"]
        objs["Drawer"].matrix_world = T.at((x, y + R.OUT * k / 4, z))
        bpy.context.view_layer.update()
        hit = T.tree(objs["Drawer"]).overlap(body)
        if hit:
            f = objs["Checkout"].data.polygons
            bad.append(f"the drawer touches the register at {k}/4: {[tuple(round(c, 2) for c in f[q].center) for _, q in hit[:3]]}")
    print("CHECK", bad or "no problems")
    return bad


def export():
    path = os.path.join(ROOT, "exports", "static", "cozy_bakery", "Retail.glb")
    info, groups = T.write_glb(path, R.PIECES, make)
    rb = T.rb
    side = {"name": "Retail", "game": "cozy_bakery", "kind": "machinery", "sheet": "furniture", "glb": os.path.relpath(path, ROOT), "tints": R.TINT, "accents": R.ACCENT, "groups": groups, "meshes": info,
            "footprint": {n: list(q) for n, q in R.FOOTPRINT.items()}, "spots": {n: {k: rb(v) for k, v in q.items()} for n, q in R.SPOT.items()},
            "room": {k: [v[0], v[2], v[1]] for k, v in R.SIZE.items()}, "screen": list(R.SCREEN), "drawer": R.OUT,
            "money": {"Stack": [R.STACK[0], R.STACK[1], R.STACK[2]], "Note": [R.NOTE[0], R.NOTE[1], R.NOTE[2]], "Coin": [2 * R.COIN[0], R.COIN[1], 2 * R.COIN[0]]},
            "solid": {n: [[*rb(c), s[0], s[2], s[1]] for c, s in q] for n, q in R.SOLID.items()}}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("EXPORT " + json.dumps({"kb": os.path.getsize(path) // 1024, "meshes": len(info), "tris": {g: q["tris"] for g, q in groups.items()}}))


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def draw(a, shot, state, tints=None, tag=""):
    clear()
    scene = bpy.context.scene
    T.light(scene, 2.3, 0.82)
    bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    bpy.context.object.data.materials.append(T.flat("Floor", (0.62, 0.42, 0.24)))
    if shot == "checkout":
        checkout(state, Matrix.Identity(4), tints)
    elif shot == "shelf":
        shelf(state, Matrix.Identity(4), tints)
    elif shot == "money":
        till(Matrix.Identity(4), 386)
    else:
        checkout(state, Matrix.Translation((-4.0, 0, 0)), tints)
        shelf(state, Matrix.Translation((4.0, 0, 0)), tints)
    for o in scene.objects:
        if o.type == "MESH":
            for m in o.data.materials:
                if m:
                    m.use_backface_culling = True
    scene.view_layers[0].material_override = T.flat("Grey", (0.42, 0.42, 0.43)) if a.grey else None
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 36
    middle = {"checkout": (0, 0, 2.3), "shelf": (0, 0, 2.7), "pair": (0, 0, 2.6), "money": (0, 0, 0.2)}[shot]
    wide = {"checkout": 7.6, "shelf": 7.4, "pair": 15.0, "money": 2.6}[shot]
    for v in a.view.split(","):
        ratio = 1.45 if shot != "pair" else 1.9
        to = Vector(middle)
        if v == "register":
            to, gap, d = Vector((R.REG[0], R.REG[1], R.TOP + 0.95)), 4.6, Vector((0.55, 1, 0.55)).normalized()
        elif v == "registerfront":
            to, gap, d = Vector((R.REG[0], R.REG[1], R.TOP + 0.95)), 4.6, Vector((0.55, -1, 0.35)).normalized()
        elif v == "tray":
            to, gap, d = Vector((R.TRAY[0], R.TRAY[1], R.TOP)), 4.0, Vector((0.15, 1, 0.9)).normalized()
        else:
            d, gap = Vector(VIEWS[v]).normalized(), wide * 1.12
        cam.location = to + d * gap
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / ratio)
        scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
        scene.render.filepath = os.path.abspath(f"{a.out}-{shot}-{state}{tag}{'-grey' if a.grey else ''}-{v}.jpg")
        bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--colors", action="store_true", help="the same pieces in eight pairs of colours")
    ap.add_argument("--out", default="retail")
    ap.add_argument("--what", default="checkout")
    ap.add_argument("--state", default="empty")
    ap.add_argument("--view", default="three")
    ap.add_argument("--px", type=int, default=1000)
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if a.check or a.export:
        clear()
        bad = check() if a.check else []
        if a.export:
            clear()
            export()
        sys.exit(1 if bad else 0)
    for shot in a.what.split(","):
        for state in a.state.split(","):
            if a.colors:
                for i, (wood, accent) in enumerate(PALETTES):
                    draw(a, shot, state, {"Timber": wood, "Accent": accent}, f"-c{i + 1}")
            else:
                draw(a, shot, state)


if __name__ == "__main__":
    main()
