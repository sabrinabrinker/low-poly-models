"""Shared look for plush toys, so every stuffed animal belongs to one collection.

The house style (knowledge note plush.style): soft closed volumes that overlap
like stuffed panels, two or three broad colours, tiny button eyes, a restrained
face, matte cloth. No fur, no gloss, no fingers. Paint is one gentle light from
straight above (toys turn, so nothing is lit from the side) plus a soft darker
tone where panels meet.

    from lowpoly import plush
    plush.puff(p, at, (rx, ry, rz), patch ring angles...)   # head, belly, muzzle, ear
    plush.felt(p, "cinnamon", near=[((0, 0, .5), .2, .3)])  # paint it
    plush.limb(p, path, radii)                              # arm, leg, tail
    plush.eye(p, x, z, r); plush.stitch(p, points, r)       # set on the surface

Coordinates: front is -Y, the toy's own left is +X. Recipes model in units of
the toy's height and scale at the end. Colours come from the game's "plush"
palette sheet (games/<game>/palette_plush.json).
"""

import math

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SHEET = "plush"
UP = Vector((0.0, -0.22, 0.975)).normalized()
RINGS = (0, 22, 45, 68, 90, 112, 135, 158, 180)


def begin(p, category):
    p.category = category
    p.style["sharp_angle"] = 100  # cloth has no crisp edges


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / ((b - a) or 1e-9)))
    return t * t * (3 - 2 * t)


def aim(d, up=(0, 0, 1)):
    """Rotation (degrees) that points a piece's Z axis along d."""
    q = Vector(d).to_track_quat("Z", "Y")
    return tuple(math.degrees(a) for a in q.to_euler("XYZ"))


# ---- volumes ---------------------------------------------------------------


def puff(p, at, size, sides=16, rings=RINGS, axis="front", shape=None, tilt=(0, 0, 0), color="cottage_cream"):
    """Stuffed volume: rings of latitude round an axis, so a run of rings from
    the pole is a sewn patch (a belly, an inner ear) with a clean round edge.
    rings are angles from the pole in degrees, or functions of the angle
    around it (0 = the toy's left, 90 = up) for a patch that isn't round.
    axis "front" starts at the face, "up" at the crown. shape(d, q) bends the
    ellipsoid: d is the direction, q the point on it. tilt turns the piece."""
    c, turn = Vector(at), Matrix.LocRotScale(None, _euler(tilt), None).to_3x3()
    out = []
    for ring in rings:
        fixed = not callable(ring)
        n = 1 if fixed and ring in (0, 180) else sides
        pts = []
        for i in range(n):
            phi = math.tau * i / sides
            th = math.radians(ring if fixed else ring(math.degrees(phi)))
            a, b, k = math.sin(th) * math.cos(phi), math.sin(th) * math.sin(phi), math.cos(th)
            d = Vector((a, -k, b)) if axis == "front" else Vector((a, b, k))
            q = Vector((d.x * size[0], d.y * size[1], d.z * size[2]))
            if shape:
                q = Vector(shape(d, q))
            pts.append(tuple(c + turn @ q))
        out.append(pts)
    p.loft(out, color=color)
    return p.smooth()


def toward(x, y, z):
    return Vector((x, y, z)).normalized()


def sculpt(p, at, size, pole, rings, sides=20, bumps=(), shape=None, color="cottage_cream"):
    """One sewn volume with a designed outline: a head with cheeks, brow and a
    muzzle that grows out of it, or a body with a belly and a seat. Rings of
    latitude run from `pole`, a direction, so a patch round the pole (muzzle,
    tummy) is part of the same surface and the detail sits where the form is.

    rings: degrees from the pole, or functions of the angle round it (0 = the
    toy's left, 90 = up). bumps: (direction, spread degrees or (across, up),
    push, power). push is a distance out along the direction, or a vector;
    power 2 is a soft swell, 4 a fuller one with a clearer foot."""
    point, ray = former(at, size, pole, bumps, shape)
    out = []
    for ring in rings:
        fixed = not callable(ring)
        n = 1 if fixed and ring in (0, 180) else sides
        out.append([tuple(point(ray(ring if fixed else ring(360 * i / sides), 360 * i / sides))) for i in range(n)])
    p.loft(out, color=color)
    return p.smooth()


def former(at, size, pole, bumps=(), shape=None):
    """The form behind sculpt(), without a mesh: point(d) is where direction d
    meets the surface, ray(degrees from the pole, degrees round it) a direction."""
    c, axis = Vector(at), Vector(pole).normalized()
    left = Vector((0, 0, 1)).cross(-axis)
    left = left.normalized() if left.length > 1e-3 else Vector((1, 0, 0))
    left = left if left.x > 0 else -left
    up = left.cross(axis) if left.cross(axis).z >= 0 else axis.cross(left)
    swells = []
    for d, spread, push, power in bumps:
        d = Vector(d).normalized()
        across = Vector((0, 0, 1)).cross(d)
        across = across.normalized() if across.length > 1e-3 else Vector((1, 0, 0))
        sx, sz = spread if isinstance(spread, (tuple, list)) else (spread, spread)
        swells.append((d, across, d.cross(across), sx, sz, d * push if isinstance(push, (int, float)) else Vector(push), power))

    def point(d):
        q = Vector((d.x * size[0], d.y * size[1], d.z * size[2]))
        if shape:
            q = Vector(shape(d, q))
        for b, across, rise, sx, sz, push, power in swells:
            off = math.degrees(b.angle(d))
            flat = Vector((d.dot(across), d.dot(rise)))
            # Straight behind the bump there is no sideways direction either, but it is 180 degrees away, not 0.
            flat = flat.normalized() * off if flat.length > 1e-4 else Vector((off, 0))
            q += push * math.exp(-0.69 * ((flat.x / sx) ** 2 + (flat.y / sz) ** 2) ** (power / 2))
        return c + q

    def ray(th, phi):
        th, phi = math.radians(th), math.radians(phi)
        return axis * math.cos(th) + (left * math.cos(phi) + up * math.sin(phi)) * math.sin(th)

    return point, ray


def settle(d, q, floor, full=2.6):
    """For a puff's shape: a stuffed toy resting on the ground. Below its middle
    the volume sags fuller than an ellipsoid (full > 2) and ends in a flat
    patch `floor` under the centre, so the base rounds into its contact."""
    t, g = min(max(0.0, -d.z), 0.9999), 1.0
    if t > 0:
        g = (1 - t**full) ** (1 / full) / math.sqrt(1 - t * t)
    return Vector((q.x * g, q.y * g, max(q.z, -floor)))


def seam(p, ring, depth):
    """Draw one ring of the last volume in along its normals: the stitched
    groove round a sewn-in panel. It shows a face or tummy patch by shape, not
    only by colour."""
    p.bm.normal_update()
    floor = min(v.co.z for v in p.grid) + 1e-5  # leave the resting patch flat
    for v, co in [(v, v.co - v.normal * depth) for v, g in p.grid.items() if g[2] == ring and v.co.z > floor]:
        v.co = co
    p.bm.normal_update()
    return p


def stand(p):
    """Pivot under the middle of the toy, on the plane it stands on. Call last,
    after scaling: Studio then drops it straight onto a shelf slot."""
    lo, hi = (Vector([f(v.co[k] for v in p.bm.verts) for k in range(3)]) for f in (min, max))
    return p.pivot(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))


def _euler(deg):
    from mathutils import Euler

    return Euler([math.radians(a) for a in deg], "XYZ")


def limb(p, path, radii, sides=10, flat=1.0, color="cottage_cream"):
    """Stuffed tube along `path`, one radius per point (0 closes an end to a
    point). flat < 1 squashes it front to back."""
    pts = [Vector(c) for c in path]
    rings = []
    for i, (c, r) in enumerate(zip(pts, radii)):
        if r <= 1e-6:
            rings.append([tuple(c)])
            continue
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((1, 0, 0)) - t * t.x
        side = side.normalized() if side.length > 0.2 else Vector((0, 1, 0)).cross(t).normalized()
        front = t.cross(side)
        rings.append([tuple(c + side * (r * math.cos(math.tau * k / sides)) + front * (r * flat * math.sin(math.tau * k / sides)))
                      for k in range(sides)])
    p.loft(rings, color=color)
    return p.smooth()


def capsule(p, a, b, ra, rb, sides=10, steps=3, bend=(0, 0, 0), flat=1.0):
    """A limb from a to b with rounded ends; bend bows its middle."""
    a, b, k = Vector(a), Vector(b), Vector(bend)
    axis = (b - a).normalized()
    path, radii = [a - axis * ra * 0.85, a - axis * ra * 0.55], [0.0, ra * 0.72]
    for i in range(steps + 1):
        t = i / steps
        path.append(a.lerp(b, t) + k * math.sin(math.pi * t))
        radii.append(ra + (rb - ra) * smoothstep(0, 1, t))
    path += [b + axis * rb * 0.55, b + axis * rb * 0.85]
    radii += [rb * 0.74, 0.0]
    return limb(p, path, radii, sides=sides, flat=flat)


def hoop(p, at, R, r, sides=16, tube=6, squash=(1, 1), tilt=(0, 0, 0), color="cottage_cream"):
    """Cloth ring (a ribbon round a neck, a rolled rim). squash scales x and y."""
    m = Matrix.LocRotScale(Vector(at), _euler(tilt), None)
    V = []
    for i in range(sides):
        a = math.tau * i / sides
        V.append([p.bm.verts.new(m @ Vector((math.cos(a) * (R + r * math.cos(math.tau * k / tube)) * squash[0],
                                              math.sin(a) * (R + r * math.cos(math.tau * k / tube)) * squash[1],
                                              r * math.sin(math.tau * k / tube)))) for k in range(tube)])
    for i in range(sides):
        for k in range(tube):
            j, h = (i + 1) % sides, (k + 1) % tube
            p.bm.faces.new((V[i][k], V[j][k], V[j][h], V[i][h]))
    p.bm.normal_update()
    p._grid(V, tube)
    p._piece([v for ring in V for v in ring], color)
    return p.smooth()


# ---- paint -----------------------------------------------------------------


def felt(p, ramp, piece="last", near=(), seams=(), low=0.27, span=0.42, across=None):
    """Matte cloth: broad light from above on a colour ramp. near is a list of
    (point, radius, strength) where another panel meets this one and the cloth
    turns darker; seams are ring numbers of the last volume drawn a tone down.
    across(co) -> 0..1 picks the row of a "fade" pattern, where one cloth is dyed
    softly into another (a fox's dark paws)."""
    faces = p._faces(None if piece == "last" else piece)
    p.bm.normal_update()
    spots = [(Vector(c), r, k) for c, r, k in near]

    def uv(v):
        u = low + span * (0.5 + 0.5 * v.normal.dot(UP))
        for c, r, k in spots:
            u -= k * max(0.0, 1 - (v.co - c).length / r)
        if seams and v in p.grid and p.grid[v][2] in seams:
            u -= 0.12
        if across:
            return (max(0.03, u), across(v.co))
        a = math.atan2(v.co.x, -v.co.y) / math.pi
        return (max(0.03, u), 0.2 + 0.6 * abs(a))

    p._map(faces, ramp, uv)
    return p


# ---- things that sit on a surface ------------------------------------------


def surface(p, x, z, back=False):
    """(point, normal) where a line from the front (or back) meets the toy."""
    p.bm.normal_update()
    p.bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(p.bm)
    s = 1 if back else -1
    hit = tree.ray_cast(Vector((x, s * 50, z)), Vector((0, -s, 0)))
    if hit[0] is None:
        raise ValueError(f"nothing at x={x:.3f}, z={z:.3f} to sit on")
    n = hit[1] if hit[1].y * s > 0 else -hit[1]
    return hit[0], n


def eye(p, x, z, r, shine=True, sink=0.25):
    """Small button eye, a shallow dome sunk into the face; one soft highlight."""
    c, n = surface(p, x, z)
    n = (n + Vector((0, -1.2, 0))).normalized()  # look ahead, not sideways
    p.lathe([(r * 0.95, -r * 0.6), (r, r * 0.05), (r * 0.72, r * 0.45), (0.0, r * 0.62)], sides=8,
            at=c - n * r * sink, rot=aim(n), color="button")
    p.smooth()
    felt(p, "button", low=0.1, span=0.4)
    ball = list(p.last)
    if shine:
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        side = n.cross(up)
        q = c + n * r * (0.5 - sink) + up * r * 0.36 + side * r * 0.24
        p.lathe([(r * 0.24, -r * 0.2), (r * 0.2, r * 0.05), (0.0, r * 0.1)], sides=5, at=q, rot=aim(n), color="cottage_cream")
        p.smooth().shade(0)
        ball += p.last
    p.last = ball
    return p


def stitch(p, points, r, color="thread", lift=0.35, flat=1.0, blunt=False):
    """Embroidered line through front-view points (x, z), laid on the surface.
    flat < 1 presses it into the cloth, so it doesn't show in profile. blunt
    ends it square, for a short single stitch (two points are enough)."""
    path = []
    for x, z in points:
        c, n = surface(p, x, z)
        path.append(c + n * r * lift)
    radii = [r] * len(path)
    radii[0] = radii[-1] = r * 0.75 if blunt else 0.0
    p.loft(_thread(path, radii, flat=flat), color=color)
    p.smooth().shade(0)
    return p


def _thread(path, radii, sides=4, flat=1.0):
    rings = []
    for i, (c, r) in enumerate(zip(path, radii)):
        if r <= 1e-6:
            rings.append([tuple(c)])
            continue
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        front = (Vector((0, -1, 0)) + t * t.y).normalized()
        side = t.cross(front)
        rings.append([tuple(c + side * r * math.cos(math.tau * k / sides) + front * r * flat * math.sin(math.tau * k / sides)) for k in range(sides)])
    return rings


def dot(p, x, z, r, ramp, lift=0.25, back=False, sides=8, wide=1.0):
    """Flat round felt spot (a cheek, a paw pad, a freckle)."""
    c, n = surface(p, x, z, back)
    p.lathe([(r * 0.96, -r * 0.5), (r, 0.0), (r * 0.7, r * lift * 0.8), (0.0, r * lift)], sides=sides, at=c - n * r * 0.02,
            rot=aim(n), scale=(1, 1, 1), color="rose")
    p.smooth()
    return felt(p, ramp, low=0.45, span=0.25)


def bow(p, at, w, ramp="sage", tilt=(0, 0, 0)):
    """Soft ribbon bow, w wide, facing front."""
    c, parts = Vector(at), []
    for s in (-1, 1):
        puff(p, c + Vector((s * w * 0.29, 0, 0)), (w * 0.25, w * 0.1, w * 0.19), sides=8, rings=(0, 45, 90, 135, 180),
             axis="front", shape=lambda d, q, s=s: (q.x, q.y, q.z * (0.62 + 0.5 * d.x * s)), tilt=(0, s * 8, 0))
        felt(p, ramp, near=[(c, w * 0.32, 0.3)])
        parts += p.last
    puff(p, c + Vector((0, -w * 0.03, 0)), (w * 0.09, w * 0.1, w * 0.1), sides=6, rings=(0, 50, 100, 180), axis="front")
    felt(p, ramp)
    p.last = parts + p.last
    if any(tilt):
        p.rotate(tilt, center=c)
    return p
