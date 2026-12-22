"""Woven basket: fat coils of wicker that swell and taper, a plaited foot ring,
two rope handles, and a gingham lining folded over the rim with a bow.

PrimaryColor: wicker and handles. AccentColor: lining, inside pad and bow; the
cream checks are fixed. Really open: the pad lies 0.75 studs below the rim, so
bread, blankets or a shelf plush sit in it. Footprint 3 x 3 studs.
"""
import math

from lowpoly import furnish

N = 20


def build(lp, p, seed, primary="honey", accent="sage"):
    k = furnish.Kit(p, "furn_basket", primary, accent)
    base, coils, ch = 0.16, 4, 0.38
    rim = base + coils * ch
    pad_z = rim - 0.75

    def R(z):  # body radius without the coils' bumps
        t = (z - base) / (rim - base)
        return 0.95 + 0.27 * t ** 0.8 + 0.07 * math.sin(math.pi * t)

    def ring(r, z, squash=1.0):
        return [(r * math.cos(math.tau * i / N), r * squash * math.sin(math.tau * i / N), z) for i in range(N)]

    # Body: each coil is a bump of its own, so the outline is woven too.
    rings = []
    for c in range(coils):
        z = base + c * ch
        rings += [ring(R(z) - 0.035, z + 0.015), ring(R(z + ch * 0.3) + 0.05, z + ch * 0.28), ring(R(z + ch * 0.7) + 0.05, z + ch * 0.72)]
    rings += [ring(R(rim) - 0.03, rim), ring(R(pad_z) - 0.19, pad_z - 0.12)]
    p.loft(rings, color="primary").smooth()
    g = p.grid
    last = len(rings) - 2

    def weave(f, v):
        ids = [g[w][3] for w in f.verts]
        js = [g[w][2] for w in f.verts]
        i = N - 1 if max(ids) - min(ids) > 1 else min(ids)
        c = min(js) // 3
        s = 0.0 if g[v][3] == i else 1.0
        t = {0: 0.02, 1: 0.28, 2: 0.72}[g[v][2] % 3] if g[v][2] // 3 == c else 0.98
        return (i % 4 + s) / 4, (c % 4 + t) / 4

    side = [f for f in p.last if len(f.verts) == 4 and max(g[v][2] for v in f.verts) <= last]
    k._uv(side, "wicker", weave)
    k.shade([f for f in p.last if f not in side], "wood", lambda co, n: 0.25)

    def plait(path, r, sides, tile_len=0.62, closed=False, squash=1.0):
        """A twisted rope along a path of points."""
        m = len(path)
        P = [furnish.Vector(q) for q in path]
        secs = []
        for i, q in enumerate(P):
            a, b = P[(i - 1) % m if closed else max(i - 1, 0)], P[(i + 1) % m if closed else min(i + 1, m - 1)]
            t = (b - a).normalized()
            ref = furnish.Vector((0, 0, 1) if closed else (1, 0, 0))  # one fixed direction, or the rope twists where it bends
            u = t.cross(ref).normalized()
            w = u.cross(t).normalized()
            secs.append([tuple(q + u * r * math.cos(math.tau * j / sides) + w * r * squash * math.sin(math.tau * j / sides)) for j in range(sides)])
        if closed:
            V = [[p.bm.verts.new(c) for c in s] for s in secs]
            for lo, hi in zip(V, V[1:] + V[:1]):
                for j in range(sides):
                    p.bm.faces.new((lo[j], lo[(j + 1) % sides], hi[(j + 1) % sides], hi[j]))
            p.bm.normal_update()
            p._grid(V, sides)
            p._piece([v for s in V for v in s], "primary")
        else:
            p.loft(secs, color="primary")
        p.smooth()
        gr = p.grid

        def twist(f, v):
            js, is_ = [gr[w][2] for w in f.verts], [gr[w][3] for w in f.verts]
            j = m - 1 if closed and max(js) - min(js) > 1 else min(js)
            i = sides - 1 if max(is_) - min(is_) > 1 else min(is_)
            if len(set(js)) == 1:
                return 0.1, 0.1
            return ((j % 4) + (0 if gr[v][2] == j else 1)) / 4, (i + (0 if gr[v][3] == i else 1)) / sides

        k._uv(p.last, "rope", twist)

    plait([(1.02 * math.cos(math.tau * i / N), 1.02 * math.sin(math.tau * i / N), 0.115) for i in range(N)], 0.115, 5, closed=True)
    # Handles: rope loops standing at the sides, let into the wall below the hem.
    for sx in (-1, 1):
        x = sx * (R(rim) + 0.07)
        path = [(x - sx * 0.05, -0.43, rim - 0.50), (x + sx * 0.03, -0.45, rim)]
        path += [(x + sx * (0.03 + 0.02 * math.sin(math.pi * i / 8)), -0.45 * math.cos(math.pi * i / 8), rim + 0.10 + 0.42 * math.sin(math.pi * i / 8)) for i in range(1, 8)]
        path += [(x + sx * 0.03, 0.45, rim), (x - sx * 0.05, 0.43, rim - 0.50)]
        plait(path, 0.095, 5)

    # Inside pad.
    a = R(pad_z) - 0.17
    k.stuffed([ring(a, pad_z - 0.16), ring(a * 0.93, pad_z - 0.03), ring(a * 0.6, pad_z + 0.02), [(0, 0, pad_z + 0.03)]], tile="gingham")

    # Lining: folded over the rim, a soft wavy hem outside.
    hem = [rim - 0.40 - 0.055 * math.cos(math.tau * i / 4) for i in range(N)]
    outer = [(x, y, z) for (x, y, _), z in zip(ring(R(rim - 0.4) + 0.105, 0), hem)]
    loops = [outer, ring(R(rim) + 0.10, rim - 0.10), ring(R(rim) + 0.04, rim + 0.075), ring(R(rim) - 0.15, rim + 0.07), ring(R(rim) - 0.22, rim - 0.08), ring(a - 0.01, pad_z - 0.10)]
    V = [[p.bm.verts.new(c) for c in r] for r in loops]
    for lo, hi in zip(V, V[1:] + V[:1]):
        for i in range(N):
            j = (i + 1) % N
            p.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    p.bm.normal_update()
    p._grid(V, N)
    p._piece([v for r in V for v in r], "accent")
    p.smooth()
    gr = p.grid
    depth = {0: 0.0, 1: 0.20, 2: 0.32, 3: 0.44, 4: 0.56, 5: 0.94}

    def cloth(f, v):
        ids = [gr[w][3] for w in f.verts]
        i = N - 1 if max(ids) - min(ids) > 1 else min(ids)
        s = 0 if gr[v][3] == i else 1
        per = 2  # checks per segment
        return ((i * per) % 32 + s * per) / 32, depth[gr[v][2]]

    k._uv(p.last, "gingham_band", cloth)

    # Bow on the front.
    y, z = -(R(rim - 0.2) + 0.125), rim - 0.20
    knot = lambda co, n: 0.62 + 0.2 * n.z
    for s in (-1, 1):
        p.lathe([(0.06, 0.0), (0.15, 0.12), (0.24, 0.32), (0.20, 0.46), (0.0, 0.52)], sides=6, at=(0, y - 0.03, z), rot=(0, s * 78, 0), scale=(1, 0.5, 1), color="accent").smooth()
        k.shade(p.last, "cloth", lambda co, n: 0.35 + 0.55 * min(1.0, abs(co.x) / 0.36) + 0.1 * n.z)
        p.prism([(0.0, 0.03), (s * 0.12, 0.02), (s * 0.38, -0.46), (s * 0.25, -0.42), (s * 0.11, -0.54)], depth=0.07, at=(0, y - 0.01, z), color="accent").smooth()
        k.shade(p.last, "cloth", lambda co, n: 0.35 + 0.45 * min(1.0, (z - co.z + 0.05) / 0.35))
    p.lathe([(0.0, -0.11), (0.095, -0.06), (0.095, 0.06), (0.0, 0.11)], sides=6, at=(0, y - 0.06, z), color="accent").smooth()
    k.shade(p.last, "cloth", lambda co, n: 0.72 + 0.2 * n.z)

    k.attach("SlotCenter", (0, 0, pad_z + 0.03))
    # Floor plus four walls, so that the opening stays open; the handles don't block anyone.
    wall, half = 0.24, 1.2
    k.done((3, 3), [((0, 0, pad_z / 2), (2 * half, 2 * half, pad_z))]
           + [((sx * (half - wall / 2), 0, (pad_z + rim) / 2), (wall, 2 * half, rim - pad_z)) for sx in (-1, 1)]
           + [((0, sy * (half - wall / 2), (pad_z + rim) / 2), (2 * (half - wall), wall, rim - pad_z)) for sy in (-1, 1)],
           surfaces=[("Inside", (0, 0, pad_z + 0.03), (1.75, 1.75), None)])
