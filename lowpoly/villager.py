"""Clothed animal villagers: collectible figurines with a skull, a body and a
wardrobe of their own, all on the walking plush's skeleton (lowpoly/rig.py).

Everything is a FORM: a function of points (n, 3) that is negative inside, in
shares of the standing height H (feet at z = 0, top of the skull near z = 1, front
is -Y, the villager's left is +X). Forms are mixed, grown, cut and painted; the
module turns them into one light skinned mesh with one painted picture.

    from lowpoly import villager as V
    v = V.Villager("Mochi", joints={"Ear": (0.2, 0.02, 0.95)})
    skull = V.join(0.08, V.egg((0, 0.01, 0.76), (0.27, 0.23, 0.23)), V.egg((0, -0.2, 0.68), (0.1, 0.08, 0.07)))
    v.shape(skull=skull, trunk=V.torso(chest=(0.14, 0.12), hips=(0.2, 0.17)), arm=V.arm(0.05), leg=V.leg(0.07),
            ear=V.both(V.egg((0.2, 0.02, 0.95), (0.07, 0.04, 0.07))))   # one skin, blended
    form, cuts = V.top(v, ease=0.02, hem=0.17)                          # a jumper: its outline and its openings
    v.wear("jumper", V.cloth(form, cuts), knitted, tris=2200, legs=0.2) # knitted(c) paints it, see Canvas
    v.button((0, 0.36), 0.016, "#B98255")                               # sewn on the front at x, z
    v.paint(fur)                                                        # fur(c) paints the skin
    v.eyes(x=0.12, z=0.78, w=0.04, h=0.045, iris=("#3A2418", "#8A5A38"), lid=0.4, lid_colour="#E9D3B4")
    v.build()                                                           # mesh, picture, skeleton, clips
    return v                                                            # recipes/villager_<id>.py: def build(V)

THE STYLE OF ALL VILLAGERS is the approved walking plushies': take plush() in place of shape() and eyes(). Then body,
limbs, felt colours and face are theirs, and only fur, ears, tail, markings and clothes are the villager's own:

    bear = V.approved("bear")                                   # skull(), RINGS, ear, tail; or your own, see villager_clover.py
    def face(p):
        V.felt_nose(p); V.smile(p); V.button_eyes(p)
    v = V.Villager("Mochi")                                     # 2.6 studs without ears, like the walkers
    v.plush(bear.skull(), bear.RINGS, bear.ear, bear.tail, face)
    fur: c.felt("caramel"); c.felt("cream", c.panel("muzzle")); c.stamp(at, form=v.parts["skull"]) for freckles
    linings: c.felt("rose", c.ear(at, turn, middle, half, front=0.012))  # a clean oval in the ear's own axes
Clothes on this body:
    form, cuts = V.top(v, ease=0.02, sleeve=0.02, cuff=0.27)    # parts sleeve and side below the armpit by itself (slit)
    jumper = V.join(0.008, V.cloth(form, cuts), V.roll(...)); jumper.split = form.split   # join() forgets it: hand it on
    v.wear("jumper", jumper, wool, legs=0.6)                    # form.split also keeps the arms' weights off the side
    v.wear("overalls", ..., arms=0)                             # anything without sleeves: trousers, vest, pinafore, apron
For the chubby legs leg_r is about 0.09. Look at --clip Wave: nothing may stretch from the hip to the wrist.

What is where:
  forms      egg tube leaf pad lathe | join grow cut both mirrored | torso arm leg, paths ARM, WIDE_ARM, LEG
  clothes    top (jumper, cardigan, vest, shirt, blouse, raincoat: sleeves, opening, ribbing), skirt (dress,
             pinafore), trousers (also overalls: bib and straps), collar, roll (rolled neck, scarf), pocket, patch
             (raised, own outline), relief (raised cables, see plait), cloth
             (cuts a form open with a real, hollow edge), Villager.button
  openings   plane above wrist front_gap; band and ruffle shape the edge at one
  paint      Canvas: fill mix tone soft inside part dots stamp, torso_uv sleeve_uv leg_uv along_arm on_arm;
             patterns ribs wales knit cable gingham argyle; embroidery daisy toast star heart moon, or your
             own on a Canvas.stamp (Stamp: lay sew disc line poly)
  Villager   shape wear button paint eyes fine build check; export(v)
Round body: V.arm(r, path=V.WIDE_ARM), or a raised sleeve drags the side along. Cloth walls: thick 0.011 or more,
and less than ease. Read Villager.check's numbers and look at the walk and Wave pictures before you call one done.
A paint function gets a Canvas c with c.P, c.N, c.x, c.y, c.z (arrays) and changes c.col. Trial builds: V.QUICK = True
(coarse net, 512 picture). scripts/villager.py draws the pictures and exports.
"""

import json
import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import config, plush, rig, sewn, velvet
from .prop import Prop

QUICK = False
smooth, clouds = velvet.smooth, velvet.clouds
# The arms hang from narrow shoulders, past the skeleton's elbow (0.25, 0.39).
ARM = [(0.07, 0.002, 0.46), (0.115, 0.003, 0.446), (0.16, 0.003, 0.424), (0.2, 0.0, 0.396), (0.236, -0.006, 0.361), (0.263, -0.013, 0.324), (0.283, -0.02, 0.287), (0.298, -0.026, 0.256)]
# For a round body: the arms stand out over the belly, so that a sleeve never grows onto the garment's side.
WIDE_ARM = [(0.07, 0.002, 0.46), (0.12, 0.003, 0.453), (0.17, 0.003, 0.441), (0.215, 0.0, 0.421), (0.255, -0.006, 0.392), (0.287, -0.013, 0.357), (0.31, -0.02, 0.32), (0.326, -0.026, 0.286)]
LEG = [(0.088, 0.0, 0.27), (0.1, 0.0, 0.2), (0.108, 0.0, 0.13), (0.112, 0.0, 0.07)]
F32 = np.float32


# ---- forms -------------------------------------------------------------------


def smin(a, b, k):
    if np.isscalar(k) and k <= 0:
        return np.minimum(a, b)
    k = np.maximum(k, 1e-6)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def smax(a, b, k):
    return -smin(-a, -b, k)


def spin(turn):
    """Rotation matrix from degrees about x, then y, then z."""
    r = Matrix.Identity(3)
    for ax, d in zip("XYZ", turn):
        r = Matrix.Rotation(math.radians(d), 3, ax) @ r
    return np.array(r, dtype=F32)


def _round(x, y, z, a, b, c):
    k1 = np.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2)
    k2 = np.sqrt((x / a**2) ** 2 + (y / b**2) ** 2 + (z / c**2) ** 2)
    return np.where(k2 > 1e-6, k1 * (k1 - 1) / np.maximum(k2, 1e-6), -np.minimum(np.minimum(a, b), c))


def egg(at, r, turn=(0, 0, 0), taper=0.0):
    """Ellipsoid. taper > 0 narrows it towards its top, < 0 towards its foot."""
    R, at = spin(turn), np.array(at, F32)

    def f(P):
        q = (P - at) @ R
        s = 1 - taper * np.clip(q[:, 2] / r[2], -1, 1) if taper else 1.0
        return _round(q[:, 0] / s, q[:, 1] / s, q[:, 2], *r)
    return f


def curve(points, steps=5):
    """A smooth line through points (any dimension)."""
    p = np.array(points, float)
    if len(p) < 3 or steps < 2:
        return p
    e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(e) - 2):
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * e[i] + (e[i + 1] - e[i - 1]) * t + (2 * e[i - 1] - 5 * e[i] + 4 * e[i + 1] - e[i + 2]) * t * t
                              + (3 * e[i] - e[i - 1] - 3 * e[i + 1] + e[i + 2]) * t**3))
    return np.array(out + [p[-1]])


def tube(path, radii, steps=1, flat=1.0):
    """A limb, strand or tail along a path; radii one per point or one number.
    flat < 1 squeezes it from front to back; steps > 1 rounds the path."""
    if np.isscalar(radii):
        radii = [radii] * len(path)
    line = curve([(*c, r) for c, r in zip(path, radii)], steps).astype(F32)
    if flat != 1.0:
        line[:, 1] /= flat

    def f(P):
        best = np.full(len(P), 9.0, F32)
        if flat != 1.0:
            P = P / np.array([1, flat, 1], F32)
        for a, b in zip(line, line[1:]):
            d = b[:3] - a[:3]
            t = np.clip(((P - a[:3]) @ d) / max(d @ d, 1e-9), 0, 1)
            q = P - a[:3] - t[:, None] * d
            best = np.minimum(best, np.sqrt((q * q).sum(1)) - (a[3] + (b[3] - a[3]) * t))
        return best * min(1.0, flat)
    return f


def _table(points):
    c = curve(points, 10)
    return lambda t: np.interp(t, c[:, 0], c[:, 1])


ROUND_EAR = ((0, 0.45), (0.25, 0.85), (0.5, 1.0), (0.8, 0.72), (0.95, 0.36), (1, 0.12))


def leaf(at, turn, length, width, thick, outline=ROUND_EAR, cup=0.5, bend=0.0, curl=0.0):
    """An ear, gill or fin: a blade that grows from `at` along its own +Z (turn:
    degrees about x, y, z), its hollow side towards -Y. outline: (share of the
    length, share of width). cup: how far the rims come forward; bend: how far
    the tip leans forward (> 0) as a share of the length; curl: sideways.
    f.local(P) gives (x, t) on the blade, x in half widths, for painting."""
    R, at, wide = spin(turn), np.array(at, F32), _table(outline)

    def place(P):
        q = (P - at) @ R
        t = np.clip(q[:, 2] / length, 0, 1)
        w = width * wide(t)
        return q, t, w, q[:, 0] - curl * length * t * t

    def f(P):
        q, t, w, x = place(P)
        d = np.minimum(thick * (0.6 + 0.4 * wide(t)), 0.9 * w)
        y = q[:, 1] + bend * length * t * t + cup * w * (np.minimum((x / w) ** 2, 1.6) - 0.35) * smooth(0, 0.25, t)
        over = np.maximum(np.maximum(q[:, 2] - length + d, -q[:, 2]), 0)
        return (np.sqrt(np.maximum(np.abs(x) - w + d, 0) ** 2 + y**2 + over**2) - d) * 0.8

    def local(P):
        _, t, w, x = place(P)
        return x / w, t
    f.local = local
    f.front = lambda N: -(N @ R)[:, 1]  # > 0 on the hollow side
    return f


def pad(at, half, r=0.02, turn=(0, 0, 0)):
    """A box with round edges, half its size per axis."""
    R, at, b = spin(turn), np.array(at, F32), np.array(half, F32) - r

    def f(P):
        q = np.abs((P - at) @ R) - b
        return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - r
    return f


def lathe(profile, deep=1.0, at=(0, 0), folds=0, depth=0.0, from_z=None, phase=0.0):
    """A turned form: profile is (z, radius) from the bottom up. deep: front to
    back as a share of the width. folds of the given depth grow from from_z
    down to the lowest point: a skirt that hangs."""
    p = sorted(profile)
    R = _table(p)
    lo, hi = p[0][0], p[-1][0]
    top_z = hi if from_z is None else from_z

    def f(P):
        x, y, z = P[:, 0] - at[0], (P[:, 1] - at[1]) / deep, P[:, 2]
        c = np.clip(z, lo, hi)
        r = R(c)
        if folds:
            r = r + depth * np.cos(folds * np.arctan2(y, x) + phase) * smooth(top_z, lo, c)
        lean = (R(np.minimum(c + 0.01, hi)) - R(np.maximum(c - 0.01, lo))) / 0.02
        return (np.sqrt(x * x + y * y) - r) / np.sqrt(1 + lean**2) * min(1, deep) + np.maximum(np.maximum(z - hi, lo - z), 0)
    return f


def join(k, *fs):
    """One form out of several, with fillets about k wide."""
    def f(P):
        out = fs[0](P)
        for g in fs[1:]:
            out = smin(out, g(P), k)
        return out
    return _like(f, fs[0])


def _like(f, form):
    """f keeps what is known of a garment: its torso, and where its sleeves are."""
    for k in ("torso", "split", "raw"):
        if hasattr(form, k):
            setattr(f, k, getattr(form, k))
    return f


def grow(f, d):
    return lambda P: f(P) - d


def cut(f, away, k=0.0):
    """f without the form `away`."""
    return lambda P: smax(f(P), -away(P), k)


def both(f):
    """The same form on the left (given) and on the right."""
    return lambda P: f(np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]))


def mirrored(f):
    return lambda P: f(P * np.array([-1, 1, 1], F32))


def slope(f, P, e=0.0015):
    """Direction in which the surface of f faces at P (unit), and f's gradient."""
    s = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], F32)
    n = sum(k * f((P + k * e).astype(F32))[:, None] for k in s)
    return n / np.maximum(np.sqrt((n * n).sum(1, keepdims=True)), 1e-9), n / (4 * e)


# ---- parts of a body ------------------------------------------------------------


def torso(chest=(0.13, 0.115), hips=(0.17, 0.15), neck=0.085, chest_z=0.415, hips_z=0.3, tall=(0.115, 0.13), belly=None, k=0.1):
    """Trunk with a neck up into the head. chest and hips: half width, half
    depth; tall: half height of either. belly: (x, y, z, radius) adds a tummy."""
    parts = [egg((0, 0.004, chest_z), (*chest, tall[0])), egg((0, 0.0, hips_z), (*hips, tall[1]))]
    if belly:
        parts.append(egg(belly[:3], (belly[3],) * 3))
    return join(k, *parts, tube([(0, 0.004, 0.43), (0, 0.008, 0.6)], [neck * 1.05, neck]))


def arm(r=0.045, wrist=None, hand=(0.046, 0.042, 0.052), thumb=0.022, k=0.03, path=ARM):
    """Both arms along path (ARM, or WIDE_ARM for a round body). hand: half sizes
    of the mitten. Leave a finger of air between the sleeve and the side: what
    touches at rest becomes one cloth and pulls a web when the arm lifts."""
    wrist = wrist or r * 0.9
    p = np.array(path)
    t = np.linspace(0, 1, len(p) - 1)
    f = tube(p[:-1], list(r + (wrist - r) * t))
    end = p[-2] * 0.45 + p[-1] * 0.55
    f = join(k, f, egg(end, hand, (0, -28, 0)))
    if thumb:
        f = join(0.02, f, egg(end + np.array([-0.028, -0.032, 0.018]), (thumb * 0.8, thumb, thumb * 1.15), (25, 0, 0)))
    f = both(f)
    f.path = path
    return f


def leg(r=0.055, ankle=None, foot=(0.06, 0.092, 0.05), ahead=0.035, toes=None, k=0.04, turn=rig.TURN):
    """Both legs along the skeleton's own line, with flat soles. foot: half
    sizes; ahead: how far its middle lies before the ankle. toes(q) may replace
    the foot by a form of your own, in the foot's frame (toes to -Y, middle of
    the ankle at 0, floor z = 0)."""
    ankle = ankle or r * 0.85
    limb = tube(LEG, [r, r, (r + ankle) / 2, ankle])
    own = toes or egg((0, -ahead, foot[2] * 0.82), foot)
    R, c = spin((0, 0, turn)), np.array([0.112, 0, 0], F32)
    f = join(k, limb, lambda P: own((P - c) @ R))
    return both(lambda P: smax(f(P), -P[:, 2], 0.022))


# ---- the shared face: see "The shared character style" in the standards --------

BEAR_SMILE = [(0.052, 0.681), (0.045, 0.6705), (0.034, 0.6635), (0.021, 0.6615), (0.009, 0.6645), (0.0, 0.6715)]


def approved(name):
    """The unchanged recipe of an approved walker (bear, rabbit, fox) as a module:
    its skull(), RINGS, ear, tail."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(f"approved_{name}", os.path.join(config.RECIPES_DIR, f"plush_walk_{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def button_eyes(p, x=0.126, z=0.756, r=0.0265, sides=8):
    """The plain glossy black button eyes, one highlight each. sides: 8 as on the
    approved walkers (plush.eye), 16 for a round outline in close-ups."""
    for s in (-1, 1):
        if sides == 8:
            plush.eye(p, s * x, z, r)
            p.bind("Head")
            continue
        c, n = plush.surface(p, s * x, z)
        n = (n + Vector((0, -1.2, 0))).normalized()
        p.lathe([(r * 0.95, -r * 0.6), (r, r * 0.05), (r * 0.72, r * 0.45), (0.0, r * 0.62)], sides=sides, at=c - n * r * 0.25, rot=plush.aim(n), color="button")
        p.smooth()
        plush.felt(p, "button", low=0.1, span=0.4)
        p.bind("Head")
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        p.lathe([(r * 0.24, -r * 0.2), (r * 0.2, r * 0.05), (0.0, r * 0.1)], sides=9, at=c + n * r * 0.25 + up * r * 0.36 + n.cross(up) * r * 0.24, rot=plush.aim(n), color="cottage_cream")
        p.smooth().shade(0)
        p.bind("Head")


def felt_nose(p, z=0.72, size=(0.045, 0.026, 0.031), wide=0.3, ramp="cocoa"):
    """A soft rounded triangle of felt; wide: how much broader it is on top."""
    c, _ = plush.surface(p, 0, z)
    plush.puff(p, c + Vector((0, 0.004, 0)), size, sides=12, rings=(0, 35, 65, 95, 180), shape=lambda d, q: (q.x * (1 + wide * d.z), q.y, q.z), tilt=(-10, 0, 0))
    plush.felt(p, ramp, low=0.12, span=0.5)
    p.bind("Head")


def smile(p, lips=BEAR_SMILE, top=0.697, r=0.0052):
    """The stitched smile. lips: its left half as (x, z), from the corner to the
    middle; top: where the short stitch under the nose begins (None: no stitch)."""
    if top:
        plush.stitch(p, [(0, top), (0, lips[-1][1] - 0.0035)], r, flat=0.6, blunt=True)
        p.bind("Head")
    plush.stitch(p, [(s * x, z) for s, row in ((-1, lips), (1, lips[-2::-1])) for x, z in row], r, flat=0.6)
    p.bind("Head")


def sewn_forms(build=None, long=1.0):
    """trunk, arm and leg of the approved plushies (sewn.trunk, arm, leg) as forms
    for clothes to lie on."""
    b = {**sewn.BUILD, **(build or {})}
    body = join(0.1, join(0.1, egg((0, 0.004, 0.405), (0.142 * b["chest"], 0.132 * b["chest"], 0.15)), egg((0, 0, 0.295), (0.202 * b["hips"], 0.176 * b["belly"], 0.145))),
                tube([(0, 0.004, 0.44), (0, 0.007, 0.53), (0, 0.008, 0.6)], [0.142, 0.124, 0.128]))
    limb = both(join(0.045, tube(sewn.ARM, [r * b["arm"] for r in sewn.ARM_R]), egg((0.25, -0.066, 0.318), (0.026,) * 3)))
    limb.path = sewn.ARM
    R, c, k = spin((0, 0, rig.TURN)), np.array([0.112, 0, 0], F32), b["foot"]
    thigh = join(0.05, tube(sewn.LEG, [r * b["leg"] for r in sewn.LEG_R]), egg((0.088, 0.002, 0.205), (0.088, 0.112, 0.085)))
    foot = egg((0, -0.043 * long, 0.046 * k), (0.084 * k, 0.128 * long, 0.074 * k))
    return {"trunk": body, "arm": limb, "leg": both(lambda P: smax(smin(thigh(P), foot((P - c) @ R), 0.075), -P[:, 2], 0.01))}


def _ball(skull, middle):
    """A head given as plush.former()'s (point, ray), as a form."""
    point, ray = skull
    c = Vector(middle)
    co = [tuple(point(ray(180 * j / 48, 360 * i / 64))) for j in range(1, 48) for i in range(64)]
    F = [(64 * j + i, 64 * j + (i + 1) % 64, 64 * j + 64 + (i + 1) % 64, 64 * j + 64 + i) for j in range(46) for i in range(64)]
    for row in (0, 46):  # close both poles, or the shading sees a dent there
        co.append(tuple(np.mean(co[64 * row : 64 * row + 64], 0)))
        F += [(64 * row + i, 64 * row + (i + 1) % 64, len(co) - 1) for i in range(64)]
    tree = BVHTree.FromPolygons(co, F)
    n, m = 61, 120  # radius by height and way round
    R = np.zeros((n, m + 1))
    for i in range(n):
        th = math.pi * i / (n - 1)
        for j in range(m):
            d = Vector((math.sin(th) * math.cos(math.tau * j / m), math.sin(th) * math.sin(math.tau * j / m), math.cos(th)))
            hit = tree.ray_cast(c + d * 0.9, -d)[0]
            R[i, j] = (hit - c).length if hit else 0.0
    R[:, m] = R[:, 0]
    R[R == 0] = np.median(R[R > 0])
    mid = np.array(middle, F32)

    def f(P):
        q = P - mid
        r = np.sqrt((q * q).sum(1)) + 1e-9
        a, b = np.arccos(np.clip(q[:, 2] / r, -1, 1)) / math.pi * (n - 1), (np.arctan2(q[:, 1], q[:, 0]) / math.tau % 1.0) * m
        i, j = np.minimum(a.astype(int), n - 2), np.minimum(b.astype(int), m - 1)
        a, b = a - i, b - j
        return (0.96 * (r - (R[i, j] * (1 - a) * (1 - b) + R[i + 1, j] * a * (1 - b) + R[i, j + 1] * (1 - a) * b + R[i + 1, j + 1] * a * b))).astype(F32)
    return f


def _rounded(net):
    """The sewn net with every face split once and its corners rounded off."""
    me = bpy.data.meshes.new("sewn")
    me.from_pydata([tuple(c) for c in net.at], [], net.faces)
    o = bpy.data.objects.new("sewn", me)
    bpy.context.scene.collection.objects.link(o)
    names, parts = sorted({b for w in net.w for b in w}), sorted(set(net.part))
    for b in names:
        g = o.vertex_groups.new(name=b)
        for i, w in enumerate(net.w):
            if w.get(b, 0) > 0:
                g.add([i], w[b], "REPLACE")
    me.attributes.new("part", "INT", "FACE").data.foreach_set("value", [parts.index(t) for t in net.part])
    m = o.modifiers.new("Round", "SUBSURF")
    m.levels = m.render_levels = 1
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    q = ev.to_mesh()
    out = sewn.Net()
    out.at = [v.co.copy() for v in q.vertices]
    out.w = [{names[g.group]: g.weight for g in sorted(v.groups, key=lambda g: -g.weight)[:4] if g.weight > 0.002} for v in q.vertices]
    out.faces = [tuple(f.vertices) for f in q.polygons]
    out.part = [parts[a.value] for a in q.attributes["part"].data]
    ev.to_mesh_clear()
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    for i, c in enumerate(out.at):
        out.at[i].z = max(c.z, 0.0)
    return out


def along_arm(P, path=ARM):
    """(s, angle, off): how far down the arm (0 shoulder to about 0.29), the way
    round it in radians (0 on top), and the distance from its line."""
    q = np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]])
    p = np.array(path, F32)
    best, s, ang, run = np.full(len(P), 9.0), np.zeros(len(P)), np.zeros(len(P)), 0.0
    for i, (a, b) in enumerate(zip(p, p[1:])):
        d = b - a
        L = float(np.sqrt(d @ d))
        u = d / L
        t = np.clip((q - a) @ u, -0.1 if i == 0 else 0, L if i < len(p) - 2 else L + 0.1)
        o = q - a - t[:, None] * u
        r = np.sqrt((o * o).sum(1))
        out = np.cross(np.array([0, 1, 0]), u)
        out /= np.sqrt(out @ out)
        take = r < best
        best[take], s[take] = r[take], run + t[take]
        ang[take] = np.arctan2(o[take] @ np.cross(u, out), o[take] @ out)
        run += L
    return s, ang, best


# ---- clothes ------------------------------------------------------------------


def plane(z, back=None, side=None):
    """Open below z (a hem). back and side: other heights at the back and over
    the hips, for a hem that curves."""
    def f(P):
        h = z
        if back is not None or side is not None:
            r = np.sqrt(P[:, 0] ** 2 + P[:, 1] ** 2) + 1e-6
            b, s = np.clip(P[:, 1] / r, 0, 1) ** 2, (np.abs(P[:, 0]) / r) ** 2
            h = z + (0 if back is None else back - z) * b + (0 if side is None else side - z) * s
        return h - P[:, 2]
    return f


def above(z, dip=0.0, wide=0.075):
    """Open above z (a neck); dip lowers the front by that much, for a V."""
    return lambda P: P[:, 2] - z + dip * np.maximum(0, 1 - np.abs(P[:, 0]) / wide) * smooth(0.02, -0.04, P[:, 1])


def wrist(s=0.24, reach=0.12, path=ARM):
    """Open from s down the arm on (sleeve end)."""
    def f(P):
        t, _, off = along_arm(P, path)
        return np.minimum(t - s, reach - off)
    return f


def front_gap(half=0.004, top=0.6, bottom=0.0):
    """Open down the middle of the front (cardigan, vest, coat)."""
    return lambda P: np.minimum(np.minimum(half - np.abs(P[:, 0]), -P[:, 1] - 0.02), np.minimum(top - P[:, 2], P[:, 2] - bottom))


def cloth(form, cuts=(), thick=0.014, deep=0.03, k=0.008):
    """The garment itself. cuts are open regions: forms that are > 0 where there
    is no cloth, or (form, hollow) with hollow False for an edge that lies flat
    on another garment. A hollow edge is a real one: `thick` cloth round a gap
    `deep` into the garment. Further in it is closed, so nothing shows through.
    Keep thick between 0.011 (thinner tears in the net) and ease - 0.002 (thicker
    meets the skin)."""
    cuts = [c if isinstance(c, tuple) else (c, True) for c in cuts]

    def f(P):
        d = form(P)
        out = d
        vals = [(c(P), hollow) for c, hollow in cuts]
        for c, _ in vals:
            out = smax(out, c, k)
        for c, hollow in vals:
            if hollow:
                out = smax(out, -np.maximum(d + thick, -(c + deep)), 0.004)
        return out
    f.raw = form
    return _like(f, form)


def band(form, opening, width=0.03, puff=0.006, edge=0.006):
    """Ribbing, a cuff or a turned hem: the last `width` before an opening
    stands `puff` further out (< 0 pulls it in)."""
    return _like(lambda P: form(P) - puff * smooth(-width - edge, -width + edge, opening(P)), form)


def ruffle(form, opening, width=0.02, puff=0.008, waves=14):
    """A frill along an opening; waves: how many round the body."""
    def f(P):
        return form(P) - puff * smooth(-width, 0, opening(P)) * (0.55 + 0.45 * np.cos(waves * np.arctan2(P[:, 1], P[:, 0])))
    return _like(f, form)


def top(v, ease=0.016, sleeve=0.014, hem=0.2, back=None, side=None, neck=0.5, dip=0.0, cuff=0.24, sleeves=True, rib=(0.03, -0.004), cuffs=(0.026, -0.002),
        body=None, open_front=False, blouse=0.0, k=0.05, slit=None):
    """Everything worn on the upper body. Returns (form, cuts) for cloth().
    ease / sleeve: how far it stands off the body and the arms; body: a form of
    your own for a boxier or hanging outline (joined with the body's, so the skin
    stays covered), or V.grow(trousers_form, 0.018) to hang over trousers;
    blouse: extra fullness of the sleeve above the cuff; cuff:
    where the sleeve ends (0.13 short, 0.24 wrist); sleeves False makes a vest;
    open_front a cardigan or coat; slit: half the gap that parts the sleeve from
    the side of the body below the armpit, so that a raised arm drags nothing along (0.006
    on the sewn body, else 0); rib and cuffs: (width, puff) of the bands."""
    trunk, limb = v.parts["trunk"], v.parts["arm"]
    path = getattr(limb, "path", ARM)
    slit = (0.006 if getattr(v, "dense", None) is not None else 0.0) if slit is None else slit
    openings = [plane(hem, back, side), above(neck, dip)]

    def core(P):
        d = trunk(P) - ease
        return smin(d, body(P), 0.03) if body else d

    def tubes(P):
        s, _, _ = along_arm(P, path)
        return smax(limb(P) - sleeve - blouse * np.exp(-(((s - cuff + 0.055) / 0.045) ** 2)), s - cuff, 0.006)

    def form(P):
        a = core(P)
        if not sleeves:
            return a
        b = tubes(P)
        out = smin(a, b, k * smooth(0.34, 0.41, P[:, 2]) + 0.002)
        if slit:  # only where the skin itself leaves room for it
            room = np.minimum(np.minimum(trunk(P), limb(P)), v.parts["leg"](P))
            h = slit * smooth(slit + 0.002, slit + 0.008, room) * smooth(0.405, 0.375, P[:, 2])
            out = np.where(h > 1e-4, smax(out, h - np.abs(a - b) / 2, 0.003), out)
        return out
    form.torso = core
    if sleeves:
        form.split = lambda P: core(P) - tubes(P)
    if rib:
        form = band(form, openings[0], *rib)
    if sleeves:
        end = wrist(cuff, path=path)
        openings.append(lambda P: np.minimum(end(P), 3 * (core(P) - 0.012)))  # never into the side of the body
        if cuffs:
            form = band(form, openings[-1], *cuffs)
    else:
        def hole(P):  # armholes
            return np.minimum(np.abs(P[:, 0]) - 0.085, 0.078 - np.hypot(P[:, 1] * 0.9, P[:, 2] - 0.43))
        openings.append(hole)
    if open_front:
        openings.append(front_gap(0.005 if open_front is True else open_front))
    return form, openings


def _reach(f, z):
    x = np.linspace(0, 0.5, 200, dtype=F32)
    return float(x[np.argmax(f(np.column_stack([x, 0 * x, 0 * x + z]).astype(F32)) > 0)])


def skirt(v, waist=0.33, hem=0.13, flare=0.24, deep=0.9, folds=9, depth=0.01, ease=0.016):
    """The hanging half of a dress: give it to top(body=...) with the same hem
    and rib=None, or join() it with a form."""
    r = max(0.1, _reach(v.parts["trunk"], waist) + ease)
    return lathe([(hem - 0.02, flare), (hem + (waist - hem) * 0.45, r + (flare - r) * 0.6), (waist, r), (waist + 0.05, r * 0.9)], deep, folds=folds, depth=depth, from_z=waist)


def trousers(v, over, ease=0.012, leg_r=0.07, ankle_r=None, hem=0.1, waist=0.34, cuffs=(0.028, 0.008), bib=None, bib_back=None, strap=(0.085, 0.018), seat=0.01, neck=0.075, room=0.01):
    """Trousers, or overalls with bib=(half width, top z, corner radius); returns
    (form, cuts). over: the form of what is worn beneath them (a top()'s form).
    strap: (how far from the middle, half width) of the shoulder straps; bib_back
    like bib; seat: extra room over the hips; room: over the legs; neck: how far the straps keep from
    the middle of the neck."""
    over = getattr(over, "torso", over)
    ankle_r = ankle_r or leg_r
    legs = both(tube([(0.09, 0, 0.27), (0.106, 0, 0.18), (0.112, 0, 0.1), (0.112, -0.004, 0.05)], [leg_r * 1.05, leg_r, (leg_r + ankle_r) / 2, ankle_r]))
    trunk, own_leg, hemline = v.parts["trunk"], v.parts["leg"], plane(hem)

    def form(P):
        low = smin(trunk(P) - ease - seat, legs(P), 0.05)
        low = smin(low, own_leg(P) - room, 0.01)
        return smin(low, over(P) - ease, 0.012)
    if cuffs:
        form = band(form, hemline, *cuffs)

    def keep(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        c = z - waist
        if bib:
            for (w, high, r), here in ((bib, y < 0), (bib_back or bib, y >= 0)):
                qx, qz = x - (w + 0.35 * np.maximum(0, waist + 0.04 - z)) + r, z - high + r
                d = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r
                c = np.where(here, smin(c, d, 0.02), c)
            off, half = strap
            c = np.minimum(c, np.maximum(np.maximum(np.abs(x - off) - half, 0.38 - z), neck - np.hypot(x, y)))
        return c
    return form, [hemline, (above(0.5), False), (keep, False)]


def collar(over, lift=0.013, width=0.055, front=0.012, neck_z=0.49, r0=0.075, scallops=0, bite=0.01, points=0.0, back=1.0, k=0.022):
    """A turned-down collar lying on the form `over`: two soft lobes that part at
    the front. scallops: number round the neck; points > 0 draws the front corners
    out (a shirt or sailor collar); back: width at the back as a share."""
    def f(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        s = np.sqrt(x * x + y * y) - r0 + np.maximum(neck_z - z, 0) * 0.9  # how far down from the neck
        a = np.arctan2(x, -y)  # 0 front, pi back
        w = width * (1 + (back - 1) * smooth(1.2, 2.6, a) + points * np.exp(-(((a - 0.42) / 0.28) ** 2)))
        if scallops:
            w = w - bite + bite * np.abs(np.cos(scallops * a / 2))
        gap = np.where(y < 0, front + 0.25 * np.maximum(s, 0) - x, -1.0)
        edge = smax(s - w, gap, k)
        return smax(smax(over(P) - lift, edge, 0.008), z - neck_z - 0.035, 0.008)
    return f


def roll(z=0.49, r=0.1, thick=0.026, deep=0.95, tilt=0.0, y=0.0, tall=1.0):
    """A ring round the neck: a rolled jumper neck or a scarf. tilt > 0 lowers
    the front."""
    def f(P):
        q = np.sqrt(P[:, 0] ** 2 + ((P[:, 1] - y) / deep) ** 2) - r
        return _round(q, 0 * q, P[:, 2] - z - tilt * P[:, 1], thick, 1.0, thick * tall)
    return f


def pocket(over, x, z, half=(0.04, 0.035), lift=0.008, r=0.014, back=False):
    """A patch pocket lying on the form `over`, on the front at x, z. A tall narrow
    one, half=(0.018, 0.14), is the button placket of a coat, shirt or cardigan:
    put it over the opening before you sew the buttons on."""
    def f(P):
        qx, qz = np.abs(P[:, 0] - x) - half[0] + r, np.abs(P[:, 2] - z) - half[1] + r
        d = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r
        lip = 0.004 * smooth(z + half[1] - 0.014, z + half[1] - 0.010, P[:, 2])
        return smax(smax(over(P) - lift - lip, d, 0.006), -P[:, 1] if back else P[:, 1], 0.004)
    return f


def patch(v, over, at, size, outline, lift=0.008, turn=0.0, grow=0.0, back=False, steps=4):
    """A thin raised piece lying on the form `over` (sewn-on toast, a leaf-shaped
    fastener): outline is a list of (a, b) as for Stamp.poly, and at, size and turn
    are those of Canvas.stamp(..., form=over), so that paint and shape agree."""
    p, right, up, n = _frame(v, at, turn, back, over)

    def f(P):
        q = P - p
        d = (_poly(q @ right / size, q @ up / size, outline, steps) - grow) * size
        return smax(smax(over(P) - lift, d, 0.005), np.abs(q @ n) - 0.07, 0.0)
    return f


def relief(form, height, high=0.006):
    """form with a raised pattern: height(P) gives 0..1 (see plait)."""
    return _like(lambda P: form(P) - high * height(P), form)


def _frame(v, at, turn=0.0, back=False, form=None, normal=None):
    if len(at) == 2:
        at, n = v.spot(at, back, form)
    else:
        at, n = np.asarray(at, float), (0, 1 if back else -1, 0)
    n = np.asarray(n if normal is None else normal, float)
    n = n / np.sqrt(n @ n)
    right = -np.cross(n, (0, 0, 1.0))
    right = right / np.sqrt(right @ right)
    up = -np.cross(right, n)
    t = math.radians(turn)
    return at, right * math.cos(t) + up * math.sin(t), up * math.cos(t) - right * math.sin(t), n


def _poly(a, b, pts, steps=1):
    p = np.array(pts, float)
    if steps > 1:
        n = len(p)
        p = curve(np.vstack([p[-2:], p, p[:2]]), steps)[2 * steps : (n + 2) * steps]
    best, inside = np.full(len(a), 9.0), np.zeros(len(a), bool)
    for q, r in zip(p, np.roll(p, -1, 0)):
        d = r - q
        t = np.clip(((a - q[0]) * d[0] + (b - q[1]) * d[1]) / max(d @ d, 1e-12), 0, 1)
        best = np.minimum(best, np.hypot(a - q[0] - t * d[0], b - q[1] - t * d[1]))
        if q[1] != r[1]:
            inside ^= ((q[1] > b) != (r[1] > b)) & (a < (r[0] - q[0]) * (b - q[1]) / (r[1] - q[1]) + q[0])
    return np.where(inside, -best, best)


# ---- paint ---------------------------------------------------------------------


def rgb(c):
    return velvet._rgb(c) if isinstance(c, str) else np.asarray(c, float)


def shade(c, k):
    """Darker (< 0, a little warmer) or lighter (> 0)."""
    c = rgb(c)
    return c * (1 + k * np.array([0.75, 1.0, 1.05])) if k < 0 else c + (1 - c) * k


_RAMPS = {}


def _ramps():
    if not _RAMPS:
        with open(os.path.join(config.GAMES_DIR, "cozy_bakery", "palette_plush.json"), encoding="utf-8") as f:
            _RAMPS.update(json.load(f)["ramps"])
    return _RAMPS


class Canvas:
    """The texels of one piece: where they lie (P, N), and their colour (col)."""

    def __init__(self, v, P, N, texel, form=None):
        self.v, self.P, self.N, self.texel, self.form = v, P, N, texel, form
        self.x, self.y, self.z = P[:, 0], P[:, 1], P[:, 2]
        self.col = np.ones((len(P), 3)) * 0.5

    def fill(self, c):
        self.col[:] = rgb(c)

    def mix(self, c, a):
        """Lay colour c over with strength a (0..1, one per texel)."""
        a = np.clip(np.broadcast_to(a, len(self.P)), 0, 1)[:, None]
        self.col = self.col * (1 - a) + rgb(c) * a

    def felt(self, ramp, a=1.0, low=0.25, span=0.45, near=()):
        """The approved plushies' matte cloth (plush.felt): one broad light from
        above on a ramp of five tones, a name of the plush palette or five hex
        colours, laid over with strength a. near: (point, radius, strength) darker."""
        u = low + span * (0.5 + 0.5 * self.N @ np.array(plush.UP))
        for at, r, k in near:
            u = u - k * np.maximum(0, 1 - np.sqrt(((self.P - np.asarray(at)) ** 2).sum(1)) / r)
        stops = np.array([rgb(c) for c in (_ramps()[ramp]["colors"] if isinstance(ramp, str) else ramp)])
        t = np.clip(u, 0.03, 1) * (len(stops) - 1)
        self.mix(np.stack([np.interp(t, np.arange(len(stops)), stops[:, i]) for i in range(3)], 1), a)

    def panel(self, *parts, edge=0.0025):
        """0..1 on the parts of the sewn skin so named (muzzle, tummy, earliningL,
        soleL, tailtip, armL, footL ...), with the outline the net gave them."""
        P, F, part, tree = self.v.dense_net
        inside = np.array([t in parts for t in part])
        seen, rim = {}, []
        for i, f in enumerate(F):
            for a, b in zip(f, f[1:] + f[:1]):
                e = (min(a, b), max(a, b))
                if e in seen and inside[seen[e]] != inside[i]:
                    rim.append(e)
                seen[e] = i
        own = P[np.unique([k for i in np.flatnonzero(inside) for k in F[i]])]
        near = np.flatnonzero(((self.P > own.min(0) - 0.02) & (self.P < own.max(0) + 0.02)).all(1))
        out = np.zeros(len(self.P))
        if len(near):
            q, best = self.P[near], np.full(len(near), 9.0)
            for a, b in rim:
                d = P[b] - P[a]
                t = np.clip((q - P[a]) @ d / max(d @ d, 1e-12), 0, 1)
                best = np.minimum(best, ((q - P[a] - t[:, None] * d) ** 2).sum(1))
            hit = np.array([inside[tree.find_nearest(c)[2]] for c in q.tolist()])
            out[near] = smooth(edge, -edge, np.where(hit, -1, 1) * np.sqrt(best))
        return out

    def ear(self, at, turn, middle, half, bend=0.0, front=None, edge=0.003):
        """0..1 inside an oval laid on both ears, for a lining or a dyed ear with a
        clean soft outline. at, turn (degrees): the place and Euler angles the left
        ear is set with (sewn.blade); middle, half: of the oval, in the straight ear's
        own (x, z), or (x, y, z) for a whole egg; bend: x += bend * z**2, as the ear's;
        front: only where y is less than this (the lining's side)."""
        P = np.column_stack([np.abs(self.x), self.y, self.z]) - np.array(at)
        q = P @ np.array(Euler([math.radians(a) for a in turn], "XYZ").to_matrix())
        q[:, 0] -= bend * q[:, 2] ** 2
        y = q[:, 1]
        if len(half) == 2:
            q = q[:, [0, 2]]
        r = np.sqrt((((q - np.array(middle)) / np.array(half)) ** 2).sum(1))
        a = smooth(edge, -edge, (r - 1) * min(half))
        return a if front is None else a * smooth(front + 0.003, front, y)

    def tone(self, k):
        """Lighter / darker by an array round 0."""
        k = np.broadcast_to(np.asarray(k, float), len(self.P))
        self.col = np.clip(self.col * (1 + k)[:, None], 0, 1)

    def soft(self, d, edge=0.012, wobble=0.006, size=0.05, seed=1):
        """0..1 inside the form values d < 0, with a soft, slightly uneven edge."""
        if wobble:
            d = d + wobble * clouds(self.P, size, seed)
        return smooth(edge, -edge, d)

    def inside(self, form, **kw):
        return self.soft(form(self.P), **kw)

    def part(self, form, rest, edge=0.005, bias=0.0, wobble=0.0):
        """0..1 where the skin belongs to form rather than to rest (a nose, an ear
        or a hoof against the head or limb it grows from)."""
        return self.soft(form(self.P) - rest(self.P) - bias, edge, wobble)

    def dots(self, points, r, c, edge=0.003, k=1.0, squash=1.0):
        """Freckles: round spots on the skin at points (x, y, z); r one or many."""
        for i, p in enumerate(points):
            q = self.P - np.asarray(p)
            rr = r[i % len(r)] if hasattr(r, "__len__") else r
            self.mix(c, k * smooth(edge, -edge, np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2 + (q[:, 2] * squash) ** 2) - rr))

    def stamp(self, at, size=1.0, turn=0.0, back=False, form=None, normal=None):
        """A flat drawing place lying on the villager: at (x, z) on the front (or
        back) or a point (x, y, z). Returns a Stamp with coordinates a (to the
        viewer's right), b (up), in units of size."""
        at, right, up, n = _frame(self.v, at, turn, back, form, normal)
        q = self.P - at
        near = (self.N @ n > 0.1) & (np.abs(q @ n) < 0.09)
        return Stamp(self, q @ right / size, q @ up / size, near, self.texel / size)

    # coordinates for cloth patterns (across, along), in shares of H
    def torso_uv(self, deep=0.9, r=0.16):
        return np.arctan2(self.x, -self.y / deep) * r, self.z

    def sleeve_uv(self, r=0.055):
        s, a, _ = self.along_arm()
        return a * r, s

    def along_arm(self):
        """along_arm for the texels: (how far down, way round, distance)."""
        return along_arm(self.P, getattr(self.v.parts["arm"], "path", ARM))

    def leg_uv(self, r=0.07):
        return np.arctan2(np.abs(self.x) - 0.108, -self.y) * r, self.z

    def on_arm(self, edge=0.006):
        """0..1: how much a texel belongs to a sleeve."""
        split = getattr(self.form, "split", None)
        return smooth(-edge, edge, split(self.P)) if split else 0 * self.x


class Stamp:
    def __init__(self, c, a, b, near, px):
        self.c, self.a, self.b, self.near, self.px = c, a, b, near, px

    def lay(self, colour, d, edge=None, k=1.0):
        """Fill where d < 0 (d in units of the stamp's size), clean edge."""
        e = edge or 0.8 * self.px
        self.c.mix(colour, k * self.near * smooth(e, -e, d))

    def disc(self, x, y, r, ry=None, turn=0.0):
        t = math.radians(turn)
        a, b = self.a - x, self.b - y
        a, b = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
        return _round(a, b, 0 * a, r, ry or r, 1.0)

    def line(self, pts, w, steps=6):
        """Distance to a smooth line, w its half width (a number or one per point)."""
        w = [w] * len(pts) if np.isscalar(w) else w
        L = curve([(*p, q) for p, q in zip(pts, w)], steps)
        best = np.full(len(self.a), 9.0)
        for p, q in zip(L, L[1:]):
            d = q[:2] - p[:2]
            t = np.clip(((self.a - p[0]) * d[0] + (self.b - p[1]) * d[1]) / max(d @ d, 1e-12), 0, 1)
            best = np.minimum(best, np.hypot(self.a - p[0] - t * d[0], self.b - p[1] - t * d[1]) - (p[2] + (q[2] - p[2]) * t))
        return best

    def poly(self, pts, steps=1):
        """Distance to a closed outline (rounded when steps > 1)."""
        return _poly(self.a, self.b, pts, steps)

    def sew(self, colour, d, angle=20, rim=0.05, k=0.08, wide=0.12):
        """Embroidered patch: fill, a darker sewn rim, satin stitches."""
        self.lay(shade(colour, -0.28), d - rim * 0.5)
        self.lay(colour, d + rim * 0.5)
        self.stitches(d, angle, k, wide)

    def stitches(self, d, angle=20, k=0.08, wide=0.12):
        t = math.radians(angle)
        self.c.tone(k * np.sin((self.a * math.cos(t) + self.b * math.sin(t)) * math.tau / wide) * self.near * smooth(self.px, -self.px, d))


def daisy(c, at, size=0.03, petals=8, white="#FFF8EA", heart="#F2B63C", turn=0.0, leaf=None, **kw):
    s = c.stamp(at, size, turn, **kw)
    if leaf:
        for x in (-1, 1):
            s.sew(leaf, s.disc(x * 0.95, -0.8, 0.5, 0.24, x * 38), 40)
    r, a = np.hypot(s.a, s.b), np.arctan2(s.b, s.a)
    d = r - (0.6 + 0.4 * np.abs(np.cos(petals * a / 2)) ** 0.7)
    s.lay(shade(white, -0.3), d - 0.07)
    s.lay(white, d)
    s.lay(shade(white, -0.16), np.maximum(np.abs(np.cos(petals * a / 2)) * r - 0.09, d), k=0.8)
    s.lay(shade(heart, -0.25), r - 0.36)
    s.lay(heart, r - 0.3)


TOAST = [(-0.78, -0.9), (0.78, -0.9), (0.84, -0.6), (0.8, 0.1), (1.0, 0.42), (0.86, 0.82), (0.42, 0.98), (0, 0.94), (-0.42, 0.98), (-0.86, 0.82), (-1.0, 0.42), (-0.8, 0.1), (-0.84, -0.6)]


def toast(c, at, size=0.07, turn=0.0, crust="#A9693A", crumb="#F6D79B", butter="#FFF0A6", **kw):
    s = c.stamp(at, size, turn, **kw)
    d = s.poly(TOAST, 4)
    s.sew(crust, d - 0.02, 90, 0.07, 0.10, 0.11)
    s.lay(shade(crumb, -0.16), d + 0.17)
    s.lay(crumb, d + 0.21)
    s.stitches(d + 0.21, 25, 0.035, 0.13)
    q = np.maximum(np.abs((s.a - 0.05) * 0.94 + (s.b - 0.05) * 0.34), np.abs((s.b - 0.05) * 0.94 - (s.a - 0.05) * 0.34)) - 0.27
    s.lay("#D9A95A", q - 0.05, k=0.8)
    s.lay(butter, q)
    s.lay("#FFFBE0", s.line([(-0.1, 0.13), (0.07, 0.19)], 0.03))


def star(c, at, size=0.02, colour="#FFE9A8", points=5, fat=0.5, turn=0.0, **kw):
    s = c.stamp(at, size, turn, **kw)
    s.sew(colour, s.poly([(math.sin(math.pi * i / points) * r, math.cos(math.pi * i / points) * r) for i, r in enumerate([1, fat] * points)]), 35)


def heart(c, at, size=0.03, colour="#F08C9B", turn=0.0, soft=None, k=1.0, **kw):
    """Sewn, or with soft=edge a painted marking (cheeks)."""
    s = c.stamp(at, size, turn, **kw)
    x, y = np.abs(s.a), s.b + 0.15
    d = np.hypot(x * 0.95, y - 0.62 * np.sqrt(np.minimum(x, 1.2))) - 0.72
    if soft:
        s.lay(colour, d, soft / size, k)
    else:
        s.sew(colour, d)


def moon(c, at, size=0.03, colour="#FFE9A8", turn=20, **kw):
    s = c.stamp(at, size, turn, **kw)
    s.sew(colour, np.maximum(s.disc(0, 0, 1), -s.disc(0.5, 0.18, 0.85)), 60)


# patterns: arrays round 0 for Canvas.tone, or masks 0..1; u across, w along, in shares of H


def ribs(u, period=0.016, k=0.13):
    return k * (np.abs(np.sin(math.pi * u / period)) ** 0.7 - 0.6)


def wales(u, period=0.0125, k=0.13):
    """Corduroy: narrow round cords with a dark line between."""
    return k * (np.sqrt(np.abs(np.sin(math.pi * u / period))) - 0.72)


def knit(u, w, size=0.013, k=0.11):
    """Plain stocking stitch: rows of little V's."""
    col = u / size
    x = np.abs(col - np.floor(col) - 0.5) * 2  # 0 in the middle of a V, 1 between
    row = (w / size * 1.15 + 0.55 * x) % 1.0
    return k * (np.sin(math.pi * row) ** 0.8 * (1 - 0.55 * smooth(0.75, 1.0, x)) - 0.55)


def plait(u, w, width=0.026, period=0.075):
    """The height 0..1 of cable()'s two strands, for relief()."""
    t = w / period * math.pi
    out = np.zeros(len(u))
    for ph in (0.0, math.pi):
        d = np.abs(u - 0.5 * width * np.sin(t + ph)) / (0.62 * width)
        out = np.maximum(out, np.sqrt(np.clip(1 - d * d, 0, 1)) * (0.78 + 0.22 * np.cos(t + ph)))
    return out


def cable(u, w, width=0.026, period=0.075, ground=-0.24):
    """A two-strand plait along w round u = 0, `width` half its width. Returns
    (tone, mask). ground: the tone beside the strands."""
    t = w / period * math.pi
    out, high = np.full(len(u), ground), np.full(len(u), -9.0)
    for ph in (0.0, math.pi):
        mid = 0.52 * width * np.sin(t + ph)
        z = np.cos(t + ph)  # which strand lies on top
        d = np.abs(u - mid) / (0.52 * width)
        body = np.sqrt(np.clip(1 - d * d, 0, 1))
        twist = 0.05 * np.sin((w + np.sign(z) * u * 0.9) / 0.0085 * math.tau)
        take = (d < 1) & (z > high)
        out = np.where(take, -0.2 + 0.32 * body + twist * body, out)
        high = np.where(take, z, high)
    return out, smooth(1.12, 1.0, np.abs(u) / width)


def gingham(u, w, period=0.045):
    """0, 0.5 or 1 per square: mix the second colour in with it."""
    f = lambda x: smooth(0.2, 0.3, np.abs((x / period) % 1.0 - 0.5))
    return 0.5 * f(u) + 0.5 * f(w)


def argyle(u, w, wide=0.07, tall=0.1):
    """Distance-like value: < 0 inside every diamond."""
    return (np.abs((u / wide) % 1.0 - 0.5) + np.abs((w / tall) % 1.0 - 0.5) - 0.46) * min(wide, tall)


# ---- eyes ------------------------------------------------------------------------


def draw_eyes(c, x, z, w=0.04, h=0.045, tilt=0.0, iris=("#2B1A12", "#7A4A2C"), pupil="#1E120D", white=None, look=(0.0, 0.0), size=0.86, pupil_size=0.5, square=2.2,
              lid=0.0, lid_colour="#D9B48C", lid_tilt=0.0, lid_bow=0.25, lower=0.0, line="#2A1A14", line_w=0.09, lashes=0, shine=0.24, ring=None, slit=1.0):
    """Both eyes, painted flat on the face with forms of their own. x, z: middle
    of the left one; w, h: half sizes; tilt: outer corner up (degrees); square:
    2 is an ellipse, 3 boxier. white: colour round the iris (None: the iris fills
    the eye); size: the iris as a share of the eye; look: shifts it. lid 0..1:
    how far the upper lid is down, lid_tilt lowers its outer end, lid_bow curves
    it; lower: the same from below. ring: a field round the eye (colour, share).
    slit: width of the pupil against its height (0.4 a cat, 1.5 a frog)."""
    form = c.v.parts["skull"]
    for side in (1, -1):
        s = c.stamp((side * x, z), 1.0, side * tilt, form=form)
        X, Y, px = s.a * side / w, s.b / h, s.px / w  # X grows outwards
        rho = (np.abs(X) ** square + np.abs(Y) ** square) ** (1 / square)
        d, near = rho - 1, s.near & (rho < 2.2)

        def lay(col, dd, k=1.0, e=None):
            e = e or 0.8 * px
            c.mix(col, k * near * smooth(e, -e, dd))
        if ring:
            lay(ring[0], rho - ring[1], 0.9, 0.16)
        lay(shade(line, 0.25), d - 0.1, 0.35, 0.16)
        lay(line, np.maximum(d - line_w * 0.6, Y - 1.05 + 1.9 * lid) if lid > 0.2 else d - line_w * 0.6)
        if lid > 0.2:  # a soft crease above a heavy lid
            lay(shade(lid_colour, -0.22), d - line_w * 0.5, 0.75)
        lay(white or iris[0], d + line_w * 0.25)
        if white:
            lay(shade(white, -0.22), np.maximum(d + line_w * 0.25, 0.45 - Y), 0.8, 0.3)
        iy = Y - look[1]
        q = np.sqrt((X - look[0]) ** 2 + (iy * (h / w if white else 1.0)) ** 2) / size
        inside = d + line_w * 0.3
        grad = smooth(0.55, -0.85, iy / size)[:, None]
        col = rgb(iris[0]) * (1 - grad) + rgb(iris[1]) * grad
        a = (near * smooth(px, -px, np.maximum(q - 1, inside)))[:, None]
        c.col = c.col * (1 - a) + col * a
        if white:
            lay(shade(iris[0], -0.35), np.maximum(np.abs(q - 0.96) - 0.07, inside), 0.8)
        if pupil_size:
            qp = q if slit == 1.0 else np.sqrt(((X - look[0]) / slit) ** 2 + (iy * (h / w if white else 1.0)) ** 2) / size
            lay(pupil, np.maximum(qp - pupil_size, inside), 1.0, 0.07)
        # glints sit on the same side of both eyes: light has one direction
        high = min(0.36, (1 - 2 * lid - shine - 0.12) / size) if lid > 0.2 else 0.36  # below a lowered lid
        for gx, gy, r, k in ((-0.32, high, shine, 1.0), (0.34, -0.45, shine * 0.48, 0.8)):
            lay("#FFFDF6", np.maximum(np.hypot(s.a / w - gx * size - look[0] * side, (s.b / h - gy * size - look[1]) * h / w) - r, inside), k)
        edge = 1 - 2 * lid - lid_tilt * X + lid_bow * (0.5 - X**2)
        if lid > 0:
            over = np.maximum(edge - Y, d - line_w * 0.75)
            lay(lid_colour, over)
            lay(shade(lid_colour, -0.16), np.maximum(over, Y - edge - 0.34), 0.7, 0.2)
            lay(line, np.maximum(np.abs(Y - edge) - line_w * (1.0 + 0.35 * X), d - line_w * 1.2))
        else:
            lay(line, np.maximum(np.abs(rho - 1.02) - line_w * np.clip(0.55 + 0.75 * Y + 0.25 * X, 0, 1.5), -Y - 0.1))
        if lower > 0:
            lay(lid_colour, np.maximum(Y + 1 - 2 * lower + 0.3 * (1 - X**2), d - line_w * 0.75))
        for i in range(lashes):
            t = math.radians(18 + 21 * i)
            p0 = np.array([math.cos(t), math.sin(t)])
            if lid > 0:
                p0[1] = min(p0[1], 1 - 2 * lid - lid_tilt * p0[0])
            dd = np.array([0.36, 0.24 - 0.02 * i]) * (1 - 0.14 * i)
            u = np.clip(((X - p0[0]) * dd[0] + (Y - p0[1]) * dd[1]) / (dd @ dd), 0, 1)
            lay(line, np.hypot(X - p0[0] - u * dd[0], Y - p0[1] - u * dd[1] - 0.05 * np.sin(math.pi * u)) - line_w * (0.75 - 0.5 * u))


# ---- meshing -------------------------------------------------------------------

BOX = ((-0.95, -0.62, -0.03), (0.95, 0.72, 1.62))


def net(f, h):
    """Quads on f = 0: (points, faces). Only blocks near the surface are measured."""
    B = 8
    lo = np.array(BOX[0], F32)
    n = [int(math.ceil((b - a) / h / B)) for a, b in zip(*BOX)]
    ax = [lo[i] + h * (np.arange(n[i]) * B + (B - 1) / 2) for i in range(3)]
    val = f(np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3).astype(F32))
    near = np.abs(val) < 0.87 * B * h * 1.9
    V = np.repeat(np.repeat(np.repeat(np.sign(val).reshape(n), B, 0), B, 1), B, 2).astype(F32)
    off = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    idx = np.stack(np.unravel_index(np.flatnonzero(near), n), -1) * B
    for s in range(0, len(idx), 100):
        g = (idx[s : s + 100, None] + off[None]).reshape(-1, 3)
        V[g[:, 0], g[:, 1], g[:, 2]] = f((lo + g * h).astype(F32))
    I = V < 0
    c = np.zeros([k - 1 for k in I.shape], np.int8)
    for d in np.ndindex(2, 2, 2):
        c += I[tuple(slice(k, None if k else -1) for k in d)]
    cell = np.argwhere((c > 0) & (c < 8))
    num = np.full(c.shape, -1, np.int32)
    num[tuple(cell.T)] = np.arange(len(cell))
    tot, cnt = np.zeros((len(cell), 3)), np.zeros(len(cell))
    for a in range(3):
        for d in np.ndindex(2, 2):
            p = np.insert(np.array(d), a, 0)
            q = p.copy()
            q[a] = 1
            va, vb = V[tuple((cell + p).T)], V[tuple((cell + q).T)]
            m = (va < 0) != (vb < 0)
            at = np.tile(p.astype(float), (len(cell), 1))
            at[:, a] = np.where(m, va / np.where(m, va - vb, 1), 0)
            tot[m] += at[m]
            cnt[m] += 1
    P = (lo + (cell + tot / cnt[:, None]) * h).astype(F32)
    F = []
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        s0, s1 = [slice(None)] * 3, [slice(None)] * 3
        s0[a], s1[a] = slice(None, -1), slice(1, None)
        A = I[tuple(s0)]
        e = np.argwhere(A != I[tuple(s1)])
        e = e[(e[:, b] > 0) & (e[:, d] > 0) & (e[:, b] < c.shape[b]) & (e[:, d] < c.shape[d])]
        ring = []
        for db, dd in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            k = e.copy()
            k[:, b] += db
            k[:, d] += dd
            ring.append(num[tuple(k.T)])
        q = np.stack(ring, 1)
        flip = ~A[tuple(e.T)]
        q[flip] = q[flip][:, ::-1]
        F.append(q)
    return settle(f, P, 3), np.concatenate(F)


def settle(f, P, rounds=2, most=0.006):
    """Press points onto f = 0."""
    for _ in range(rounds):
        _, g = slope(f, P)
        d = np.clip(f(P), -most, most)[:, None]
        P = (P - g * d / np.maximum((g * g).sum(1, keepdims=True), 0.05)).astype(F32)
    return P


def _tidy(P, F):
    used, F2 = np.unique(F, return_inverse=True)
    return P[used], F2.reshape(F.shape).astype(np.int32)


def _thin(P, F, tris):
    """Fewer triangles, kept where the form bends."""
    me = bpy.data.meshes.new("net")
    me.from_pydata(P.tolist(), [], F.tolist())
    o = bpy.data.objects.new("net", me)
    bpy.context.scene.collection.objects.link(o)
    now = (F.shape[1] - 2) * len(F)
    if tris < now:
        m = o.modifiers.new("Thin", "DECIMATE")
        m.ratio, m.use_collapse_triangulate = tris / now, True
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = ev.to_mesh()
    out.calc_loop_triangles()
    p = np.array([v.co for v in out.vertices], F32)
    f = np.array([t.vertices for t in out.loop_triangles], np.int32)
    ev.to_mesh_clear()
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    return p, f


def _sheets(F, n):
    """A number per vertex, the same for all of one connected sheet."""
    root = np.arange(n)
    while True:
        m = np.minimum.reduce([root[F[:, i]] for i in range(F.shape[1])])
        new = root.copy()
        for i in range(F.shape[1]):
            np.minimum.at(new, F[:, i], m)
        new = new[new]
        if (new == root).all():
            return root
        root = new


def _normals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    a = np.sqrt((n * n).sum(1))
    return n / np.maximum(a, 1e-12)[:, None], a / 2


# ---- the villager ----------------------------------------------------------------


def _charts(F, nor, K, own):
    """Cut the faces into few, fairly flat charts: a number per face."""
    A = _pairs(F)
    group = K * 100 + own + 1  # pieces and fine places never share a chart
    A = A[group[A[:, 0]] == group[A[:, 1]]]
    dirs = np.array([(0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)], float)
    fit = nor @ dirs.T
    fit[own >= 0] = np.eye(6)[0] * 9
    vote = np.zeros_like(fit)
    for _ in range(14):
        lab = np.argmax(fit + 0.42 * vote, 1)
        vote[:] = 0
        np.add.at(vote, (A[:, 0], lab[A[:, 1]]), 1)
        np.add.at(vote, (A[:, 1], lab[A[:, 0]]), 1)

    for least in (3, 8, 16, 24):  # crumbs join the neighbour they share most edges with
        for _ in range(3):
            c = _parts(F, lab)
            n = np.bincount(c, minlength=len(F))
            count = {}
            for a, b in A[c[A[:, 0]] != c[A[:, 1]]].tolist():
                for x, y in ((a, b), (b, a)):
                    if n[c[x]] < least and n[c[y]] >= n[c[x]]:
                        count.setdefault(int(c[x]), {}).setdefault(int(lab[y]), 0)
                        count[int(c[x])][int(lab[y])] += 1
            if not count:
                break
            for k, v in count.items():
                lab[c == k] = max(v, key=v.get)
    return _parts(F, lab)


def _pairs(F):
    """Faces that share an edge."""
    pair, seen = [], {}
    for i, f in enumerate(F.tolist()):
        for a, b in zip(f, f[1:] + f[:1]):
            e = (min(a, b), max(a, b))
            if e in seen:
                pair.append((seen[e], i))
            seen[e] = i
    return np.array(pair)


def _parts(F, lab):
    """A number per connected group of faces with the same label."""
    A, root = _pairs(F), np.arange(len(F))
    A = A[lab[A[:, 0]] == lab[A[:, 1]]]
    while True:
        new = root.copy()
        np.minimum.at(new, A[:, 0], root[A[:, 1]])
        np.minimum.at(new, A[:, 1], root[A[:, 0]])
        new = new[new]
        if (new == root).all():
            return root
        root = new


def _folded(uv, chart, scale):
    """Faces that lie on another face of their own chart; uv in shares of H."""
    out = set()
    for k in np.unique(chart):
        ids = np.flatnonzero(chart == k)
        if len(ids) < 2:
            continue
        q = (uv[ids] - uv[ids].min((0, 1))) * scale
        n = np.ceil(q.max((0, 1))).astype(int) + 2
        if n.prod() > 4e7:  # never ask for gigabytes
            raise RuntimeError(f"chart {k} is {n.tolist()} texels large")
        seen = np.full((n[1], n[0]), -1)
        for i, (a, b, c) in zip(ids.tolist(), q):
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            lo, hi = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
            x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
            w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
            w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
            eps = 0.25 / math.sqrt(abs(det))
            m = (w1 > eps) & (w2 > eps) & (1 - w1 - w2 > eps)
            s = seen[lo[1] : hi[1], lo[0] : hi[0]]
            if (s[m] >= 0).any():
                out.add(i)
            s[m] = i
    return out


class Piece:
    def __init__(self, name, form, paint, tris, weights, step):
        self.name, self.form, self.paint, self.tris, self.weights, self.step = name, form, paint, tris, weights, step
        self.P = self.F = self.N = self.W = self.C = None


class Villager:
    def __init__(self, name, height=2.6, joints=None, gait=None, ao=0.34):
        """name: the id of the standards; height in studs without ears, the
        approved walkers' 2.6 (stay within 5%: the game makes them all larger); joints:
        own rest places for Ear, Tail or Charm only; gait: changes to rig.GAITS."""
        self.name, self.height, self.joints, self.ao = name, height, joints or {}, ao
        self.gait = {**rig.GAITS["plush_walk_bear"], **(gait or {})}
        self.parts, self.pieces, self.buttons, self.close = {}, [], [], []
        self._eyes, self._fur, self.note = [], None, {}
        self.dense = self.dense_net = self.sewn_on = None  # filled by plush()

    # -- making it

    def shape(self, skull, trunk, arm, leg, ear=None, tail=None, tris=3800, step=0.0072, k=None):
        """The one continuous skin. ear and tail are forms (use both() for a pair).
        k: widths of the fillets, {"neck", "shoulder", "hip", "ear", "tail"}."""
        k = {"neck": 0.03, "shoulder": 0.05, "hip": 0.05, "ear": 0.03, "tail": 0.02, **(k or {})}
        self.parts = {"skull": skull, "trunk": trunk, "arm": arm, "leg": leg, "ear": ear, "tail": tail}

        def skin(P):
            d = smin(trunk(P), leg(P), k["hip"])
            if tail:
                d = smin(d, tail(P), k["tail"])
            d = smin(d, arm(P), k["shoulder"] * smooth(0.35, 0.42, P[:, 2]) + 0.002)
            h = skull(P)
            if ear:
                h = smin(h, ear(P), k["ear"])
            return smin(d, h, k["neck"])
        self.skin = skin
        self.pieces.insert(0, Piece("skin", skin, None, tris, {}, step))
        return self

    def plush(self, skull, rings, ears, tail, face, tris=3600, middle=(0, 0.012, 0.75), long=1.0, build=None, **kw):
        """The approved walking plushies' own body, brought to life: sewn.biped()
        with its arguments, its net rounded once more, in place of shape(). skull,
        rings, ears and tail as in recipes/plush_walk_*.py; face(p) sews on eyes, nose and
        smile: button_eyes(p), felt_nose(p), smile(p), or pieces of its own from
        plush.puff, felt, stitch, each bound to "Head"."""
        net = _rounded(sewn.biped(skull, rings, ears, tail, long=long, build=build, **kw))
        p = Prop(f"Sewn{self.name}", game="cozy_bakery", sheet="plush")
        plush.begin(p, "villager")
        sewn.sew(p, net)
        mine = set(p.last)
        p.bm.verts.index_update()
        used = sorted({i for f in net.faces for i in f})  # as sew() numbers them
        facing = {frozenset(used[v.index] for v in f.verts): tuple(used[v.index] for v in f.verts) for f in p.last}  # sew() turns them all outwards
        net.faces = [facing[frozenset(f)] for f in net.faces]
        face(p)
        self.shape(skull=_ball(skull, middle), **sewn_forms(build, long), tris=tris)
        names = [n for n in rig.joints() if n != "Root"]
        g, P, F = self.pieces[0], np.array([tuple(c) for c in net.at], F32), [tuple(f) for f in net.faces]
        W = np.array([[w.get(n, 0.0) for n in names] for w in net.w])
        T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in (1, 2)], np.int32)
        a, b, c = (P[T[:, i]] for i in range(3))
        if np.einsum("ij,ij->", a, np.cross(b, c)) < 0:
            T, F = T[:, ::-1], [f[::-1] for f in F]
        N, n = np.zeros_like(P), np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        for i in range(3):
            np.add.at(N, T[:, i], n)
        N /= np.maximum(np.sqrt((N * N).sum(1, keepdims=True)), 1e-12)
        g.P, g.F = P, np.array(F, np.int32)
        self.sides = None
        self.dense = (P, T, N, W / W.sum(1, keepdims=True), BVHTree.FromPolygons(P.tolist(), T.tolist()))
        self.dense_net = (P, F, net.part, BVHTree.FromPolygons(P.tolist(), F))
        self.sewn_on = self._sewn_on(p, mine, names)
        p.bm.free()
        return self

    def _sewn_on(self, p, skin, names):
        """The face's pieces as one Piece, in the colours of the plush palette."""
        import bmesh

        extra = [f for f in p.bm.faces if f not in skin]
        bmesh.ops.recalc_face_normals(p.bm, faces=extra)
        p.bm.normal_update()
        layer, back = p.bm.verts.layers.deform.verify(), {i: n for n, i in p.bones.items()}
        num, P, N, C, W, F = {}, [], [], [], [], []
        for f in extra:
            t, ids = f[p.tile_layer] - 1, []
            for loop in f.loops:
                if t >= 0:
                    stops = np.array([rgb(c) for c in _ramps()[p.palette.tiles[t][1]]["colors"]])
                    u = np.clip(loop[p.tu], 0, 1) * (len(stops) - 1)
                    col = tuple(round(float(np.interp(u, np.arange(len(stops)), stops[:, i])), 4) for i in range(3))
                else:
                    col = tuple(c / 255 for c in p.palette.rgb(p.palette.names[f[p.color_layer]]))
                v = loop.vert
                if (v, col) not in num:
                    num[v, col] = len(P)
                    P.append(tuple(v.co))
                    N.append(tuple(v.normal))
                    C.append(col)
                    w = {back[i]: x for i, x in v[layer].items()}
                    W.append([w.get(n, 0.0) for n in names])
                ids.append(num[v, col])
            F += [(ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)]
        g = Piece("face", None, None, 0, {}, 0)
        g.P, g.N, g.C, g.W, g.F = np.array(P, F32), np.array(N, F32), np.array(C), np.array(W), np.array(F, np.int32)
        return g

    def _follow(self, P, legs=1.0, head=0.0, rigid=None, skin=False, arms=1.0, split=None):
        """(weights, normals) of the sewn skin nearest to P. Cloth takes them over,
        so that it moves with what is beneath it; legs and head as in wear()."""
        names = [n for n in rig.joints() if n != "Root"]
        if rigid:
            return np.eye(len(names))[np.full(len(P), names.index(rigid))], None
        Q, T, N, W, tree = self.dense
        if split is not None and not skin:
            # below the shoulder a sleeve takes its weights from the arm only, and the side of the body from the body only
            if self.sides is None:
                on = W[:, [i for i, b in enumerate(names) if "arm" in b.lower()]].sum(1)[T].mean(1)
                self.sides = [(Q, t, N, W, BVHTree.FromPolygons(Q.tolist(), t.tolist())) for t in (T[on > 0.6], T[on < 0.25])]
            whole, plain = self.dense, dict(legs=legs, head=head, arms=arms)
            each = []
            try:
                for self.dense in (whole, *self.sides):
                    each.append(self._follow(P, **plain))
            finally:
                self.dense = whole
            t, k = smooth(0.38, 0.44, P[:, 2])[:, None], smooth(-0.008, 0.008, split(P))[:, None]
            return each[0][0] * t + (each[1][0] * k + each[2][0] * (1 - k)) * (1 - t), each[0][1]
        near = [tree.find_nearest(c) for c in P.tolist()]
        q, t = np.array([tuple(h[0]) for h in near]), T[[h[2] for h in near]]
        a, b, c = (Q[t[:, i]].astype(float) for i in range(3))
        n = np.cross(b - a, c - a)
        A = np.maximum((n * n).sum(1), 1e-20)
        u, v = np.einsum("ij,ij->i", np.cross(c - b, q - b), n) / A, np.einsum("ij,ij->i", np.cross(a - c, q - c), n) / A
        k = np.clip(np.stack([u, v, 1 - u - v], 1), 0, 1)
        k = (k / k.sum(1, keepdims=True))[:, :, None]
        w, m = (W[t] * k).sum(1), (N[t] * k).sum(1)
        if not skin:
            for i, name in enumerate(names):
                keep = head if name in ("Head", "Ear.L", "Ear.R") else 0.0 if name == "Tail" else legs if name[:4] in ("Thig", "Shin", "Foot") else 1.0
                w[:, names.index("Body")] += w[:, i] * (1 - keep)
                w[:, i] *= keep
            k = np.full(len(P), float(arms))
            for i, name in enumerate(names):
                if "arm" in name.lower():
                    w[:, names.index("Body")] += w[:, i] * (1 - k)
                    w[:, i] *= k
        return w, m / np.maximum(np.sqrt((m * m).sum(1, keepdims=True)), 1e-9)

    def paint(self, fur):
        self._fur = fur

    def wear(self, name, form, paint, tris=1500, legs=1.0, head=0.0, step=0.0052, rigid=None, arms=1.0, keep=0.0075, loose=False):
        """Put a garment on, inner ones first. legs: how much it follows the legs
        (1 trousers, 0.2 a jumper's hem, 0.35 a skirt); arms: the
        same for the arms (0 for trousers and overalls, on the sewn body); rigid: a bone that holds
        all of it (a hat: "Head"); keep: how deep under outer
        pieces this one is kept before it is cut away as hidden: more (0.03) where a raised arm
        pulls it out from under them, as a sleeve under a pinafore; loose: a piece that swings
        clear of the others (a puff sleeve on "UpperArm.L"): it is never cut away, nor anything beneath it."""
        self.pieces.append(Piece(name, form, paint, tris, {"legs": legs, "head": head, "rigid": rigid, "split": getattr(form, "split", None)}, step))
        self.pieces[-1].arms, self.pieces[-1].keep, self.pieces[-1].loose = arms, keep, loose
        return form

    def button(self, at, r=0.016, colour="#F4E7CF", holes=2, form=None, back=False, thick=0.4, sides=12):
        """A round button on the outermost cloth at (x, z)."""
        self.buttons.append((at, r, colour, holes, form, back, thick, sides))

    def eyes(self, density=1.7, reach=0.2, **kw):
        """See draw_eyes for the values. density: how much finer the face lies in
        the picture; reach: half the size of that part of the face."""
        self._eyes.append(kw)
        self.close.append(((0, kw["z"] - 0.05), reach, density, True))

    def fine(self, at, r, factor=1.5):
        """Give a round of the front at (x, z) more of the picture (embroidery)."""
        self.close.append((at, r, factor, False))

    # -- finding places

    def whole(self, P):
        return np.minimum.reduce([q.form(P) for q in self.pieces])

    def spot(self, at, back=False, form=None):
        """Where the outermost surface lies at x, z on the front (or back), and
        which way it faces there."""
        f = form or self.whole
        y = np.linspace(0.6, 0, 1200, dtype=F32) * (1 if back else -1)
        P = np.column_stack([np.full(1200, at[0]), y, np.full(1200, at[1])]).astype(F32)
        d = f(P) < 0
        i = int(np.argmax(d)) if d.any() else 1199
        return P[i].astype(float), slope(f, P[i : i + 1])[0][0].astype(float)

    # -- skinning

    def weights(self, P, legs=1.0, head=1.0, rigid=None, split=None):
        names = [n for n in rig.joints() if n != "Root"]
        W = {n: np.zeros(len(P)) for n in names}
        if rigid:
            W[rigid][:] = 1.0
            return np.column_stack([W[n] for n in names])
        x, z = P[:, 0], P[:, 2]
        half = {"L": smooth(-0.022, 0.022, x)}
        half["R"] = 1 - half["L"]
        own = {"L": x > 0, "R": x <= 0}
        trunk, limb, legf, skull = (self.parts[k](P) for k in ("trunk", "arm", "leg", "skull"))
        ear, tail = self.parts["ear"], self.parts["tail"]
        s, _, _ = along_arm(P, getattr(self.parts["arm"], "path", ARM))
        h = smooth(-0.02, 0.025, trunk - skull) * smooth(0.44, 0.5, z) * head
        a = smooth(-0.012, 0.02, split(P)) * smooth(0.02, 0.12, s) * (1 - h) if split else 0 * x
        e = smooth(0.0, 0.04, skull - ear(P)) * h if ear else 0 * x
        l = smooth(0.285, 0.185, z) * (1 - a) * (1 - h) * legs
        t = smooth(0.0, 0.035, np.minimum(trunk, legf) - tail(P)) * (1 - a) * (1 - h) * smooth(-0.02, 0.03, P[:, 1]) if tail else 0 * x
        l = l * (1 - t)
        fore, shin, foot = smooth(0.13, 0.215, s), smooth(0.185, 0.115, z), smooth(0.105, 0.055, z)
        for S in "LR":
            W[f"UpperArm.{S}"] = a * (1 - fore) * own[S]
            W[f"Forearm.{S}"] = a * fore * own[S]
            W[f"Thigh.{S}"] = l * half[S] * (1 - shin)
            W[f"Shin.{S}"] = l * half[S] * shin * (1 - foot)
            W[f"Foot.{S}"] = l * half[S] * shin * foot
            W[f"Ear.{S}"] = e * own[S]
        W["Head"], W["Tail"] = h - e, t
        W["Body"] = np.maximum(0, 1 - sum(W.values()))
        return np.column_stack([W[n] for n in names])

    # -- putting it together

    def _button(self, at, r, colour, holes, form, back, thick, sides):
        p, n = self.spot(at, back, form)
        q = np.array(Vector(n).to_track_quat("Z", "Y").to_matrix())
        P, F, N = [], [], []
        for k, h, side, face in ((1.0, -0.55, 1, 0), (1.0, 0.5, 0.8, 0.6), (0.86, 1.0, 0.1, 1), (0.66, 0.86, -0.25, 1)):
            for i in range(sides):
                a = math.tau * i / sides
                P.append(p + q @ np.array([r * k * math.cos(a), r * k * math.sin(a), r * thick * h]))
                N.append(q @ np.array([side * math.cos(a), side * math.sin(a), face]))
        P.append(p + n * r * thick * 0.8)
        N.append(n)
        for i in range(sides):
            o = (i + 1) % sides
            for j in range(3):
                a, b = j * sides + i, j * sides + o
                F += [(a, b, b + sides), (a, b + sides, a + sides)]
            F.append((3 * sides + i, 3 * sides + o, 4 * sides))

        def paint(c):
            c.fill(colour)
            s = c.stamp(p, r, normal=n)
            s.lay(shade(colour, -0.2), np.abs(np.hypot(s.a, s.b) - 0.68) - 0.06, 0.08)
            for x, y in {2: ((-0.24, 0), (0.24, 0)), 4: ((-0.2, -0.2), (0.2, -0.2), (0.2, 0.2), (-0.2, 0.2)), 0: ()}[holes]:
                s.lay(shade(colour, -0.6), s.disc(x, y, 0.13))
        g = Piece("button", None, paint, 0, {}, 0)
        g.P, g.F, g.N = np.array(P, F32), np.array(F, np.int32), np.array(N, F32)
        at = np.repeat(p[None].astype(F32), len(P), 0)
        g.W = self.weights(at, head=0.0) if self.dense is None else self._follow(at)[0]
        return g

    def build(self):
        """Net, thin, weigh, unwrap, paint, rig. Returns the mesh object; the
        skeleton is self.arm, the clips self.clips, numbers in self.note."""
        coarse = 1.4 if QUICK else 1.0
        solids = list(self.pieces)
        for i, g in enumerate(solids):
            sewn_skin = i == 0 and self.dense is not None
            P, F = (g.P, g.F) if sewn_skin else net(g.form, g.step * coarse)
            mid, hide = P[F].mean(1), np.zeros(len(F), bool)
            for j, o in enumerate(solids):  # what lies inside another piece is never seen
                if j != i and not (getattr(g, "loose", False) or getattr(o, "loose", False)):
                    hide |= o.form(mid) < (-getattr(g, "keep", 0.0075) if j > i else -0.02)
            P, F = _tidy(P, F[~hide])
            sheet = _sheets(F, len(P))
            P, F = _tidy(P, F[np.bincount(sheet, minlength=len(P))[sheet[F[:, 0]]] > 60])
            P, F = _thin(P, F, g.tris)
            if sewn_skin:
                g.P, g.F = P, F
                g.W, g.N = self._follow(P, skin=True)
                continue
            g.P, g.F = settle(g.form, P, 2, 0.003), F
            g.N = slope(g.form, g.P)[0]
            W = self._follow(g.P, **{k: g.weights[k] for k in ("legs", "head", "rigid", "split")}, arms=g.arms)[0] if self.dense is not None else self.weights(g.P, **({"head": 1.0, "split": lambda Q: np.minimum(self.parts["trunk"](Q), self.parts["leg"](Q)) - self.parts["arm"](Q)} if i == 0 else g.weights))
            for _ in range(0 if g.weights.get("rigid") else 3):
                A, C = W.copy(), np.ones(len(W))
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    np.add.at(A, F[:, a], W[F[:, b]])
                    np.add.at(A, F[:, b], W[F[:, a]])
                    np.add.at(C, F[:, a], 1)
                    np.add.at(C, F[:, b], 1)
                W = 0.5 * W + 0.5 * A / C[:, None]
            g.W = W
        solids[0].paint = self._skin_paint
        parts = solids + [self._button(*b) for b in self.buttons] + ([self.sewn_on] if self.sewn_on else [])
        self.note["pieces"] = {}
        for g in parts:
            self.note["pieces"][g.name] = self.note["pieces"].get(g.name, 0) + len(g.F)
        self.note["triangles"] = sum(len(g.F) for g in parts)
        obj = self._object(parts)
        self._picture(obj, parts)
        self._rig(obj)
        return obj

    def _skin_paint(self, c):
        self._fur(c)
        for e in self._eyes:
            draw_eyes(c, **e)

    def _object(self, parts):
        start = np.cumsum([0] + [len(g.P) for g in parts])
        P, N, W = (np.concatenate([getattr(g, k) for g in parts]) for k in "PNW")
        F = np.concatenate([g.F + s for g, s in zip(parts, start)])
        K = np.concatenate([np.full(len(g.F), k) for k, g in enumerate(parts)])
        name = f"Villager{self.name}"
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
        me = bpy.data.meshes.new(name)
        me.from_pydata((P * self.height).tolist(), [], F.tolist())
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        me.normals_split_custom_set_from_vertices(N.tolist())
        me.attributes.new("lp_piece", "INT", "FACE").data.foreach_set("value", K.astype(np.int32))
        keep, T = np.argsort(-W, 1)[:, :4], np.zeros_like(W)
        np.put_along_axis(T, keep, np.take_along_axis(W, keep, 1), 1)
        T[T < 0.02] = 0
        T /= T.sum(1, keepdims=True)
        for i, b in enumerate(n for n in rig.joints() if n != "Root"):
            grp = obj.vertex_groups.new(name=b)
            for j in np.flatnonzero(T[:, i]):
                grp.add([int(j)], float(T[j, i]), "REPLACE")
        self.P, self.F, self.N, self.K = P, F, N, K
        return obj

    def _unwrap(self, obj, size):
        """Charts; the face and fine places lie flat and larger."""
        mid = self.P[self.F].mean(1)
        nor, area = _normals(self.P, self.F)
        own = np.full(len(self.F), -1)
        for i, (at, r, _, face) in enumerate(self.close):
            here = self.K == 0 if face else (self.K > 0) & (self.K < len(self.pieces))
            own[here & (np.hypot(mid[:, 0] - at[0], mid[:, 2] - at[1]) < r) & (nor[:, 1] < -0.42) & (own < 0)] = i
        rest, me, view = own < 0, obj.data, bpy.context.view_layer
        me.uv_layers.new(name="UVMap")
        view.update()
        for o in view.objects:
            o.select_set(False)
        obj.select_set(True)
        view.objects.active = obj

        def edit(select, *ops):
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_mode(type="FACE")
            bpy.ops.mesh.select_all(action="DESELECT")
            bpy.ops.object.mode_set(mode="OBJECT")
            me.polygons.foreach_set("select", select)
            bpy.ops.object.mode_set(mode="EDIT")
            for op in ops:
                op()
            bpy.ops.object.mode_set(mode="OBJECT")
            uv = np.empty(len(me.loops) * 2)
            me.uv_layers.active.data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 3, 2)
            a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
            return uv, np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2

        chart = _charts(self.F, nor, self.K, own)
        keys = np.empty(len(me.edges) * 2, np.int32)
        me.edges.foreach_get("vertices", keys)
        keys = [(min(a, b), max(a, b)) for a, b in keys.reshape(-1, 2).tolist()]
        for attempt in range(4):
            beside = {}
            for i, f in enumerate(self.F.tolist()):
                for a, b in zip(f, f[1:] + f[:1]):
                    beside.setdefault((min(a, b), max(a, b)), set()).add(int(chart[i]))
            me.edges.foreach_set("use_seam", [len(beside[e]) > 1 for e in keys])
            uv, flat = edit(np.ones(len(own), bool), lambda: bpy.ops.uv.select_all(action="SELECT"), lambda: bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.002))
            for k in np.unique(chart):  # every chart at one scale, then the face and fine places larger
                m = chart == k
                want = self.close[own[m][0]][2] if own[m][0] >= 0 else 1.0
                own_size = math.sqrt(area[m].sum())
                grown = uv[m] * (own_size / math.sqrt(max(flat[m].sum(), 1e-12)))
                if flat[m].sum() < 1e-10 or np.ptp(grown.reshape(-1, 2), axis=0).max() > 12 * own_size:
                    # the unwrapping gave up on this chart: press it flat instead
                    d = (nor[m] * area[m][:, None]).sum(0)
                    q = np.array(Vector(d if d @ d > 1e-20 else (0, -1, 0)).to_track_quat("Z", "Y").to_matrix())
                    grown = (self.P[self.F[m]] @ q)[:, :, :2]
                uv[m] = grown * want
            twice = _folded(uv, chart, 0.6 * size)
            self.note["folded_faces"] = len(twice)
            if not twice:
                break
            spots = np.zeros(len(self.P), bool)  # what folds over itself becomes a chart of its own
            spots[self.F[list(twice)]] = True
            loose = spots[self.F].any(1)
            loose[list(twice)] = True
            _, fresh = np.unique(np.stack([chart, loose]), axis=1, return_inverse=True)
            chart = _parts(self.F, fresh.reshape(-1))
        self.note["charts"] = len(np.unique(chart))
        me.uv_layers.active.data.foreach_set("uv", uv.reshape(-1))
        uv, flat = edit(np.ones(len(own), bool), lambda: bpy.ops.uv.select_all(action="SELECT"),
                        lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=2.5 / size, shape_method="CONCAVE"))
        obj.select_set(False)
        self.note["texels_per_height"] = round(size * math.sqrt(flat[rest].sum() / area[rest].sum()))
        self.note["picture_used"] = round(float(flat.sum()), 3)
        return uv, np.sqrt(area / np.maximum(flat, 1e-12)) / size

    def _picture(self, obj, parts):
        size = 512 if QUICK else 1024
        uv, texel = self._unwrap(obj, size)
        uv = uv * size - 0.5
        P, N = np.zeros((size, size, 3), F32), np.zeros((size, size, 3), F32)
        C = np.zeros((size, size, 3))
        tint = np.concatenate([np.zeros((len(g.P), 3)) if g.C is None else g.C for g in parts])
        K, T, best = np.full((size, size), -1), np.zeros((size, size)), np.full((size, size), -9.0)
        for i, t in enumerate(self.F):
            a, b, c = uv[i]
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1, 0)
            hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2, size)
            x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
            w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
            w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
            w0 = 1 - w1 - w2
            depth = np.minimum(np.minimum(w0, w1), w2) * math.sqrt(abs(det))
            s = (slice(lo[1], hi[1]), slice(lo[0], hi[0]))
            take = (depth > -1.2) & (depth > best[s])
            if not take.any():
                continue
            w = np.stack([w0, w1, w2], -1)[take]
            P[s][take], N[s][take] = w @ self.P[t], w @ self.N[t]
            C[s][take] = np.clip(w, 0, 1) @ tint[t]
            K[s][take], T[s][take], best[s][take] = self.K[i], texel[i], depth[take]
        on = K >= 0
        N /= np.maximum(np.sqrt((N * N).sum(-1, keepdims=True)), 1e-6)
        img = np.zeros((size, size, 3))
        for k, g in enumerate(parts):
            m = K == k
            if m.any() and g.C is not None:
                img[m] = np.clip(C[m], 0, 1)
            elif m.any():
                c = Canvas(self, P[m], N[m], float(np.median(T[m])), g.form)
                g.paint(c)
                img[m] = self._finish(c, g.form is not None)
        for _ in range(6):  # carry the paint past the edges of the charts
            tot, num = np.zeros_like(img), np.zeros((size, size))
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                m = np.roll(on, st, ax)
                tot += np.roll(img, st, ax) * m[..., None]
                num += m
            new = ~on & (num > 0)
            img[new] = tot[new] / num[new][:, None]
            on = on | new
        img[~on] = img[on].mean(0)
        folder = os.path.join(config.GAMES_DIR, "cozy_bakery", "paint")
        os.makedirs(folder, exist_ok=True)
        self.texture = os.path.join(folder, f"Villager{self.name}{'_quick' if QUICK else ''}.png")
        velvet._png(self.texture, img[::-1])
        obj.data.materials.clear()
        mat = velvet._material(f"Villager{self.name}", self.texture)
        if self.dense is not None:  # the same cloth as the walkers' palette material
            b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.9, 0.5
        obj.data.materials.append(mat)

    def _finish(self, c, shaded=True):
        """Soft contact shade from the forms, light from above, a little cloudiness."""
        P, N, dark = c.P.astype(F32), c.N.astype(F32), np.zeros(len(c.P))
        if shaded:
            for d, k in ((0.018, 0.40), (0.05, 0.34), (0.11, 0.26)):
                q = P + N * d
                gap = np.concatenate([self.whole(q[i : i + 50000]) for i in range(0, len(q), 50000)])
                dark += k * np.clip(1 - gap / d, 0, 1)
        dark = smooth(0.12, 1.0, dark)
        if self.dense is not None:  # felt() holds the light already
            return np.clip(c.col * (1 - self.ao * dark)[:, None] * (1 + dark[:, None] * np.array([0.05, -0.02, -0.03])), 0, 1)
        light = 1 - self.ao * dark + 0.035 * N[:, 2] + 0.022 * clouds(P, 0.2, 3) + 0.014 * clouds(P, 0.07, 5)
        tint = 1 + dark[:, None] * np.array([0.05, -0.02, -0.03])
        return np.clip(c.col * light[:, None] * tint, 0, 1)

    def _rig(self, obj):
        self.obj, self.arm = obj, rig.armature(obj, self.height, self.joints)
        sole = self.P[self.P[:, 2] < 0.004]
        if len(sole):  # so that the walk rolls over the real toes
            self.gait["foot"] = round(float(-sole[:, 1].min() / 0.116), 3)
        g = self.gait
        self.clips = [rig.clip(self.arm, "Walk", rig.toddle(g), g["cycle"], g), rig.clip(self.arm, "Idle", rig.idle_pose, 72, g)]
        self.clips += [rig.clip(self.arm, n, fn, k, g) for n, (fn, k) in rig.GESTURES.items()]
        self.arm.animation_data.action = None
        rig.pose(self.arm, {})

    # -- measuring

    def check(self, clips=("Walk", "Idle", "Wave")):
        """Weights, feet, and cloth while the clips play, at the worst frame:
        "through" counts faces that lie under a garment and cut its outer
        side; "touch" counts bare skin, a hand mostly, that runs into cloth. Faces that
        meet cloth at rest already (necks, hems) are left out: meet_at_rest."""
        obj, arm, H = self.obj, self.arm, self.height
        out = {k: v for k, v in rig.check_rig(obj, arm).items() if k in ("bones", "max_influences", "weight_error", "unweighted", "rest_turn")}
        mid, F, sets = self.P[self.F].mean(1), self.F.tolist(), []
        for k, g in enumerate(self.pieces):
            raw = getattr(g.form, "raw", None)
            if raw is None:
                continue
            shell = np.flatnonzero((self.K == k) & (np.abs(raw(mid)) < 0.003))
            below, d = np.flatnonzero(self.K < k), g.form(mid)
            sets.append(([F[i] for i in shell], [F[i] for i in below], d[below] < 0.0))
        sc, calm = bpy.context.scene, [set() for _ in sets]

        def cuts():
            co, a, b, where = rig._verts(obj), 0, 0, []
            for n, (shell, below, under) in enumerate(sets):
                hit = {i for i, _ in BVHTree.FromPolygons(co, below).overlap(BVHTree.FromPolygons(co, shell))}
                if at_rest:  # necks and hems meet the skin beneath them
                    calm[n] |= hit
                hit -= calm[n]
                where += [[round(x / H, 2) for x in co[below[i][0]]] for i in hit if under[i]]
                a, b = a + sum(bool(under[i]) for i in hit), b + sum(not under[i] for i in hit)
            return a, b, min(c.z for c in co), where[:4]
        arm.animation_data.action = None
        rig.pose(arm, {})
        at_rest = True
        cuts()
        at_rest = False
        out["meet_at_rest"] = sum(map(len, calm))
        for info in self.clips:
            if info["name"] in clips:
                arm.animation_data.action = bpy.data.actions[info["action"]]
                rows = []
                for f in range(0, info["frames"], 3):
                    sc.frame_set(1 + f)
                    rows.append((*cuts(), f))
                a, b = max(rows, key=lambda r: r[0]), max(rows, key=lambda r: r[1])
                out[info["name"]] = {"through": a[0], "frame": a[4], "where": a[3], "touch": b[1], "touch_frame": b[4], "lowest": round(min(r[2] for r in rows), 3), "leg_short": info["leg_short"], "speed": info.get("speed")}
        arm.animation_data.action = None
        rig.pose(arm, {})
        return out


# ---- export ------------------------------------------------------------------------


def export(v, game="cozy_bakery"):
    """exports/glb/<game>/Villager<Id>.glb (skinned, with its picture) and .json
    (sizes, joints, and the clips as bone-local turns like rig.export's)."""
    out = os.path.join(config.EXPORTS_DIR, game)
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"Villager{v.name}.glb")
    v.arm.animation_data.action = None
    rig.pose(v.arm, {})
    hidden = v.obj.hide_render, v.arm.hide_render
    v.obj.hide_render = v.arm.hide_render = False
    for o in bpy.context.view_layer.objects:
        o.select_set(o in (v.obj, v.arm))
    bpy.context.view_layer.objects.active = v.arm
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_skins=True, export_def_bones=False,
                              export_materials="EXPORT", export_image_format="AUTO", export_animations=False, export_cameras=False, export_lights=False, export_normals=True)
    v.obj.hide_render, v.arm.hide_render = hidden
    size = v.obj.dimensions
    data = {"name": f"Villager{v.name}", "id": v.name, "game": game, "category": "villager", "glb": path, "texture": os.path.relpath(v.texture, config.REPO_ROOT),
            "tris": v.note["triangles"], "pieces": v.note["pieces"], "height_without_ears": v.height, "expected_size_studs": {"x": round(size.x, 3), "y": round(size.z, 3), "z": round(size.y, 3)},
            "joints_studs": {k: [round(c * v.height, 4) for c in p] for k, p in rig.joints(v.joints).items()}, "walk_speed": v.clips[0]["speed"],
            "clips": [{k: x for k, x in c.items() if k != "action"} for c in v.clips]}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    return path
