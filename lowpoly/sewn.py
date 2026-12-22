"""One continuous stuffed body: a single closed mesh from ear to sole.

plush.puff() and plush.limb() make volumes that poke into each other, which
shows as creases at every shoulder, hip and ankle. Here the toy is one skin:

1. Form: a distance field per body part (rounded bones and ellipsoids). Where a
   limb meets the trunk the two fields are mixed with a smooth minimum, so the
   shoulder and hip are fillets, not intersections.
2. Net: the quads are designed, not remeshed. The trunk is a tube whose sides
   and seat open into loops of 10 (arms), 12 (legs) and 16 (neck, tummy) edges;
   each limb continues its loop, so closed edge loops ring every joint.
3. Fit: the net is relaxed and pressed onto the form a few times. Each vertex
   knows which parts it may blend with, so an arm hanging close to the tummy
   doesn't get webbed to it.
4. Skin: weights are laid along each limb, then spread over the net's own
   edges, so they fade across the joint loops and never jump at a seam.

Markings (tummy, muzzle, inner ears, soles) are faces of the same skin in
another cloth. Units: standing height; front is -Y, the toy's left is +X.
"""

import math

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import plush
from .rig import TURN

SEAM = 99  # ring number of the verts along a sewn-in panel (plush.felt seams=)


# ---- form --------------------------------------------------------------------


def blend(a, b, k):
    """Smooth minimum: a fillet about k wide where two forms meet."""
    if k <= 0:
        return min(a, b)
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k / 4


def egg(q, at, r):
    d = q - Vector(at)
    a = Vector((d.x / r[0], d.y / r[1], d.z / r[2])).length
    b = Vector((d.x / r[0] ** 2, d.y / r[1] ** 2, d.z / r[2] ** 2)).length
    return a * (a - 1) / b if b > 1e-9 else -min(r)


def tube(q, path, radii):
    best = 9.0
    for a, b, ra, rb in zip(path, path[1:], radii, radii[1:]):
        a, b = Vector(a), Vector(b)
        t = min(1.0, max(0.0, (q - a).dot(b - a) / (b - a).length_squared))
        best = min(best, (q - a.lerp(b, t)).length - (ra + (rb - ra) * t))
    return best


ARM = [(0.09, 0.002, 0.424), (0.145, 0.004, 0.427), (0.19, 0.005, 0.421), (0.231, 0.004, 0.404), (0.265, -0.002, 0.379), (0.291, -0.012, 0.348), (0.308, -0.021, 0.317), (0.317, -0.027, 0.296)]
ARM_R = [0.066, 0.064, 0.062, 0.061, 0.0615, 0.064, 0.0665, 0.066]
LEG = [(0.076, 0.002, 0.265), (0.087, 0, 0.215), (0.098, 0, 0.165), (0.106, 0, 0.12), (0.111, 0, 0.085)]
LEG_R = [0.09, 0.089, 0.085, 0.08, 0.075]


# A species' own build, as factors on the teddy's: shoulders, width and depth of
# the seat and tummy, thickness of arms and legs, width and height of the paws.
BUILD = {"chest": 1.0, "hips": 1.0, "belly": 1.0, "arm": 1.0, "leg": 1.0, "foot": 1.0}


def trunk(q, b=BUILD):
    f = blend(egg(q, (0, 0.004, 0.405), (0.142 * b["chest"], 0.132 * b["chest"], 0.15)),
              egg(q, (0, 0.0, 0.295), (0.202 * b["hips"], 0.176 * b["belly"], 0.145)), 0.1)
    return blend(f, tube(q, [(0, 0.004, 0.44), (0, 0.007, 0.53), (0, 0.008, 0.6)], [0.142, 0.124, 0.128]), 0.1)


def arm(q, b=BUILD):
    f = tube(q, ARM, [r * b["arm"] for r in ARM_R])
    return blend(f, (q - Vector((0.25, -0.066, 0.318))).length - 0.026, 0.045)  # thumb


def leg(q, long, b=BUILD):
    f = blend(tube(q, LEG, [r * b["leg"] for r in LEG_R]), egg(q, (0.088, 0.002, 0.205), (0.088, 0.112, 0.085)), 0.05)  # a full thigh
    spin = Matrix.Rotation(math.radians(-TURN), 3, "Z")
    c = Vector((0.112, 0, 0))
    r = spin @ (q - c)
    foot = egg(r, (0, -0.043 * long, 0.046 * b["foot"]), (0.084 * b["foot"], 0.128 * long, 0.074 * b["foot"]))
    return blend(f, foot, 0.075)


def press(q, field, steps=9):
    """Move q onto the surface field(q) = 0."""
    e = 1e-3
    for _ in range(steps):
        f = field(q)
        if abs(f) < 2e-5:
            break
        g = Vector([(field(q + d) - field(q - d)) / (2 * e) for d in (Vector((e, 0, 0)), Vector((0, e, 0)), Vector((0, 0, e)))])
        if g.length < 1e-3:
            break
        q = q - g * (max(-0.03, min(0.03, f)) / g.length_squared)
    return q


# ---- net ---------------------------------------------------------------------


class Net:
    def __init__(self):
        self.at, self.faces, self.part = [], [], []  # part: the region a face belongs to
        self.field, self.w, self.stiff, self.fixed, self.seam = {}, [], set(), set(), set()

    def add(self, co, w, field=None, fixed=False, stiff=False):
        self.at.append(Vector(co))
        self.w.append(dict(w))
        k = len(self.at) - 1
        if field:
            self.field[k] = field
        if fixed or not field:
            self.fixed.add(k)
        if stiff:
            self.stiff.add(k)
        return k

    def face(self, part, *ids):
        self.faces.append(tuple(ids))
        self.part.append(part)

    def bridge(self, part, a, b, parts=None):
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            self.face(parts(i) if parts else part, a[i], a[j], b[j], b[i])

    def fan(self, part, loop, tip):
        for i, a in enumerate(loop):
            self.face(part, a, loop[(i + 1) % len(loop)], tip)

    def grid(self, part, rows, holes, wrap=True):
        """Quads between rows of equal length. holes are (row, row, set of
        column cells) blocks to leave open."""
        n = len(rows[0])
        for r, (a, b) in enumerate(zip(rows, rows[1:])):
            for c in range(n):
                if any(r0 <= r < r1 and c in cells for r0, r1, cells in holes):
                    continue
                d = (c + 1) % n
                self.face(part(r, c) if callable(part) else part, a[c], a[d], b[d], b[c])

    def near(self):
        out = [set() for _ in self.at]
        for f in self.faces:
            for i, a in enumerate(f):
                b = f[(i + 1) % len(f)]
                out[a].add(b)
                out[b].add(a)
        return out

    def fit(self, rounds=5, pull=0.5):
        """Even out the net along the surface, pressing it back on each time."""
        near = self.near()
        free = [k for k in self.field if k not in self.fixed and near[k]]
        for k in self.field:
            self.at[k] = press(self.at[k], self.field[k])
        for _ in range(rounds):
            new = {}
            for k in free:
                mid = sum((self.at[j] for j in near[k]), Vector()) / len(near[k])
                new[k] = press(self.at[k].lerp(mid, pull), self.field[k])
            for k, co in new.items():
                self.at[k] = co

    def ease(self, ids, rounds=5):
        """Round off the tight inside corners (armpits, between the legs) by
        plain averaging, free of the form."""
        near = self.near()
        for _ in range(rounds):
            new = {k: self.at[k].lerp(sum((self.at[j] for j in near[k]), Vector()) / len(near[k]), 0.5) for k in ids}
            for k, co in new.items():
                self.at[k] = co

    def round_off(self, *parts):
        """Give a cloth panel a smooth outline: a new vert halfway along every
        edge where the panel meets other cloth, on the curve through its
        neighbours. Costs two triangles an edge, and only there."""
        other = {}
        for k, f in enumerate(self.faces):
            for a, b in zip(f, f[1:] + f[:1]):
                other.setdefault(frozenset((a, b)), []).append(k)
        rim = [e for e, ks in other.items() if len(ks) == 2 and (self.part[ks[0]] in parts) != (self.part[ks[1]] in parts)]
        beside = {}
        for e in rim:
            for i in e:
                beside.setdefault(i, []).append(next(j for j in e if j != i))
        for e in rim:
            a, b = e
            before, after = (next((j for j in beside[i] if j != o), o) for i, o in ((a, b), (b, a)))
            co = (9 * (self.at[a] + self.at[b]) - self.at[before] - self.at[after]) / 16
            mix = {n: (self.w[a].get(n, 0) + self.w[b].get(n, 0)) / 2 for n in {*self.w[a], *self.w[b]}}
            top = sorted(((x, n) for n, x in mix.items()), reverse=True)[:4]
            m = self.add(co, {n: x / sum(y for y, _ in top) for x, n in top})
            for k in other[e]:
                f = list(self.faces[k])
                i = f.index(a)
                f.insert(i + 1 if f[(i + 1) % len(f)] == b else i, m)
                self.faces[k] = tuple(f)

    def soften(self, rounds=3, folds=(), more=4):
        """Spread the weights over the net; stiff verts (face, mitts, soles) keep
        theirs. folds (armpits, seat) get more rounds: their edges are short, so
        the same step in weight would stretch them many times over."""
        near = self.near()
        for r in range(rounds + more):
            new = []
            for k, w in enumerate(self.w):
                if k in self.stiff or not near[k] or (r >= rounds and k not in folds):
                    new.append(w)
                    continue
                mix = {b: 0.5 * x for b, x in w.items()}
                for j in near[k]:
                    for b, x in self.w[j].items():
                        mix[b] = mix.get(b, 0) + 0.5 * x / len(near[k])
                new.append(mix)
            self.w = new
        for k, w in enumerate(self.w):
            top = sorted(((x, b) for b, x in w.items() if x > 0.015), reverse=True)[:4]
            total = sum(x for x, _ in top)
            self.w[k] = {b: x / total for x, b in top}


def weights(net):
    """fn(co) -> weights of the skin nearest to co, so that a stitch or a
    button sewn on a bending part bends with it."""
    tree = BVHTree.FromPolygons(net.at, net.faces)

    def at(co):
        hit, _, k, _ = tree.find_nearest(co)
        mix = {}
        for i in net.faces[k]:
            x = 1 / ((net.at[i] - hit).length + 1e-4)
            for b, y in net.w[i].items():
                mix[b] = mix.get(b, 0) + x * y
        top = sorted(((x, b) for b, x in mix.items()), reverse=True)[:4]
        return {b: x for x, b in top}

    return at


# ---- ears and tails ----------------------------------------------------------


def blade(c, turn, length, width, thick, dish=0.3, bend=None, inner=None, fill=(0.8, 0.95), root=0.0):
    """place(i, t) for leaf(): an upright ear with its lining side in front. t
    runs from the root (0) to the tip (1); width(t) and thick(t) are half sizes,
    the hollow (dish, smaller is deeper) fills up over fill towards the tip and,
    with root, over the first root of the ear, so neither end creases.
    bend(q) curls the straight ear before it is turned and set at c; inner(t)
    is the lining's share of the width."""
    def place(i, t):
        w, d = width(t), thick(t)
        v = w * (inner(t) if inner else 0.66)
        full = max(plush.smoothstep(*fill, t), 1 - plush.smoothstep(0.5 * root, root, t) if root else 0.0)
        x, y = [(v, -0.8 * d), (0, -(dish + (0.95 - dish) * full) * d), (-v, -0.8 * d), (-w, 0.05 * d), (-0.66 * w, 0.8 * d), (0, d), (0.66 * w, 0.8 * d), (w, 0.05 * d)][i]
        q = Vector((x, y, t * length))
        return Vector(c) + turn @ (bend(q) if bend else q)
    return place


def leaf(net, s, hole, form, place, rows, middle, lining=(2, None)):
    """An ear of any outline grown out of the head's hole: rows of eight round
    place(column, t), columns 0-2 in front. Each column starts where it leaves
    the head, so none is buried. The lining is the front of rows lining[0] to
    lining[1]."""
    S = "L" if s > 0 else "R"
    start = []
    for i in range(8):
        t = 0.0
        while t < 0.6:
            q = place(i, t)
            hit = form.find_nearest(q)[0]
            if (q - hit).dot(hit - Vector(middle)) > 0:
                break
            t += 0.01
        start.append(t)
        root = sum((place(k, t) for k in range(8)), Vector()) / 8
        q = form.find_nearest(q + (q - root) * 0.14)[0]
        net.at[hole[i]] = Vector((q.x * s, q.y, q.z))
        net.w[hole[i]] = {"Head": 1.0}
    last, n = hole, len(rows)
    lo, hi = lining[0], lining[1] or n - 1
    for j, t in enumerate(rows, 1):
        row = []
        for i in range(8):
            q = place(i, start[i] + (rows[-1] - start[i]) * t / rows[-1])
            row.append(net.add((q.x * s, q.y, q.z), {f"Ear.{S}": 1.0} if j > 1 else {"Head": 0.5, f"Ear.{S}": 0.5}, stiff=j > 2))
        net.bridge("ear" + S, last, row, parts=lambda i: ("earlining" if lo <= j <= hi and i in (0, 1) else "ear") + S)
        last = row
    a, cloth = last, "ear" + S
    net.face(cloth, a[0], a[1], a[2])
    net.face(cloth, a[0], a[2], a[3], a[7])
    net.face(cloth, a[7], a[3], a[4], a[6])
    net.face(cloth, a[4], a[5], a[6])


def brush(net, hole, path, radii, tip=None, flat=1.0, wide=99):
    """A tail grown out of the seat along path, one row of eight per point; it
    ends in a point beyond the last. Rows from tip on are another cloth; rows
    from wide on have twelve sides, for a tail thick enough to show its corners."""
    pts, last = [Vector(c) for c in path], hole
    for j, (c, r) in enumerate(zip(pts[:-1], radii)):
        d = (pts[j + 1] - pts[max(j - 1, 0)]).normalized()
        up = Vector((1, 0, 0)).cross(d).normalized()
        out = d.cross(up)
        row = []
        sides = 12 if j >= wide else 8
        for i in range(sides):
            a = math.radians(45) + math.tau * i / sides
            q = c + out * (r * flat * math.cos(a)) + up * (r * math.sin(a))
            k = min(1.0, 0.5 + 0.5 * j)
            row.append(net.add(q, {"Tail": k, "Body": 1 - k} if k < 1 else {"Tail": 1.0}, stiff=j > 1))
        cloth = "tailtip" if tip is not None and j >= tip else "tail"
        if len(row) == len(last):
            net.bridge(cloth, last, row)
        else:  # three new edges to every two old ones
            for k in range(4):
                a, b, c2 = last[2 * k], last[2 * k + 1], last[(2 * k + 2) % 8]
                e, f, g, h = row[3 * k], row[3 * k + 1], row[3 * k + 2], row[(3 * k + 3) % 12]
                net.face(cloth, a, b, f, e)
                net.face(cloth, b, g, f)
                net.face(cloth, b, c2, h, g)
        last = row
    net.fan("tailtip" if tip is not None else "tail", last, net.add(pts[-1], {"Tail": 1.0}, stiff=True))


# ---- the biped ---------------------------------------------------------------

N = 16  # columns round the trunk: 0 = left, 4 = back, 8 = right, 12 = front
M = 20  # columns round the head, counted round its pole: 0 = left, 5 = up, 15 = down


def biped(skull, rings, ears, tail, patch=(0.128, 0.122, 0.327), long=1.0, build=None, ear_at=1):
    """The whole skin. skull is plush.former()'s (point, ray) for the head and
    rings its rings of latitude (12 or more; 5 to 9 must lie round the neck).
    ears(net, side, head) adds one ear from a hole in the head, tail(net, loop)
    closes the tail's hole. build changes the body (BUILD), long the feet,
    ear_at the head column where the ear's hole begins (1 wide, 2 nearer the
    top)."""
    b = {**BUILD, **(build or {})}
    net, pits = Net(), []
    point, ray = skull

    def turn(c):  # the same column on the toy's right
        return (8 - c) % N

    def fused(ka=0.0, kl=0.0):
        def f(q):
            m = Vector((abs(q.x), q.y, q.z))
            d = trunk(m, b)
            if ka:
                d = blend(d, arm(m, b), ka)
            if kl:
                d = blend(d, leg(m, long, b), kl)
            return d
        return f

    # Trunk: rows from the neck down to the hips. The last row dips front and
    # back (between the legs) and rises over the hips.
    rows = []
    levels = [0.522, 0.49, 0.46, 0.42, 0.37, 0.322, 0.28, 0.236, 0.186]
    for r, z in enumerate(levels):
        row = []
        for c in range(N):
            a = math.tau * c / N
            side = abs(math.cos(a))
            lift = {6: 0.012, 7: 0.034, 8: 0.062}.get(r, 0.0) * side
            toward_arm = min(abs((c if c <= 8 else c - N) - q) for q in (0, 8, -8))
            ka = ({0: 0.08, 1: 0.08, 2: 0.05}.get(toward_arm, 0.0) if r in (1, 2, 3) else 0.06 if r == 4 and toward_arm < 2 else 0.0)
            kl = {8: 0.1, 7: 0.07, 6: 0.03}.get(r, 0.0)
            co = Vector((0.16 * math.cos(a), 0.005 + 0.14 * math.sin(a), z + lift))
            row.append(net.add(press(co, lambda q: trunk(q, b)), {"Body": 1.0}, fused(ka, kl), fixed=r == 0))
        rows.append(row)
    left_arm, right_arm = {15, 0}, {7, 8}
    net.grid("trunk", rows, [(1, 4, left_arm), (1, 4, right_arm), (3, 7, {10, 11, 12, 13}), (5, 7, {3, 4})])

    # Tummy: a round panel of the same surface. Its rim is a row of the trunk's
    # own verts, slid into an oval.
    w, h, z0 = patch
    rim = [(3, 10), (3, 11), (3, 12), (3, 13), (3, 14), (4, 14), (5, 14), (6, 14), (7, 14), (7, 13), (7, 12), (7, 11), (7, 10), (6, 10), (5, 10), (4, 10)]
    rim = [rows[r][c] for r, c in rim]

    def oval(k, scale):
        a = math.radians(135 - 22.5 * k)
        return Vector((w * scale * math.cos(a), 0, z0 + h * scale * math.sin(a)))

    def to_front(q):  # straight back from the front onto the trunk
        lo, hi = -0.3, 0.0
        for _ in range(30):
            y = (lo + hi) / 2
            lo, hi = (y, hi) if trunk(Vector((q.x, y, q.z)), b) > 0 else (lo, y)
        return Vector((q.x, lo, q.z))

    for k, i in enumerate(rim):
        net.at[i] = to_front(oval(k, 1.0))
        net.field[i] = fused()
        net.fixed.add(i)
        net.seam.add(i)
    inner = [net.add(to_front(oval(k, 0.56)), {"Body": 1.0}, fused(), fixed=True) for k in range(16)]
    hub = net.add(to_front(Vector((0, 0, z0))), {"Body": 1.0}, fused(), fixed=True)
    net.bridge("tummy", rim, inner)
    net.fan("tummy", inner, hub)

    # Arms.
    axis = [Vector(c) for c in ARM]
    # Rows down the arm fan out from the armpit: on top they start at the
    # shoulder, underneath only where the arm has left the body.
    steps = [(0.172, 0.251), (0.196, 0.257), (0.22, 0.264), (0.243, 0.27), (0.265, 0.28), (0.285, 0.293), (0.302, 0.306), (0.316, 0.316)]

    def along(x):
        k = next(i for i in range(len(axis) - 1) if axis[i + 1].x >= x)
        t = (x - axis[k].x) / (axis[k + 1].x - axis[k].x)
        d = (axis[min(k + 2, len(axis) - 1)] - axis[max(k - 1, 0)]).normalized()
        out = Vector((0, 1, 0)).cross(d).normalized()  # up and outwards
        return axis[k].lerp(axis[k + 1], t), out if out.z > 0 or out.x > 0 else -out, Vector((0, 1, 0)) - d * d.y

    for s, S in ((1, "L"), (-1, "R")):
        cell = [(1, -1), (1, 0), (1, 1), (2, 1), (3, 1), (4, 1), (4, 0), (4, -1), (3, -1), (2, -1)]
        loop = [rows[r][c % N if s > 0 else turn(c)] for r, c in cell]
        for k, i in enumerate(loop):  # an even ring round the shoulder, leaning out of the body
            net.w[i] = {"Body": 0.55, f"UpperArm.{S}": 0.45}
            a = math.radians(36 * (k - 1))
            net.at[i] = Vector((s * (0.172 - 0.02 * math.cos(a)), 0.004 + 0.076 * math.sin(a), 0.42 + 0.074 * math.cos(a)))
        pits += loop[3:8] + [rows[5][0 if s > 0 else 8]]
        last = loop
        for j, (above, below) in enumerate(steps):
            f = plush.smoothstep(0.3, 0.72, (j + 0.5) / len(steps))
            wt = {"Body": 0.12 if j == 0 else 0.0, f"UpperArm.{S}": (1 - f) * (0.88 if j == 0 else 1), f"Forearm.{S}": f}
            ka = {0: 0.06, 1: 0.05, 2: 0.03}.get(j, 0.0)
            field = fused(ka) if ka else (lambda q: arm(Vector((abs(q.x), q.y, q.z)), b))
            row = []
            for i in range(10):
                a = math.radians(36 * (i - 1))
                c, out, back = along(above + (below - above) * (0.5 - 0.5 * math.cos(a)))
                co = c + (out * math.cos(a) + back * math.sin(a)) * 0.062
                row.append(net.add((co.x * s, co.y, co.z), wt, field, stiff=j >= 6))
            net.bridge("arm" + S, last, row)
            if j < 3:
                pits += row[4:7]
            last = row
        end = axis[-1] + (axis[-1] - axis[-2]).normalized() * 0.056
        shrunk = [net.add(Vector((s * end.x, end.y, end.z)).lerp(net.at[i], 0.62), {f"Forearm.{S}": 1.0}, field, stiff=True) for i in last]
        net.bridge("arm" + S, last, shrunk)
        tip = net.add((s * end.x, end.y, end.z), {f"Forearm.{S}": 1.0}, field, stiff=True)
        net.fan("arm" + S, shrunk, tip)

    # Seat: three verts between the legs join front and back.
    inside = []
    seat = [net.add((0, y, 0.155), {"Body": 0.7, "Thigh.L": 0.15, "Thigh.R": 0.15}, fused(0, 0.05)) for y in (-0.06, 0.004, 0.066)]
    pits += seat + [rows[8][12], rows[8][4]]
    for s, S in ((1, "L"), (-1, "R")):
        half = [rows[8][c % N if s > 0 else turn(c)] for c in (12, 13, 14, 15, 0, 1, 2, 3, 4)]
        loop = half + [seat[2], seat[1], seat[0]]
        for i in half[1:-1]:
            net.w[i] = {"Body": 0.5, f"Thigh.{S}": 0.5}
        last = loop
        c0 = Vector((0.112, 0, 0))
        spin = Matrix.Rotation(math.radians(TURN), 3, "Z")
        # Rows down the leg and out along the foot: z in front, z behind, y in
        # front, y behind, half width.
        spec = [(0.182, 0.182, -0.09, 0.09, 0.09), (0.158, 0.158, -0.088, 0.088, 0.088), (0.134, 0.132, -0.088, 0.085, 0.084), (0.114, 0.104, -0.095, 0.082, 0.082),
                (0.1, 0.075, -0.126, 0.082, 0.083), (0.074, 0.048, -0.154, 0.084, 0.085), (0.036, 0.022, -0.168, 0.08, 0.084), (0.0, 0.0, -0.142, 0.049, 0.064)]
        for j, (zf, zb, yf, yb, wide) in enumerate(spec):
            wide *= b["foot"] if j >= 4 else 1.0
            flat = j == len(spec) - 1
            mid = sum((a.lerp(b, max(0.0, min(1.0, (a.z - 0.5 * (zf + zb)) / (a.z - b.z)))) for a, b in [(Vector(LEG[1]), Vector(LEG[-1]))]), Vector())
            row = []
            for i in range(12):
                a = math.radians(30 * (i - 4))
                u = 0.5 + 0.5 * math.sin(a)  # 0 at the toes, 1 at the heel
                if j < 4:
                    co = Vector((mid.x + wide * math.cos(a), wide * math.sin(a), zf + (zb - zf) * u))
                else:
                    co = c0 + spin @ Vector((wide * math.cos(a), long * ((yf + yb) / 2 + (yb - yf) / 2 * math.sin(a)), zf + (zb - zf) * u))
                z = co.z
                shin = plush.smoothstep(0.215, 0.09, z)
                ankle = plush.smoothstep(0.125, 0.055, z)
                wt = {"Body": 0.1 if j == 0 else 0.0, f"Thigh.{S}": 1 - shin, f"Shin.{S}": shin * (1 - ankle), f"Foot.{S}": shin * ankle}
                if j >= 6:
                    wt = {f"Foot.{S}": 1.0}
                field = fused(0, {0: 0.08, 1: 0.05}[j]) if j < 2 else (lambda q: leg(Vector((abs(q.x), q.y, q.z)), long, b))
                row.append(net.add((co.x * s, co.y, co.z), wt, None if flat else field, stiff=j >= 6))
            inside += [(i, s) for i in row]
            net.bridge(("leg" if j < 4 else "foot") + S, last, row)
            last = row
        net.face("sole" + S, *last)
        net.seam.update(last)

    # Tail.
    hole = [rows[r][c] for r, c in ((5, 3), (5, 4), (5, 5), (6, 5), (7, 5), (7, 4), (7, 3), (6, 3))]
    for i, (x, z) in zip(hole, ((1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0))):
        n = math.hypot(x, z)
        net.at[i] = press(Vector((0.064 * x / n, 0.17, 0.27 + 0.064 * z / n)), lambda q: trunk(q, b))
        net.fixed.add(i)
    tail(net, hole)

    # Head: rings round the muzzle, open below for the neck and at each ear.
    head = []
    for r, ring in enumerate(rings[1:-1], 1):
        head.append([net.add(point(ray(ring(18 * c) if callable(ring) else ring, 18 * c)), {"Head": 1.0}, stiff=r < 5 or c not in range(12, 19)) for c in range(M)])
    front, rear = (net.add(point(ray(t, 0)), {"Head": 1.0}, stiff=True) for t in (0, 180))
    e = ear_at
    holes = [(4, 8, {13, 14, 15, 16}), (7, 9, {e, e + 1}), (7, 9, {8 - e, 9 - e})]
    net.grid(lambda r, c: "muzzle" if r < 2 else "head", head, holes)
    net.fan("muzzle", head[0], front)
    net.fan("head", head[-1], rear)
    net.seam.update(head[2])
    dense = [[point(ray(180 * j / 48, 360 * i / 64)) for i in range(64)] for j in range(1, 48)]
    co = [q for ring in dense for q in ring]
    quads = [(64 * j + i, 64 * j + (i + 1) % 64, 64 * j + 64 + (i + 1) % 64, 64 * j + 64 + i) for j in range(46) for i in range(64)]
    form = BVHTree.FromPolygons(co, quads)

    # Neck: the hole under the chin, one loop, and the trunk's top row, all with
    # the same 16 columns.
    order = [(4, c) for c in (13, 14, 15, 16, 17)] + [(5, 17), (6, 17), (7, 17)] + [(8, c) for c in (17, 16, 15, 14, 13)] + [(7, 13), (6, 13), (5, 13)]
    ids = [head[r][c] for r, c in order]
    cols = [(10 + k) % N for k in range(16)]
    for i, c in zip(ids, cols):
        a = math.tau * c / N
        d = Vector((math.cos(a), math.sin(a), 0))
        hit = form.ray_cast(Vector((0, 0.008, 0)) + d * 0.166, Vector((0, 0, 1)))
        net.at[i] = hit[0]
        net.w[i] = {"Head": 0.85, "Body": 0.15}
        net.stiff.discard(i)
    neck = []
    for c in cols:
        a = math.tau * c / N
        neck.append(net.add((0.137 * math.cos(a), 0.007 + 0.137 * math.sin(a), 0.55), {"Head": 0.5, "Body": 0.5}))
    net.bridge("neck", ids, neck)
    net.bridge("neck", neck, [rows[0][c] for c in cols])

    for s, S in ((1, "L"), (-1, "R")):
        q = [(7, e), (7, e + 1), (7, e + 2), (8, e + 2), (9, e + 2), (9, e + 1), (9, e), (8, e)]
        ears(net, s, [head[r][c if s > 0 else 10 - c] for r, c in q], form)
    net.fit()
    net.ease(pits)
    net.ease(rows[0] + rows[1] + neck, 3)  # no corner where the neck meets the shoulders
    for i, s in inside:  # evening out must not push one leg through the other
        if net.at[i].x * s < 0.003:
            net.at[i].x = s * 0.008
    for i in range(len(net.at)):  # the floor
        net.at[i].z = max(net.at[i].z, 0.0)
    ring = set(pits).union(*(net.near()[i] for i in pits))
    net.soften(4, ring)
    for panel in (("tummy",), ("muzzle",), ("earliningL",), ("earliningR",)):
        net.round_off(*panel)
    return net


def sew(p, net):
    """Make the net's faces in the Prop, one piece per part of the body (the
    trunk first) and skin them. Returns {part: faces}."""
    used = {i for f in net.faces for i in f}
    V = {i: p.bm.verts.new(net.at[i]) for i in sorted(used)}
    out = {}
    order = sorted(set(net.part), key=lambda t: (t not in ("trunk", "tummy"), t))
    group = {"tummy": "trunk", "muzzle": "head", "soleL": "footL", "soleR": "footR", "earliningL": "earL", "earliningR": "earR",
             "tailtip": "tail"}
    idx, numbers = p.palette.idx("cottage_cream"), {}
    for part in order:
        g = group.get(part, part)
        if g not in numbers:
            p.pieces += 1
            numbers[g] = p.pieces
        for ids, t in zip(net.faces, net.part):
            if t != part:
                continue
            f = p.bm.faces.new([V[i] for i in ids])
            f[p.color_layer], f[p.piece_layer], f[p.shade_layer] = idx, numbers[g], 1.0
            out.setdefault(part, []).append(f)
    p.last = [f for fs in out.values() for f in fs]
    import bmesh

    bmesh.ops.recalc_face_normals(p.bm, faces=p.last)
    # It judges inside and outside by the outermost face, which a folded ear can fool.
    size = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in p.last)
    if size < 0:
        bmesh.ops.reverse_faces(p.bm, faces=p.last)
    p.bm.normal_update()
    p.grid = {v: (0, 0, SEAM if i in net.seam else 0, 0) for i, v in V.items()}
    look = {tuple(round(c, 6) for c in v.co): net.w[i] for i, v in V.items()}
    p.bind(lambda co: look[tuple(round(c, 6) for c in co)])
    p.smooth()
    return out
