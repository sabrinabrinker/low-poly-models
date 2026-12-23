"""Build, check and draw a building from architecture/ with approved furniture in and around it.

    scripts/blender_queue.sh --python scripts/building.py -- toy_shop --out references/toy-shop --shots front,close
    ... --grey          the same without paint, to judge the shape alone
    ... --check         sizes, triangles and clearances only, no picture
    ... --export        one GLB with a mesh per group and colour channel, and its .json
    ... --doors 0.5     folding doors: 0 closed .. 1 folded away
    ... --patio 4 --inside Parquet --outside Brick     how the shop is furnished

Prints BUILD <json>: triangles per group and channel, whether the doorway, the room,
the patio's ground and the customers' routes are free. Exit 1 on a fault.
"""
import argparse
import importlib.util
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import lowpoly as lp  # noqa: E402

GUESTS = [  # approved pieces only
    ("plush_decor_cat", (-13.9, -15.7, 2.74), -8, {}), ("plush_decor_narwhal", (-11.6, -15.75, 2.74), 8, {}), ("plush_decor_penguin", (-9.4, -15.7, 2.74), -6, {}),
    ("plush_walk_bear", (-2.6, -23.6, 0), 14, {}), ("plush_walk_fox", (1.4, -29.8, 0), -18, {}), ("plush_walk_rabbit", (0.6, -9.5, 0), -20, {}),
    ("furn_short_shelf", (-12.5, 13.0, 0), 0, {"primary": "honey", "accent": "sage"}), ("furn_short_shelf", (-7.5, 13.0, 0), 0, {"primary": "honey", "accent": "sage"}),
    ("furn_armchair", (13.4, 10.6, 0), -35, {"primary": "honey", "accent": "rose"}), ("furn_square_table", (4.0, 6.5, 0), 0, {"primary": "honey"}),
    ("furn_dining_chair", (0.9, 6.3, 0), 80, {"primary": "honey", "accent": "sage"}), ("furn_dining_chair", (7.1, 6.8, 0), -84, {"primary": "honey", "accent": "sage"}),
    ("berry_tart", (4.0, 6.5, 2.7), 0, {}), ("plush_decor_cat", (-12.5, 12.9, 3.6), 10, {}), ("plush_decor_penguin", (-7.5, 12.9, 3.6), -5, {}),
]
OUTDOORS = [  # once the patio has four columns
    ("furn_square_table", (8.6, -21.0, 0), 0, {"primary": "honey"}), ("furn_dining_chair", (5.6, -21.0, 0), 90, {"primary": "honey", "accent": "rose"}),
    ("furn_dining_chair", (11.6, -21.0, 0), -90, {"primary": "honey", "accent": "rose"}), ("berry_tart", (8.6, -21.0, 2.7), 0, {}),
    ("furn_woven_basket", (-10.2, -20.2, 0), 12, {"primary": "honey", "accent": "sage"}), ("furn_armchair", (-9.6, -24.2, 0), 25, {"primary": "honey", "accent": "sage"}),
]
SHOTS = {  # from, to, lens, width / height
    "front": ((-11.0, -64.0, 17.0), (0.6, -8.0, 9.2), 38, 1.6),
    "corner": ((33.0, -52.0, 19.0), (2.0, -8.0, 7.6), 40, 1.6),
    "close": ((-15.5, -35.0, 7.0), (-6.5, -15.0, 6.6), 34, 1.5),
    "street": ((1.5, -40.0, 5.6), (0.5, -14.0, 7.6), 30, 1.6),
    "inside": ((0.0, -34.0, 33.0), (0.0, 0.5, 1.5), 36, 1.45),
    "back": ((34.0, 50.0, 26.0), (0.0, 0.0, 8.0), 40, 1.6),
    "sign": ((2.0, -34.0, 9.0), (0.0, -17.0, 12.2), 50, 1.6),
    "aboard": ((8.6, -33.0, 4.6), (4.4, -25.2, 1.5), 45, 1.4),
    "curtains": ((4.0, 4.0, 6.2), (11.9, -14.0, 6.0), 30, 1.5),
    "bay": ((-3.0, 1.5, 6.4), (-12.6, -14.0, 5.6), 30, 1.5),
    "sidewin": ((-4.0, 6.0, 6.2), (-17.6, 2.5, 6.2), 30, 1.5),
    "door": ((-5.0, -36.0, 6.4), (0.0, -15.0, 6.2), 34, 1.5),
    "doorin": ((3.0, 6.0, 5.6), (0.0, -15.0, 5.4), 26, 1.5),
    "ceil1": ((0.0, 13.0, 4.0), (0.0, -8.0, 14.5), 17, 1.3),
    "ceil2": ((-13.0, 10.0, 4.0), (12.0, -6.0, 15.0), 17, 1.3),
    "ceil3": ((13.0, 10.0, 4.0), (-12.0, -6.0, 15.0), 17, 1.3),
    "ceil4": ((0.0, -12.5, 4.0), (0.0, 9.0, 15.0), 17, 1.3),
    "valance": ((9.6, -7.6, 7.4), (11.6, -14.0, 7.7), 32, 1.5),
    "drape": ((13.6, -8.6, 6.3), (9.0, -14.0, 6.2), 34, 1.1),
    "atticin": ((9.5, 3.0, 13.6), (18.0, 0.0, 15.5), 36, 1.3),
    "atticout": ((31.0, -9.0, 14.0), (18.0, 0.0, 15.2), 42, 1.3),
    "peak": ((33.0, -9.0, 24.5), (19.0, 0.0, 21.2), 52, 1.3),
    "peakup": ((27.0, 4.5, 14.5), (19.4, 0.0, 21.0), 38, 1.3),
    "ridgetop": ((17.0, -15.0, 33.0), (5.0, 0.0, 21.0), 34, 1.4),
    "porchpeak": ((-6.5, -31.0, 21.5), (0.0, -18.0, 18.6), 52, 1.3),
    "porchup": ((3.6, -23.0, 4.6), (-1.0, -16.5, 14.0), 24, 1.3),
    "valley": ((-19.0, -29.0, 25.0), (-5.5, -10.0, 15.5), 44, 1.4),
    "eaves": ((30.0, -19.0, 15.0), (18.6, -16.2, 11.0), 48, 1.3),
    "eavesback": ((-28.0, 28.0, 14.5), (-18.8, 16.2, 11.0), 48, 1.3),
    "gable": ((-3.0, 5.0, 7.0), (-17.7, 0.0, 14.6), 24, 1.3),
    "porcheave": ((12.0, -24.5, 9.0), (8.2, -17.2, 10.7), 62, 1.3),
    "underpeak": ((25.0, -4.0, 20.0), (18.8, 0.0, 21.5), 60, 1.3),
    "bow": ((9.7, -10.4, 5.6), (9.0, -14.0, 5.2), 46, 1.2),
    "bowside": ((12.2, -12.0, 5.9), (9.2, -14.0, 5.2), 46, 1.2),
    "patio": ((0.0, -52.0, 24.0), (0.0, -20.0, 1.5), 40, 1.6),
}


def look_at(scene, a, c, lens):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens, cam.data.clip_end, cam.location = lens, 400, a
    cam.rotation_euler = (Vector(c) - Vector(a)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam


def panes(glass):
    m = bpy.data.materials.new("Glass")
    m.use_nodes = True
    q = m.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value, q["Alpha"].default_value = (0.70, 0.86, 0.92, 1), 0.25, 0.16
    m.surface_render_method = "BLENDED"
    out = []
    for x, y, z, sx, sy, sz, yaw in glass:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((sx, sy, sz, 1))
        o.data.materials.append(m)
        o.visible_shadow = False
        out.append(o)
    return out


def blocked(trees, a, c, r=1.0, heights=(0.6, 2.0, 3.5, 5.0)):
    """What a walker of radius r meets between two points on the ground."""
    a, c = Vector((*a, 0)), Vector((*c, 0))
    d = (c - a)
    L = d.length
    d.normalize()
    side = Vector((-d.y, d.x, 0))
    hits = set()
    for s in (-r, 0, r):
        for h in heights:
            for name, t in trees.items():
                loc, _, _, dist = t.ray_cast(a + side * s + Vector((0, 0, h)), d, L)
                if loc is not None:
                    hits.add((name, round(loc.x, 1), round(loc.y, 1), h))
    return sorted(hits)


def export(name, look, mod, made, glass):
    """One GLB: a mesh <Group>_<Channel> each, with its place in the sidecar, in Roblox
    axes from the group's own origin. Read back once to compare."""
    folder = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
    title = "".join(w.capitalize() for w in name.split("_"))
    path = os.path.join(folder, title + ".glb")
    rb = lambda v: [round(-v[0], 4) + 0.0, round(v[2], 4), round(v[1], 4)]
    parts, info = [], {}
    for group, (obj, _) in made.items():
        for i, ch in enumerate(obj["lp_channels"]):
            o = obj.copy()
            o.data = obj.data.copy()
            bpy.context.scene.collection.objects.link(o)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")  # else the box in the sidecar is too big
            bm.to_mesh(o.data)
            bm.free()
            mat = obj.data.materials[i]
            o.data.materials.clear()
            o.data.materials.append(mat)
            for p in o.data.polygons:
                p.material_index = 0
            o.name = o.data.name = f"{group}_{ch}"
            co = [v.co for v in o.data.vertices]
            lo, hi = (Vector([fn(c[k] for c in co) for k in range(3)]) for fn in (min, max))
            o.data.calc_loop_triangles()
            info[o.name] = {"center": rb((lo + hi) / 2), "size": [round(q, 4) for q in ((hi - lo).x, (hi - lo).z, (hi - lo).y)], "tris": len(o.data.loop_triangles)}
            parts.append(o)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in parts:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="NONE", export_cameras=False, export_lights=False, export_animations=False, export_extras=False)
    names = {o.name for o in parts}
    for o in parts:
        bpy.data.objects.remove(o, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    back = {}
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            back[o.name.split(".")[0]] = len(o.data.loop_triangles)
        bpy.data.objects.remove(o, do_unlink=True)
    wrong = sorted(names ^ set(back)) + [n for n in names & set(back) if back[n] != info[n]["tris"]]
    side = {"name": title, "game": "cozy_bakery", "kind": "building", "sheet": "furniture", "glb": os.path.relpath(path, ROOT), "tints": mod.tints(look), "meshes": info,
            "glass": [[*rb((x, y, z)), sx, sz, sy, yaw] for x, y, z, sx, sy, sz, yaw in glass], "solid": [[*rb(c), s[0], s[2], s[1]] for c, s in mod.collision()],
            "sign": {"at": rb(mod.SIGN["at"]), "size": mod.SIGN["size"]}, "open": {"at": rb(mod.OPEN["at"]), "size": mod.OPEN["size"]},
            "door": {"x": mod.RAIL[0], "z": mod.RAIL[1], "leaf": round(mod.LEAF[0], 4), "thick": mod.LEAF[1], "leaves": mod.LEAF[3], "height": mod.LEAF[2]}}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("EXPORT " + json.dumps({"glb": path, "kb": os.path.getsize(path) // 1024, "meshes": len(info), "tris": sum(i["tris"] for i in info.values()), "biggest": max(i["tris"] for i in info.values()), "round_trip": wrong or "same"}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--look", default="coral")
    ap.add_argument("--out", default="building")
    ap.add_argument("--shots", default="front")
    ap.add_argument("--px", type=int, default=1500)
    ap.add_argument("--grey", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--patio", type=int, default=2)
    ap.add_argument("--inside", default="Planks")
    ap.add_argument("--outside", default="Pavers")
    ap.add_argument("--doors", type=float, default=1.0)
    ap.add_argument("--sign", default="Plushie Shop")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene, 2.3, 0.82)
    spec = importlib.util.spec_from_file_location(a.name, os.path.join(ROOT, "architecture", a.name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    glass_at, want = [], None if a.export or a.check else set(mod.BUILDING) | set(mod.LOOSE) | {"Garden", "Lawn", "PatioSide", "Inside" + a.inside, "Patio" + a.outside}
    made = mod.build(a.look, glass_at, want)
    reports = [r for _, r in made.values()]
    ground = [n for n in made if n.startswith(("Inside", "Patio", "Lawn"))]
    trees = {n: BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons]) for n, (o, _) in made.items() if n not in ground and n not in mod.LOOSE}
    door = [h for x in (-5.3, -3, 0, 3, 5.3) for h in blocked(trees, (x, -20), (x, -10), 0.0, (0.3, 3, 6, 9))]
    routes = {k: [h for p, q in zip(v, v[1:]) for h in blocked(trees, p, q, 1.6)] for k, v in mod.ROUTES.items()}
    walls = [v.co for n in mod.BUILDING if n in made for v in made[n][0].data.vertices]
    inside = [tuple(round(c, 1) for c in v) for v in walls if abs(v.x) < mod.W / 2 - mod.T - 0.6 and mod.FRONT + 1.4 < v.y < mod.D / 2 - mod.T - 0.6 and 0.05 < v.z < mod.H - 0.6]
    inside = [q for q in inside if q[2] < 2.7 or mod.W / 2 - mod.T - abs(q[0]) > 1.2 and q[1] - mod.FRONT - mod.T > 1.2]  # curtains may stand out a little
    # Under the ceiling only timber may show: anything else there is a roof or chimney that runs through.
    lid = made["Roof"][0]
    hang = sorted({lid["lp_channels"][f.material_index] for f in lid.data.polygons if (c := f.center).z < mod.main_z(c.y) - 0.60 and abs(c.x) < mod.W / 2 - 0.9 and abs(c.y) < mod.D / 2 - mod.T} - {"Timber", "Ceiling"})
    # The folding doors on their whole way, against everything that stands still.
    swing = set()
    for k in (0, 0.2, 0.4, 0.6, 0.8, 1):
        for side, i, M in mod.door_poses(k):
            leaf = made["DoorLeaf"][0].data
            t = BVHTree.FromPolygons([M @ v.co for v in leaf.vertices], [tuple(f.vertices) for f in leaf.polygons])
            swing |= {f"doors at {k} touch {n}" for n, o in trees.items() if t.overlap(o)}
            if k == 1 and min(abs((M @ v.co).x) for v in leaf.vertices) < mod.DOOR / 2 - 0.06:
                swing.add(f"folded panel {i} stands in the doorway")
    # Two faces in one place flicker: look for them where the room shows them.
    double = set()
    flat = [(n, o, f, f.normal.copy(), f.center.copy()) for n, (o, _) in made.items() if n in mod.BUILDING for f in o.data.polygons if f.area > 0.05]
    flat = [q for q in flat if abs(q[4].x) < mod.W / 2 - 0.3 and abs(q[4].y) < mod.D / 2 - 0.3 and q[4].z > 0.05]
    for n, o, f, normal, c in flat:
        for m, t in trees.items():
            for loc, other, index, dist in t.find_nearest_range(c, 0.004):
                if other.dot(normal) > 0.999 and not (m == n and index == f.index) and (m != n or not set(o.data.polygons[index].vertices) & set(f.vertices)):
                    double.add(f"doubled surface: {n} {o['lp_channels'][f.material_index]} with {m} at {tuple(round(v, 1) for v in c)}")
    # Roblox draws only the front of a face, so a line of sight that passes a back and goes on is a
    # hole: look at the whole roof from all round, from below its eaves, and from the room.
    holes, seen_at = {}, []
    spots = [(x, y, min(mod.main_z(y), mod.main_z(0)) + dz) for x in [q * 1.31 - 19.6 for q in range(31)] for y in [q * 1.37 - 18.9 for q in range(28)] for dz in (-0.45, 0.35)]
    top = mod.main_z(0)
    spots += [(x, y, top + dz) for x in [q * 0.33 - 19.8 for q in range(121)] for y, dz in ((-0.97, -0.55), (-0.97, -0.40), (-0.97, -0.30), (0.97, -0.55), (0.97, -0.40), (0.97, -0.30), (0, 0.1))]  # closely along the ridge
    for up in (-0.12, 0.15, 0.5, 1.1):
        seen_at += [(48 * math.cos(t) * math.cos(up), 48 * math.sin(t) * math.cos(up), 15 + 48 * math.sin(up)) for t in [math.tau * i / 14 for i in range(14)]]
    # From close by, all round and from below: the three gable peaks and the porch's two eaves.
    near = []
    for c in [(k * (mod.W / 2 + mod.SIDE), 0, top) for k in (-1, 1)] + [(0, mod.GY, mod.gable_z(0))] + [(k * mod.GH, mod.GY + 0.8, mod.GZ - 0.6) for k in (-1, 1)]:
        cloud = [Vector(c) + Vector((i * 0.21, j * 0.21, k * 0.13)) for i in range(-3, 4) for j in range(-6, 7) for k in range(-7, 6)]
        if c[1]:
            cloud = [Vector(c) + Vector((q.y - c[1], q.x - c[0], q.z - c[2])) for q in cloud]
        eyes = [Vector(c) + 9 * Vector((math.cos(t) * math.cos(up), math.sin(t) * math.cos(up), math.sin(up))) for up in (-0.75, -0.3, 0.1, 0.5) for t in [math.tau * (i + 0.5) / 10 for i in range(10)]]
        near += [(e, cloud) for e in eyes if abs(e.x) > mod.W / 2 + mod.SIDE + 0.5 or e.y < mod.GY - 0.5 or e.z > max(mod.main_z(e.y), mod.gable_z(e.x)) + 1 and math.dist(e[:2], (11.4, -3.6)) > 2.5]  # not from within the shop or its chimney
    for eye, points in [(e, spots) for e in seen_at] + near + [((x, y, 5.0), [q for q in spots if abs(q[0]) < 17.4 and abs(q[1]) < 13.6]) for x in (-13, 0, 13) for y in (-10, 10)]:
        for q in points:
            d = (Vector(q) - Vector(eye)).normalized()
            start, first = Vector(eye), None
            for _ in range(8):  # a back is not drawn: what stands behind it is what one sees
                hit = min(((h[3], n, h[1], h[0]) for n, t in trees.items() if n in mod.BUILDING and (h := t.ray_cast(start, d, 90))[0] is not None), key=lambda h: h[0], default=None)
                if hit is None or hit[2].dot(d) < 0:
                    break
                first = first or hit
                start = hit[3] + d * 0.002
            if first and (hit is None or hit[1] != first[1] or (hit[3] - first[3]).length > 3):  # the slit between two shingles shows the roof just below it
                holes.setdefault((first[1], tuple(round(v) for v in first[3])), []).append(first[3])
    holes = [f"hole in {k[0]} near {tuple(round(v, 1) for v in w[0])}, seen {len(w)} times" for k, w in sorted(holes.items(), key=lambda q: -len(q[1])) if len(w) > 8]  # a few grazing looks along the slit between two shingles do not show; a cap that floats 0.3 gives 17
    # Every pane must be glass alone: look through it beside the bars, both ways.
    shut = set()
    for x, y, z, sx, _, sz, yaw in glass_at:
        turn = Matrix.Rotation(math.radians(yaw), 3, "Z")
        for q in (-0.08, 0.08):
            for way in (-1, 1):
                start, d = Vector((x, y, z - 0.1 * sz)) + turn @ Vector((q * sx, -1.5 * way, 0)), turn @ Vector((0, way, 0))
                shut |= {f"window at {round(x, 1), round(y, 1), round(z, 1)} is blocked by {n}" for n, t in trees.items() if t.ray_cast(start, d, 3.0)[0] is not None}
    planted = [tuple(round(c, 1) for c in v.co) for v in made["Garden"][0].data.vertices if abs(v.co.x) < 18 and mod.FRONT - mod.DEEP < v.co.y < mod.FRONT and v.co.z < 6]
    raised = [f"{n} {round(max(v.co.z for v in made[n][0].data.vertices), 3)}" for n in ground if n != "Lawn" and max(v.co.z for v in made[n][0].data.vertices) > 0.03]
    fault = [r["name"] + ": " + q for r in reports for q in r["problems"]] + [f"doorway: {h}" for h in door[:3]] + [f"route {k}: {h}" for k, v in routes.items() for h in v[:3]] + [f"in the room: {q}" for q in inside[:3]] + [f"through the ceiling: {q}" for q in hang] + sorted(swing) + sorted(shut) + sorted(double)[:12] + holes[:14]
    fault += [f"on the patio's ground: {q}" for q in planted[:3]] + [f"a step in the floor: {q}" for q in raised]
    print("BUILD " + json.dumps({"tris": {r["name"]: r["tris"] for r in reports}, "meshes": sum(len(r["channels"]) for r in reports), "building_tris": sum(made[n][1]["tris"] for n in mod.BUILDING), "faults": fault}))
    if a.export:
        export(a.name, a.look, mod, made, glass_at)
    if a.check or a.export:
        sys.exit(1 if fault else 0)
    for o, _ in made.values():  # Roblox draws only the front of a face, so a hole must show here too
        for m in o.data.materials:
            m.use_backface_culling = True
    glass = panes(glass_at)

    def put(group, x, y, turn=0):
        o = made[group][0].copy()
        o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        scene.collection.objects.link(o)

    bought, free = mod.columns(a.patio)
    for x in bought:
        put("Patio" + a.outside, x, mod.FRONT)
    for x in free:
        put("Lawn", x, mod.FRONT)
    put("PatioSide", max(bought) + 3, mod.FRONT)
    put("PatioSide", min(bought) - 3.4, mod.FRONT)
    put("PavementSign", 4.5, -25.0, 12)
    for side, i, M in mod.door_poses(a.doors):
        for n in ("DoorLeaf",) + (("DoorPull",) if i == mod.LEAF[3] else ()):
            o = made[n][0].copy()
            o.matrix_world = M
            scene.collection.objects.link(o)
    for n in ("Patio" + a.outside, "Lawn", "PatioSide", *mod.LOOSE):
        made[n][0].hide_render = True
    roof, name_board = made["Roof"][0], made["Sign"][0]
    for name, at, yaw, params in GUESTS + (OUTDOORS if a.patio >= 4 else []):
        rep = lp.recipe(name, seed=1, game="cozy_bakery", **params)
        o = bpy.data.objects[rep["name"]]
        o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world
        o.name = f"Guest_{len(bpy.data.objects)}"
        o.data.name = o.name
    t = bpy.data.curves.new("Sign", "FONT")
    t.body, t.size, t.align_x, t.align_y, t.extrude = a.sign, 1.25, "CENTER", "CENTER", 0.01
    t.size = 1.45
    font = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
    if os.path.exists(font):
        t.font = bpy.data.fonts.load(font)
    ink = bpy.data.materials.new("SignInk")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.96, 0.89, 0.76, 1)
    t.materials.append(ink)
    sign = bpy.data.objects.new("Sign", t)
    sign.location, sign.rotation_euler = mod.SIGN["at"], (math.radians(90), 0, 0)
    scene.collection.objects.link(sign)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.16))
    ground = bpy.context.object
    g = bpy.data.materials.new("Ground")
    g.use_nodes = True
    g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.52, 0.19, 1)
    g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    ground.data.materials.append(g)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.data.lights["Sun"].color = (1.0, 0.95, 0.86)
    if a.grey:
        m = bpy.data.materials.new("Grey")
        m.use_nodes = True
        q = m.node_tree.nodes["Principled BSDF"].inputs
        q["Base Color"].default_value, q["Roughness"].default_value = (0.42, 0.42, 0.43, 1), 1
        scene.view_layers[0].material_override = m
        for o in glass:
            o.hide_render = True
    for shot in a.shots.split(","):
        src, to, lens, ratio = SHOTS[shot]
        look_at(scene, src, to, lens)
        roof.hide_render = name_board.hide_render = sign.hide_render = shot == "inside"
        scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / ratio)
        scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
        scene.render.filepath = os.path.abspath(f"{a.out}-{shot}{'-grey' if a.grey else ''}.jpg")
        bpy.ops.render.render(write_still=True)
    sys.exit(1 if fault else 0)


main()
