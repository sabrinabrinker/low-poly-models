"""Draw, check and export the machines of architecture/machinery.py.

    scripts/blender_queue.sh --python scripts/machinery.py -- --out PREFIX --what bench,sewing,pair [--state empty|two|six|bundle|loaded|stitch|working|done|huge] [--grey] [--view front,left,right,back,over,close,phone,stitch]
    ... --check      floating pieces, triangle budgets, room for the biggest plushies, clear way for moving parts
    ... --parts      Machinery.parts.json: the same machines as plain parts, for trying them in Roblox
    ... --export     exports/glb/cozy_bakery/Machinery.glb and its sidecar (no upload)
"""
import argparse
import itertools
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bmesh  # noqa: E402
import bpy  # noqa: E402
import machinery as M  # noqa: E402
import market  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import lowpoly as lp  # noqa: E402
from lowpoly import architecture as arch  # noqa: E402
from lowpoly.prop import PIECE_LAYER  # noqa: E402

HUGE = 1.55
SHAPES = ("narwhal", "penguin", "cat")
CENTER = {"bench": (0, 0, 2.6), "sewing": (0, 0, 2.9), "pair": (0, 0, 2.8)}
VIEWS = {"front": (0, -1, 0.22), "left": (-1, -0.25, 0.22), "right": (1, -0.25, 0.22), "back": (0.25, 1, 0.30), "over": (0.02, -0.55, 1.0), "three": (0.55, -1, 0.42), "threeleft": (-0.55, -1, 0.42)}


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    q = m.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (*rgb, 1), 1
    return m


def at(spot, scale=1.0, turn=0.0):
    return Matrix.Translation(spot) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(scale, 4)


def size_of(obj):
    co = [obj.matrix_world.to_3x3() @ v.co for v in obj.data.vertices]
    return [max(c[k] for c in co) - min(c[k] for c in co) for k in range(3)]


def good(name, tint, M0, room):
    b = arch.Build(f"Good_{len(bpy.data.objects)}", {**market.TINT, "Cloth": market.TINT.get(tint, tint)}, seed=3)
    market.good(b, name)
    obj, _ = b.finish()
    s = size_of(obj)
    k = min(room[0] / s[0], room[1] / s[1], room[2] / s[2])
    obj.matrix_world = M0 @ Matrix.Scale(k, 4)
    return obj


def plush(shape, M0):
    rep = lp.recipe("plush_decor_" + shape, seed=1, game="cozy_bakery")
    o = bpy.data.objects[rep["name"]]
    low = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    o.matrix_world = M0 @ Matrix.Translation((0, 0, -low)) @ o.matrix_world
    o.name = f"Plush_{len(bpy.data.objects)}"
    return o


def piece(name, M0, tints=None):
    keep = dict(M.TINT)
    M.TINT.update(tints or {})
    obj, rep = M.build(name)
    M.TINT.clear()
    M.TINT.update(keep)
    obj.matrix_world = M0
    if rep["problems"]:
        print("PROBLEM", name, rep["problems"])
    return obj, rep


SIX = (("Fluff", None), ("RollStrawberry", None), ("Ribbon", "Rose"), ("SachetHoney", None), ("Beads", None), ("RollStar", None))
TWO = (("Fluff", None), ("RollStrawberry", None))
SHADE = {"Roll": "Rose", "RollStrawberry": "Rose", "RollCow": "Cotton", "RollGingham": "Red", "RollFloral": "Lilac", "RollStar": "Night", "RollFleece": "Cotton"}  # a roll's ground colour


def loose(name, tint, M0, width):
    """An ingredient as it lies in the basket: cotton as clumps, pellets and beads as a heap."""
    b = arch.Build(f"Loose_{len(bpy.data.objects)}", {**market.TINT, "Cloth": market.TINT.get(tint, tint)}, seed=3)
    if name == "Fluff":
        for x, y, z, r in ((-0.24, 0.04, 0.20, 0.25), (0.25, 0.08, 0.19, 0.23), (0.02, -0.15, 0.21, 0.24), (0.03, 0.05, 0.46, 0.22)):
            market.puff(b, (x, y, z), r, n=5, turn=x * 9)
    elif name in ("Pellets", "Beads"):
        k, r = (26, 0.10) if name == "Pellets" else (19, 0.125)
        for i in range(k):
            q, a = 0.40 * math.sqrt((i + 0.5) / k), i * 2.4
            b.use("Pellet" if name == "Pellets" else ("Cotton", "Rose", "Cotton", "Blue", "Cotton", "Yellow")[i % 6]).p.sphere(r=r, detail=1, at=(q * math.cos(a), q * math.sin(a), r + 0.28 * (1 - (q / 0.42) ** 2)), color="").smooth()
            b.tone(lambda co, n: 0.84 + 0.14 * n.z)
    else:
        market.good(b, name)
    obj, _ = b.finish()
    s = size_of(obj)
    obj.matrix_world = M0 @ Matrix.Scale(width / max(s[0], s[1]) * (0.86 if name in ("Ribbon",) else 1), 4)
    return obj


def sheet(name, tint, M0, width):
    """A roll of cloth unrolled on the mat: the sheet, its print, and what is left on the roll."""
    k = width / M.SHEET[0]
    ground = market.TINT[SHADE[name]] if not tint else market.TINT.get(tint, tint)
    T = M0 @ Matrix.Scale(k, 4)
    piece("Sheet", T, {"Cloth": ground})
    if "Print" + name[4:] in M.PRINTS:
        piece("Print" + name[4:], T, {"Cloth": ground})
    o = good(name, tint or "Rose", Matrix.Identity(4), (9, 9, 9))
    r = 0.19
    o.matrix_world = T @ Matrix.Translation((M.SHEET[0] / 2, M.SHEET[3], r)) @ Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Diagonal((r / market.GOOD_R, r / market.GOOD_R, M.SHEET[0] / market.GOOD_H, 1))


def bench(state, M0):
    piece("Workbench", M0)
    S = M.SPOT["Workbench"]
    if state in ("six", "two"):
        chosen = SIX if state == "six" else TWO
        for zone, items in (("Basket", [q for q in chosen if q[0][:4] != "Roll"]), ("Mat", [q for q in chosen if q[0][:4] == "Roll"])):
            for (name, tint), (x, y, w) in zip(items, M.LAYOUT[zone][len(items) - 1]):
                (loose if zone == "Basket" else sheet)(name, tint, M0 @ at(Vector(S[zone]) + Vector((x, y, 0))), w)
    elif state not in ("empty",):
        piece("Bundle", M0 @ at(S["Bundle"]), {"Cloth": market.TINT["Rose"]})


def sewing(state, M0):
    piece("Sewing", M0, {"Thread": market.TINT["Rose"]})
    S = M.SPOT["Sewing"]
    work = state in ("working", "stitch")
    lift = {"Needle": 0.0 if state == "stitch" else 0.22 if work else 0.30, "Lever": -0.12 if work else 0.10}
    for name in ("Needle", "Lever", "Wheel", "Spool"):
        x, y, z = S[name]
        T = M0 @ at((x, y, z + lift.get(name, 0)))
        if name == "Wheel":
            T = T @ Matrix.Rotation(math.radians(200 if work else 60), 4, "X")
        piece(name, T, {"Thread": market.TINT["Rose"]})
    if work:
        x, y, z = S["Cloth"]
        s = 0.0 if state == "stitch" else -0.3
        piece("Cloth", M0 @ at((x - s, y - M.seam(s), z)), {"Cloth": market.TINT["Rose"]})
        if state == "stitch":
            for q, tone in zip(M.STITCHES, ((0.34, 0.56, 0.30), (0.93, 0.62, 0.64), (0.93, 0.62, 0.64))):
                for r, h, rgb in ((0.13, 0.012, (0.99, 0.95, 0.88)), (0.095, 0.018, tone)):
                    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=M0 @ Vector((x - s + q, y - M.seam(s) + M.seam(q), z + 0.05)))
                    bpy.context.object.data.materials.append(flat("Mark", rgb))
    if state in ("loaded", "working", "stitch"):
        if state != "working":
            piece("Bundle", M0 @ at(S["Bundle"]), {"Cloth": market.TINT["Rose"]})
        for i, (name, tint) in enumerate(TWO if work else SIX):
            good(name, tint or "Rose", M0 @ at(S[f"Material{(5, 4)[i] if work else i + 1}"]), M.SIZE["Material"])
    if state in ("done", "huge"):
        for n in range(4):
            big = state == "huge" or n == 1
            plush(SHAPES[0] if state == "huge" else SHAPES[n % 3], M0 @ at(S[f"Output{n + 1}"], HUGE if big else 1.0))


def pieces(obj):
    got, layer = {}, obj.data.attributes[PIECE_LAYER].data
    for f in obj.data.polygons:
        got.setdefault(layer[f.index].value, []).append(f)
    out = []
    for fs in got.values():
        index = {}
        polys = [[index.setdefault(v, len(index)) for v in f.vertices] for f in fs]
        co = [obj.data.vertices[v].co.copy() for v in index]
        out.append((BVHTree.FromPolygons(co, polys), co, obj["lp_channels"][fs[0].material_index]))
    return out


def floating(obj, near=0.03):
    """Pieces that hang in the air: nothing that leads to the ground touches them."""
    parts = pieces(obj)
    lo = [[min(c[k] for c in co) - near for k in range(3)] for _, co, _ in parts]
    hi = [[max(c[k] for c in co) + near for k in range(3)] for _, co, _ in parts]
    meet = lambda i, j: all(lo[i][k] <= hi[j][k] and lo[j][k] <= hi[i][k] for k in range(3))

    def touch(i, j):
        a, b = parts[i], parts[j]
        if a[0].overlap(b[0]):
            return True
        return any(b[0].find_nearest(c, near)[0] is not None for c in a[1]) or any(a[0].find_nearest(c, near)[0] is not None for c in b[1])

    floor = min(q[2] for q in lo)
    todo = [i for i in range(len(parts)) if lo[i][2] < floor + 0.2]
    left = set(range(len(parts))) - set(todo)
    while todo:
        i = todo.pop()
        for j in [j for j in left if meet(i, j) and touch(i, j)]:
            left.discard(j)
            todo.append(j)
    return [(parts[i][2], tuple(round((lo[i][k] + hi[i][k]) / 2, 2) for k in range(3))) for i in sorted(left)]


def tree(obj):
    co = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(co, [tuple(f.vertices) for f in obj.data.polygons])


def check():
    bad = []
    objs = {}
    for name in M.PIECES:
        obj, rep = piece(name, Matrix.Identity(4))
        objs[name] = obj
        air = floating(obj) if name in ("Workbench", "Sewing") else []
        print("PIECE", name, rep["tris"], "of", M.BUDGET[name], rep["channels"], rep["lo"], rep["hi"], "in the air:", air or "nothing")
        bad += [f"{name}: {q}" for q in rep["problems"]] + [f"{name}: floating {q}" for q in air]
        if name in M.FOOTPRINT:
            w, d = M.FOOTPRINT[name]
            if rep["lo"][0] < -w / 2 - 0.01 or rep["hi"][0] > w / 2 + 0.01 or rep["lo"][1] < -d / 2 - 0.01 or rep["hi"][1] > d / 2 + 0.01:
                bad.append(f"{name} is wider than its footprint")
    bench_tree, sew_tree = tree(objs["Workbench"]), tree(objs["Sewing"])
    up = Matrix.Translation((0, 0, 0.03))
    for i in range(6):  # every ingredient on every pad of the tray, neighbours apart
        for g in market.GOODS if i in (0, 5) else ("Roll", "Fluff"):
            o = good(g, "Rose", up @ at(M.SPOT["Sewing"][f"Material{i + 1}"]), M.SIZE["Material"])
            if tree(o).overlap(sew_tree):
                bad.append(f"{g} cuts into Material{i + 1}")
            bpy.data.objects.remove(o, do_unlink=True)
    for zone, (a, c) in (("Basket", (M.OVAL[0] * 0.88, M.OVAL[1] * 0.88)), ("Mat", M.MAT_HALF)):  # basket and mat, one to six things
        for n, places in enumerate(M.LAYOUT[zone], 1):
            deep = (M.SHEET[1] + M.SHEET[3] + 0.2) / M.SHEET[0] if zone == "Mat" else 1
            for i, (x, y, w) in enumerate(places):
                d = w * deep
                out = max(abs(x) + w / 2 - a, abs(y) + d / 2 - c) if zone == "Mat" else math.hypot(x / (a - w * 0.42), y / max(0.01, c - w * 0.42)) - 1
                if out > 0.005:
                    bad.append(f"{zone} {n}: thing {i + 1} lies {out:.2f} outside")
                for u, v, k in places[:i]:
                    apart = max(abs(x - u) - (w + k) / 2, abs(y - v) - deep * (w + k) / 2) if zone == "Mat" else math.hypot(x - u, y - v) - 0.84 * (w + k) / 2
                    if apart < -0.005:
                        bad.append(f"{zone} {n}: thing {i + 1} lies on another ({apart:.2f})")
    here = []
    for shape in SHAPES:  # four Huge ones of the same design
        batch = [plush(shape, up @ at(M.SPOT["Sewing"][f"Output{n + 1}"], HUGE)) for n in range(4)]
        bpy.context.view_layer.update()
        print("HUGE", shape, [round(q, 2) for q in size_of(batch[0])], "room", M.SIZE["Output"])
        trees = [tree(o) for o in batch]
        for n, t in enumerate(trees):
            if t.overlap(sew_tree):
                bad.append(f"huge {shape} cuts into the station at Output{n + 1}")
        bad += [f"huge {shape}s {i + 1} and {j + 1} touch" for (i, p), (j, q) in itertools.combinations(enumerate(trees), 2) if p.overlap(q)]
        for o in batch:
            bpy.data.objects.remove(o, do_unlink=True)
    # Every moving part through its whole way. The needle bar runs in the head and the point in the
    # plate, the lever in its slot, so only what lies between those counts for them.
    # The reel's thread and the wheel's hub touch them on purpose. FEED: how far the cloth travels.
    ways = {"Needle": ([(0, 0, 0.30 * k / 4) for k in range(5)], (3.48, 4.0)), "Cloth": ([(x, -M.seam(-x), 0) for k in range(9) for x in (M.FEED[0] + (M.FEED[1] - M.FEED[0]) * k / 8,)], (0, 9))}
    faces = objs["Sewing"].data.polygons
    for name, (steps, (z0, z1)) in ways.items():
        for s in steps:
            objs[name].matrix_world = at(Vector(M.SPOT["Sewing"][name]) + Vector(s))
            hit = [tuple(round(c, 2) for c in faces[q].center) for _, q in tree(objs[name]).overlap(sew_tree) if z0 < faces[q].center.z < z1]
            if hit:
                bad.append(f"{name} at {s} touches the machine at {sorted(set(hit))[:3]}")
    print("CHECK", bad or "no problems")
    return bad


def rb(v):
    """A Blender place as Roblox numbers."""
    return [round(-v[0], 4) + 0.0, round(v[2], 4) + 0.0, round(v[1], 4) + 0.0]


def write_glb(path, names, make):
    """Every piece as one mesh per colour channel, "<Piece>_<Channel>", round the piece's own origin.
    make(name) -> object, report. Also used by scripts/retail.py."""
    parts, info, groups = [], {}, {}
    for group in names:
        obj, rep = make(group)
        groups[group] = {"tris": rep["tris"], "channels": list(obj["lp_channels"])}
        for i, ch in enumerate(obj["lp_channels"]):
            o = obj.copy()
            o.data = obj.data.copy()
            bpy.context.scene.collection.objects.link(o)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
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
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="NONE", export_cameras=False, export_lights=False, export_animations=False, export_extras=False)
    return info, groups


def export():
    path = os.path.join(ROOT, "exports", "glb", "cozy_bakery", "Machinery.glb")
    info, groups = write_glb(path, M.PIECES, lambda name: piece(name, Matrix.Identity(4)))
    side = {"name": "Machinery", "game": "cozy_bakery", "kind": "machinery", "sheet": "furniture", "glb": os.path.relpath(path, ROOT), "tints": M.TINT, "groups": groups, "meshes": info,
            "footprint": {n: list(q) for n, q in M.FOOTPRINT.items()}, "spots": {n: {k: rb(v) for k, v in q.items()} for n, q in M.SPOT.items()},
            "feed": [-q for q in M.FEED], "seam": {"high": -M.SEAM[0], "wave": M.SEAM[1], "stitches": [-q + 0.0 for q in M.STITCHES], "sway": M.SWAY},
            "layout": {z: [[[-x + 0.0, y, w] for x, y, w in places] for places in q] for z, q in M.LAYOUT.items()}, "sheet": list(M.SHEET), "room": {k: [v[0], v[2], v[1]] for k, v in M.SIZE.items()}, "view": {n: {"at": rb(q["at"]), "size": list(q["size"]), "pitch": q["pitch"]} for n, q in M.VIEW.items()},
            "solid": {n: [[*rb(c), s[0], s[2], s[1]] for c, s in q] for n, q in M.SOLID.items()}}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("EXPORT " + json.dumps({"kb": os.path.getsize(path) // 1024, "meshes": len(info), "tris": {g: q["tris"] for g, q in groups.items()}}))


def export_only(name):
    """One piece as a file of its own, exports/glb/cozy_bakery/Machinery-<name>.glb, when only that one changed;
    its new sizes go into the machines' sidecar as well."""
    root = os.path.join(ROOT, "exports", "glb", "cozy_bakery", "Machinery")
    info, groups = write_glb(f"{root}-{name}.glb", (name,), lambda n: piece(n, Matrix.Identity(4)))
    with open(root + ".json", encoding="utf-8") as f:
        side = json.load(f)
    side["meshes"].update(info)
    side["groups"].update(groups)
    with open(root + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("EXPORT " + json.dumps(info))


def closeup(name, ratio, lens):
    """The game's own close-up: looks down on the work surface from the front."""
    v = M.VIEW[{"bench": "Workbench", "sewing": "Sewing"}.get(name, name)]
    w, h = v["size"]
    half = 18 / lens  # a 36 mm wide sensor
    dist = max(w / 2 / half, h / 2 / (half / ratio)) + 1.0
    a = math.radians(v["pitch"])
    to = Vector(v["at"])
    return to + Vector((0, -math.cos(a), math.sin(a))) * dist, to


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--only", help="export just this piece")
    ap.add_argument("--parts", action="store_true", help="the same machines as plain parts, for trying them in Roblox")
    ap.add_argument("--out", default="machinery")
    ap.add_argument("--what", default="bench")
    ap.add_argument("--state", default="empty")
    ap.add_argument("--view", default="three")
    ap.add_argument("--px", type=int, default=1100)
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if a.parts:
        import machinery_parts
        return machinery_parts.write(ROOT)
    if a.only:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        return export_only(a.only)
    if a.check or a.export:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bad = check() if a.check else []
        if a.export:
            for o in list(bpy.data.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            export()
        sys.exit(1 if bad else 0)
    for shot in a.what.split(","):
        for state in a.state.split(","):
            for o in list(bpy.data.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            scene = bpy.context.scene
            light(scene, 2.3, 0.82)
            bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
            scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
            bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
            bpy.context.object.data.materials.append(flat("Floor", (0.62, 0.42, 0.24)))
            if shot == "bench":
                bench(state, Matrix.Identity(4))
            elif shot == "sewing":
                sewing(state, Matrix.Identity(4))
            else:  # as in the shop, seen from the front: the bench right of the station
                sewing({"six": "empty", "bundle": "loaded"}.get(state, state), Matrix.Translation((-4.9, 0, 0)))
                bench("six" if state in ("six", "working", "done") else "bundle", Matrix.Translation((4.85, 0, 0)))
            for o in scene.objects:
                if o.type == "MESH":
                    for m in o.data.materials:
                        if m:
                            m.use_backface_culling = True
            scene.view_layers[0].material_override = flat("Grey", (0.42, 0.42, 0.43)) if a.grey else None
            cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
            scene.collection.objects.link(cam)
            scene.camera = cam
            wide = {"bench": 7.6, "sewing": 13.0, "pair": 19.5}[shot]
            for v in a.view.split(","):
                ratio = 812 / 375 if v == "phone" else 1.45 if shot != "pair" else 2.0
                cam.data.lens = 36
                if v in ("close", "phone", "stitch"):
                    src, to = closeup("Stitch" if v == "stitch" else shot, ratio, cam.data.lens)
                else:
                    to = Vector(CENTER[shot])
                    side = abs(VIEWS[v][0]) > 0.9
                    d = Vector(VIEWS[v]).normalized()
                    src = to + d * ((9.5 if side else wide) * 1.12 + (3 if side else 0))
                cam.location = src
                cam.rotation_euler = (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
                scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / ratio)
                scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
                scene.render.filepath = os.path.abspath(f"{a.out}-{shot}-{state}{'-grey' if a.grey else ''}-{v}.jpg")
                bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
