"""Draw the market from architecture/market.py (stands) and garden.py (the ground between).

    scripts/blender_queue.sh --python scripts/market.py -- --out PREFIX --what cotton,rainbow,specialty,dreamy,locked,plan,garden,arrive,heart,rainbowroom,dreamyroom [--px 1100] [--grey] [--behind] [--near] [--below]
    ... --view front,left,right,back,over,counter,inside,rack,side,tomato,seat    one picture a side, see CLOSE
    scripts/blender_queue.sh --python scripts/market.py -- --check | --inspect --what cotton,... | --export | --layout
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
import garden  # noqa: E402
import market  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import lowpoly as lp  # noqa: E402
from lowpoly import architecture as arch  # noqa: E402
from lowpoly import furnish  # noqa: E402
from lowpoly.prop import PIECE_LAYER  # noqa: E402

FONT = "/Applications/RobloxStudio.app/Contents/Resources/content/fonts/FredokaOne-Regular.ttf"
VIEW = {"cotton": ((12.5, -27.0, 9.5), (0.2, 0, 6.6)), "rainbow": ((-12.5, -27.0, 9.0), (0, 0, 6.6)), "specialty": ((12.0, -28.0, 9.5), (0, 0, 6.8)), "dreamy": ((-12.5, -31.0, 9.0), (0, 0, 8.2)), "locked": ((-9.0, -31.0, 8.5), (0, 0, 6.6))}
PLOTS = ((24, 48), (-24, 48))  # the shops


GARDEN = {  # camera, target, shape, lens
    "plan": ((0, -9.99, 200), (0, -10, 0), 0.92, 0),
    "garden": ((3, 50, 40), (0, -20, 0), 1.75, 26),
    "arrive": ((0, 14, 8.5), (0, -16, 3.5), 1.75, 22),
    "heart": ((3, -12, 8), (-7, -40, 3.0), 1.75, 24),
    "rainbowroom": ((4, -29, 7.5), (22, -41, 4.0), 1.75, 24),
    "dreamyroom": ((-6, -23, 7.5), (-30, -23, 4.5), 1.75, 24),
}


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    q = m.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (*rgb, 1), 1
    return m


def words(text, M):
    for body, at, size, ch in text:
        t = bpy.data.curves.new("Word", "FONT")
        t.body, t.size, t.align_x, t.align_y, t.extrude = body, size, "CENTER", "CENTER", 0.01
        if os.path.exists(FONT):
            t.font = bpy.data.fonts.load(FONT, check_existing=True)
        h = market.TINT[ch] if ch != "Dark" else "#634A3B"
        t.materials.append(flat("Ink" + ch, [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]))
        o = bpy.data.objects.new("Word", t)
        o.matrix_world = M @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(90), 4, "X")
        bpy.context.scene.collection.objects.link(o)


def guest(name, at, yaw, **k):
    rep = lp.recipe(name, seed=1, game="cozy_bakery", **k)
    o = bpy.data.objects[rep["name"]]
    o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world
    o.name = o.data.name = f"Guest_{len(bpy.data.objects)}"


def ground_words(body, x, y, size, ch="Dark", z=0.2, turn=180):
    words([(body, (0, 0, 0), size, ch)], Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X"))


def shelve(name, M):
    """The goods of a sample rotation on a stand's display places."""
    for i, ((good, tint), (x, y, z, turn, k)) in enumerate(zip(market.SAMPLE.get(name, ()), market.DISPLAY[name])):
        b = arch.Build(f"Good_{name}_{i}", {**market.TINT, "Cloth": market.TINT[tint or "Rose"]}, seed=3)
        market.good(b, good)
        obj, rep = b.finish()
        obj.matrix_world = M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(k, 4)


def place(obj, tints, M):
    """A copy of a piece in its own colours."""
    o = obj.copy()
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = M
    o.hide_render = False
    for slot, ch in zip(o.material_slots, obj["lp_channels"]):
        if tints.get(ch):
            slot.link = "OBJECT"
            slot.material = furnish.material(Sheet.sheet, ch, tints[ch])
    return o


class Sheet:
    sheet = None


def whole(plan, shut=()):
    """The garden with its stands, as WorldBuilder lays it out. shut: rooms still closed."""
    tris, made = 0, {}
    Sheet.sheet = arch.Build("Sheet", garden.TINT).sheet
    for piece, x, y, yaw, k, tints, where in garden.layout():
        if piece not in made:
            obj, rep = garden.build(piece)
            obj.hide_render = True
            made[piece] = (obj, rep["tris"])
            print("PIECE", piece, rep["tris"], rep["problems"])
        tris += made[piece][1]
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(k, 4)
        place(made[piece][0], tints, M)
        if piece == "Gate":
            words([(market.NAMES[where], garden.SIGN["Gate"]["at"], 0.78, "Dark")], M)
            if where in shut:
                obj, _ = garden.build("Lock")
                obj.matrix_world = M
                n = market.LOCK[where]
                words([("Discover", (0, -0.31, 3.52), 0.56, "Dark"), (f"{n} Plushies", (0, -0.31, 2.95), 0.74, "Dark"), ("to Unlock", (0, -0.31, 2.38), 0.56, "Dark")], M)
    for name, (x, y, yaw) in garden.STAND.items():
        obj, rep, text = market.build(name)
        tris += rep["tris"]
        obj.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        words(text, obj.matrix_world)
        shelve(name, obj.matrix_world)
        attendant(name, obj.matrix_world)
    b = arch.Build("Shops", {**garden.TINT, "Roof": "#C96F5F", "Wall": "#F4E3C1"}, seed=4)
    b.use("Path").paving(-48, 48, 15, 21, cell=2.6)
    for px, py in PLOTS:  # the approved shops, only as blocks
        b.use("Wall").p.box((36, 30, 1 if plan else 11), (px, py, 0), color="")
        b.tone(0.9)
        b.use("Roof").p.box((38, 32, 0.3), (px, py, 1 if plan else 11), color="")
        b.tone(0.8)
        b.use("Path").p.box((36, 12, 0.04), (px, py - 21, 0), color="")
        b.tone(0.9)
    b.finish(60000)
    print("GARDEN", tris, "triangles", len(garden.layout()), "pieces")


def attendant(name, M):
    x, y, h, animal, k = market.ATTEND[name]
    guest("plush_walk_" + animal.lower(), (0, 0, 0), 0)
    o = bpy.data.objects[f"Guest_{len(bpy.data.objects)}"]
    o.matrix_world = M @ Matrix.Translation((x, y, h + 0.08)) @ Matrix.Scale(k, 4) @ o.matrix_world


GROUPS = {**{n.capitalize(): ("stand", n) for n in market.STANDS}, **{n: ("good", n) for n in market.GOODS}, **{n: ("piece", n) for n in garden.PIECES}}
import sugar  # noqa: E402  the fifth stand; added after GROUPS, so the approved market's export stays as it is

sugar.register(market)
import cart  # noqa: E402  the Flower Cart on the hill

cart.register(market)
import woodland  # noqa: E402  the Woodland Stall on the hilltop

woodland.register(market)
OWN = {"sugar": sugar, "cart": cart, "woodland": woodland}  # stands with a file of their own
VIEW["sugar"] = ((12.5, -29.0, 9.5), (0, 0, 6.8))
VIEW["cart"] = ((12.5, -29.0, 9.5), (0, 0, 6.6))
VIEW["woodland"] = ((12.5, -30.0, 9.5), (0, 0, 6.4))
MORE = {k: {k.capitalize(): ("stand", k), **{n: ("good", n) for n in q.GOODS}} for k, q in OWN.items()}
FILE = {"sugar": "SugarStitch", "cart": "FlowerCart", "woodland": "WoodlandStall"}


def made(group):
    kind, n = GROUPS.get(group) or next(q[group] for q in MORE.values() if group in q)
    if kind == "stand":
        return market.build(n)[:2]
    if kind == "piece":
        return garden.build(n)
    b = arch.Build(n, {**garden.TINT, **next((q.TINT for q in OWN.values() if n in q.GOODS), {})}, seed=3)
    market.good(b, n)
    return b.finish()


def inside(p, box, grow):
    (cx, cy, cz), (sx, sy, sz) = box
    return abs(p[0] - cx) < sx / 2 + grow and abs(p[1] - cy) < sy / 2 + grow and p[2] < cz + sz / 2 + grow


def check():
    """Everything a player could walk through, and whether every counter can be reached."""
    bad = []
    for group, (kind, n) in GROUPS.items():
        obj, rep = made(group)
        bad += [f"{group}: {q}" for q in rep["problems"]]
        boxes = market.SOLID[n] if kind == "stand" else garden.SOLID.get(n, ())
        if kind == "good" or n in ("Paths", "Meadow", "Lavender", "Lock"):
            continue
        loose = {}
        for v in obj.data.vertices:
            if 0.7 < v.co.z < 5.0 and not any(inside(v.co, q, 0.45) for q in boxes if q[1][2] > 0.5):
                k = tuple(round(c) for c in v.co)
                loose[k] = loose.get(k, 0) + 1
        print("COLLISION", group, rep["tris"], "triangles", len(boxes), "boxes, outside them:", sorted(loose.items(), key=lambda q: -q[1])[:8])
        bpy.data.objects.remove(obj, do_unlink=True)
    # Walk on a grid of half studs with the width of an avatar.
    solid = []
    for piece, x, y, yaw, k, _, _ in garden.layout():
        solid += [(x, y, yaw, k, q) for q in garden.SOLID.get(piece, ())]
    for n, (x, y, yaw) in garden.STAND.items():
        solid += [(x, y, yaw, 1, q) for q in market.SOLID[n] if q[1][2] > 0.5]
    shut = [(*garden.GATE[n], 1, garden.CLOSED) for n in market.LOCK]
    for closed in (True, False):
        block = set()
        for x, y, yaw, k, ((cx, cy, cz), (sx, sy, sz)) in solid + (shut if closed else []):
            if (cz - sz / 2) * k > 5:
                continue
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            r = k * math.hypot(cx, cy) + k * math.hypot(sx, sy) / 2 + 1.1
            for i in range(math.floor((x - r) * 2), math.ceil((x + r) * 2) + 1):
                for j in range(math.floor((y - r) * 2), math.ceil((y + r) * 2) + 1):
                    dx, dy = i / 2 - x, j / 2 - y
                    if abs((dx * c + dy * s) / k - cx) < sx / 2 + 1.0 / k and abs((-dx * s + dy * c) / k - cy) < sy / 2 + 1.0 / k:
                        block.add((i, j))
        start = (0, 36)
        seen, todo = {start: 0}, [start]
        for p in todo:
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (p[0] + d[0], p[1] + d[1])
                if q not in seen and q not in block and abs(q[0]) < 130 and -160 < q[1] < 40:
                    seen[q] = seen[p] + 0.5
                    todo.append(q)
        for n, (x, y, yaw) in garden.STAND.items():
            f = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))))
            goal = (round((x + f.x * market.COUNTER * 1.35) * 2), round((y + f.y * market.COUNTER * 1.35) * 2))
            print("WALK", "closed" if closed else "open", n, seen.get(goal, "no way"))
            if (goal in seen) != (not closed or n not in market.LOCK):
                bad.append(f"way to {n} with gates {'closed' if closed else 'open'}")
        print("SPAWN free", (0, -12) not in block)
    print("CHECK", bad or "no problems")
    return bad


def pieces(obj):
    """Vertices and polygons of every separately built piece."""
    got, layer = {}, obj.data.attributes[PIECE_LAYER].data
    names = obj["lp_channels"]
    for f in obj.data.polygons:
        got.setdefault(layer[f.index].value, []).append(f)
    out = []
    for fs in got.values():
        index = {}
        polys = [[index.setdefault(v, len(index)) for v in f.vertices] for f in fs]
        co = [obj.data.vertices[v].co.copy() for v in index]
        out.append((BVHTree.FromPolygons(co, polys), co, names[fs[0].material_index]))
    return out


def loose(obj, near=0.03):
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
    todo = [i for i in range(len(parts)) if lo[i][2] < floor + 0.45]
    left = set(range(len(parts))) - set(todo)
    while todo:
        i = todo.pop()
        for j in [j for j in left if meet(i, j) and touch(i, j)]:
            left.discard(j)
            todo.append(j)
    return [(parts[i][2], tuple(round((lo[i][k] + hi[i][k]) / 2, 2) for k in range(3))) for i in sorted(left)]


def displays(name, obj):
    """As many display places as the stand sells ingredients, and room on each for every one there is."""
    bad, spots = [], market.DISPLAY[name]
    if len(spots) != {"rainbow": 4, "sugar": 3, "cart": 3, "woodland": 3}.get(name, 2):
        bad.append(f"{len(spots)} display places")
    tree = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    trees = []
    for x, y, z, turn, k in spots:
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(k, 4)
        here = []
        for n in (OWN[name].GOODS if name in OWN else market.GOODS):
            g, _ = made(n)
            co = [M @ v.co for v in g.data.vertices]
            low = min(c.z for c in co) - z
            if abs(low) > 0.02:
                bad.append(f"{n} stands {low:.3f} off its place")
            polys = [tuple(f.vertices) for f in g.data.polygons]
            here.append((n, BVHTree.FromPolygons(co, polys)))
            if BVHTree.FromPolygons([c + Vector((0, 0, 0.03)) for c in co], polys).overlap(tree):
                bad.append(f"{n} cuts into {name} at {x:.2f}, {y:.2f}")
            bpy.data.objects.remove(g, do_unlink=True)
        trees.append(here)
    for one, two in itertools.combinations(trees, 2):
        bad += [f"{a} and {b} touch" for a, p in one for b, q in two if p.overlap(q)]
    return bad


def inspect(only):
    bad = []
    for name in only:
        obj, rep, _ = market.build(name)
        air, wrong = loose(obj), displays(name, obj)
        print("INSPECT", name, rep["tris"], "triangles, in the air:", air or "nothing", "displays:", wrong or "fine")
        bad += [*rep["problems"], *air, *wrong]
        bpy.data.objects.remove(obj, do_unlink=True)
    for n in (OWN[only[0]].GOODS if only[0] in OWN and len(only) == 1 else market.GOODS):
        obj, rep = made(n)
        air = loose(obj)
        print("GOOD", n, rep["tris"], "in the air:", air or "nothing")
        bad += air
    return bad


CLOSE = {  # what the eye should rest on: camera, target, lens
    "front": ((0, -24, 5.5), (0, 0, 6.2), 34), "left": ((-24, -5, 7), (0, 0, 6), 34), "right": ((24, -5, 7), (0, 0, 6), 34), "back": ((4, 25, 8), (0, 0, 6), 34),
    "over": ((0, -13, 27), (0, 0, 4), 34), "counter": ((1.8, -10.5, 6.3), (0, -2.6, 3.8), 34), "inside": ((3.5, 1.6, 5.2), (-1.5, -3.2, 3.4), 24),
    "rack": ((1.6, -4.6, 6.6), (0.2, 2.6, 6.3), 30), "side": ((-6.6, 0.4, 7.0), (0.4, 2.7, 6.4), 40), "tomato": ((3.4, -9.4, 15.2), (0, -0.3, 12.3), 46), "seat": ((-5.6, -7.0, 11.9), (0, -0.3, 11.8), 46), "vault": ((2.5, -1.0, 4.6), (-6.0, 1.6, 7.6), 24), "left_show": ((-2.4, -8.2, 4.9), (-1.0, -2.6, 3.9), 40),
    # from high up on three sides: what pokes through a roof shows only here
    "high_left": ((-17, -9, 19), (0, 0, 8), 34), "high_right": ((17, -9, 19), (0, 0, 8), 34), "high_back": ((3, 19, 19), (0, 0, 8), 34),
}


def rows():
    """The layout in Roblox's directions, for the sidecar."""
    return [[p, round(-x, 4) + 0.0, round(y, 4) + 0.0, yaw, k, t, w] for p, x, y, yaw, k, t, w in garden.layout()]


def relayout():
    """Pieces moved, meshes unchanged: only the sidecar is written, nothing needs uploading."""
    path = os.path.join(ROOT, "exports", "glb", "cozy_bakery", "MarketGarden.json")
    with open(path, encoding="utf-8") as f:
        side = json.load(f)
    old, side["layout"] = side["layout"], json.loads(json.dumps(rows()))
    side["tints"] = {**garden.TINT}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("LAYOUT", len(side["layout"]), "pieces,", sum(r not in old for r in side["layout"]), "moved")


def export(only=""):
    """One GLB: a mesh <Group>_<Channel> each, every group at its own origin. only: one stand of MORE, in its own file."""
    folder = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
    path = os.path.join(folder, FILE[only] + ".glb" if only else "MarketGarden.glb")
    rb = lambda v: [round(-v[0], 4) + 0.0, round(v[2], 4) + 0.0, round(v[1], 4) + 0.0]
    boxes = lambda items: [[*rb(c), s[0], s[2], s[1]] for c, s in items]
    parts, info, groups = [], {}, {}
    for group in MORE[only] if only else GROUPS:
        obj, rep = made(group)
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
    names = {o.name for o in parts}
    for o in parts:
        bpy.data.objects.remove(o, do_unlink=True)
    before, back = set(bpy.data.objects), {}
    bpy.ops.import_scene.gltf(filepath=path)
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            back[o.name.split(".")[0]] = len(o.data.loop_triangles)
    wrong = sorted(names ^ set(back)) + [n for n in names & set(back) if back[n] != info[n]["tris"]]
    if only:
        ax, ay, ah, animal, k = market.ATTEND.get(only, (0, 0, 0, None, 1))  # the hill's gate has nobody
        at, half = market.SIGN[only]
        side = {"name": market.NAMES[only], "tints": {**market.TINT}, "groups": groups, "meshes": info, "solid": boxes(market.SOLID[only]), "counter": rb((0, -market.COUNTER, 0)), "display": [[*rb((dx, dy, dz)), turn, q] for dx, dy, dz, turn, q in market.DISPLAY.get(only, ())],
                "attendant": {"at": rb((ax, ay, ah + 0.08)), "animal": animal, "scale": k}, "sign": {"at": rb(at), "size": [2 * half - 1.1, 1.1], "ink": "FCF5E6"}}
        with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
            json.dump(side, f, indent=1)
        print("EXPORT", len(info), "meshes", sum(i["tris"] for i in info.values()), "triangles, round trip", wrong or "same")
        return wrong
    layout = rows()
    stands = {}
    for n, (x, y, yaw) in garden.STAND.items():
        ax, ay, ah, animal, k = market.ATTEND[n]
        at, half = market.SIGN[n]
        stands[n] = {"at": rb((x, y, 0))[::2], "yaw": round(yaw % 360, 3), "gate": [*rb((*garden.GATE[n][:2], 0))[::2], round(garden.GATE[n][2] % 360, 3)], "solid": boxes(market.SOLID[n]), "counter": rb((0, -market.COUNTER, 0)),
                     "display": [[*rb((dx, dy, dz)), turn, s] for dx, dy, dz, turn, s in market.DISPLAY[n]], "attendant": {"at": rb((ax, ay, ah + 0.08)), "animal": animal, "scale": k}, "sign": {"at": rb(at), "size": [2 * half - 1.1, 1.1], "ink": "FCF5E6" if n != "rainbow" else "634A3B"}}
    side = {"name": "MarketGarden", "game": "cozy_bakery", "kind": "market", "sheet": "furniture", "glb": os.path.relpath(path, ROOT), "tints": {**garden.TINT}, "groups": groups, "meshes": info, "layout": layout, "stands": stands,
            "solid": {n: boxes(q) for n, q in garden.SOLID.items()}, "closed": boxes([garden.CLOSED])[0], "signs": {n: {"at": rb(q["at"]), "size": list(q["size"])} for n, q in garden.SIGN.items()}}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("EXPORT " + json.dumps({"kb": os.path.getsize(path) // 1024, "meshes": len(info), "tris": sum(i["tris"] for i in info.values()), "biggest": max((i["tris"], n) for n, i in info.items()), "round_trip": wrong or "same"}))
    return wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="collision boxes against the meshes, ways to every counter")
    ap.add_argument("--inspect", action="store_true", help="pieces in the air, room on the display places; of the stands in --what")
    ap.add_argument("--view", default="", help="look from these sides instead: " + ",".join(CLOSE))
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--only", default="", help="with --export: one stand of MORE (sugar) in its own file")
    ap.add_argument("--layout", action="store_true", help="only rewrite where the pieces stand, in the sidecar")
    ap.add_argument("--out", default="market")
    ap.add_argument("--what", default="cotton")
    ap.add_argument("--px", type=int, default=1100)
    ap.add_argument("--behind", action="store_true", help="look at the stand from its back")
    ap.add_argument("--below", action="store_true", help="up under the roof, as a short player looks")
    ap.add_argument("--near", action="store_true", help="only the goods, close")
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if a.layout:
        return relayout()
    if a.inspect:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        sys.exit(1 if inspect(a.what.split(",")) else 0)
    if a.check or a.export:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        sys.exit(1 if (a.check and check()) or (a.export and export(a.only)) else 0)
    for shot in a.what.split(","):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        scene = bpy.context.scene
        light(scene, 2.3, 0.82)
        bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
        bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, -0.12))
        bpy.context.object.data.materials.append(flat("Ground", (0.36, 0.52, 0.19)))
        ratio, lens = 1.12, 36
        if shot in GARDEN:
            whole(shot == "plan", () if shot in ("plan", "rainbowroom") else ("rainbow", "specialty", "dreamy"))
            src, to, ratio, lens = GARDEN[shot]
            if shot != "plan":
                guest("plush_walk_bear", (1.5, -8, 0), 20)
                guest("plush_walk_rabbit", (17, -12, 0), 110)
                guest("plush_walk_fox", (-6.0, -21, 0), 40)
            else:
                for body, at, size in (("Your shop", PLOTS[0], 3.4), ("Neighbor's shop", PLOTS[1], 3.4)):
                    ground_words(body, *at, size, "Trim", z=1.6)
        else:
            name = "specialty" if shot == "locked" else shot
            obj, rep, text = market.build(name, shot == "locked")
            words(text, Matrix.Identity(4))
            shelve(name, Matrix.Identity(4))
            attendant(name, Matrix.Identity(4))
            print("STAND", name, rep["tris"], "triangles", rep["problems"])
            b = arch.Build("Paving", {"Path": "#D9CBB4", "Grout": "#B9A88F"}, seed=2)
            b.use("Grout").ground(-13, 13, -14, 8, z=-0.05, tone=0.6)
            b.use("Path").paving(-13, 13, -14, 8, cell=2.6)
            b.finish()
            s = 1 if VIEW[shot][0][0] > 0 else -1
            guest("plush_walk_bear", (s * 4.6 if shot != "locked" else 6.2, -9.4, 0), s * 20)
            if shot != "locked":
                guest("plush_walk_rabbit", (-s * 5.0, -9.0, 0), 160)
            src, to = VIEW[shot]
            if a.near:
                src, to, lens = (src[0] * 0.45, -19, 6.2), (0, 0, 4.4), 48
            if a.below:
                src, to, lens = (-1.2, -7.6, 3.0), (0.6, 0, 8.6), 24
            if a.behind:
                src = (-src[0], -src[1] - 4, src[2])
        for o in scene.objects:
            if o.type == "MESH":
                for m in o.data.materials:
                    if m:
                        m.use_backface_culling = True
        if a.grey:
            m = flat("Grey", (0.42, 0.42, 0.43))
            scene.view_layers[0].material_override = m
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        cam.data.clip_end, cam.location = 400, src
        if lens:
            cam.data.lens = lens
        else:  # the plan is drawn without perspective
            cam.data.type, cam.data.ortho_scale = "ORTHO", 142
        cam.rotation_euler = (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
        if not lens:
            cam.rotation_euler = (0, 0, math.pi)  # the shops at the bottom, as a player faces the market
        scene.collection.objects.link(cam)
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / ratio)
        scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
        scene.render.filepath = os.path.abspath(f"{a.out}-{shot}{'-grey' if a.grey else ''}{'-behind' if a.behind else ''}{'-near' if a.near else ''}{'-below' if a.below else ''}.jpg")
        if a.view:
            kind = scene.render.filepath
            for v in a.view.split(","):
                src, to, cam.data.lens = CLOSE[v]
                cam.location = src
                cam.rotation_euler = (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
                scene.render.filepath = kind[:-4] + f"-{v}.jpg"
                bpy.ops.render.render(write_still=True)
        else:
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
