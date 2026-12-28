"""Check, draw and export The Cozy Corner (architecture/cozy_corner.py), with real furniture inside.

    scripts/blender_queue.sh --python scripts/cozy_corner.py -- --shots outside,inside,grey
    ... --check      triangles, doorway, ways through the room, window panes; no picture
    ... --export     exports/glb/cozy_bakery/CozyCorner.glb and .json, for tools/cozy_corner_config.py

The arrangements come from the game's tools/showroom.json, sizes and surfaces of the pieces from their
exports, so the picture shows what the game will show. Prints BUILD <json>; exit 1 on a fault.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(HERE, "building.py"), encoding="utf-8").read()
exec(compile(source.rsplit("\nmain()", 1)[0], os.path.join(HERE, "building.py"), "exec"))  # its helpers, not its main

GAME = os.path.join(ROOT, "..", "worktrees", "cozy")
VIEWS = {  # camera, target, lens, width / height, picture, grey
    "outside": ((-21.0, -58.0, 17.0), (-2.2, -4.0, 10.6), 34, 1.4, "outside", False),
    "inside": ((9.6, -2.6, 8.2), (-9.0, -0.9, 1.6), 16, 1.45, "inside", False),
    "grey": ((-21.0, -58.0, 17.0), (-2.2, -4.0, 10.6), 34, 1.4, "grey", True),
    "eye": ((0.0, -46.0, 5.2), (0.0, 0.0, 8.6), 32, 1.3, "eye", False),
    "back": ((26.0, 34.0, 17.0), (0.0, 0.0, 8.0), 32, 1.4, "back", False),
    "room": ((0.8, -12.8, 7.4), (0.0, 6.0, 3.4), 17, 1.45, "room", False),
}


def furniture(mod):
    """Every piece of the arrangements at its place in the room."""
    out = []
    with open(os.path.join(GAME, "tools", "showroom.json"), encoding="utf-8") as f:
        spots = json.load(f)["spots"]
    config = open(os.path.join(GAME, "src", "shared", "Config", "Furniture.luau"), encoding="utf-8").read()
    sides = {}
    for path in [os.path.join(GAME, "tools", "furniture", n) for n in os.listdir(os.path.join(GAME, "tools", "furniture"))]:
        with open(path, encoding="utf-8") as f:
            sides |= {p["id"]: p["side"] for p in json.load(f)["pieces"]}
    for spot, (sx, sy) in zip(spots, mod.SPOTS):
        at = {}
        for piece in spot["pieces"]:
            item = piece["item"]
            row = re.search(rf"\n\t{item} = \{{(.*?)\n\t\}},", config, re.S)[1]
            with open(os.path.join(ROOT, "exports", "glb", "cozy_bakery", sides.get(item, f"Furn{item}_1") + ".json"), encoding="utf-8") as f:
                side = json.load(f)
            turn = math.radians(90 * piece["turn"])
            m = Matrix.Translation((-piece["x"], piece["z"], 0)) @ Matrix.Rotation(turn, 4, "Z")
            if "on" in piece:
                host, top = at[piece["on"]]
                m = host @ Matrix.Translation((0, 0, top)) @ m
            else:
                m = Matrix.Translation((sx, sy, 0)) @ m
            at[item] = (m, max([q[2] for q in side["physics"]["surfaces"]], default=0))
            paint = {k: piece.get(k) or (re.search(rf'\n\t\t{k} = "(\w+)"', row) or [0, None])[1] for k in ("primary", "accent")}
            out.append((side["recipe"], m, paint))
    return out


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="outside")
    ap.add_argument("--px", type=int, default=1100)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--out", default="references/cozy-corner")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene, 2.3, 0.82)
    spec = importlib.util.spec_from_file_location("cozy_corner", os.path.join(ROOT, "architecture", "cozy_corner.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    glass = []
    made = mod.build("cozy", glass)
    reports = [r for _, r in made.values()]
    trees = {n: BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons]) for n, (o, _) in made.items() if n != "InsidePlanks"}
    high = (0.4, 2.0, 3.5, 5.0)
    fault = [f"{r['name']}: {q}" for r in reports for q in r["problems"]]
    fault += [f"doorway: {h}" for x in (-4.3, 0, 4.3) for h in blocked(trees, (x, -19), (x, -11), 0.0, (0.4, 3, 6, 9))][:3]
    fault += [f"way {k}: {h}" for k, v in mod.ROUTES.items() for p, q in zip(v, v[1:]) for h in blocked(trees, p, q, 1.5, high)][:6]
    for x, y, z, sx, _, sz, yaw in glass:  # a pane must be glass alone
        turn = Matrix.Rotation(math.radians(yaw), 3, "Z")
        for way in (-1, 1):
            start, d = Vector((x, y, z - 0.1 * sz)) + turn @ Vector((0.08 * sx, -1.2 * way, 0)), turn @ Vector((0, way, 0))
            fault += [f"window at {round(x, 1), round(y, 1), round(z, 1)} blocked by {n}" for n, t in trees.items() if n != "Garden" and t.ray_cast(start, d, 2.4)[0] is not None]
    # From anywhere in the room one sees no back of a face: the camera may stand there.
    open_ = {}
    for eye in [Vector((x, y, z)) for x in (-12, 0, 12) for y in (-11, 0, 11.5) for z in (4.8, 9.5)]:
        for i in range(900):
            t, u = i * 2.39996, 1 - 2 * (i + 0.5) / 900
            d = Vector((math.cos(t) * math.sqrt(1 - u * u), math.sin(t) * math.sqrt(1 - u * u), u))
            hit = min(((h[3], n, h[1], h[0]) for n, t2 in trees.items() if (h := t2.ray_cast(eye, d, 60))[0] is not None), key=lambda h: h[0], default=None)
            if hit and hit[2].dot(d) > 0.02:
                open_.setdefault((hit[1], tuple(round(v / 2) * 2 for v in hit[3])), []).append(1)
            elif hit is None and (eye + d * min((math.copysign(side, q) - e) / q for e, q, side in ((eye.x, d.x, 15), (eye.y, d.y, 14)) if abs(q) > 1e-6)).z > 10:  # not through door or window
                open_.setdefault(("sky", tuple(round(v / 3) * 3 for v in eye + d * 12)), []).append(1)
    fault += [f"seen from behind: {k[0]} near {k[1]}, {len(v)}x" for k, v in sorted(open_.items(), key=lambda q: -len(q[1]))[:8] if len(v) > 2]
    lo, hi = [[fn(v.co[i] for n, (o, _) in made.items() if n != "Garden" for v in o.data.vertices) for i in range(3)] for fn in (min, max)]
    print("BUILD " + json.dumps({"tris": {r["name"]: r["tris"] for r in reports}, "all": sum(r["tris"] for r in reports), "meshes": sum(len(r["channels"]) for r in reports), "from": [round(q, 1) for q in lo], "to": [round(q, 1) for q in hi], "faults": fault}))
    if a.export:
        mod.OPEN, mod.RAIL, mod.LEAF = mod.SIGN, (0, 0), (0, 0, 0, 0)  # building.py asks for them; this shop has no doors
        export("cozy_corner", "cozy", mod, made, glass)
        path = os.path.join(ROOT, "exports", "glb", "cozy_bakery", "CozyCorner.json")
        with open(path, encoding="utf-8") as f:
            side = json.load(f)
        del side["open"], side["door"]
        rb = lambda x, y, z=0.0: [round(-x, 3) + 0.0, z, round(y, 3)]
        x, y, w, d, h = mod.COUNTER
        side["room"] = {"width": mod.W, "depth": mod.D, "wall": mod.T, "height": mod.H, "door": mod.DOOR}
        side["bounds"] = {"x0": round(-hi[0], 2), "x1": round(-lo[0], 2), "z0": round(lo[1], 2), "z1": round(hi[1], 2), "top": round(hi[2], 2)}
        side["path"] = {"half": mod.PATH[0], "end": mod.PATH[2]}
        side["counter"] = {"at": rb(x, y, h), "size": [w, h, d]}
        side["keeper"] = rb(*mod.KEEPER)
        side["spots"] = [rb(*q) for q in mod.SPOTS]
        side["spot"] = mod.SPOT
        side["lamps"] = [rb(xx, yy, round(mod.H - 2.4, 2)) for yy in (-6.6, 5.6) for xx in (-9.4, 9.4)] + [rb(q[0], q[1], 9.0) for q in mod.LAMPS]
        side["roof"] = [[n, [round(q, 3) for q in s], [round(q, 3) for q in c], round(r, 4)] for n, s, c, r in mod.solid_roof()]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(side, f, indent=1)
    if a.check or a.export:
        sys.exit(1 if fault else 0)
    for o, _ in made.values():
        for m in o.data.materials:
            m.use_backface_culling = True
        if o.name not in scene.collection.all_objects:
            scene.collection.objects.link(o)
    windows = panes(glass)
    for i, (name, m, paint) in enumerate(furniture(mod)):
        rep = lp.recipe(name, seed=1, game="cozy_bakery", **{k: v for k, v in paint.items() if v})
        o = bpy.data.objects[rep["name"]]
        o.matrix_world = m @ o.matrix_world
        o.name = f"Piece_{i}"
        o.data.name = o.name
    keeper = lp.recipe("plush_walk_fox", seed=1, game="cozy_bakery")
    o = bpy.data.objects[keeper["name"]]
    o.matrix_world = Matrix.Translation(mod.KEEPER) @ Matrix.Scale(1.7, 4) @ o.matrix_world
    t = bpy.data.curves.new("Name", "FONT")
    t.body, t.size, t.align_x, t.align_y, t.extrude = "The Cozy Corner", 1.12, "CENTER", "CENTER", 0.01
    font = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"  # only for the picture; the game writes in Fredoka
    if os.path.exists(font):
        t.font = bpy.data.fonts.load(font)
    ink = bpy.data.materials.new("Ink")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.98, 0.92, 0.80, 1)
    t.materials.append(ink)
    words = bpy.data.objects.new("Name", t)
    words.location, words.rotation_euler = mod.SIGN["at"], (math.radians(90), 0, 0)
    scene.collection.objects.link(words)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.06))
    g = bpy.data.materials.new("Ground")
    g.use_nodes = True
    g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.52, 0.19, 1)
    g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    bpy.context.object.data.materials.append(g)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.data.lights["Sun"].color = (1.0, 0.95, 0.86)
    lamp = bpy.data.lights.new("Room", "AREA")  # the pendant lamps' light, for the views indoors
    lamp.energy, lamp.size, lamp.color = 900, 14, (1.0, 0.90, 0.76)
    room = bpy.data.objects.new("Room", lamp)
    room.location = (0, 0, 10.6)
    scene.collection.objects.link(room)
    grey = bpy.data.materials.new("Grey")
    grey.use_nodes = True
    q = grey.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (0.42, 0.42, 0.43, 1), 1
    for shot in a.shots.split(","):
        src, to, lens, ratio, title, plain = VIEWS[shot]
        look_at(scene, src, to, lens)
        scene.view_layers[0].material_override = grey if plain else None
        for o in windows:
            o.hide_render = plain
        scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / ratio)
        scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 90
        scene.render.filepath = os.path.abspath(f"{a.out}-{title}.jpg")
        bpy.ops.render.render(write_still=True)
    sys.exit(1 if fault else 0)


run()
