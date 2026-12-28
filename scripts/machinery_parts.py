"""The machines of architecture/machinery.py as plain parts, for trying them in Roblox before
their meshes are approved and uploaded. The same drawing code runs on a recorder instead of a
mesh, so sizes, places and colours agree. Called by scripts/machinery.py --parts; writes
exports/glb/cozy_bakery/Machinery.parts.json: per piece shape, size, place, turn, colour channel and shade."""
import json
import math
import os

import furnish_shapes
import machinery as M
import market
from mathutils import Matrix, Vector

from lowpoly import furnish

C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # Blender to Roblox directions
SPIN = Matrix.Rotation(math.radians(90), 3, "Z")  # Roblox cylinders lie along their X


class Outline(list):
    half = None


def euler(rot):
    x, y, z = (math.radians(q) for q in rot)
    return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")


def along(p, q):
    """A frame at the middle of p-q whose Z runs along it."""
    d = (q - p).normalized()
    return Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()


class Prop:
    def __init__(self, b):
        self.b = b

    def smooth(self):
        return self

    def sphere(self, r, detail=1, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), color=""):
        self.b.add("Ball", [2 * r * s for s in scale], Matrix.Translation(at) @ euler(rot))
        return self

    def cylinder(self, r, h, sides=8, at=(0, 0, 0), rot=(0, 0, 0), color=""):
        T = Matrix.Translation(at) @ euler(rot)
        self.b.add("Cylinder", (2 * r, 2 * r, h), T @ Matrix.Translation((0, 0, h / 2)))
        return self

    def lathe(self, profile, sides=16, at=(0, 0, 0), rot=(0, 0, 0), color=""):
        self.b.stack(profile, at, rot)
        return self


class Recorder:
    """Takes the calls a Build takes and keeps a list of simple shapes."""

    def __init__(self):
        self.p, self.rows, self.ch, self.last = Prop(self), [], "Timber", 0

    def add(self, shape, size, matrix):
        self.rows.append({"shape": shape, "size": [max(0.01, q) for q in size], "m": matrix, "ch": self.ch, "tone": 0.88})

    def start(self):
        self.last = len(self.rows)

    def use(self, ch):
        self.ch = ch
        return self

    def coat(self, base=0.80, edge=0.99, thin=0.13):
        for r in self.rows[self.last :]:
            r["tone"] = base + 0.08
        return self

    def tone(self, fn, *_):
        if not callable(fn):
            self.coat(fn)
        return self

    def mark(self):
        return len(self.rows)

    def place(self, mark, matrix):
        k = matrix.to_scale()[0]
        for r in self.rows[mark:]:
            r["m"] = matrix @ r["m"]
            r["size"] = [q * k for q in r["size"]]
        return self

    def board(self, size, at=(0, 0, 0), bevel=0.05, housed=False, row=None, yaw=0.0):
        self.start()
        self.add("Block", size, Matrix.Translation(Vector(at) + Vector((0, 0, size[2] / 2))))
        return self

    def beam(self, stations, side, up, bevel=0.05, **_):
        self.start()
        (p, w, h), (q, _, _) = stations[0], stations[-1]
        p, q = Vector(p), Vector(q)
        y = (q - p).normalized()
        x = Vector(side).normalized()
        R = Matrix((x, y, x.cross(y))).transposed().to_4x4()
        self.add("Block", (2 * w, (q - p).length, 2 * h), Matrix.Translation((p + q) / 2) @ R)
        return self

    def stack(self, profile, at, rot):
        self.start()
        T = Matrix.Translation(at) @ euler(rot)
        steps = []  # radius, from, to: neighbours of nearly the same radius are one cylinder
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            if z1 - z0 > 0.015 and max(r0, r1) > 0.01:
                r = (r0 + r1) / 2 if min(r0, r1) > 0 else max(r0, r1) * 0.75
                if steps and abs(steps[-1][0] - r) < 0.05 and abs(steps[-1][2] - z0) < 0.03:
                    q = steps[-1]
                    q[0] = (q[0] * (q[2] - q[1]) + r * (z1 - z0)) / (z1 - q[1])
                    q[2] = z1
                else:
                    steps.append([r, z0, z1])
        for r, z0, z1 in steps:
            self.add("Cylinder", (2 * r, 2 * r, z1 - z0), T @ Matrix.Translation((0, 0, (z0 + z1) / 2)))
        return self

    def turned(self, profile, at, sides=9, rot=(0, 0, 0), phase=0.0):
        return self.stack([(r, z) for r, z, _ in profile], at, rot)

    def cutout(self, outline, depth, holes=(), at=(0, 0, 0), rot=(0, 0, 0), bevel=0.035, row=0, upright=True, flip=0.0):
        self.start()
        T = Matrix.Translation(at) @ euler(rot)
        half = getattr(outline, "half", None)
        if half:  # rounded corners: two blocks and four posts
            a, c = half
            r = min(a, c) * 0.42
            self.add("Block", (2 * a - 2 * r, depth, 2 * c), T)
            self.add("Block", (2 * a, depth, 2 * c - 2 * r), T)
            for x in (-1, 1):
                for z in (-1, 1):
                    self.add("Cylinder", (2 * r, 2 * r, depth), T @ Matrix.Translation((x * (a - r), 0, z * (c - r))) @ Matrix.Rotation(math.radians(90), 4, "X"))
            return self
        lo, hi = min(x for x, _ in outline), max(x for x, _ in outline)
        n = 14 if hi - lo > 2 else 6
        for i in range(n):  # any other outline: upright slices
            x0, x1 = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            x, zs = (x0 + x1) / 2 + 1e-4, []  # beside a corner, never on it
            for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]):
                if (ax - x) * (bx - x) < 0:
                    zs.append(az + (bz - az) * (x - ax) / (bx - ax))
            if len(zs) >= 2:
                self.add("Block", ((x1 - x0) * 1.15, depth, max(zs) - min(zs)), T @ Matrix.Translation((x, 0, (max(zs) + min(zs)) / 2)))
        return self

    def raw(self, verts, faces, u, v=None, out=None, smooth=False, tile="cloth"):
        self.start()
        V = [Vector(q) for q in verts]
        for f in faces:
            q = [V[i] for i in f]
            if len(q) == 6:  # a small round mark
                c = sum(q, Vector()) / 6
                r = (q[0] - c).length
                self.add("Cylinder", (2 * r, 2 * r, 0.03), Matrix.Translation(c) @ Matrix.Rotation(math.radians(90), 4, "X"))
            elif len(q) == 4:
                x = ((q[1] + q[2]) - (q[0] + q[3])) / 2
                y = ((q[2] + q[3]) - (q[0] + q[1])) / 2
                n = x.cross(y).normalized()
                X = x.normalized()
                R = Matrix((X, n.cross(X), n)).transposed().to_4x4()
                self.add("Block", (x.length, y.length, 0.012), Matrix.Translation(sum(q, Vector()) / 4) @ R)
            shade = u[f[0]] if not isinstance(u, tuple) else 0.85
            self.rows[-1]["tone"] = min(1, shade + 0.05)
        return self


def tube(b, points, radius, ch, closed=False, sides=8, up=None, square=2.0, dome=0.0, tone=None):
    b.use(ch).start()
    P = [Vector(p) for p in points]
    size = radius if isinstance(radius, list) else [radius] * len(P)
    size = [q if isinstance(q, tuple) else (q, q) for q in size]
    if square > 2:  # a body with flat cheeks: a run of short drums across the path
        end, reach = P[-1], size[-1][0]
        n = next(i for i, p in enumerate(P) if (p - end).length < reach)
        # the last drum ends where the body ends
        P, size = P[:n] + [end + (P[n - 1] - end).normalized() * reach], size[:n] + [size[-1]]
        for p, (s, t) in zip(P, size):
            b.add("Cylinder", (2 * s, 2 * s, 2 * t), Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, "X"))
        return b
    for i in range(len(P) if closed else len(P) - 1):
        p, q = P[i], P[(i + 1) % len(P)]
        r = sum(size[i]) / 2
        b.add("Cylinder", (2 * r, 2 * r, (q - p).length * (1.08 if closed else 1)), along(p, q))
        if not closed and 0 < i:
            b.add("Ball", (2 * r,) * 3, Matrix.Translation(p))
    return b


def folded(b, at, w, d, layers, chans, h=0.36):
    x, y, z = at
    for i in range(layers):
        b.use(chans[i % len(chans)]).start()
        c = z + (i + 0.5) * h
        b.add("Block", (w, d - h / 2, h * 0.94), Matrix.Translation((x, y + h / 4, c)))
        b.add("Cylinder", (h * 0.98, h * 0.98, w), Matrix.Translation((x, y - d / 2 + h / 2, c)) @ Matrix.Rotation(math.radians(90), 4, "Y"))


def bundle(b):
    """The parcel, without the ribbon's soft pull."""
    w, d, h = 0.60, 0.48, 0.21
    folded(b, (0, 0, 0), 2 * w, 2 * d, 3, ("Cloth",), h)
    top = 3 * h
    b.use("Accent").board((2 * w + 0.03, 0.16, top + 0.02), (0, 0, 0)).coat(0.86)
    b.board((0.16, 2 * d + 0.04, top + 0.02), (0, 0, 0)).coat(0.86)
    for s in (-1, 1):
        b.p.sphere(r=0.17, at=(s * 0.19, 0, top + 0.09), rot=(0, s * -18, 0), scale=(1.25, 0.72, 0.66))
        b.rows[-1]["tone"] = 0.95
    b.p.sphere(r=0.09, at=(0, 0, top + 0.10))
    b.rows[-1]["tone"] = 0.98
    at = (0.27, -d - 0.045, top * 0.44)
    b.use("Honey")
    for x, z, r in ((0, 0, 0.165), (0.105, 0.125, 0.07), (-0.105, 0.125, 0.07)):
        b.start()
        b.add("Cylinder", (2 * r, 2 * r, 0.035), Matrix.Translation((at[0] + x, at[1], at[2] + z)) @ Matrix.Rotation(math.radians(90), 4, "X"))
        b.coat(0.92)
    b.use("Timber")
    for x, z, r in ((-0.06, 0.035, 0.018), (0.06, 0.035, 0.018), (0, -0.03, 0.026)):
        b.start()
        b.add("Cylinder", (2 * r, 2 * r, 0.012), Matrix.Translation((at[0] + x, at[1] - 0.02, at[2] + z)) @ Matrix.Rotation(math.radians(90), 4, "X"))
        b.coat(0.2)


def turned_x(at, r, length):
    """A drum along X."""
    return ("Cylinder", (2 * r, 2 * r, length), Matrix.Translation(at) @ Matrix.Rotation(math.radians(90), 4, "Y"))


def slope(b, p, q, wide, thick, along):
    """A board from p to q, as wide along the axis `along`."""
    p, q = Vector(p), Vector(q)
    y, x = (q - p).normalized(), Vector(along)
    R = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    b.add("Block", (wide, (q - p).length, thick), Matrix.Translation((p + q) / 2) @ R)


def cloth(b):
    """The big cloth as boards: the flat on the bed, its falls over two edges, its hems on the table."""
    L, R, F, B, low = M.LEFT, M.RIGHT, M.FRONT - 0.09, M.BACK, M.LOW  # boards have no soft bend: more room to the bed
    b.use("Cloth").board((R - L, B - F, 0.045), ((L + R) / 2, (F + B) / 2, 0)).coat(0.84)
    mid = low + 0.02
    b.start()
    slope(b, ((L + R) / 2, F + 0.01, 0.02), ((L + R) / 2, F - 0.20, mid), R - L, 0.045, (1, 0, 0))
    b.coat(0.74)
    b.board((R - L + 0.20, 0.20, 0.045), ((L + R) / 2 - 0.10, F - 0.28, low)).coat(0.82)
    b.start()
    slope(b, (L + 0.01, (F + B) / 2, 0.02), (L - 0.20, (F + B) / 2, mid), B - F, 0.045, (0, 1, 0))
    b.coat(0.78)
    b.board((0.54, B - F + 0.44, 0.045), (L - 0.45, (F + B) / 2 - 0.22, low)).coat(0.84)
    # rounded edges where it bends, and the corner between the two falls
    b.start()
    b.add(*turned_x(((L + R) / 2, F + 0.005, 0.0), 0.045, R - L))
    b.add("Cylinder", (0.09, 0.09, B - F), Matrix.Translation((L + 0.005, (F + B) / 2, 0.0)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    b.add("Ball", (0.42, 0.42, 0.78), Matrix.Translation((L + 0.0, F - 0.0, low)))
    b.coat(0.80)
    x = L + 0.10
    while x < R - 0.14:
        M.dash(b, x, x + 0.12)
        x += 0.20


def weave(b, at, a, c, h):
    """The basket's wall as rows of short blocks, set like bricks."""
    x, y, z = at
    n = 20
    for row in range(3):
        k = (0.90, 0.96, 1.0)[row]
        for i in range(n):
            t = math.tau * (i + 0.5 * (row % 2)) / n
            px, py = a * k * math.cos(t), c * k * math.sin(t)
            d = Vector((-a * math.sin(t), c * math.cos(t), 0))
            b.use("Straw").start()
            turn = Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
            b.add("Block", (d.length * k * math.tau / n * 0.99, 0.12, h / 3 * 0.96), Matrix.Translation((x + px, y + py, z + h * (row + 0.5) / 3)) @ turn)
            b.coat(0.72 + 0.10 * (i % 2) + 0.03 * row)


def basket(b, at, a, c, h):
    """As drawn, with the lining's inside as a floor and a ring of boards."""
    x, y, z = at
    weave(b, (x, y, z), a - 0.06, c - 0.06, h - 0.08)
    n = 28
    tube(b, M.oval(a, c, n, (x, y, z + h - 0.05)), 0.12, "Trim", closed=True)
    b.coat(0.88)
    for i in range(20):  # the lining, down to the cushion
        t = math.tau * i / 20
        d = Vector((-a * math.sin(t), c * math.cos(t), 0))
        b.use("Trim").start()
        b.add("Block", (d.length * 0.9 * math.tau / 20 * 1.06, 0.04, h - 0.22), Matrix.Translation((x + a * 0.88 * math.cos(t), y + c * 0.88 * math.sin(t), z + 0.14 + (h - 0.14) / 2)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z"))
        b.coat(0.70)
    b.start()
    b.add("Ball", (2 * a * 0.93, 2 * c * 0.93, 0.36), Matrix.Translation((x, y, z + 0.18)))
    b.coat(0.76)
    M.bow(b, (x, y - c - 0.13, z + h - 0.10), 1.0)
    for r in b.rows[-9:]:
        r["tone"] = 0.95


def sheet(b):
    w, front, back, _ = M.SHEET
    b.use("Cloth").board((w, front + back, 0.034), (0, (back - front) / 2, 0)).coat(0.86)
    b.start()
    b.add(*turned_x((0, -front, 0.022), 0.024, w))
    b.coat(0.92)


def printed(name):
    def draw(b):
        if name == "PrintStrawberry":
            for ch, pts, tone in M.prints(name):
                c = [sum(p[k] for p in pts) / len(pts) for k in (0, 1)]
                b.use(ch).start()
                if ch == "Berry":
                    b.add("Ball", (0.115, 0.135, 0.02), Matrix.Translation((c[0], c[1], 0.036)))
                else:
                    b.add("Ball", (0.105, 0.045, 0.02), Matrix.Translation((c[0], c[1] + 0.008, 0.042)))
                b.coat(tone)
        elif name in ("PrintCow", "PrintFloral", "PrintStar"):
            for i, (ch, pts, tone) in enumerate(M.prints(name)):
                x0, x1, y0, y1 = (f(p[k] for p in pts) for k in (0, 1) for f in (min, max))
                c, size = ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0, y1 - y0)
                b.use(ch).start()
                if ch == "Lamp":  # a star: a square and one more, turned
                    for turn in (0, 45):
                        b.add("Block", (size[0] * 0.62, size[0] * 0.62, 0.012), Matrix.Translation((*c, 0.037)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
                else:
                    b.add("Ball", (*size, 0.02), Matrix.Translation((*c, 0.042 if ch == "Honey" else 0.036)) @ Matrix.Rotation(0.6 * (i % 4) if ch == "Ink" else 0, 4, "Z"))
                b.coat(tone)
        else:
            M.printed(name)(b)
            for r in b.rows:
                if name == "PrintGingham":
                    r["m"] = Matrix.Translation((0, 0, -0.018)) @ r["m"]
    return draw


def record():
    keep = furnish.rounded
    def rounded(a, b, n=20, e=5.0):
        o = Outline(keep(a, b, n, e))
        o.half = (a, b)
        return o
    furnish.rounded, M.tube, furnish_shapes.tube, market.folded, M.disc, M.basket = rounded, tube, tube, folded, disc, basket
    out = {}
    for name, fn in {"Workbench": M.workbench, "Sewing": M.station, "Needle": M.needle, "Lever": M.lever, "Wheel": M.wheel, "Spool": M.spool, "Cloth": cloth, "Bundle": bundle, "Sheet": sheet, **{n: printed(n) for n in M.PRINTS}}.items():
        b = Recorder()
        fn(b)
        rows = []
        for r in b.rows:
            R = C @ r["m"].to_3x3().normalized() @ C.transposed()
            s = r["size"]
            size = [s[0], s[2], s[1]]
            if r["shape"] == "Cylinder":
                R, size = R @ SPIN, [s[2], s[0], s[1]]
            q = R.to_quaternion()
            rows.append({"shape": r["shape"], "size": size, "at": list(C @ r["m"].translation), "turn": [q.x, q.y, q.z, q.w], "channel": r["ch"], "shade": min(1.0, r["tone"] + 0.04)})
        out[name] = rows
    out["tint"] = {k: v.lstrip("#") for k, v in M.TINT.items()}
    return out


def disc(b, at, r, h, ch, tone=0.84, sides=16):
    b.use(ch).stack([(r, 0), (r, h)], at, (0, 0, 0))
    b.coat(0.95)
    b.stack([(r - 0.07, h * 0.3), (r - 0.07, h + 0.005)], at, (0, 0, 0))
    b.coat(tone)


def write(root):
    path = os.path.join(root, "exports", "glb", "cozy_bakery", "Machinery.parts.json")
    data = record()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("PARTS", {k: len(v) for k, v in data.items()})
