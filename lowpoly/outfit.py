"""Clothes a worker can change: made on an approved, unchanged walking plush,
exported without it. The cloth is built with lowpoly/villager.py (forms, wear(),
paint) on the walker's own net, and takes its bone weights from the skin under
it, so both move alike on two skeletons of the same names.

    from lowpoly import outfit as O, villager as V
    o = O.Outfit("PicnicApron")                 # on the rabbit; o.skin, o.parts, o.tail, o.ears are its forms
    o.wear("apron", O.torso_only(form), paint, tris=2400, legs=0.4)
    o.build()                                   # o.obj: the clothes alone, o.arm: the skeleton
Recipes: recipes/outfit_<name>.py with build(O); scripts/outfits.py draws, checks and exports.

Lessons built in: sleeves are pieces of their own (sleeves()) set into a closed side
(torso_only()), or a raised arm drags the side along; the cotton tail and the long ears
need openings (tail_hole, ear_holes); the bow's tails need shallow cloth (near_bow).
"""

import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import lowpoly as lp

from . import config, rig, sewn
from . import villager as V

F32 = np.float32
STUDS = 2.6
BUILD = {"rabbit": {"chest": 0.9, "hips": 1.0, "belly": 1.0, "arm": 0.92, "leg": 0.97, "foot": 1.07}}


class Outfit(V.Villager):
    def __init__(self, name, animal="rabbit", ao=0.2):
        kin = V.approved(animal)
        super().__init__(name, height=STUDS, joints=dict(kin.JOINTS), ao=ao)
        self.animal, self.kin, self.gait, self.rounds = animal, kin, dict(rig.GAITS[f"plush_walk_{animal}"]), {}
        whole, V._rounded = V._rounded, _quads  # the walker's skin is the net itself, not the villagers' rounder one
        try:
            self.plush(kin.skull(), kin.RINGS, kin.ear, kin.tail, lambda p: None, tris=9000, middle=kin.MIDDLE, long=1.24, build=BUILD[animal],
                       patch=(0.122, 0.118, 0.318), ear_at=2)
        finally:
            V._rounded = whole
        self.sewn_on = None
        self._fur = lambda c: c.fill("#FFFFFF")
        self.armpit()
        self.tail = V.egg((0, 0.25, 0.278), (0.092, 0.092, 0.092))
        self.ears = _ears(kin)
        # a sleeve's root must not lose its faces inside the arm
        t, l, a, h = (self.parts[k] for k in ("trunk", "leg", "arm", "skull"))
        self.pieces[0].form = lambda Q: np.minimum(np.minimum(np.minimum(t(Q), l(Q)), h(Q)), np.maximum(a(Q), -0.019))

    def armpit(self, sleeve=0.22, side=0.65):
        """A villager's hidden skin is cut away; here it all stays, so sleeve and side share the
        armpit's faces between them: a sleeve follows skin with more than `sleeve` of the arm's
        weight, the side skin with less than `side`."""
        Q, T, N, W, _ = self.dense
        on = W[:, [i for i, b in enumerate(n for n in rig.joints() if n != "Root") if "arm" in b.lower()]].sum(1)[T].mean(1)
        self.sides = [(Q, t, N, W, BVHTree.FromPolygons(Q.tolist(), t.tolist())) for t in (T[on > sleeve], T[on < side])]

    def _object(self, parts):
        s = parts[0]  # the skin is only there to dress
        s.P, s.N, s.W, s.F = np.zeros((0, 3), F32), np.zeros((0, 3), F32), np.zeros((0, len(rig.joints()) - 1)), np.zeros((0, 3), np.int32)
        self.note["pieces"].pop("skin", None)
        self.note["triangles"] = sum(self.note["pieces"].values())
        for g in parts:
            for _ in range(self.rounds.get(g.name, 0)):
                g.W = _spread(g.W, g.F)
        return super()._object(parts)

    def build(self):
        obj = super().build()
        old, name = f"Villager{self.name}", f"{self.name}_{self.animal.capitalize()}"
        obj.name = obj.data.name = name
        self.arm.name = self.arm.data.name = f"{name}_Rig"
        new = os.path.join(os.path.dirname(self.texture), f"{name}{'_quick' if V.QUICK else ''}.png")
        os.replace(self.texture, new)
        self.texture = new
        for m in obj.data.materials:
            m.name = name
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    n.image.filepath, n.image.name = new, name
        self.model = name
        return obj


def _quads(net):
    """The walker's net as it is, its few triangles cut into quads."""
    def mean(ids):
        w = {}
        for i in ids:
            for b, x in net.w[i].items():
                w[b] = w.get(b, 0) + x / len(ids)
        net.at.append(sum((net.at[i] for i in ids), Vector((0, 0, 0))) / len(ids))
        net.w.append(dict(sorted(w.items(), key=lambda q: -q[1])[:4]))
        return len(net.at) - 1
    F, part = [], []
    for f, t in zip(net.faces, net.part):
        if len(f) == 4:
            F.append(tuple(f))
            part.append(t)
            continue
        mid, n = mean(f), len(f)
        half = [mean((f[i], f[(i + 1) % n])) for i in range(n)]
        F += [(half[i - 1], f[i], half[i], mid) for i in range(n)]
        part += [t] * n
    net.faces, net.part = F, part
    return net


def _spread(W, F, k=0.5):
    A, C = W.copy(), np.ones(len(W))
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for x, y in ((a, b), (b, a)):
            np.add.at(A, F[:, x], W[F[:, y]])
            np.add.at(C, F[:, x], 1)
    return (1 - k) * W + k * A / C[:, None]


def _ears(kin):
    """The lower half of the rabbit's ears as two smooth flat tubes (its own net is too
    faceted for a clean opening): root, lean and widths as in plush_walk_rabbit.ear()."""
    def one(s, lean):
        d = np.array([math.sin(math.radians(lean)), 0, math.cos(math.radians(lean))])
        path = [np.array([0.088, 0.017, 0.93]) + d * t + np.array([0, 0.35 * max(t, 0) ** 2 - 0.09 * t, 0]) for t in (-0.05, 0.0, 0.06, 0.12, 0.19)]
        return V.tube([(s * x, y, z) for x, y, z in path], [0.054, 0.058, 0.065, 0.073, 0.082], 3, flat=0.52)
    return V.join(0.0, one(1, 11), one(-1, 7))


# ---- shapes ------------------------------------------------------------------


def torso_only(f, deep=0.019):
    """A garment's body: hangs on the trunk alone, never drawn along by an arm."""
    g = V._like(lambda P: np.maximum(f(P), -deep), f)
    g.split = lambda P: -np.ones(len(P), F32)
    return g


def sleeves(o, ease=0.019, end=0.2, cuff=(0.026, 0.003), blouse=0.0, wide=0.0, thick=0.013, rough=None):
    """Both sleeves as pieces of their own. end: how far down the arm (0.13 short, 0.25 wrist);
    blouse: fullness above the cuff; wide: how much it widens towards its end."""
    limb, stop = o.parts["arm"], V.wrist(end, reach=0.25, path=sewn.ARM)

    def tube(P):
        s, _, _ = V.along_arm(P, sewn.ARM)
        d = limb(P) - ease - blouse * np.exp(-(((s - end + 0.055) / 0.045) ** 2)) - wide * V.smooth(0.05, end, s)
        return d if rough is None else d - rough(P)
    f = V.cloth(V.band(tube, stop, *cuff) if cuff else tube, [stop], thick=thick, deep=0.02)
    f.split = lambda P: np.ones(len(P), F32)
    return f


def gusset(o, paint, lift=0.017, tris=240, half=0.048, floor=0.358):
    """The piece under the arm between sleeve and side, front to back. It lies on the skin of
    the armpit and moves exactly like it, so a raised arm shows cloth there and no fur."""
    way = V.both(V.tube([(0.178, -0.085, 0.392), (0.195, -0.03, 0.385), (0.195, 0.03, 0.385), (0.178, 0.085, 0.392)], half))
    o.wear("gusset", lambda P: V.smax(V.smax(o.skin(P) - lift, way(P), 0.024), floor - P[:, 2], 0.012), paint, tris=tris, legs=0.0, arms=1.0, loose=True)


def trunk(o, ease=0.02, body=None, bow=0.009):
    """What lies on the trunk, shallow under the bow's hanging ends."""
    t = o.parts["trunk"]

    def f(P):
        d = t(P) - ease + (ease - bow) * near_bow(P)
        return d if body is None else V.smin(d, body(P), 0.03)
    f.torso = f
    return f


def near_bow(P):
    return V.smooth(0.10, 0.06, np.abs(P[:, 0])) * V.smooth(0.36, 0.40, P[:, 2]) * (P[:, 1] < 0)


def tail_hole(o, room=0.015):
    """An opening for the cotton tail, for cloth(cuts)."""
    return lambda P: np.where(P[:, 1] > 0.05, room - o.tail(P), -1.0)


def ear_holes(o, room=0.012, more=0.10):
    """Openings for both ears, wider further up, where the ears swing further."""
    return lambda P: room + more * np.clip(P[:, 2] - 0.98, 0, 0.12) - o.ears(P)


def lie(form, path, half, lift=0.014, k=0.006, steps=6):
    """A strap or ribbon lying on form along a path of points near it."""
    L = V.curve(path, steps).astype(F32)
    L = V.settle(form, L, 12)
    way = V.tube(L.tolist(), half)
    return lambda P: V.smax(form(P) - lift, way(P), k)


def frame(at, turn=(0, 0, 0), side=1):
    """points -> (across, out to the back, up) in a turned frame; side -1 mirrors it."""
    R, c, m = V.spin(turn), np.array(at, F32), np.array([side, 1, 1], F32)
    return lambda P: ((P - c) * m) @ R


def ribbon_loop(at, long, high, fat, turn, side=1, folds=3, deep=0.10):
    """One loop of a big soft bow: gathered at the knot, full further out."""
    to, H = frame(at, turn, side), V._table([(0, 0.34), (0.15, 0.42), (0.4, 0.8), (0.68, 1.0), (0.88, 0.86), (0.97, 0.5), (1, 0.2)])

    def f(P):
        q = to(P)
        u = q[:, 0] / long
        c = np.clip(u, 0, 1)
        h, t = high * H(c), fat * (0.45 + 0.55 * H(c))
        w = q[:, 2] / h
        t = t * (1 - deep * (1 - c) * (1 - np.cos(folds * math.tau * np.clip(w, -1, 1))))
        r = (np.abs(w) ** 2.6 + np.abs(q[:, 1] / t) ** 2.2) ** (1 / 2.4)
        return np.maximum((r - 1) * np.minimum(h, t) * 0.75, np.maximum(-q[:, 0], q[:, 0] - long))
    return f


def ribbon_end(path, half, flat=0.010, notch=0.022):
    """A hanging end that widens (half: one per point) and closes with a notch. path: points on its middle."""
    L = V.curve([(*p, h) for p, h in zip(path, half)], 5).astype(F32)
    d = L[-1, :3] - L[-2, :3]
    d /= np.sqrt(d @ d)

    def f(P):
        best, y = np.full(len(P), 9.0, F32), np.zeros(len(P), F32)
        across = np.zeros(len(P), F32)
        for a, b in zip(L, L[1:]):
            e = b[:3] - a[:3]
            t = np.clip(((P - a[:3]) @ e) / (e @ e), 0, 1)
            m = a[:3] + t[:, None] * e
            s = np.cross(e, (0, 1, 0))
            s /= np.sqrt(s @ s)
            q = P - m
            x = q @ s
            n = q - x[:, None] * s
            r = np.maximum(np.abs(x) - (a[3] + (b[3] - a[3]) * t), np.sqrt((n * n).sum(1)) - flat)
            take = r < best
            best[take], across[take] = r[take], x[take]
        over = (P - L[-1, :3]) @ d + notch * np.maximum(0, 1 - np.abs(across) / half[-1])
        return V.smax(best, over, 0.004)
    return f


def big_bow(at, loop=(0.125, 0.052, 0.034), ends=None, tilt=16, lean=0, knot=(0.026, 0.022, 0.03)):
    """The bow at a back (its flat side towards -Y): two loops, two ends, a knot."""
    x, y, z = at
    parts = [ribbon_loop((x + s * 0.006, y, z), *loop, (0, -tilt, lean), s) for s in (1, -1)]
    if ends:
        parts += [ribbon_end([(x + s * p[0], y + p[1], z + p[2]) for p in ends[0]], ends[1]) for s in (1, -1)]
    k = V.egg((x, y + 0.008, z), knot)
    return V.join(0.004, V.join(0.0, *parts), k)


def petal(a, r, points=5, deep=0.35):
    return r * (1 - deep + deep * np.abs(np.cos(points * a / 2)) ** 0.8)


# ---- the wearer, for pictures and checks ---------------------------------------


def wearer(animal="rabbit", sheet="strawberry"):
    """The unchanged approved walker with the worker's own picture."""
    rep = lp.recipe(f"plush_walk_{animal}", seed=1, game="cozy_bakery")
    obj = bpy.data.objects[rep["name"]]
    path = os.path.join(config.GAMES_DIR, "cozy_bakery", "plush", f"{sheet}.png")
    img = bpy.data.images.load(path)
    for m in obj.data.materials:
        for n in m.node_tree.nodes if m and m.use_nodes else ():
            if n.type == "TEX_IMAGE":
                n.image = img
    obj.hide_render = True
    return obj


def turns(arm, table):
    """{bone: quaternion about the toy's own axes} on the rest pose."""
    rig.pose(arm, {})
    b = arm.data.bones["Root"].matrix_local.to_3x3().to_quaternion()
    for bone, q in table.items():
        arm.pose.bones[bone].rotation_quaternion = b.inverted() @ q @ b
    bpy.context.view_layer.update()


def keys_pose(arm, press=0.0):
    """The right arm out over the register keys, as WorkerController turns it."""
    turns(arm, {"UpperArm.R": rig.rot(rig.X, 20 * press - 35) @ rig.rot(rig.Z, 62)})


def shell(obj):
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    F = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return co.reshape(-1, 3), F


def _cover(o, body, reach):
    """Per face of the wearer: is there cloth outside it, and does it stand out through cloth?"""
    co, F = shell(body)
    cc, cf = shell(o.obj)
    tree = BVHTree.FromPolygons(cc.tolist(), cf)
    over, through = np.zeros(len(F), bool), np.zeros(len(F), bool)
    mid = np.zeros((len(F), 3))
    for i, f in enumerate(F):
        p = co[list(f)]
        m = p.mean(0)
        n = np.zeros(3)
        for j in range(1, len(f) - 1):
            n += np.cross(p[j] - p[0], p[j + 1] - p[0])
        n /= max(np.sqrt(n @ n), 1e-12)
        mid[i] = m
        c, d = Vector(m), Vector(n)
        over[i] = tree.ray_cast(c, d, reach * STUDS)[0] is not None
        if not over[i]:
            hit = tree.ray_cast(c, -d, 0.03 * STUDS)
            through[i] = hit[0] is not None and hit[1].dot(d) > 0.2
    return over, through, mid / STUDS


def check(o, body, reach=0.07):
    """Faces of the wearer that lie under cloth at rest and show or stick out in a pose."""
    o.arm.animation_data.action = None
    rig.pose(o.arm, {})
    over, thr, mid = _cover(o, body, reach)
    out = {"covered": int(over.sum()), "rest_through": int(thr.sum()), "where_rest": np.round(mid[thr][:6], 2).tolist()}
    sc = bpy.context.scene

    def look(name):
        a, t, _ = _cover(o, body, reach)
        bad = (over & ~a) & t
        out[name] = {"through": int(bad.sum()), "bare": int((over & ~a & ~t).sum()), "where": np.round(mid[bad][:5], 2).tolist()}
    keys_pose(o.arm)
    look("Keys")
    rig.pose(o.arm, {})
    for info in o.clips:
        if info["name"] in ("Walk", "Wave"):
            o.arm.animation_data.action = bpy.data.actions[info["action"]]
            for f in (0.2, 0.7) if info["name"] == "Walk" else (0.4, 0.55):
                sc.frame_set(1 + round(f * info["frames"]))
                bpy.context.view_layer.update()
                look(f"{info['name']}{f}")
    o.arm.animation_data.action = None
    rig.pose(o.arm, {})
    return out


def export(o, game="cozy_bakery"):
    """exports/glb/<game>/<model>_<Animal>.glb: the clothes alone, skinned, with their picture; .json beside it."""
    path = os.path.join(config.EXPORTS_DIR, game, f"{o.model}.glb")
    o.arm.animation_data.action = None
    rig.pose(o.arm, {})
    o.obj.hide_render = o.arm.hide_render = False
    for x in bpy.context.view_layer.objects:
        x.select_set(x in (o.obj, o.arm))
    bpy.context.view_layer.objects.active = o.arm
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_skins=True, export_def_bones=False,
                              export_materials="EXPORT", export_image_format="AUTO", export_animations=False, export_cameras=False, export_lights=False, export_normals=True)
    o.obj.hide_render = o.arm.hide_render = True
    co = np.array([v.co for v in o.obj.data.vertices])
    lo, hi = co.min(0), co.max(0)
    from .exporter import _roblox_offset

    s = hi - lo
    data = {"name": o.model, "game": game, "category": "worker_outfit", "fits": o.animal, "glb": path, "texture": os.path.relpath(o.texture, config.REPO_ROOT),
            "tris": o.note["triangles"], "pieces": o.note["pieces"], "expected_size_studs": {"x": round(s[0], 3), "y": round(s[2], 3), "z": round(s[1], 3)},
            "pivot_offset_studs": _roblox_offset(-(lo + hi) / 2), "studio": f"ServerStorage.Assets.Outfits.{o.model}",
            "joints_studs": {k: [round(c * STUDS, 4) for c in p] for k, p in rig.joints(o.joints).items()}}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, default=float)
    return path
