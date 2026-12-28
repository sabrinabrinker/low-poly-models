"""Draw, check and export the plants and grounds of lowpoly/nature.py and lowpoly/ground.py.

    scripts/blender_queue.sh --python scripts/nature.py -- --out PREFIX --show tree,bush,flowers,flowers2 [--px 1000] [--grey]
    scripts/blender_queue.sh --python scripts/nature.py -- --out PREFIX --scene near,game,... [--low]
    scripts/blender_queue.sh --python scripts/nature.py -- --export
"""
import argparse
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bpy  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from lowpoly import nature  # noqa: E402

SHOW = {  # pieces with place, camera, target, lens
    "tree": ([("TreeTrunk", 0, 0), ("TreeCrown", 0, 0)], (9, -27, 9), (0, 0, 6.6), 42),
    "under": ([("TreeTrunk", 0, 0), ("TreeCrown", 0, 0)], (5, -11, 3.5), (0, 0, 7.4), 32),
    "crown": ([("TreeTrunk", 0, 0), ("TreeCrown", 0, 0)], (6, -13, 11), (0.6, -1, 8.8), 50),
    "bush": ([("Bush", -2.6, 0), ("Hedge", 1.6, 0), ("Hedge", 4.9, 0.05)], (1, -13, 6.5), (1.1, 0, 1.2), 42),
    "flowers": ([("Daisy", -2.3, 0), ("Tulip", 0, 0), ("Pansy", 2.3, 0)], (0, -7.0, 3.8), (0, 0, 0.72), 44),
    "flowers2": ([("Rose", -2.3, 0), ("Hyacinth", 0, 0), ("Lavender", 2.3, 0)], (0, -7.0, 3.8), (0, 0, 0.78), 44),
    "small": ([("Tuft", -0.8, 0), ("Pebbles", 0.6, 0)], (0, -3.4, 1.9), (0, 0, 0.2), 44),
}


def flat(name, c):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Specular IOR Level"].default_value = (*c, 1), 1, 0
    return m


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def daylight(scene):
    light(scene, 2.5, 0.80)
    bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.93, 0.96, 1.0, 1)


def shoot(scene, src, to, lens, path, px, ratio):
    cam = scene.camera
    if cam is None:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
    cam.data.clip_end, cam.data.lens, cam.location = 500, lens, src
    cam.rotation_euler = (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = px, int(px / ratio)
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "PNG" if path.endswith(".png") else "JPEG", 93
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def put(obj, x, y, yaw=0.0, k=1.0, tint=None, z=0.0):
    o = obj.copy()
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(k, 4)
    o.hide_render = False
    if tint:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = nature.material(tint)
    return o


def pieces(names):
    made = {}
    for n in names:
        made[n] = nature.build(n)
        made[n].hide_render = True
        print("PIECE", n, made[n]["tris"], "triangles", [round(q, 2) for q in made[n].dimensions])
    return made


# ---- the sample scene (Blender x, y): a bend of the market's path, a tree, a hedge, beds

LINE = [(-6, -26), (-3.2, -15), (1.2, -5), (1.0, 5), (6, 15), (15, 25)]
SPOTS = [  # plant, x, y, turn, scale
    ("Hedge", 9.0, 9.0, 8, 1.0), ("Hedge", 12.2, 9.3, 184, 1.03), ("Hedge", 15.4, 9.2, -4, 0.98), ("Hedge", 18.5, 8.6, 168, 1.02),
    ("Bush", -4.6, 7.2, 20, 1.05), ("Bush", -15.8, 1.6, 200, 1.2), ("Bush", 20.4, 5.6, 80, 1.0), ("Bush", -13.2, 13.5, 110, 1.15), ("Bush", 6.0, -13.6, 300, 0.85),
    ("Rose", 8.0, 6.5, 0, 1.15), ("Rose", 10.1, 7.2, 140, 1.0), ("Lavender", 12.3, 7.1, 0, 1.15), ("Lavender", 13.6, 6.2, 90, 1.3), ("Lavender", 15.2, 7.0, 200, 1.1), ("Lavender", 16.6, 6.3, 30, 1.0),
    ("Tulip", 6.6, 4.3, 0, 1.05), ("Tulip", 7.9, 4.8, 100, 0.95), ("Tulip", 7.6, 3.4, 220, 1.12), ("Tulip", 9.4, 5.1, 40, 1.0), ("Hyacinth", 10.9, 5.0, 0, 1.15), ("Hyacinth", 12.0, 5.3, 130, 1.0), ("Hyacinth", 11.6, 4.0, 40, 1.05), ("Hyacinth", 14.6, 4.9, 70, 1.1),
    ("Pansy", 6.4, 1.9, 0, 1.0), ("Pansy", 8.6, 2.3, 60, 1.08), ("Pansy", 9.8, 3.2, 20, 0.95), ("Pansy", 10.5, 2.0, -40, 1.02), ("Pansy", 13.2, 3.5, 30, 1.0),
    ("Cover", 6.7, 5.4, 0, 1.2), ("Cover", 7.0, 3.9, 70, 1.25), ("Cover", 8.7, 4.3, 150, 1.3), ("Cover", 8.9, 6.2, 210, 1.1), ("Cover", 10.6, 4.4, 20, 1.3), ("Cover", 11.4, 6.0, 300, 1.2), ("Cover", 12.6, 4.6, 80, 1.3), ("Cover", 14.0, 5.1, 170, 1.2), ("Cover", 15.4, 5.6, 260, 1.1), ("Cover", 7.6, 2.4, 40, 1.0), ("Cover", 11.8, 2.9, 110, 1.0),
    ("Daisy", -5.6, -1.4, 0, 1.05), ("Daisy", -7.3, -0.4, 80, 1.15), ("Daisy", -7.0, -2.6, 200, 0.95), ("Daisy", -4.6, 1.4, 300, 0.9), ("Cover", -6.4, -1.3, 30, 1.0), ("Daisy", 14.0, -11.6, 40, 0.95), ("Daisy", 15.4, -10.6, 150, 1.05),
]
SHORT = [(-4.0, -3.4), (-4.9, -4.2), (-3.4, -5.6), (-8.6, -1.9), (-9.0, -3.4), (-11.9, 2.4), (-6.2, 4.0), (5.4, 0.2), (6.4, -0.6), (4.9, -2.2), (12.6, 1.4), (15.3, 3.2), (16.4, 4.0), (17.9, 4.6), (-3.0, -8.2), (-2.6, -10.4), (4.5, 2.6), (5.0, -6.9), (4.9, 5.0), (-1.2, 2.6), (-1.4, -16.4), (-0.4, -17.2),
         (-7.4, -12.4), (-8.4, -13.2), (-8.0, -11.4), (13.0, -3.8), (13.9, -4.8), (12.4, -12.2), (4.6, -11.8), (4.2, -14.8), (-16.0, -7.6), (-17.0, -6.6), (-1.6, 8.6), (-2.8, 9.4), (17.6, -8.0), (18.6, -8.8), (5.2, 11.0), (-12.4, -10.0)]
PEBBLES = [(8.4, -6.4, 30, 1.0), (11.2, -8.6, 100, 1.3), (6.8, -8.8, 200, 0.9), (3.9, -1.0, 10, 0.8), (-5.4, -9.4, 60, 1.1)]


TREES = [(-9.5, 5.5, 25, 1.0), (-24, 20, 140, 1.15), (22, 24, 250, 1.2), (4, 31, 80, 1.05), (-9, 35, 10, 1.2), (34, 17, 10, 1.1)]
KINDS = ["Grass", "Meadow", "Shade", "Worn", "Dirt"]


def edge(x, y):
    """A tuft that would stand on the stones moves out to the path's edge."""
    for _ in range(40):
        if way(x, y) >= 0.25:
            break
        near = min((q for q in ((x + 0.15 * math.cos(a), y + 0.15 * math.sin(a)) for a in [k * math.pi / 4 for k in range(8)])), key=lambda q: -way(*q))
        x, y = near
    return x, y


def tuft_size(i):
    return 1.1 + 0.35 * ((i * 7) % 5) / 5


def kind(x, y):
    """Which ground a 4-stud point has."""
    d = way(float(x), float(y))
    n = math.sin(x * 0.31 + 2) * math.cos(y * 0.27)
    bare = math.hypot((x - 9) / 5.2, (y + 7.5) / 3.6)
    if bare < 1:
        return "Dirt"
    if bare < 1.75 or (y < 13 and (d < 0.6 or (d < 2.6 and n > 0.15))):
        return "Worn"
    if math.hypot(x + 9.5, y - 5.5) < 5.5 or (5 < x < 17 and 3 < y < 8.5):
        return "Shade"
    return "Meadow" if n > 0.35 else "Grass"


def cells():
    """The ground for the game's terrain: one letter a point, rows from y -32 to 44, x from -44 to 44."""
    return ["".join(kind(x, y)[0] if kind(x, y) != "Shade" else "H" for x in range(-44, 45, 4)) for y in range(-32, 45, 4)]


def way(x, y):
    """Distance from the path's edge, below 0 on it."""
    import garden
    return min(garden.seg(Vector((x, y)), a, b) for a, b in zip(garden.LINES[0][0], garden.LINES[0][0][1:])) - garden.LINES[0][1]


def hill(x, y):
    import numpy as np
    q = np.clip((y - 13 + 2.5 * np.sin(x * 0.10)) / 26, 0, 1)
    return 6.5 * q * q * (3 - 2 * q) * (1 + 0.25 * np.sin(x * 0.13 + 1))


def lay_ground():
    """The ground as Roblox's terrain shows it: one material per 4-stud point, melted into its
    neighbours. The picture is mixed here only to look at; the game gets the three tiles."""
    import numpy as np

    from lowpoly import ground
    x0, x1, y0, y1, k = -44, 44, -32, 44, 26
    gx, gy = np.arange(x0, x1 + 1, 4), np.arange(y0, y1 + 1, 4)
    W = np.zeros((len(gy), len(gx), 5))
    for j, y in enumerate(gy):
        for i, x in enumerate(gx):
            W[j, i, KINDS.index(kind(x, y))] = 1
    h, w = (y1 - y0) * k, (x1 - x0) * k
    X, Y = np.meshgrid(x0 + (np.arange(w) + 0.5) / k, y1 - (np.arange(h) + 0.5) / k)
    a, b = (X - x0) / 4, (Y - y0) / 4
    i, j = np.clip(a.astype(int), 0, len(gx) - 2), np.clip(b.astype(int), 0, len(gy) - 2)
    f, g = (a - i)[..., None], (b - j)[..., None]
    M = W[j, i] * (1 - f) * (1 - g) + W[j, i + 1] * f * (1 - g) + W[j + 1, i] * (1 - f) * g + W[j + 1, i + 1] * f * g
    P = ground.pictures()
    u, v = np.mod(X / ground.STUDS, 1), np.mod(Y / ground.STUDS, 1)
    r, c = (v * ground.PX).astype(int) % ground.PX, (u * ground.PX).astype(int) % ground.PX
    tiles = np.stack([P[ground.PICTURE[q]][r, c] * nature.rgb(ground.TINT[q]) for q in KINDS], 2)
    lum = tiles.mean(-1)
    M = np.clip(M + 0.35 * (lum - lum.mean(-1, keepdims=True)) * (M > 0.02), 0, None) ** 2.2
    M /= M.sum(-1, keepdims=True)
    path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "nature-ground-preview.png")
    nature._png(path, (tiles * M[..., None]).sum(2))
    n, m = 88, 76
    V = [(x0 + (x1 - x0) * q / n, y0 + (y1 - y0) * t / m) for t in range(m + 1) for q in range(n + 1)]
    V = [(x, y, float(hill(x, y)) - 0.03) for x, y in V]
    F = [(t * (n + 1) + q, t * (n + 1) + q + 1, (t + 1) * (n + 1) + q + 1, (t + 1) * (n + 1) + q) for t in range(m) for q in range(n)]
    me = bpy.data.meshes.new("Lawn")
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new(name="UV")
    for l in me.loops:
        x, y, _ = V[l.vertex_index]
        uv.data[l.index].uv = ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))
    for q in me.polygons:
        q.use_smooth = True
    mat = flat("Lawn", (1, 1, 1))
    t = mat.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path)
    mat.node_tree.links.new(t.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(mat)
    o = bpy.data.objects.new("Lawn", me)
    bpy.context.scene.collection.objects.link(o)


def lay_path():
    """The market's own path, along LINE."""
    import garden
    garden.LINES, garden.DISCS = [(garden.curve(LINE), 3.3)], [((0, 900), 1.0)]
    garden.TINT["Grout"] = "#D3AC7E"  # the market's stones, bedded in the same warm dirt that shows beside them
    obj, rep = garden.build("Paths")
    # beyond the scene and up the hill there is no path
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > 14.2 or f.calc_center_median().y < -30], context="FACES")
    bm.to_mesh(obj.data)
    print("PATH", len(obj.data.polygons), "faces")


SCENE = {  # camera, target, lens, shape: what a player sees, then close
    "game": ((-1.5, -25, 10.5), (1.6, 2, 2.6), 27, 1.6),
    "wide": ((-22, -30, 19), (3, 4, 1.0), 28, 1.6),
    "tree": ((-1.0, -13, 5.6), (-9.0, 6, 6.6), 27, 1.25),
    "beds": ((5.2, -5.4, 4.6), (10.6, 4.8, 0.9), 30, 1.6),
    "daisies": ((-2.6, -7.4, 3.2), (-6.8, -0.8, 0.8), 34, 1.6),
    "wind": ((-1.5, -13, 5.2), (1.2, 5, 4.4), 21, 1.5),
    "back": ((-24, 17, 8), (-6, 3, 4.0), 28, 1.6),
    "soil": ((2.2, -16.5, 6.2), (7.4, -6.6, 0), 32, 1.6),
}


LEAN = {"TreeCrown": 0.022, "Bush": 0.012, "Hedge": 0.0, "Tuft": 0.10, "Cover": 0.02}  # radians; every flower 0.065


def sway(o, name, base, t):
    """The game's wind (src/shared/Rules/Wind.luau), one 4-second loop of it. Roots stay where they are."""
    import numpy as np
    most = LEAN.get(name, 0.065 if name in nature.PETALS else 0)
    if not most:
        return
    x, y, z = base.translation
    along, own, turn = (x * 0.86 + y * 0.51), (x * 7.13 + y * 3.71) % 1, 2 * math.pi
    lean = most * (0.35 + 0.50 * math.sin(turn * (t / 4 - along / 38)) + 0.20 * math.sin(turn * (t / 2 - along / 9 + own)))
    side = most * 0.30 * math.sin(turn * (t / 4 + own))
    root = Matrix.Translation((x, y, z + nature.HINGE.get(name, 0) * base.to_scale().z))
    o.matrix_world = root @ Matrix.Rotation(lean, 4, Vector((-0.51, 0.86, 0))) @ Matrix.Rotation(side, 4, Vector((0.86, 0.51, 0))) @ root.inverted() @ base


def sample(made):
    """Puts everything in place. Returns the moving pieces and those that Low leaves out."""
    moving, extra = [], []
    lay_path()
    lay_ground()
    for n in ("TreeTrunk", "TreeCrown"):
        for x, y, t, k in TREES:
            o = put(made[n], x, y, t, k, z=float(hill(x, y)))
            if n == "TreeCrown":
                moving.append((o, n, o.matrix_world.copy()))
    for n, x, y, t, k in SPOTS:
        o = put(made[n], x, y, t, k, nature.PETALS.get(n), z=float(hill(x, y)))
        moving.append((o, n, o.matrix_world.copy()))
        if n == "Cover":
            extra.append(o)
    for i, (x, y) in enumerate(edge(*q) for q in SHORT):
        o = put(made["Tuft"], x, y, i * 77, tuft_size(i))
        moving.append((o, "Tuft", o.matrix_world.copy()))
        if i % 3:
            extra.append(o)
    extra += [put(made["Pebbles"], x, y, t, k) for x, y, t, k in PEBBLES]
    import lowpoly as lp
    rep = lp.recipe("plush_walk_bear", seed=1, game="cozy_bakery")
    bpy.data.objects[rep["name"]].matrix_world = Matrix.Translation((0.2, -8.5, 0.05)) @ Matrix.Rotation(math.radians(-25), 4, "Z")
    return moving, extra


def export():
    """NatureSample.glb: every plant once at its own origin and the bend of path; the sidecar
    says where each stands and what the ground is made of. Coordinates as in Roblox: (-x, z, y)."""
    import json

    import numpy as np
    folder = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
    path = os.path.join(folder, "NatureSample.glb")
    made = pieces(nature.PLANTS)
    nature.sheet()
    from lowpoly import ground
    ground.write()
    parts = list(made.values())
    old = set(bpy.data.objects)
    lay_path()
    for o in set(bpy.data.objects) - old:
        import bmesh
        for i, ch in enumerate(o["lp_channels"]):
            q = o.copy()
            q.data = o.data.copy()
            bpy.context.scene.collection.objects.link(q)
            bm = bmesh.new()
            bm.from_mesh(q.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(q.data)
            m = o.data.materials[i]
            q.data.materials.clear()
            q.data.materials.append(m)
            q.name = q.data.name = "Path_" + ch
            parts.append(q)
        bpy.data.objects.remove(o)
    info = {}
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    for o in parts:
        o.hide_render = False
        o.data.calc_loop_triangles()
        co = np.array([v.co[:] for v in o.data.vertices])
        lo, hi = co.min(0), co.max(0)
        c, z = (lo + hi) / 2, hi - lo
        info[o.name] = {"center": [round(float(q), 4) for q in (-c[0], c[2], c[1])], "size": [round(float(q), 4) for q in (z[0], z[2], z[1])], "tris": len(o.data.loop_triangles), "hinge": nature.HINGE.get(o.name, 0)}
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="NONE", export_cameras=False, export_lights=False, export_animations=False, export_extras=False)
    before, back = set(bpy.data.objects), {}
    bpy.ops.import_scene.gltf(filepath=path)
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            back[o.name.split(".")[0]] = len(o.data.loop_triangles)
    wrong = [n for n in set(info) | set(back) if n not in info or n not in back or info[n]["tris"] != back[n]]
    row = lambda n, x, y, t, k, z=0.0, extra=False: [n, round(-x, 3), round(z, 3), round(y, 3), t, round(k, 3), extra]  # extra: Low leaves it out
    rows = []
    for x, y, t, k in TREES:
        rows += [row(n, x, y, t, k, float(hill(x, y))) for n in ("TreeTrunk", "TreeCrown")]
    rows += [row(n, x, y, t, k, float(hill(x, y)), n == "Cover") for n, x, y, t, k in SPOTS] + [row("Tuft", x, y, i * 77 % 360, tuft_size(i), extra=i % 3 > 0) for i, (x, y) in enumerate(edge(*q) for q in SHORT)] + [row("Pebbles", x, y, t, k, extra=True) for x, y, t, k in PEBBLES]
    used = sum(info[r[0]]["tris"] for r in rows)
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump({"name": "NatureSample", "game": "cozy_bakery", "kind": "nature", "sheet": "nature", "glb": os.path.relpath(path, ROOT), "meshes": info, "petals": nature.PETALS, "rows": rows,
                   "ground": {"studs": ground.STUDS, "tint": ground.TINT, "picture": ground.PICTURE, "cells": cells()}, "path_tint": {"Path": "#D9CBB4", "Grout": "#D3AC7E"}}, f, indent=1)
    print("EXPORT", os.path.getsize(path) // 1024, "kB,", len(info), "meshes,", sum(i["tris"] for i in info.values()), "triangles; the scene draws", used, "in", len(rows), "copies; round trip", wrong or "same")
    return wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="nature")
    ap.add_argument("--show", default="")
    ap.add_argument("--scene", default="")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--wind", default="", help="folder for 120 frames")
    ap.add_argument("--low", action="store_true")
    ap.add_argument("--px", type=int, default=1000)
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    clear()
    scene = bpy.context.scene
    if a.export:
        sys.exit(1 if export() else 0)
    made = pieces(nature.PLANTS)  # all of them: they share one sheet
    if a.scene:
        nature.sheet()
        daylight(scene)
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.90, 1.0, 1)
        moving, extra = sample(made)
        shots = [q for q in a.scene.split(",") if q]
        for shot in shots:
            src, to, lens, ratio = SCENE[shot]
            shoot(scene, src, to, lens, f"{a.out}-{shot}.jpg", a.px, ratio)
        if a.wind:  # one 4-second loop at 30 a second
            os.makedirs(a.wind, exist_ok=True)
            src, to, lens, ratio = SCENE["wind"]
            for f in range(120):
                for o, n, base in moving:
                    sway(o, n, base, f / 30)
                shoot(scene, src, to, lens, os.path.join(a.wind, f"{f:04d}.png"), 560, ratio)
        if a.low:  # Roblox drops shadows below quality level 4, and the game its extras
            for o in extra:
                o.hide_render = True
            for l in bpy.data.lights:
                l.use_shadow = False
            for shot in shots:
                src, to, lens, ratio = SCENE[shot]
                shoot(scene, src, to, lens, f"{a.out}-{shot}-low.jpg", a.px, ratio)
        return
    print("SHEET", nature.sheet())
    daylight(scene)
    bpy.ops.mesh.primitive_plane_add(size=600)
    bpy.context.object.data.materials.append(flat("Lawn", (0.33, 0.50, 0.17)))
    if a.grey:
        scene.view_layers[0].material_override = flat("Grey", (0.42, 0.42, 0.43))
    for shot in [q for q in a.show.split(",") if q]:
        items, src, to, lens = SHOW[shot]
        new = [put(made[n], x, y, tint=nature.PETALS.get(n)) for n, x, y in items]
        shoot(scene, src, to, lens, f"{a.out}-{shot}{'-grey' if a.grey else ''}.jpg", a.px, 1.0 if shot in ("tree", "under", "crown") else 1.6)
        for o in new:
            bpy.data.objects.remove(o)


main()
