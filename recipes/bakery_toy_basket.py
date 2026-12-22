"""Toy basket: a wide thick-walled basket in broad honey weave on ivory bun
feet, with a sage gingham liner folded over the rim in a scalloped hem, two
stout loop handles, a soft gingham pad inside and a rose bow on the front.

Really open: the pad lies 0.65 studs below the rim, so toys sit in it and look
over the edge. Slot1 and Slot2 hold a pair side by
side; SlotCenter one big toy (use it instead of the pair).
"""
import math

SHEET = "plush"
N = 24  # points round the basket


def oval(a, b, z, e=2.7):
    """N points evenly spaced round a rounded oblong of half-axes a, b."""
    fine = []
    for i in range(721):
        t = math.tau * i / 720
        c, s = math.cos(t), math.sin(t)
        fine.append((a * math.copysign(abs(c) ** (2 / e), c), b * math.copysign(abs(s) ** (2 / e), s)))
    d = [0.0]
    for q0, q1 in zip(fine, fine[1:]):
        d.append(d[-1] + math.dist(q0, q1))
    out, k = [], 0
    for i in range(N):
        want = d[-1] * i / N
        while d[k + 1] < want:
            k += 1
        f = (want - d[k]) / ((d[k + 1] - d[k]) or 1)
        out.append((fine[k][0] + (fine[k + 1][0] - fine[k][0]) * f, fine[k][1] + (fine[k + 1][1] - fine[k][1]) * f, z))
    return out


def fold(s, turns, cells, span):
    """Tile coordinate that runs out and back `turns` times round the basket,
    turning in the middle of a cell so checks and strands join up."""
    w = abs(((s * turns + 1) % 2) - 1)
    return (0.5 + span * w) / cells


def collar(p, rings, color):
    """A closed ring of cloth: rings joined first to last as well."""
    V = [[p.bm.verts.new(c) for c in ring] for ring in rings]
    for lo, hi in zip(V, V[1:] + V[:1]):
        for i in range(N):
            j = (i + 1) % N
            p.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    p.bm.normal_update()
    p._grid(V, N)
    return p._piece([v for ring in V for v in ring], color)


def tube(p, path, r, color, sides=6):
    """Round rod along a path in the YZ plane at one x."""
    rings = []
    for i, (x, y, z) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        ty, tz = b[1] - a[1], b[2] - a[2]
        k = math.hypot(ty, tz)
        ny, nz = -tz / k, ty / k
        rings.append([(x + r * math.cos(math.tau * q / sides), y + ny * r * math.sin(math.tau * q / sides),
                       z + nz * r * math.sin(math.tau * q / sides)) for q in range(sides)])
    return p.loft(rings, color=color).smooth()


def build(lp, p, seed, weave="weave_honey", liner="gingham_sage", pad="gingham_rose", handle="honey_dark", feet="ivory", bow="rose_textile"):
    p.category = "basket"
    foot, h, wall = 0.2, 1.5, 0.17
    a0, b0, a1, b1 = 1.56, 1.08, 1.88, 1.34  # half-axes at the bottom and the rim
    pad_z = foot + 0.85  # high enough for a toy's face to show over the rim

    def outer(t, grow=0.0):  # t 0 bottom, 1 rim: a slightly bellied taper
        k = t + 0.12 * math.sin(math.pi * t)
        return a0 + (a1 - a0) * k + grow, b0 + (b1 - b0) * k + grow

    rings = [oval(*outer(t), foot + h * t) for t in (0.0, 0.1, 0.5, 1.0)]
    rings[0] = oval(*outer(0, -0.07), foot)
    rings += [oval(*outer(1, -wall), foot + h), oval(*outer((pad_z - 0.1 - foot) / h, -wall), pad_z - 0.1)]
    p.loft(rings, color="honey")
    p.smooth()
    # One strand to a segment, alternate ones half a strand up: over and under.
    tile = p.palette.tile(weave) + 1
    for f in p.band(0, 3):
        ids = [p.grid[v][3] for v in f.verts]
        j = N - 1 if max(ids) - min(ids) > 1 else min(ids)
        f[p.tile_layer] = tile
        for loop in f.loops:
            loop[p.tu] = (1 + (p.grid[loop.vert][3] - j) % N) / 6
            loop[p.tv] = (0.1 + 5.2 * (loop.vert.co.z - foot) / h + 0.5 * (j % 2)) / 6
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.lathe([(0.13, 0.0), (0.21, 0.07), (0.15, 0.24)], sides=8, at=(sx * 1.02, sy * 0.68, 0), color=feet)
            p.smooth().shade(0.4)
    # Pad: a plump gingham cushion that fills the floor.
    ia, ib = outer((pad_z - 0.06 - foot) / h, -wall + 0.02)
    p.loft([oval(ia, ib, pad_z - 0.14), oval(ia - 0.1, ib - 0.1, pad_z - 0.02), oval(ia - 0.35, ib - 0.35, pad_z)], color="rose_textile")
    p.smooth()
    p.pattern(pad, axis="z", cell=0.2)
    # Liner folded over the rim: scalloped hem outside, down to the pad inside.
    zt = foot + h
    hem = [0.36 + 0.15 * math.sin(math.pi * (i % 3) / 3) for i in range(N)]
    drape = [oval(*outer(1 - d / h, 0.05), zt - d)[i] for i, d in enumerate(hem)]
    a_in, b_in = outer(1, -wall)
    low = outer((pad_z - 0.03 - foot) / h, -wall - 0.03)
    collar(p, [drape, oval(*outer(0.95, 0.09), zt - 0.02), oval(*outer(1, 0.0), zt + 0.08), oval(a_in - 0.01, b_in - 0.01, zt + 0.05),
               oval(a_in - 0.05, b_in - 0.05, zt - 0.06), oval(*low, pad_z - 0.05)], "sage")
    p.smooth()
    over = {0: None, 1: 0.13, 2: 0.0, 3: -0.17, 4: -0.29, 5: pad_z - zt - 0.3}  # studs of cloth from the top of the fold

    def cloth(s, t, co, n):
        k = round(t * 5)
        d = over[k] if over[k] is not None else zt - co.z + 0.11
        return (fold(s, 6, 12, 8), min(1.0, max(0.0, (0.4 + (0.62 - d) / 0.215) / 12)))

    p.ramp_grid(liner, cloth)
    # Stout loop handles at the ends, let into the wall.
    for sx in (-1, 1):
        x = sx * (a1 - wall / 2 - 0.03)
        path = [(x - sx * 0.06, -0.46, zt - 0.3)]
        path += [(x, -0.46 * math.cos(math.pi * k / 6), zt + 0.06 + 0.44 * math.sin(math.pi * k / 6)) for k in range(1, 6)]
        path += [(x - sx * 0.06, 0.46, zt - 0.3)]
        tube(p, path, 0.1, handle).shade(0.5)
    # Bow on the front, on the hem.
    y = -(outer(0.8, 0.07)[1])
    for s in (-1, 1):
        p.lathe([(0.0, -0.02), (0.1, 0.05), (0.19, 0.2), (0.17, 0.33), (0.0, 0.41)], sides=6, at=(0, y - 0.07, zt - 0.24), rot=(0, s * 82, 0), scale=(1, 0.5, 1), color=bow)
        p.smooth().shade(0.6)
        p.prism([(0.0, 0.02), (s * 0.09, 0.02), (s * 0.26, -0.36), (s * 0.15, -0.33), (s * 0.06, -0.4)], depth=0.05, at=(0, y - 0.035, zt - 0.25), color=bow).shade(0.5)
    p.lathe([(0.0, -0.09), (0.085, -0.05), (0.085, 0.05), (0.0, 0.09)], sides=6, at=(0, y - 0.1, zt - 0.24), scale=(1, 0.9, 1), color="rose")
    p.smooth().shade(0.4)
    p.pivot((0, 0, 0))  # the bow must not pull the pivot off centre
    p.attach("Slot1", (-0.7, 0, pad_z))
    p.attach("Slot2", (0.7, 0, pad_z))
    p.attach("SlotCenter", (0, 0, pad_z))
