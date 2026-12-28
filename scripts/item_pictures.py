"""The 2D pictures of all things in the game's menus, from the real models.

    scripts/blender_queue.sh --python scripts/item_pictures.py -- --only furniture --sheet
    scripts/blender_queue.sh --python scripts/item_pictures.py -- --only kits Garden Picnic --sheet
    scripts/blender_queue.sh --python scripts/item_pictures.py -- --only materials,plushies,machines,workers,cash,people --sheet
        ids         only these again; the others keep their picture
        --missing   only what has no picture yet
        --sheet     also _sheet.png of each kind: all of it on the game's cream and sage, large and at 80 px
        --game      the game's folder, for its Config (default: the integration worktree, else the main one)

Writes games/cozy_bakery/ui/items/<kind>/<Id>.png, 384 px (people 512), transparent, one even white outline
round each item, which is drawn as large as fits. Ids, colours, bills and designs are read from the
game's own Config, so whatever is new there only needs this script again. A model that no Config
list names is one line in THINGS.

furniture  the exported GLB in the colours it is bought in, seen as in the catalog. A piece without a model
           is drawn from the same plain boxes the game shows, as a soft rug (SOFT)
kits       the workbench's own bundle (architecture/furnish_shapes.py): the recipe's cloths folded on each other,
           the one that gives the kit its colour on top and with its print, and in front of it what else the bill asks for
materials  what lies on the market stands (MarketGarden.glb), in the material's colour
plushies   Config/Plushies: the model of the animal in the picture of the design. Huge is the same picture:
           the game only makes the model larger
workers    the design of Config/Workers, on its stool if it needs one
machines, cash   THINGS
people     head and shoulders of the customers of Config/Cast, framed and lit like the friends'
           (scripts/villager_portraits.py, which draws those)
"""
import argparse
import importlib.util
import json
import math
import os
import re
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bmesh  # noqa: E402
import bpy  # noqa: E402
import furnish_shapes  # noqa: E402
import machinery as M  # noqa: E402
import market  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from lowpoly import architecture as arch  # noqa: E402
from lowpoly import furnish  # noqa: E402

GLB = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
OUT = os.path.join(ROOT, "games", "cozy_bakery", "ui", "items")
SIZE, FINE = 384, 2  # pixels of a picture; it is drawn FINE times as large
LINE, AIR = 7.5, 4  # pixels: the white outline, and the free edge outside it
CLOSE = 4  # pixels: gaps the outline leaves narrower than twice this are filled with white
SLIT = 2  # pixels: slits in the item itself narrower than twice this are closed in its own colour
FOV = 20
YAW, TIP = 28, 16  # degrees, as UI/FurniturePicture: from one side and from above; a wall piece from the front
FLAT, KIT = 48, (24, 30)  # a rug is seen from higher up, and a kit
PLUMP = 1.22  # times the height of the bundle
SOFT = ("PlayRug",)  # no model yet
CREAM, SAGE = "#FFF4DF", "#91B79B"
STATIC = os.path.join(ROOT, "exports", "static", "cozy_bakery")
# kind -> id -> (file, its mesh group, moving groups that stand at the sidecar's spot of their name, the view)
THINGS = {
    "machines": {
        "Workbench": (GLB, "Machinery", "Workbench", (), (YAW, 20)),
        "SewingMachine": (GLB, "Machinery", "Sewing", ("Needle", "Lever", "Wheel", "Spool"), (YAW, 20)),
        "Checkout": (STATIC, "Retail", "Checkout", ("Drawer", "Key"), (YAW, 20)),
        "RetailStand": (STATIC, "Retail", "Shelf", (), (YAW, 20)),
    },
    "cash": {
        "Coin": (STATIC, "Money", "MoneyCoin", (), (YAW, 50)),
        "Coins": (STATIC, "Money", "MoneyCoins", (), (YAW, 28)),
        "Bundle": (STATIC, "Money", "MoneyBundle", (), (YAW, 34)),
        "Bills": (STATIC, "Money", "MoneyBills", (), (YAW, 34)),
        "Heap": (STATIC, "Money", "MoneyHeap", (), (YAW, 34)),
    },
}
KINDS = ("furniture", "kits", "materials", "plushies", "workers", "people", *THINGS)


def config(game):
    """What the pictures need of the game's Config, in the game's order."""
    def read(name):
        with open(os.path.join(game, "src", "shared", "Config", name + ".luau"), encoding="utf-8") as f:
            return f.read()

    def entries(text):
        return re.findall(r"(?ms)^\t(\w+) = \{(.*?)(?:^\t\}|\},?$)", text)

    word = lambda key, body: (re.search(rf'\b{key} = "([^"]*)"', body) or [None, None])[1]
    paints = dict(re.findall(r'id = "(\w+)", name = "[^"]*", hex = "(\w+)"', read("Paints")))
    furniture = {}
    for i, body in re.findall(r"(?ms)^\t(\w+) = \{\n(.*?)^\t\},", read("Furniture")):
        head = body.split("groups = {")[0]
        furniture[i] = {k: paints.get(word(k, head)) for k in ("primary", "accent")}
        furniture[i] |= {"place": word("place", head), "flat": "\t\tflat = true" in body, "boxes": body}
    materials = {i: {"look": word("look", b), "color": word("color", b), "order": int(re.search(r"order = (\d+)", b)[1])} for i, b in entries(read("Materials"))}
    kits = {i: re.findall(r"(\w+) = \d", re.search(r"(?s)bill = \{(.*?)\}", b)[1]) for i, b in re.findall(r"(?ms)^\t(\w+) = \{\n(.*?)^\t\},", read("RecipeGroups"))}
    text = read("Plushies")
    glb = {}
    for animal, asset in re.findall(r'(\w+) = \{ asset = "(\w+)"', text):
        glb[animal] = {"PlushBee": "PlushDecorBumblebee_1"}.get(asset) or re.sub("^Attendant", "PlushWalk", re.sub("^Plush", "PlushDecor", asset)) + "_1"
    plushies = {i: (glb[animal], sheet) for i, animal, sheet in re.findall(r'(\w+) = look\("(\w+)", "(\w+)"\)', text)}
    people = {}
    for body in read("Cast").split("\t\tid = ")[1:]:
        look = re.search(r'look = \{ animal = "(\w+)", sheet = "(\w+)" \}', body)
        if look:  # without a look they never come
            people[re.match(r'"(\w+)"', body)[1]] = (glb[look[1]], look[2])
    workers = {i: {"design": word("design", b), "stool": float(re.search(r"stool = ([\d.]+)", b)[1])} for i, b in re.findall(r"(?ms)^\t(\w+) = \{\n(.*?)^\t\}", read("Workers"))}
    paint = {i: {k: "#" + paints[word(k, b)] for k in ("primary", "accent")} for i, b in re.findall(r"(?ms)^\t(\w+) = \{\n(.*?)^\t\},", read("Equipment"))}
    return {"furniture": furniture, "materials": materials, "kits": kits, "plushies": plushies, "people": people, "workers": workers, "paint": paint}


def sidecars(game):
    """Which exported model an id has: the collections name theirs, the first pieces are called alike."""
    side = {}
    folder = os.path.join(game, "tools", "furniture")
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            side.update({p["id"]: p["side"] for p in json.load(f)["pieces"] if p.get("side")})
    return side


# ---- furniture


def imported(path, keep=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    return [o for o in new if o.type == "MESH" and (keep is None or keep(o))]


def furniture(item, spec, side):
    sheet = furnish.Sheet("cozy_bakery")
    if item in SOFT:
        return rug(spec)
    if item == "PavementSign":  # made and uploaded with the toy shop
        meshes = imported(os.path.join(GLB, "ToyShop.glb"), lambda o: o.name.startswith("PavementSign_"))
        with open(os.path.join(ROOT, "exports", "glb", "cozy_bakery", "ToyShop.json"), encoding="utf-8") as f:
            tints = json.load(f)["tints"]
    else:
        name = side.get(item, f"Furn{item}_1")
        meshes = imported(os.path.join(GLB, name + ".glb"))
        with open(os.path.join(GLB, name + ".json"), encoding="utf-8") as f:
            tints = {c["name"]: c["default_tint"] for c in json.load(f)["channels"]}
    for m in {m for o in meshes for m in o.data.materials if m}:  # the file's own have no picture, but furnish.material's names
        bpy.data.materials.remove(m)
    for o in meshes:
        channel = o.name.split(".")[0].split("_")[-1]
        colour = spec.get(channel.lower()) or tints[channel]
        o.data.materials.clear()
        o.data.materials.append(furnish.material(sheet, channel, "#" + colour.lstrip("#")))
    return meshes


def rug(spec):
    """The game's stand-in of two flat boxes, with the soft corners and edges of cloth."""
    b = arch.Build("Rug", {"Primary": "#" + spec["primary"], "Accent": "#" + spec["accent"]}, seed=1)
    sizes = [(float(w), float(h), float(d)) for w, h, d in re.findall(r"\{ 0, [\d.]+, 0, ([\d.]+), ([\d.]+), ([\d.]+) \}", spec["boxes"])]
    for channel, (w, h, d) in zip(("Accent", "Primary"), sizes):
        rings = [(1.0, 0.0, 0.70), (1.0, h * 0.6, 0.86), (0.985, h, 0.99), (0.955, h, 0.93), (0.5, h, 0.91)]
        n, V, U = 40, [], []
        for k, z, u in rings:
            V += [(x * k, y * k, z) for x, y in furnish.rounded(w / 2, d / 2, n, 7)]
            U += [u] * n
        F = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rings) - 1) for i in range(n)] + [tuple(range(4 * n, 5 * n))]
        b.use(channel).raw(V, F, U, out=lambda c: (c.x * 0.1, c.y * 0.1, 1), smooth=True)
    return [b.finish()[0]]


# ---- everything else


def groups(folder, name, wanted, tints=None):
    """Mesh groups "<Group>_<Channel>" of an export, in their colours: wanted is {group: where, in Roblox numbers}."""
    path = os.path.join(folder, name)
    with open(path + ".json", encoding="utf-8") as f:
        side = json.load(f)
    split = lambda o: o.name.split(".")[0].split("_")
    meshes = imported(path + ".glb", lambda o: split(o)[0] in wanted)
    if {split(o)[0] for o in meshes} != set(wanted):
        raise SystemExit(f"{name}: not all of {list(wanted)} are in the export")
    for m in list(bpy.data.materials):  # as in furniture(): the file's own are white and have furnish.material's names
        bpy.data.materials.remove(m)
    sheet, colours = furnish.Sheet("cozy_bakery"), {**side["tints"], **(tints or {})}
    for o in meshes:
        group, channel = split(o)
        x, y, z = wanted[group]
        o.matrix_world = Matrix.Translation((-x, z, y)) @ o.matrix_world
        o.data.materials.clear()
        o.data.materials.append(furnish.material(sheet, channel, colours[channel]))
    return meshes


def spots(folder, name, group):
    with open(os.path.join(folder, name + ".json"), encoding="utf-8") as f:
        return json.load(f).get("spots", {}).get(group, {})


def thing(folder, name, group, moving, paint):
    at = spots(folder, name, group)
    tints = {"Timber": paint["primary"], "Accent": paint["accent"]} if paint else None
    return groups(folder, name, {group: (0, 0, 0), **{m: at[m] for m in moving}}, tints)


def dyed(name, sheet):
    """The painted picture of a design: the shared sheet of the walkers, its own, or the one its model was made with."""
    game = os.path.join(ROOT, "games", "cozy_bakery")
    other = os.path.join(game, "plush", re.sub(r"([A-Z])", r"-\1", sheet).lower() + ".png")
    if os.path.exists(other):
        return other
    if name.startswith("PlushWalk"):
        if sheet != "classic":
            raise SystemExit(f"no sheet {other}")
        return os.path.join(game, "palette_plush.png")
    return os.path.join(game, "paint", name + ".png")


def plush(name, sheet):
    meshes = [o for o in imported(os.path.join(GLB, name + ".glb")) if o.name.split(".")[0] == name]
    mat = bpy.data.materials.new("Plush")
    mat.use_nodes = True
    mat.use_backface_culling = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    skin, tex = next(n for n in N if n.type == "BSDF_PRINCIPLED"), N.new("ShaderNodeTexImage")
    skin.inputs["Roughness"].default_value, skin.inputs["Specular IOR Level"].default_value = 1.0, 0.0
    tex.image = bpy.data.images.load(dyed(name, sheet))
    L.new(tex.outputs["Color"], skin.inputs["Base Color"])
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(mat)
    return meshes


def own_pictures(designs):
    """Two designs of one model must not end with the same picture because a file is missing."""
    seen = {}
    for i, look in designs.items():
        path = dyed(*look)
        if not os.path.exists(path) or (look[0], path) in seen:
            raise SystemExit(f"{i}: no picture of its own ({path}, also {seen.get((look[0], path))})")
        seen[look[0], path] = i


def worker(spec, plushies):
    """On its stool, both as large as in the shop (Config/Plushies.customer, Config/Stool)."""
    body = plush(*plushies[spec["design"]])
    meshes, top = [], spec["stool"]
    if top:
        meshes = furniture("WorkerStool", {"primary": None, "accent": None}, {})
        for o in meshes:
            o.matrix_world = Matrix.Scale(top / 1.3, 4) @ o.matrix_world
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ v.co).z for o in body for v in o.data.vertices)
    for o in body:
        while o.parent:
            o = o.parent
        o.matrix_world = Matrix.Translation((0, 0, top - 0.03)) @ Matrix.Scale(1.4, 4) @ Matrix.Translation((0, 0, -low)) @ o.matrix_world
    return body + meshes


def bust(V, item, look):
    """A customer like a village friend: V's own model, framing and outline."""
    V.WALKERS[item] = (look[0], None)
    meshes = V.model(item, False)
    tex = bpy.data.images.load(dyed(*look))
    for m in {s.material for o in meshes for s in o.material_slots}:
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = tex
        m.node_tree.links.new(n.outputs["Color"], next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    big, _ = V.render(item, meshes)
    return V.smaller(V.outline(big, V.LINE * V.FINE), V.FINE)


# ---- kits


def printed(look, ground):
    """The cloth's print as the workbench's sheet has it (machinery.prints), as a picture of one length."""
    w, front, back, _ = M.SHEET
    n = 640
    x, y = np.meshgrid((np.arange(n) + 0.5) / n * w - w / 2, (np.arange(n) + 0.5) / n * (front + back) - front)
    rgb = lambda c: np.array(furnish.tint(c))
    a = np.ones((n, n, 3)) * rgb("#" + ground)
    kind = look[4:]
    if kind == "Gingham":  # broad checks: they must still be seen at 80 pixels
        k = np.floor((x + w / 2) / (w / 7)).astype(int) % 2 + np.floor((y + front) / (w / 7)).astype(int) % 2
        a[k == 1], a[k == 2] = rgb(M.TINT["Half"]), rgb(M.TINT["Trim"])
    elif kind == "Fleece":  # not a print: the cloth's own soft curls
        d = np.full((n, n), 9.0)
        for j in range(-1, 9):
            for i in range(-1, 8):
                d = np.minimum(d, np.hypot(x + w / 2 - 0.19 * (i + 0.5 * (j % 2)), y + front - 0.17 * j))
        a *= (1.03 - 1.1 * np.clip(d - 0.045, 0, 1) ** 1.05)[..., None]
    else:
        for channel, pts, tone in M.prints("Print" + kind):
            inside = np.zeros((n, n), bool)
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if y0 != y1:
                    inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
            a[inside] = rgb(M.TINT[channel]) * (0.9 + 0.1 * tone)
    img = bpy.data.images.new("Print", n, n)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones((n, n))]).astype(np.float32).ravel())
    img.pack()
    return img


def put_on(obj, slot, img, zoom=1.35):
    """The print on one of an object's cloths, running over the fold in front without a seam."""
    mat = obj.data.materials[slot] = obj.data.materials[slot].copy()
    me, layer = obj.data, obj.data.uv_layers.new(name="Print", do_init=False)
    w, front, back, _ = M.SHEET
    for f in me.polygons:
        if f.material_index != slot:
            continue
        for i in f.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co
            u = c.x + (c.z - 0.6) * (-1 if f.normal.x > 0 else 1) if abs(f.normal.x) > 0.7 else c.x
            v = c.y + 0.35 + (0 if abs(f.normal.x) > 0.7 else c.z - 0.6)
            layer.data[i].uv = (u / zoom / w + 0.5, (v / zoom + front) / (front + back))
    N, L = mat.node_tree.nodes, mat.node_tree.links
    uv, tex = N.new("ShaderNodeUVMap"), N.new("ShaderNodeTexImage")
    uv.uv_map, tex.image = "Print", img
    L.new(uv.outputs[0], tex.inputs[0])
    mix = next(n for n in N if n.type == "MIX")
    L.new(tex.outputs["Color"], next(s for s in mix.inputs if s.identifier == "B_Color"))


def loose(look, colour, at, width, turn=0.0):
    """Something of the bill as it lies in the workbench's basket (scripts/machinery.py, loose)."""
    b = arch.Build("Loose", {**market.TINT, "Cloth": "#" + colour}, seed=3)
    if look == "Fluff":
        for x, y, z, r in ((-0.24, 0.04, 0.20, 0.25), (0.25, 0.08, 0.19, 0.23), (0.02, -0.15, 0.21, 0.24), (0.03, 0.05, 0.46, 0.22)):
            market.puff(b, (x, y, z), r, n=5, turn=x * 9)
    elif look in ("Pellets", "Beads"):
        n, r = (22, 0.115) if look == "Pellets" else (13, 0.165)
        for i in range(n):
            q, a = 0.42 * math.sqrt((i + 0.5) / n), i * 2.4
            b.use("Pellet" if look == "Pellets" else ("Cotton", "Rose", "Blue", "Cotton", "Yellow")[i % 5])
            b.p.sphere(r=r, detail=1, at=(q * math.cos(a), q * math.sin(a), r + 0.30 * (1 - (q / 0.42) ** 2)), color="").smooth()
            b.tone(lambda co, n: 0.84 + 0.14 * n.z)
    else:
        market.good(b, look)
    obj, _ = b.finish()
    P = [v.co for v in obj.data.vertices]
    lo, hi = (Vector([f(c[k] for c in P) for k in range(3)]) for f in (min, max))
    k = width / max(hi.x - lo.x, hi.y - lo.y)
    obj.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    return obj


def kit(bill, materials):
    cloths = sorted((i for i in bill if materials[i]["look"].startswith("Roll")), key=lambda i: -materials[i]["order"])
    rest = [materials[i] for i in sorted(bill, key=lambda i: materials[i]["order"]) if i not in cloths]
    # top to bottom; the first is the kit's colour (Rules/Crafting.color)
    pile = (cloths * 3)[:3] if len(cloths) != 2 else [cloths[0], cloths[1], cloths[0]]
    tints = {**M.TINT, **{f"Cloth{k}": "#" + materials[i]["color"] for k, i in enumerate(cloths)}}
    b = arch.Build("Bundle", tints, seed=5)
    keep, chans = market.folded, [f"Cloth{cloths.index(i)}" for i in pile[::-1]]

    def folded(b, at, w, d, layers, _, h):
        keep(b, at, w, d, layers, chans, h=h)
        for i in range(layers):  # the round folds closed at their ends: seen from near, daylight shows there
            q = 1 - 0.03 * (i % 2)
            D, z = d * q / 2, at[2] + i * h
            side = [(D, 0.03), (-D + 0.16, 0.01), (-D + 0.035, 0.24), (-D + 0.005, 0.5), (-D + 0.035, 0.78), (-D + 0.16, 0.98), (0, 1.02), (D, 0.96)]
            for s in (-1, 1):
                b.use(chans[i]).raw([(s * (w * q / 2 - 0.006), y, z + c * h) for y, c in side], [tuple(range(8))], [0.6] * 8, out=(s, 0, 0))

    market.folded = folded
    try:
        furnish_shapes.parcel(b, 0.60, 0.48, "Cloth", "Accent", "Honey")
    finally:
        market.folded = keep
    tag = [f for f in b.p.bm.faces if f[b.p.color_layer] in (b.sheet.index["Honey"], b.sheet.index["Timber"])]
    if any(q["look"].startswith("Sachet") for q in rest):  # the scent bag stands where the paper bear hangs
        bmesh.ops.delete(b.p.bm, geom=tag, context="FACES")
    else:  # the bear keeps its shape
        for v in {v for f in tag for v in f.verts}:
            v.co.z = 0.30 + (v.co.z - 0.30) / PLUMP
    obj, _ = b.finish()
    for slot, channel in enumerate(list(obj["lp_channels"])):
        if channel.startswith("Cloth"):
            cloth = materials[cloths[int(channel[5:])]]
            if cloth["look"] != "Roll":
                put_on(obj, slot, printed(cloth["look"], cloth["color"]))
    obj.matrix_world = Matrix.Diagonal((1, 1, PLUMP, 1))  # plumper than on the bench: a small picture is square
    made = [obj]
    for thing in rest:
        look = thing["look"]
        if look == "Ribbon":
            made.append(loose(look, thing["color"], (0.80, -0.30, 0), 0.46))
        elif look.startswith("Sachet"):
            made.append(loose(look, thing["color"], (0.36, -0.78, 0), 0.56, YAW * 0.8))
        else:
            made.append(loose(look, thing["color"], (-0.24, -0.86, 0), 0.70))
    return made


# ---- the picture


def aim(meshes, yaw, tip):
    """A camera from that side whose picture the meshes just fill, with room for the outline."""
    yaw, tip = math.radians(yaw), math.radians(tip)
    away = Vector((math.sin(yaw) * math.cos(tip), -math.cos(yaw) * math.cos(tip), math.sin(tip)))
    bpy.context.view_layer.update()
    P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in meshes])
    middle = (P.min(0) + P.max(0)) / 2
    far = 0.46 * float(np.linalg.norm(P.max(0) - P.min(0))) / math.sin(math.radians(FOV / 2))
    turn = (-away).to_track_quat("-Z", "Y").to_matrix()
    Q = (P - middle) @ np.array(turn)  # in the camera's own directions, the item's middle at 0
    s = Q[:, :2] / (far - Q[:, 2:3])
    lo, hi = s.min(0), s.max(0)
    span = float((hi - lo).max()) / (1 - 2 * (LINE + AIR + 0.5) / SIZE)
    data = bpy.data.cameras.new("Cam")
    data.sensor_width, data.lens = 36, 36 / span
    data.shift_x, data.shift_y = (float(q) / span for q in (lo + hi) / 2)
    data.clip_start, data.clip_end = far * 0.05, far * 4
    cam = bpy.data.objects.new("Cam", data)
    cam.matrix_world = Matrix.Translation(Vector(middle) + away * far) @ turn.to_4x4()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


def finished(V, a):
    """The render with its outline, small gaps closed, at the picture's size."""
    p = 2 * CLOSE * FINE  # closing needs to see beyond the picture's edge
    a = np.pad(a, ((p, p), (p, p), (0, 0)))
    alpha = a[..., 3]
    grow = lambda q, r: V.outline(np.dstack([a[..., :3], q]), r)[..., 3]
    # slits inside the item belong to it: they take the shaded colour beside them, never the outline's white
    whole = np.maximum(alpha, 1 - grow(1 - grow(alpha, SLIT * FINE), SLIT * FINE))
    n = 2 * SLIT * FINE
    near, weight = np.zeros_like(a[..., :3]), np.zeros_like(alpha)
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            q = np.roll(alpha, (dy, dx), (0, 1))
            near += np.roll(a[..., :3], (dy, dx), (0, 1)) * q[..., None]
            weight += q
    fill = (whole - alpha)[..., None]
    beside = near / np.maximum(weight, 1e-6)[..., None] * 0.82
    a[..., :3] = (a[..., :3] * alpha[..., None] + beside * fill) / np.maximum(whole, 1e-6)[..., None]
    alpha = whole
    grown = 1 - grow(1 - grow(alpha, (LINE + CLOSE) * FINE), CLOSE * FINE)
    grown = np.maximum(grown, alpha)
    rgb = (a[..., :3] * alpha[..., None] + (grown - alpha)[..., None]) / np.maximum(grown, 1e-6)[..., None]
    rgb[grown < 1e-4] = 1.0  # white where nothing is: no dark seam when the picture is scaled
    return V.smaller(np.dstack([rgb, grown])[p:-p, p:-p], FINE)


def on(V, a, colour, side):
    """One tile with the picture at `side` pixels."""
    k = math.gcd(len(a), side)
    s = V.smaller(np.repeat(np.repeat(a, side // k, 0), side // k, 1), len(a) // k)
    tile = np.ones((side, side, 3)) * [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tile * (1 - s[..., 3:]) + s[..., :3] * s[..., 3:]


def sheet(V, path, made):
    halves = []
    for colour in (CREAM, SAGE):
        rows = []
        for side, cols in ((192, 6), (80, 14)):
            for i in range(0, len(made), cols):
                row = [on(V, a, colour, side) for a in made[i : i + cols]]
                row = np.concatenate(row, 1)
                full = np.ones((side + 8, 1160, 3)) * on(V, made[0], colour, side)[0, 0]
                full[4 : 4 + side, 4 : 4 + row.shape[1]] = row
                rows.append(full)
        halves.append(np.concatenate(rows, 0))
    V.png(path, np.concatenate(halves, 1))
    print("SHEET", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--only", required=True, help="one kind or several with commas: " + " ".join(KINDS))
    ap.add_argument("--missing", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--game")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    beside = os.path.dirname(ROOT)
    game = a.game or next(p for p in (os.path.join(beside, "worktrees", "integration"), os.path.join(beside, "build-a-plushie-factory")) if os.path.isdir(p))
    lists = {**config(game), **THINGS}
    kinds = a.only.split(",")
    if set(kinds) - set(KINDS):
        sys.exit(f"unknown kind: {set(kinds) - set(KINDS)}")
    if set(a.ids) - {i for k in kinds for i in lists[k]}:
        sys.exit(f"unknown: {set(a.ids) - {i for k in kinds for i in lists[k]}}")
    own_pictures(lists["plushies"])
    # the portraits' script runs when it is imported: without ids it only empties the scene and sets their light
    spec = importlib.util.spec_from_file_location("villager_portraits", os.path.join(ROOT, "scripts", "villager_portraits.py"))
    V, argv = importlib.util.module_from_spec(spec), sys.argv
    sys.argv = ["", "--", "--out", bpy.app.tempdir]
    spec.loader.exec_module(V)
    sys.argv = argv
    sc = bpy.context.scene
    sun = sc.objects["Sun"]
    sky = sc.world.node_tree.nodes["Background"].inputs[1]
    portrait = (sun.rotation_euler.copy(), sun.data.energy, sky.default_value)
    sc.eevee.taa_render_samples = 24
    sc.render.film_transparent = True
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    side, bad = sidecars(game), False
    for kind in kinds:
        known, out = lists[kind], os.path.join(OUT, kind)
        os.makedirs(out, exist_ok=True)
        if kind == "people":
            sun.rotation_euler, sun.data.energy, sky.default_value = portrait
        else:
            sun.rotation_euler = (math.radians(48), 0, math.radians(-22))
            sun.data.energy, sky.default_value = LIGHT
        for item in known:
            path = os.path.join(out, item + ".png")
            if (a.ids and item not in a.ids) or (a.missing and os.path.exists(path)):
                continue
            for o in list(bpy.data.objects):
                if o != sun:
                    bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.orphans_purge(do_recursive=True)
            if kind == "people":
                done = bust(V, item, known[item])
            else:
                meshes, view = made(kind, item, lists, side)
                aim(meshes, *view)
                for o in bpy.data.objects:
                    o.hide_render = o.type == "MESH" and o not in meshes
                sc.render.resolution_x = sc.render.resolution_y = SIZE * FINE
                sc.render.filepath = os.path.join(bpy.app.tempdir, "item.png")
                bpy.ops.render.render(write_still=True)
                done = finished(V, V.pixels(sc.render.filepath))
            rim = float(max(done[0, :, 3].max(), done[-1, :, 3].max(), done[:, 0, 3].max(), done[:, -1, 3].max()))
            bad |= rim > 0.02
            V.png(path, done)
            print("PICTURE", kind, item, "CUT BY THE EDGE" if rim > 0.02 else "", len(bpy.data.meshes), len(bpy.data.images), flush=True)
        if a.sheet:
            there = [i for i in known if os.path.exists(os.path.join(out, i + ".png"))]
            sheet(V, os.path.join(out, "_sheet.png"), [V.pixels(os.path.join(out, i + ".png")) for i in there])
    if bad:
        sys.exit(1)


def made(kind, item, lists, side):
    """The meshes of one item and from where they are seen."""
    spec = lists[kind][item]
    if kind == "furniture":
        return furniture(item, spec, side), (0 if spec["place"] == "wall" else YAW, FLAT if spec["flat"] else TIP)
    if kind == "kits":
        return kit(spec, lists["materials"]), KIT
    if kind == "materials":
        return groups(GLB, "MarketGarden", {spec["look"]: (0, 0, 0)}, {"Cloth": "#" + spec["color"]}), (YAW, TIP)
    if kind == "plushies":
        return plush(*spec), (YAW, TIP)
    if kind == "workers":
        return worker(spec, lists["plushies"]), (YAW, TIP)
    folder, name, group, moving, view = spec
    return thing(folder, name, group, moving, lists["paint"].get(item)), view


LIGHT = (1.1, 0.83)  # sun, sky: a face turned to the light shows its own colour

try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(1)
