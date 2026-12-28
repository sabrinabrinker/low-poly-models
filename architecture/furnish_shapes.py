"""Two soft shapes the machines need: a tube of any section along a path, and a tied pile of cloth."""
import math

from mathutils import Vector


def tube(b, points, radius, ch, closed=False, sides=8, up=None, square=2.0, dome=0.0, tone=None):
    """One smooth skin along a path. radius: a number, or (in the path's plane, across it), or a
    list of those per point; up: the direction 'across'; square 2 is round, 4 a rounded square;
    dome: how far the ends bulge. No joints inside, so a bent body stays one form."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    size = radius if isinstance(radius, list) else [radius] * n
    size = [q if isinstance(q, tuple) else (q, q) for q in size]
    across = Vector(up).normalized() if up else None
    rings, last = [], None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i else p
        c = pts[(i + 1) % n] if closed or i < n - 1 else p
        d = (c - a).normalized()
        if across:
            v = across
        else:
            v = last - d * last.dot(d) if last else d.orthogonal()
            v.normalize()
            last = v
        w = d.cross(v).normalized()
        rings.append((p, d, w, v, *size[i]))
    def loop(p, w, v, s, t):
        out = []
        for k in range(sides):
            a = math.tau * (k + 0.5) / sides
            x, y = math.cos(a), math.sin(a)
            q = (abs(x) ** square + abs(y) ** square) ** (-1 / square)
            out.append(tuple(p + w * (x * q * s) + v * (y * q * t)))
        return out
    V, mid = [], []
    if not closed and dome:
        p, d, w, v, s, t = rings[0]
        V += loop(p - d * dome, w, v, s * 0.72, t * 0.72) + loop(p - d * dome * 0.45, w, v, s * 0.93, t * 0.93)
        mid += [p, p]
    for p, d, w, v, s, t in rings:
        V += loop(p, w, v, s, t)
        mid.append(p)
    if not closed and dome:
        p, d, w, v, s, t = rings[-1]
        V += loop(p + d * dome * 0.45, w, v, s * 0.93, t * 0.93) + loop(p + d * dome, w, v, s * 0.72, t * 0.72)
        mid += [p, p]
    m = len(mid)
    F = [(j * sides + k, j * sides + (k + 1) % sides, ((j + 1) % m) * sides + (k + 1) % sides, ((j + 1) % m) * sides + k) for j in range(m if closed else m - 1) for k in range(sides)]
    if not closed:
        F += [tuple(range(sides))[::-1], tuple((m - 1) * sides + k for k in range(sides))]
    line = [(mid[j], mid[(j + 1) % m]) for j in range(m if closed else m - 1)]
    turn = 0.0  # signed volume along the skin says which way round its faces look
    for f, (p, q) in zip(F, [line[j] for j in range(len(line)) for _ in range(sides)]):
        c = sum((Vector(V[i]) for i in f), Vector()) / len(f)
        nrm = (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]]))
        turn += nrm.dot(c - (p + q) / 2)
    b.use(ch).raw(V, F if turn > 0 else [f[::-1] for f in F], [0.8] * len(V), smooth=True)
    b.tone(tone or (lambda co, nn: 0.82 + 0.14 * nn.z))
    return b


def parcel(b, w, d, cloth, ribbon, tag):
    """A soft pile of folded cloth on 0, half sizes w and d, tied both ways with a bow on top. Every
    layer shows its round fold in front; the ribbon draws the pile in. The tag is a bear's head cut
    from paper: this will be a plushie."""
    import market

    h, n = 0.21, 3
    mark = b.mark()
    market.folded(b, (0, 0, 0), 2 * w, 2 * d, n, (cloth,), h=h, closed=True)

    def band(V, F, U, out, smooth=False):
        """Ribbon, seen from both sides: a mesh shows only the front of a face."""
        back = (lambda c: tuple(-q for q in out(c))) if callable(out) else tuple(-q for q in out)
        b.use(ribbon).raw(V, F, U, out=out, smooth=smooth)
        b.raw(V, F, [0.8 * u for u in U], out=back, smooth=smooth)

    top = n * h
    for v in [v for v in b.p.bm.verts if v not in mark]:  # soft corners, drawn in at the ribbon, fuller between
        x, y, z = v.co
        r = 1 - 0.05 * (abs(x / w) * abs(y / d)) ** 2
        q = math.exp(-((x / 0.16) ** 2))
        v.co.x, v.co.y = x * r, y * r * (1 - 0.05 * q)
        v.co.z = z * (1.05 - 0.10 * q - 0.10 * (x / w) ** 2)
    half = 0.08
    for along in (0, 1):
        s = w if along == 0 else d
        z = lambda q: top * (1.05 - 0.10 * math.exp(-((q * w / 0.16) ** 2)) - 0.10 * q * q) if along == 0 else top * 0.955
        side = s * (0.985 if along == 0 else 0.95) + 0.025
        path = [(side, 0.01), (side + 0.012, top * 0.5), (side, z(1) - 0.05), (side - 0.05, z(1) + 0.022)] + [(s * k, z(k) + 0.026) for k in (0.6, 0.25, 0)]
        path = path + [(-a, c) for a, c in path[-2::-1]]
        V = [((a, g * half, c) if along == 0 else (g * half, a, c)) for a, c in path for g in (-1, 1)]
        U = [0.84 + 0.12 * (g > 0) for _ in path for g in (-1, 1)]
        band(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)], U, out=lambda c: (c.x, c.y, 1.4 * (c.z - top * 0.6)), smooth=True)
    z = top * 0.955
    for s in (-1, 1):  # bow: two soft loops, two short ends
        b.use(ribbon).p.sphere(r=0.17, detail=1, at=(s * 0.19, 0, z + 0.10), rot=(0, s * -18, 0), scale=(1.25, 0.72, 0.66), color="").smooth()
        b.tone(lambda co, nn: 0.80 + 0.18 * nn.z)
        e = [(s * 0.05, -0.05, z + 0.07), (s * 0.17, -0.20, z + 0.07), (s * 0.27, -0.34, z + 0.05)]
        V = [(x + q * 0.055, y + q * s * 0.03, c) for x, y, c in e for q in (-1, 1)]
        band(V, [(0, 1, 3, 2), (2, 3, 5, 4)], [0.7, 0.7, 0.92, 0.92, 0.98, 0.98], out=(0, -0.3, 1))
    b.p.sphere(r=0.09, detail=1, at=(0, 0, z + 0.10), scale=(1, 1, 0.85), color="").smooth()
    b.tone(lambda co, nn: 0.84 + 0.14 * nn.z)
    # the bear: head and two ears in one outline, hanging from the front ribbon
    arc = lambda cx, cz, r, a0, a1, k: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / k)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    outline = arc(0.105, 0.125, 0.07, -30, 145, 5) + arc(-0.105, 0.125, 0.07, 35, 210, 5) + arc(0, 0, 0.165, 165, 375, 9)
    at = (0.27, -d - 0.045, top * 0.44)
    b.use(tag).cutout(outline, 0.035, at=at, rot=(-6, 0, 0), bevel=0.01).coat(0.92, 0.99)
    for x, zz, r in ((-0.06, 0.035, 0.018), (0.06, 0.035, 0.018), (0, -0.03, 0.026)):
        b.use("Timber").raw([(at[0] + x + r * math.cos(t), at[1] - 0.026 - 0.10 * (zz - 0.02), at[2] + zz + r * math.sin(t)) for t in [math.tau * k / 6 for k in range(6)]], [tuple(range(6))], [0.12] * 6, out=(0, -1, 0))
    tube(b, [(at[0] - 0.02, at[1] + 0.0, at[2] + 0.17), (0.16, -d - 0.05, top * 0.80), (0.05, -d - 0.045, top * 0.84)], 0.012, ribbon, sides=4)
    return b
