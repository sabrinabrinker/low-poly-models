"""Check, draw and export Petal & Pine (architecture/petal_pine.py): scripts/cozy_corner.py with other
names and measures. Same arguments: --shots outside,inside,back,side,eye,room,high | --check | --export

    scripts/blender_queue.sh --python scripts/petal_pine.py -- --shots outside,side

Rooms, plants and approved furniture come from architecture/petal_rooms.py. More views: arch, hall, hall2, left, right, till, side, high, far, door.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(HERE, "cozy_corner.py"), encoding="utf-8").read()


def swap(a, b):
    global text
    assert a in text, a
    text = text.replace(a, b)


swap('"architecture", "cozy_corner.py"', '"architecture", "petal_pine.py"')
swap('mod.build("cozy", glass)', 'mod.build("petal", glass)')
swap('export("cozy_corner", "cozy"', 'export("petal_pine", "petal"')
swap("CozyCorner.json", "PetalPine.json")
swap('default="references/cozy-corner"', 'default="references/petal-pine"')
swap('"The Cozy Corner", 1.12', '"Petal & Pine", 1.2')
swap("in enumerate(furniture(mod))", "in enumerate(pieces(mod))")
swap("windows = panes(glass)", "windows = panes(glass + mod.rooms.GREEN) + sloped(mod)")
swap('[rb(xx, yy, round(mod.H - 2.4, 2)) for yy in (-6.6, 5.6) for xx in (-9.4, 9.4)] + [rb(q[0], q[1], 9.0) for q in mod.LAMPS]', '[rb(*q) for q in mod.BOWL]')
swap('    reports = [r for _, r in made.values()]', """    kit = mod.rooms.kit("petal")
    whole = {**made, **kit}
    reports = [r for _, r in whole.values()]
    for g, spots in mod.rooms.KIT.items():
        for i, (x, y, z, turn, k) in enumerate(spots):
            o = kit[g][0].copy()
            o.data = kit[g][0].data.copy()
            o.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(k, 4))
            made[f"{g}_{i}"] = (o, kit[g][1])
    for o, _ in kit.values():
        o.hide_render = True""")
swap('"meshes": sum(', '"shown": sum(r["tris"] for _, r in made.values()), "meshes": sum(')
swap('mod, made, glass)\n', 'mod, whole, glass)\n')
swap("x in (-12, 0, 12) for y in (-11, 0, 11.5)", "x in (-10, 0, 10) for y in (-9.5, 0, 9.6)")
swap("(eye.x, d.x, 15), (eye.y, d.y, 14)", "(eye.x, d.x, 13), (eye.y, d.y, 12)")
swap('        side["roof"] =', '''        R = mod.rooms
        side["glass"] += [[*rb(x, y, z), sx, sz, sy, yaw] for x, y, z, sx, sy, sz, yaw in R.GREEN]
        side["tilted"] = [[round(q, 3) for q in (*rb(x, y, z), sx, sz, sy, tilt)] for x, y, z, sx, sy, sz, tilt in R.TILTED]
        side["kit"] = {g: [[round(q, 3) for q in (*rb(x, y, z), turn, k)] for x, y, z, turn, k in v] for g, v in R.KIT.items()}
        side["furnish"] = [[item, *[round(q, 3) for q in (*rb(x, y, z), turn)], p, a] for item, x, y, z, turn, p, a in R.FURNISH]
        side["hall"] = {"x0": R.X0, "xv": R.XV, "xe": R.XE, "half": R.GY, "eaves": R.EV, "ridge": R.RI}
        side["roof"] =''')
swap('    "outside": (', '''    "arch": ((-6.5, -4.5, 6.2), (16.0, 1.0, 5.0), 20, 1.45, "arch", False),
    "hall": ((15.5, -5.0, 6.6), (26.0, 3.0, 5.0), 17, 1.45, "hall", False),
    "hall2": ((30.4, -5.6, 6.6), (19.0, 3.5, 5.2), 17, 1.45, "hall2", False),
    "left": ((4.0, -3.0, 6.6), (-9.0, -1.5, 4.0), 16, 1.45, "left", False),
    "right": ((-5.0, 1.0, 6.6), (9.0, -1.0, 4.0), 16, 1.45, "right", False),
    "till": ((-0.6, -5.5, 6.0), (0.4, 7.0, 4.6), 24, 1.3, "till", False),
    "join": ((22, -23, 7.5), (15, -9, 7.0), 24, 1.45, "join", False),
    "joinback": ((24, 26, 8.0), (15, 10, 7.0), 24, 1.45, "joinback", False),
    "joinin": ((20.5, -1.5, 6.2), (13.0, 0.6, 6.6), 18, 1.45, "joinin", False),
    "side": ((44.0, -40.0, 15.0), (2.0, 0.0, 8.0), 34, 1.4, "side", False),
    "high": ((34.0, -34.0, 40.0), (1.0, 0.0, 9.0), 34, 1.3, "high", False),
    "far": ((-46.0, 6.0, 14.0), (0.0, 0.0, 8.0), 34, 1.4, "far", False),
    "door": ((7.0, -27.0, 8.0), (0.5, -12.0, 9.0), 26, 1.2, "door", False),
    "outside": (''')
swap("\ndef run():", """
def sloped(mod):
    R, out = mod.rooms, []
    glass = bpy.data.materials["Glass"]
    for x, y, z, sx, sy, sz, tilt in R.TILTED:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Diagonal((sx, sy, sz, 1))
        out.append(o)
    for x, s, _ in R.WEDGE:
        me = bpy.data.meshes.new("Gable")
        me.from_pydata([(x, 0, R.EV), (x, s * R.GY, R.EV), (x, 0, R.RI)], [], [(0, 1, 2)])
        o = bpy.data.objects.new("Gable", me)
        bpy.context.scene.collection.objects.link(o)
        out.append(o)
    for o in out:
        o.data.materials.append(glass)
        o.visible_shadow = False
    return out


def pieces(mod):
    folder = os.path.join(ROOT, "..", "worktrees", "integration")
    config = open(os.path.join(folder, "src", "shared", "Config", "Furniture.luau"), encoding="utf-8").read()
    paints = open(os.path.join(folder, "src", "shared", "Config", "Paints.luau"), encoding="utf-8").read()
    hexes = {k: "#" + v for k, v in re.findall(r'id = "(\\w+)".*?hex = "(\\w+)"', paints)}
    sides, out = {}, []
    for n in os.listdir(os.path.join(folder, "tools", "furniture")):
        with open(os.path.join(folder, "tools", "furniture", n), encoding="utf-8") as f:
            sides |= {p["id"]: p["side"] for p in json.load(f)["pieces"]}
    for item, x, y, z, turn, primary, accent in mod.rooms.FURNISH:
        row = re.search(rf"\\n\\t{item} = \\{{(.*?)\\n\\t\\}},", config, re.S)[1]
        with open(os.path.join(ROOT, "exports", "glb", "cozy_bakery", sides.get(item, f"Furn{item}_1") + ".json"), encoding="utf-8") as f:
            side = json.load(f)
        own = lambda k: (re.search(rf'\\n\\t\\t{k} = "(\\w+)"', row) or [0, None])[1]
        out.append((side["recipe"], Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"), {k: hexes[v] for k, v in (("primary", primary or own("primary")), ("accent", accent or own("accent"))) if v in hexes}))
    return out


def run():""")
exec(compile(text, os.path.join(HERE, "cozy_corner.py"), "exec"))
