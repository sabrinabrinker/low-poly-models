"""Pre-upload checks. Everything here is cheap and returns a compact dict, so
Claude can read the result in a few tokens and fix problems before uploading."""

import bmesh
import bpy
from mathutils.bvhtree import BVHTree

from . import config

ROBLOX_MAX_TRIS = 20_000
TOUCH = 0.01  # studs: pieces closer than this count as touching


def floating_parts(bm, touch=TOUCH):
    """Closed pieces that neither cut into nor touch the rest of the prop:
    [{"gap": studs to the nearest other piece, "center": (x, y, z)}]."""
    seen, trees = set(), []
    for start in bm.faces:
        if start.index in seen:
            continue
        seen.add(start.index)
        stack, index, verts, polys = [start], {}, [], []
        while stack:
            f = stack.pop()
            for v in f.verts:
                if v.index not in index:
                    index[v.index] = len(verts)
                    verts.append(v.co.copy())
            polys.append([index[v.index] for v in f.verts])
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        trees.append((BVHTree.FromPolygons(verts, polys), verts))
    n = len(trees)
    if n < 2:
        return []
    group = list(range(n))

    def find(a):
        while group[a] != a:
            a = group[a]
        return a

    gap = [float("inf")] * n
    for i in range(n):
        for j in range(i + 1, n):
            (ti, vi), (tj, vj) = trees[i], trees[j]
            if ti.overlap(tj):
                d = 0.0
            else:
                d = min(min(tj.find_nearest(v)[3] for v in vi), min(ti.find_nearest(v)[3] for v in vj))
            gap[i], gap[j] = min(gap[i], d), min(gap[j], d)
            if d <= touch:
                group[find(i)] = find(j)
    sizes = {}
    for i in range(n):
        sizes[find(i)] = sizes.get(find(i), 0) + len(trees[i][1])
    main = max(sizes, key=sizes.get)
    out = []
    for i in range(n):
        if find(i) != main:
            vs = trees[i][1]
            out.append({"gap": round(gap[i], 3), "center": tuple(round(sum(v[k] for v in vs) / len(vs), 2) for k in range(3))})
    return out


def check(obj, game=None):
    game = game or obj.get("lp_game", "default")
    cfg = config.load_game(game)
    problems = []

    if obj.type != "MESH":
        return {"ok": False, "name": obj.name, "problems": [f"{obj.name} is a {obj.type}, not a mesh"]}

    depsgraph = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        tris = len(mesh.loop_triangles)
        world = [obj.matrix_world @ v.co for v in mesh.vertices]
        bm = bmesh.new()
        bm.from_mesh(mesh)
        non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        layer = bm.faces.layers.int.get("lp_color")
        unpainted = 0 if layer else len(bm.faces)
        floating = floating_parts(bm, TOUCH + 1.5 * float(obj.get("lp_outline", 0.0)))
        bm.free()
        zero_area = sum(1 for t in mesh.loop_triangles if t.area < 1e-7)
        uv_sets = len(mesh.uv_layers)
        uvs = [c for loop in mesh.uv_layers[0].data for c in loop.uv] if uv_sets else [0.0]
        uv_out = min(uvs) < -1e-4 or max(uvs) > 1.0001
    finally:
        ev.to_mesh_clear()

    if world:
        mins = [min(v[i] for v in world) for i in range(3)]
        maxs = [max(v[i] for v in world) for i in range(3)]
        size = [round(maxs[i] - mins[i], 2) for i in range(3)]
    else:
        size, mins = [0, 0, 0], [0, 0, 0]
        problems.append("mesh is empty")

    cls, budget = config.size_class(cfg, max(size))
    category = obj.get("lp_category")
    if category and category in cfg.get("category_budgets", {}):
        cls, budget = category, int(cfg["category_budgets"][category])
    if tris > ROBLOX_MAX_TRIS:
        problems.append(f"{tris} tris is over Roblox's {ROBLOX_MAX_TRIS} limit")
    elif tris > budget:
        problems.append(f"{tris} tris is over the {cls} budget of {budget}")
    if non_manifold:
        problems.append(f"{non_manifold} non-manifold edges")
    if loose:
        problems.append(f"{loose} loose verts")
    if unpainted:
        problems.append(f"{unpainted} faces have no palette color")
    if floating:
        worst = max(floating, key=lambda f: f["gap"])
        problems.append(f"{len(floating)} floating pieces (one near {worst['center']}, {worst['gap']} studs from the rest)")
    if uv_sets != 1:
        problems.append(f"{uv_sets} UV sets, Roblox uses exactly 1")
    elif uv_out:
        problems.append("UVs outside 0-1")
    if any(abs(s - 1) > 1e-4 for s in obj.scale) or any(abs(r) > 1e-4 for r in obj.rotation_euler):
        problems.append("object rotation/scale not applied")
    if abs(mins[2]) > 0.01:
        problems.append(f"bottom is at z={mins[2]:.2f}, not 0")
    if not obj.data.materials or not obj.data.materials[0].name.startswith(("LP_Palette", "LP_Paint")):
        problems.append("missing the palette or painted material")

    report = {
        "ok": not problems,
        "name": obj.name,
        "tris": tris,
        "budget": budget,
        "size_class": cls,
        "size_studs": size,  # x (width), y (depth), z (height)
        "problems": problems,
    }
    if zero_area:
        report["zero_area_tris"] = zero_area  # harmless slivers from straight edges in flat caps
    return report
