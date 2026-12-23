"""The toy shop: a prebuilt player shell for one 36 x 30 plot, its patio and its strip of street.

Landmarks: a deep shingled roof, a wide open doorway under its own gable, one deep
display window, a button-shaped attic window and a cotton-reel chimney. Original
design: no building of another game is copied.

Fits the game's plot (src/shared/Config/Shop.luau there): floor 36 x 30 with its top at
0, walls 0.8 thick and 11 high, doorway 11 wide, front to -Y (Roblox -Z).

Groups, each one mesh per colour channel:
  WallFront, WallBack, WallPlusX, WallMinusX   named after Roblox's axes; the game hides
        the ones between a player inside and their camera
  Roof, Sign    everything above the walls; hidden for a player who is inside
  OpenSign      plaque over the door; the game writes Open or Closed on it
  DoorLeaf      one panel of the folding doors, three a side; DoorPull: its handle
  Inside*       one floor for the room per pattern
  Patio*, Lawn  one 6 x 12 column in front of the shop: bought, or not yet
  PatioSide     the edging that moves outwards when the patio grows
  Garden        planting beside the shop and the public sidewalk, never on the patio's ground
  PavementSign  a piece of furniture the owner may move
"""
import math
import random

import bmesh
from mathutils import Matrix, Vector

from lowpoly import architecture as arch

W, D, H, T, DOOR = 36.0, 30.0, 11.0, 0.8, 11.0
FRONT = -D / 2
PITCH = 0.72  # rise per stud of the main roof
OVER, SIDE = 1.7, 1.5  # eaves in front and behind, at the gable ends
GP, GH, GY = 0.92, 8.3, -18.3  # entrance gable: pitch, half width at the eaves, front edge
GZ = 11.3  # height of its eaves
BAY = (-15.4, -7.9, 2.7, 7.9)  # display window x0 x1 z0 z1
FLAT = (8.4, 15.0, 3.5, 8.5)
SIDEWIN = (-6.0, 0.5, 3.9, 8.5)
ATTIC = (-1.5, 1.5, 14.2, 17.2)  # high in both gable ends
COLUMN, DEEP = 6.0, 12.0  # one patio column
RAIL = (6.1, -15.6)  # folding doors: x of the outer hinge, y of their street face
LEAF = (6.1 / 3, 0.2, 9.15, 3)  # width, thickness, height, panels a side
PITCH_X = 48.0  # shop to shop along the street

# What a player may colour. Everything in FIXED stays as painted.
LOOKS = {
    "coral": {"Wall": "#F4E3C1", "Inner": "#F7EBD3", "Ceiling": "#E3BB88", "Panel": "#8DB79F", "Accent": "#7FAE95", "Timber": "#D9A76C", "Roof": "#C96F5F", "Awning": "#8DBB9E", "Curtain": "#F0B9B4", "Floor": "#D8AC7A", "Patio": "#D9CBB4"},
    "slate": {"Wall": "#F0D9D0", "Inner": "#E9E3F0", "Ceiling": "#A9744F", "Panel": "#B9A3D8", "Accent": "#B9656F", "Timber": "#8A5A3C", "Roof": "#6F8296", "Awning": "#D98C92", "Curtain": "#8E9FD6", "Floor": "#B98A66", "Patio": "#B9BCC4"},
    "moss": {"Wall": "#F6EBD3", "Inner": "#F3E2B8", "Ceiling": "#C98F5C", "Panel": "#D9A76C", "Accent": "#D79A4A", "Timber": "#A9623F", "Roof": "#6F9377", "Awning": "#EBC46C", "Curtain": "#93BC97", "Floor": "#E3C08D", "Patio": "#CFA58A"},
}
FIXED = {"Trim": "#FCF5E6", "Thread": "#E7A0A5", "Stone": "#CFC2AE", "Metal": "#5C5550", "Lamp": "#FFE9AE", "Leaf": "#86B45F", "LeafDark": "#55813F", "Tile": "#FBF1DF", "Joint": "#A08A72",
         "Rose": "#EE9FA6", "Butter": "#F2CF73", "White": "#FFF8EA", "Lilac": "#B9A3D8", "Soil": "#7D5A43", "Path": "#D9CBB4", "Grout": "#B9A88F", "Grass": "#9CC070", "Bark": "#A67B55",
         "Primary": "#D9A76C", "Bear": "#C98F5C", "Snout": "#F3DDB4", "Ink": "#4A3B36"}


def tints(look):
    return {**LOOKS[look], **FIXED}


def pick(look, names):
    t = tints(look)
    return {n: t[n] for n in names.split()}


def main_z(y):
    return H + 0.45 + PITCH * (D / 2 - abs(y))


def gable_z(x):
    return GZ + GP * (GH - abs(x))


# ---- walls ------------------------------------------------------------------

DOORWAY = (-DOOR / 2, DOOR / 2, -1, 9.7)


def wall(b, wide, deep, holes, door=None, yaw=0):
    """One wall with both faces, built looking to -Y at depth -deep."""
    p = b.p
    x = wide / 2
    b.use("Wall").siding(-x, x, 1.3, H, -deep, holes)
    hall = x - T
    b.use("Panel").sheet_wall(-hall, hall, 0.35, 3.1, -deep + T - 0.06, [h for h in holes if h[2] < 2.5], tile="beadboard")  # runs on below every window
    b.use("Inner").sheet_wall(-hall, hall, 3.1, H, -deep + T, holes)
    # Rail and skirting break only at the door.
    for (d, t, z), look in (((0.24, 0.3, 3.0), {}), ((0.2, 0.5, 0), {"low": 0.76})):
        gaps = [(-hall, hall)]
        for h in holes:
            if h is door:
                gaps = [g for a, c in gaps for g in (((a, h[0] - 0.7), (h[1] + 0.7, c)) if a < h[0] and h[1] < c else ((a, c),))]
        for a, c in gaps:
            if c - a > 0.1:
                b.use("Trim").board((c - a, d, t), ((a + c) / 2, -deep + T - 0.02, z), bevel=0.06 if z else 0.05)
                b.coat(*look.values())
    b.use("Timber").board((wide - 0.1, T + 0.38, 0.55), (0, -deep + T / 2 + 0.07, H - 0.45), bevel=0.08, row=2)
    # Stone foot: big cushioned blocks, broken by the doorway.
    b.use("Stone")
    runs = [(-x - 0.2, -DOOR / 2 - 1.0), (DOOR / 2 + 1.0, x + 0.2)] if not yaw else [(-x - 0.2, x + 0.2)]
    for a, c in runs:
        k = max(1, round((c - a) / 2.9))
        for i in range(k):
            u0, u1 = a + (c - a) * i / k, a + (c - a) * (i + 1) / k
            g = b.rng.uniform(0, 0.10)
            p.box((u1 - u0 - 0.06, 0.62, 1.42 - g * 0.5), ((u0 + u1) / 2, -deep - 0.05 - g, 0), color="").bevel(0.13)
            t = b.rng.uniform(0.60, 0.72)
            b.tone(lambda co, q, t=t: t + 0.24 * max(0, q.z) + 0.05 * co.z - 0.05)


def posts(b, sy):
    b.use("Timber")
    for sx in (-1, 1):
        b.board((1.05, 1.05, H - 0.1), (sx * (W / 2 - 0.18), sy * (D / 2 - 0.18), 0), bevel=0.13, row=sx + sy)
        b.board((0.5, 0.5, H - 0.4), (sx * (W / 2 - T - 0.15), sy * (D / 2 - T - 0.15), 0), bevel=0.08, row=sx)


def turn(b, m, yaw, glass, panes):
    R = Matrix.Rotation(math.radians(yaw), 4, "Z")
    b.place(m, R)
    for x, y, z, sx, sy, sz, _ in panes:
        v = R @ Vector((x, y, z))
        glass.append((v.x, v.y, z, sx, sy, sz, yaw))


def wall_back(look, glass):
    b = arch.Build("WallBack", pick(look, "Wall Inner Panel Trim Timber Stone"), seed=4)
    m = b.mark()
    wall(b, W, D / 2, [], yaw=180)
    turn(b, m, 180, glass, [])
    posts(b, 1)
    return b.finish()


def wall_side(name, yaw, look, glass):
    b = arch.Build(name, pick(look, "Wall Inner Panel Trim Timber Stone Curtain"), seed=5)
    q = SIDEWIN if yaw > 0 else (-SIDEWIN[1], -SIDEWIN[0], *SIDEWIN[2:])
    m, panes = b.mark(), []
    wall(b, D, W / 2, [q], yaw=yaw)
    b.window(*q, -W / 2, 3, 1, glass=panes, transom=7.0)
    b.curtain(*q, -W / 2 + T, look=1)
    turn(b, m, yaw, glass, panes)
    return b.finish()


def wall_front(look, glass):
    b = arch.Build("WallFront", pick(look, "Wall Inner Panel Trim Accent Timber Stone Awning Curtain White Metal Leaf Rose Butter Lilac Soil"), seed=4)
    p = b.p
    wall(b, W, D / 2, [DOORWAY, BAY, FLAT], DOORWAY)
    posts(b, -1)
    b.use("Stone").ground(-DOOR / 2, DOOR / 2, FRONT - 0.02, FRONT + T + 0.05, 0.004, tone=0.8)  # threshold, flush
    # Doorway: heavy posts and head, open all day.
    b.use("Timber")
    for s in (-1, 1):
        b.board((1.0, 1.3, 10.0), (s * (DOOR / 2 + 0.5), FRONT + 0.3, 0), bevel=0.12, row=1 + s)
    b.board((DOOR + 2.6, 1.4, 1.15), (0, FRONT + 0.3, 9.55), bevel=0.13, row=2)  # its top edge ends inside the wall plate: an edge that looks up catches the sun as a white line
    # The rail the folding doors hang from; the doors are groups of their own.
    b.board((2 * RAIL[0] + 0.5, 0.42, 0.24), (0, RAIL[1] + 0.12, 9.33), bevel=0.06, row=1)

    # Display bay: panelled counter, corner posts, shallow deck for plushies.
    x0, x1, z0, z1 = BAY
    out = 1.75
    yf = FRONT - out
    mid, wide = (x0 + x1) / 2, x1 - x0
    b.use("Accent")
    p.box((wide + 0.5, out + 0.3, z0 - 0.45), (mid, FRONT - out / 2 + 0.1, 0.4), color="")
    b.tone(lambda co, n: 0.70 + 0.03 * co.z)
    k = 4
    for i in range(k):
        cx = x0 - 0.1 + (wide + 0.2) * (i + 0.5) / k
        b.board((wide / k - 0.42, 0.16, z0 - 1.15), (cx, yf - 0.06, 0.78), bevel=0.07).coat(0.82, thin=0.12)
    b.use("Stone")
    for i in range(3):
        a = x0 - 0.4 + (wide + 0.8) * (i + 0.5) / 3
        p.box(((wide + 0.8) / 3 - 0.06, out + 0.62, 0.62), (a, FRONT - out / 2 + 0.02, 0), color="").bevel(0.12)
        b.tone(lambda co, q: 0.66 + 0.22 * max(0, q.z))
    b.use("Timber").board((wide + 1.0, out + 0.95, 0.34), (mid, FRONT - out / 2 + 0.22, z0 - 0.32), bevel=0.09, row=1)
    b.use("Trim")
    for xx in (x0 + 0.02, x1 - 0.02):
        b.board((0.42, 0.42, z1 - z0 + 0.1), (xx, yf + 0.12, z0), bevel=0.08).coat()
        b.board((0.42, 0.88, z1 - z0 + 0.1), (xx, FRONT + 0.26, z0), bevel=0.07).coat()
        b.board((0.16, out, 0.2), (xx, FRONT - out / 2, 6.45), bevel=0).coat(0.86)
        glass.append((xx, FRONT - out / 2, (z0 + z1) / 2, out, 0.05, z1 - z0, 90))
    for i in (1, 2):
        b.board((0.17, 0.2, z1 - z0), (x0 + wide * i / 3, yf + 0.12, z0), bevel=0).coat(0.86)
    for i in range(6):
        if i % 2:
            b.board((0.13, 0.16, z1 - 6.45), (x0 + wide * i / 6, yf + 0.12, 6.45), bevel=0).coat(0.86)
    b.board((wide, 0.28, 0.26), (mid, yf + 0.12, 6.35), bevel=0.05).coat(0.88)
    b.board((wide + 0.6, out + 0.5, 0.5), (mid, FRONT - out / 2 + 0.06, z1), bevel=0.09).coat()
    glass.append((mid, yf + 0.12, (z0 + z1) / 2, wide, 0.05, z1 - z0, 0))

    # The other window, with its flower box.
    b.window(*FLAT, FRONT, 3, 1, glass=glass, transom=7.0)
    fx, fw = (FLAT[0] + FLAT[1]) / 2, FLAT[1] - FLAT[0]
    b.use("Timber").board((fw + 0.3, 0.2, 0.95), (fx, FRONT - 1.35, 2.15), bevel=0.07, row=0)
    b.board((fw + 0.1, 1.2, 0.2), (fx, FRONT - 0.75, 2.15), bevel=0, row=1)
    for s in (-1, 1):
        b.board((0.2, 1.25, 0.95), (fx + s * (fw / 2 + 0.05), FRONT - 0.75, 2.15), bevel=0.06, row=2)
        b.cutout([(0, 0), (0.95, 0), (0.95, 0.22), (0.5, 0.35), (0.22, 0.8), (0, 0.8)], 0.26, rot=(0, 0, -90), at=(fx + s * 2.3, FRONT - 0.1, 1.4), bevel=0.04)
    b.use("Soil").p.box((fw, 1.1, 0.1), (fx, FRONT - 0.72, 2.85), color="")
    b.tone(0.6)
    rng = random.Random(8)
    for i in range(9):
        b.tuft((fx - fw / 2 + 0.4 + (fw - 0.8) * i / 8, FRONT - 0.78 + rng.uniform(-0.2, 0.2), 2.9), h=0.62, blades=6)
    for i in range(12):
        c = ("Rose", "White", "Butter", "Rose", "Lilac")[i % 5]
        b.flower((fx - fw / 2 + 0.35 + (fw - 0.7) * i / 11, FRONT - 0.95 + 0.42 * (i % 2), 2.9), 0.33, c, "Butter" if c != "Butter" else "Timber", lean=(rng.uniform(-0.3, 0.3), -0.25), stem=0.55 + 0.25 * (i % 2))

    # Curtains behind both windows; the display deck stays free in front of them.
    # Indoors the bay lines up with the other windows: same rail, same rod, same hems. The
    # deck lies lower than the rail, so the rail runs on in front of it.
    b.use("Panel").board((BAY[1] - BAY[0], 0.08, 0.5), ((BAY[0] + BAY[1]) / 2, FRONT + T - 0.13, BAY[2] - 0.05), bevel=0).coat(0.8)  # its back, seen from the street
    b.curtain(BAY[0], BAY[1], FLAT[2], FLAT[3], FRONT + T, look=1, part=0.29, drop=1.5)
    b.curtain(*FLAT, FRONT + T, look=1)

    # Awnings: the same cloth, deeper over the bay.
    b.awning(BAY[0] - 0.75, BAY[1] + 0.75, FRONT - 0.1, 9.75, 3.7, 1.55, 9, ("Awning", "White"))
    b.awning(FLAT[0] - 0.7, FLAT[1] + 0.7, FRONT - 0.1, 9.75, 2.5, 1.2, 9, ("Awning", "White"))

    return b.finish()


def lantern(b, at, s=1.0):
    x, y, z = at
    b.use("Metal")
    b.p.lathe([(0.24 * s, 0), (0.36 * s, 0.05 * s), (0.36 * s, 0.14 * s), (0.28 * s, 0.18 * s)], sides=6, at=at, color="")
    b.tone(lambda co, n: 0.55 + 0.25 * max(0, n.z))
    b.p.lathe([(0.46 * s, 1.0 * s), (0.42 * s, 1.1 * s), (0.18 * s, 1.36 * s), (0.10 * s, 1.52 * s), (0, 1.56 * s)], sides=6, at=at, color="")
    b.tone(lambda co, n: 0.55 + 0.35 * max(0, n.z))
    b.use("Lamp").p.lathe([(0.26 * s, 0.17 * s), (0.33 * s, 1.02 * s)], sides=6, at=at, color="")
    b.tone(lambda co, n: 0.92)
    b.use("Metal")
    for i in range(6):
        a = math.tau * i / 6
        b.beam([((x + 0.29 * s * math.cos(a), y + 0.29 * s * math.sin(a), z + 0.15 * s), 0.035 * s, 0.035 * s), ((x + 0.37 * s * math.cos(a), y + 0.37 * s * math.sin(a), z + 1.03 * s), 0.035 * s, 0.035 * s)], (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0), bevel=0)
        b.coat(0.62, 0.62)


# ---- roof -------------------------------------------------------------------


def rake(b, channel, at, end, thick, top, low, bevel, line=None):
    """One board that climbs a gable and comes down again, mitred at the peak and cut
    upright at both ends. at(along, z) -> point; top, low: its edges above the roof's own
    line (the main roof's unless line is given)."""
    line = line or main_z
    mid, half = (top + low) / 2, (top - low) / 2
    a, c = Vector(at(0, 0)), Vector(at(1, 0))
    side = (c - a).cross(Vector((0, 0, 1)))
    b.use(channel).beam([(at(x, line(x) + mid), thick, half) for x in (-end, 0, end)], side, (0, 0, 1), bevel=bevel).coat()


def soffit(b, z, x0, x1, y0, y1, along, parts):
    """Boards under a roof's overhang, so its underside is not one flat tone. z(x, y): height."""
    b.use("Timber")
    p0, p1 = (x0, x1) if along == "x" else (y0, y1)
    for i in range(parts):
        a, c = p0 + (p1 - p0) * i / parts + 0.02, p0 + (p1 - p0) * (i + 1) / parts - 0.02
        V = [(a, y0), (c, y0), (c, y1), (a, y1)] if along == "x" else [(x0, a), (x0, c), (x1, c), (x1, a)]
        u = b.rng.random() * 0.2
        b.raw([(x, y, z(x, y)) for x, y in V], [(0, 1, 2, 3)], [u, u + abs(c - a) / 14, u + abs(c - a) / 14, u], [0.12, 0.12, 0.88, 0.88], out=(0, 0, -1), tile=f"board{i % 2}")


def ceiling(b, zr, wide=1.56, groove=0.05, low=0.61):
    """Broad boards under the main roof, laid along the ridge over the rafters: quiet
    grain, staggered joints and a soft V between two boards. A channel of its own."""
    x1, y1 = W / 2 - 0.3, D / 2 - T - 0.1
    n = round(y1 / wide)
    b.use("Ceiling")
    for s in (-1, 1):
        for i in range(n):
            a, c = y1 * i / n, y1 * (i + 1) / n
            x, k = -x1, i + (2 if s > 0 else 0)
            while x < x1 - 0.05:
                L = (9.0, 12.0, 7.0)[k % 3] * (0.55 if x == -x1 and i % 2 else 1)
                d = x1 if x + L > x1 - 2.5 else x + L
                q = lambda u, v, deep: (u, s * v, main_z(v) - low + deep)
                g = groove
                V = [q(x, a, g), q(d, a, g), q(d, c, g), q(x, c, g), q(x + g, a + g, 0), q(d - g, a + g, 0), q(d - g, c - g, 0), q(x + g, c - g, 0)]
                u0 = b.rng.uniform(0.62, 0.78)  # each board a little lighter or darker, one or two soft grain lines
                v0 = b.rng.choice((0.03, 0.20, 0.27, 0.50, 0.66))
                b.raw(V[4:], [(0, 1, 2, 3)], [u0, u0 + 0.10, u0 + 0.10, u0], [v0, v0 + 0.02, v0 + 0.28, v0 + 0.26], out=(0, 0, -1), tile="wood")
                t = b.rng.uniform(0.40, 0.48)
                b.raw(V, [(e, (e + 1) % 4, 4 + (e + 1) % 4, 4 + e) for e in range(4)], [t - 0.08] * 4 + [t + 0.14] * 4, out=(0, 0, -1))
                x, k = d, k + 1
    b.use("Timber").board((2 * x1 - 0.2, 0.56, 0.36), (0, 0, zr - 0.78), bevel=0.07, row=0)  # ridge board, where both sides meet


def roof(look, glass):
    b = arch.Build("Roof", pick(look, "Roof Timber Ceiling Wall Inner Trim Accent Stone Thread Metal Lamp"), seed=6)
    p = b.p
    half = W / 2 + SIDE
    ye, zr = D / 2 + OVER, main_z(0)
    up = Vector((0, 1, PITCH)).normalized()
    slope = (Vector((0, 0, zr)) - Vector((0, -ye, main_z(-ye)))).length

    def chevron(th, z, ends, y):
        c = [(-y, main_z(y) + z), (0, zr + z), (y, main_z(y) + z)]
        ring = lambda x: [(x, q, h) for q, h in c] + [(x, q, h - th) for q, h in reversed(c)]
        p.loft([ring(-ends), ring(ends)], color="")

    b.use("Roof")
    chevron(0.34, 0.0, half, ye)
    b.tone(0.30)
    b.use("Timber")
    chevron(0.22, -0.34, half - 0.12, ye - 0.12)
    b.tone(lambda co, n: 0.62, lambda co: 0.24)
    for s in (-1, 1):  # fascia along the eaves, barge boards up the gable ends
        b.use("Trim")
        for a, c in ([(-half, half)] if s > 0 else [(-half, 1.0 - GH), (GH - 1.0, half)]):
            b.board((c - a, 0.24, 0.72), ((a + c) / 2, s * (ye + 0.04), main_z(ye) - 0.62), bevel=0.07).coat()
        rake(b, "Trim", lambda y, z: (s * (half + 0.02), y, z), ye + 0.2, 0.17, 0.50, -0.62, 0.08)

    def seen(q):  # main shingles that the entrance gable does not cover
        return not (q.y < 0 and abs(q.x) < GH - 0.4 and gable_z(q.x) > q.z + 0.5)

    # Where the two roofs meet, their shingles end in one clean valley.
    dip = lambda x: (gable_z(x) - H - 0.45) / PITCH - D / 2
    fall = [((0, dip(0), 0), (s * GP / PITCH, 1, 0)) for s in (-1, 1)] + [((0, 0, 0), (1, 0, 0))]
    m = b.mark()
    b.use("Roof").shingles((-half, -ye - 0.18, main_z(ye) - 0.13), (1, 0, 0), up, 2 * half, slope + 0.1, keep=seen, k=5)
    b.carve(m, fall + [((s * (GH - 0.6), 0, 0), (1, 0, 0)) for s in (-1, 1)], lambda c: abs(c.x) < GH - 0.6 and c.y < dip(c.x))
    b.shingles((half, ye + 0.18, main_z(ye) - 0.13), (-1, 0, 0), Vector((0, -1, PITCH)).normalized(), 2 * half, slope + 0.1, k=4)
    b.ridge((0.25 - half, 0, zr - 0.28), (half - 0.12, 0, zr - 0.28), r=0.85, pitch=PITCH, rest=0.28)
    for s in (-1, 1):  # the last cap sits on the tips of the barge boards
        b.ridge((s * (half + 0.2), 0, zr - 0.28), (s * (half - 0.25), 0, zr - 0.28), r=0.85, pitch=PITCH, rest=0.78, sink=0.12)

    # Gable ends of the main roof.
    for yaw in (90, -90):
        m = b.mark()
        width = lambda z: max(0.0, (main_z(0) - 0.5 - z) / PITCH)
        b.use("Wall").siding(-D / 2, D / 2, H, zr - 0.5, -W / 2, [ATTIC], top=width)
        rake(b, "Trim", lambda x, z: (x, -W / 2 - 0.13, z), D / 2 + 0.1, 0.17, -0.50, -1.02, 0.04)  # covers the boards' ends under the roof
        # Indoors the same beadboard as the wall panelling, board above board, in the wall's own colour.
        y, wall_end = -W / 2 + 0.3, D / 2 - T
        step = 2 * wall_end / math.ceil(2 * wall_end / 3.2)
        lid = lambda x: main_z(x) - 0.58
        x0, x1, z0, z1 = ATTIC
        end = D / 2 - 0.2
        cuts = sorted({-end, end, x0, x1, 0.0} | {q for i in range(-9, 10) if -end < (q := -wall_end + step * (i + 9 - 1)) < end})
        for a, c in zip(cuts, cuts[1:]):
            col = math.floor(((a + c) / 2 + wall_end) / step)
            u = lambda x, col=col: (x + wall_end) / step - col
            for low, high in ([(H, z0), (z1, None)] if x0 < (a + c) / 2 < x1 else [(H, None)]):
                V = [(a, y, low), (c, y, low), (c, y, high or lid(c)), (a, y, high or lid(a))]
                b.use("Inner").raw(V, [(0, 1, 2, 3)], [u(q[0]) for q in V], [0.24 + 0.5 * (q[2] - H) / (zr - H) for q in V], out=(0, 1, 0), tile="beadboard")
        rake(b, "Trim", lambda x, z: (x, y + 0.07, z), end, 0.09, -0.55, -0.98, 0.04)
        panes = []  # a real opening: one frame, one set of bars and one pane, the same from both sides
        b.window(*ATTIC, -W / 2, 2, 2, deep=0.7, glass=panes)
        turn(b, m, yaw, glass, panes)

    # Entrance gable: runs back into the main slope.
    into = ((0, 0, main_z(0) - 0.25), (0, -PITCH, 1))  # inside the thickness of the main roof's front slope
    m = b.mark()
    peak = gable_z(0)
    back = -(D / 2 - (peak - H - 0.45) / PITCH) + 0.6
    x1 = GH
    b.use("Roof")
    c = [(-x1, GZ), (0, peak), (x1, GZ)]
    p.loft([[(x, y, z) for x, z in c] + [(x, y, z - 0.34) for x, z in reversed(c)] for y in (GY, back)], color="")
    b.tone(0.30)
    b.use("Timber")
    p.loft([[(x * 0.985, y, z - 0.34) for x, z in c] + [(x * 0.985, y, z - 0.54) for x, z in reversed(c)] for y in (GY + 0.01, back)], color="")
    b.tone(lambda co, n: 0.62, lambda co: 0.24)
    run = math.hypot(GH, GH * GP)
    above = lambda q: q.z > main_z(q.y) - 0.5
    for s in (-1, 1):
        u = Vector((-s, 0, GP)).normalized()
        start = Vector((s * (GH + 0.14), 0, GZ - 0.12))
        if s < 0:
            b.use("Roof").shingles((start.x, back, start.z), (0, -1, 0), u, back - GY + 0.1, run + 0.1, keep=above, k=5)
        else:
            b.use("Roof").shingles((start.x, GY - 0.1, start.z), (0, 1, 0), u, back - GY + 0.1, run + 0.1, keep=above, k=5)
        lip = [(start.x - s * q, y, start.z + GP * q) for q, y in ((0, GY - 0.05), (0.7, GY - 0.05), (0.7, back), (0, back))]
        b.raw(lip, [(0, 1, 2, 3)], [0.3] * 4, out=(0, 0, -1))  # the lowest row overhangs: close it from below
        # Scalloped barge board, like the pinked edge of a cloth; both are mitred at the peak.
        k = 7
        L, low = run + 0.42, -0.03
        pts = [(0.0, 0.62), (L + 0.8, 0.62), (L + 0.8, low), (L, low)]
        for i in range(k):
            a = L - L * i / k
            pts += [(a - L / k * q, low - 0.34 * math.sin(math.pi * q)) for q in (0.2, 0.5, 0.8)] + [(a - L / k, low)]
        edge = b.mark()
        b.use("Trim").cutout(pts[:-1] + [(0.0, low)], 0.26, bevel=0.05)
        b.coat(0.84, 0.99, thin=0.09)
        ang = math.degrees(math.atan(GP))
        new = {v for f in p.last for v in f.verts}
        flip = Matrix.Scale(-1, 4, (1, 0, 0)) if s > 0 else Matrix.Identity(4)
        M = flip @ Matrix.Translation((-GH - 0.25, GY - 0.12, GZ - 0.62)) @ Matrix.Rotation(math.radians(-ang), 4, "Y")
        bmesh.ops.transform(p.bm, matrix=M, verts=list(new))
        if s > 0:
            bmesh.ops.reverse_faces(p.bm, faces=p.last)
        b.cut_below(edge, (0, 0, 0), (s, 0, 0))
    b.use("Trim").p.cylinder(r=0.62, h=0.34, sides=16, at=(0, GY + 0.04, peak - 0.42), rot=(90, 0, 0), color="").bevel(0.08)
    b.tone(lambda co, n: 0.84 - 0.12 * n.y)
    b.use("Roof").ridge((0, GY + 0.25, peak - 0.30), (0, back + 0.4, peak - 0.30), r=0.74, pitch=GP, rest=0.30)
    b.ridge((0, GY - 0.23, peak - 0.30), (0, GY + 0.35, peak - 0.30), r=0.74, pitch=GP, rest=0.75, sink=0.12)
    b.cut_below(m, *into)  # nothing of this gable hangs in the room
    b.use("Timber").turned([(0.20, 0.14, 0.7), (0.17, 0.24, 0.8), (0.34, 0.75, 0.95), (0.36, 1.0, 0.98), (0.20, 1.35, 0.9), (0.0, 1.45, 0.98)], (0, GY - 0.1, peak + 0.2), sides=10)
    # Its face: boards above a head beam on two posts' brackets.
    yf = GY + 1.45
    b.use("Wall").siding(-GH, GH, 10.9, peak - 0.6, yf, top=lambda z: max(0.0, (peak - 0.55 - z) / GP))
    b.use("Inner").raw([(-GH + 0.3, yf + 0.25, 10.9), (GH - 0.3, yf + 0.25, 10.9), (0, yf + 0.25, peak - 0.6)], [(0, 1, 2)], [0.7] * 3, out=(0, 1, 0))
    rake(b, "Trim", lambda x, z: (x, yf - 0.13, z), GH - 0.55, 0.17, -0.48, -0.98, 0.04, gable_z)  # as on the main gables
    b.use("Timber").board((2 * GH - 1.0, 0.62, 0.8), (0, yf - 0.02, 10.35), bevel=0.1, row=2)
    b.use("Trim").board((2 * GH - 1.9, 0.4, 0.95), (0, yf + 0.02, 9.5), bevel=0.08).coat()
    b.use("Timber")
    for s in (-1, 1):
        b.board((0.62, FRONT - yf + 0.2, 0.8), (s * (GH - 0.85), (FRONT + yf) / 2, 10.35), bevel=0.1, row=1)
        arc = [(FRONT - 0.05, 7.9), (FRONT - 0.45, 8.9), (FRONT - 0.95, 9.7), (yf + 0.05, 10.45)]
        b.beam([((s * (GH - 0.85), y, z), 0.2, 0.24) for y, z in arc], (1, 0, 0), (0, 0.6, 0.8), bevel=0.05, row=0)

    for s in (-1, 1):  # lanterns under the ends of the head beam, clear of the doorway
        b.use("Metal").board((0.09, 0.09, 0.7), (s * 6.65, yf - 0.1, 8.95), bevel=0).coat(0.6)
        lantern(b, (s * 6.65, yf - 0.1, 7.45), 1.05)
    # Button window: a turned rim and four round panes.
    zc = 15.55
    ring = lambda ro, ri, d, u: p.lathe([(ri, 0), (ro - 0.06, 0), (ro, 0.08), (ro, d - 0.1), (ro - 0.12, d), (ri + 0.12, d), (ri, d - 0.12), (ri, 0.001)], sides=24, at=(0, yf, zc), rot=(90, 0, 0), color="").smooth() and b.tone(u)
    b.use("Trim")
    ring(1.62, 1.22, 0.5, lambda co, n: 0.80 - 0.16 * n.y)
    b.use("Accent").p.cylinder(r=1.3, h=0.2, sides=24, at=(0, yf, zc), rot=(90, 0, 0), color="")
    b.tone(0.74)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        px, pz = 0.58 * math.cos(a), 0.58 * math.sin(a)
        b.use("Trim").p.lathe([(0.32, 0), (0.44, 0), (0.44, 0.10), (0.38, 0.15), (0.32, 0.10), (0.32, 0.001)], sides=14, at=(px, yf - 0.18, zc + pz), rot=(90, 0, 0), color="").smooth()
        b.tone(0.9)
        b.use("Lamp").p.cylinder(r=0.34, h=0.05, sides=14, at=(px, yf - 0.18, zc + pz), rot=(90, 0, 0), color="")
        b.tone(0.9)
    # Cotton-reel chimney.
    cx, cy = 11.4, -3.6
    base = main_z(cy)
    b.use("Stone")
    m = b.mark()
    for i in range(-1, 3):
        for j, (dx, w) in enumerate(((-0.62, 1.2), (0.62, 1.2)) if i % 2 else ((-0.9, 0.66), (0.36, 1.8))):
            p.box((w, 2.4, 1.12), (cx + dx, cy, base - 2.3 + i * 1.15), color="").bevel(0.1)
            t = b.rng.uniform(0.6, 0.74)
            b.tone(lambda co, n, t=t: t + 0.2 * max(0, n.z))
    b.cut_below(m, *into)  # the stack ends in the roof, not under the ceiling
    b.use("Metal").board((2.95, 0.3, 0.34), (cx, cy - 1.28, main_z(cy - 1.28) + 0.16), bevel=0.06).coat(0.86)  # flashing
    z = base + 1.15
    b.use("Timber").turned([(1.62, 0, 0.55), (1.72, 0.10, 0.9), (1.72, 0.42, 0.9), (1.55, 0.55, 0.98), (1.1, 0.56, 0.4)], (cx, cy, z), sides=22)
    prof = [(1.05, 0.5)]
    for i in range(6):
        prof += [(1.14, 0.56 + i * 0.36), (1.27, 0.66 + i * 0.36), (1.27, 0.80 + i * 0.36), (1.14, 0.90 + i * 0.36)]
    prof.append((1.0, 2.8))
    b.use("Thread").p.lathe(prof, sides=22, at=(cx, cy, z), color="").smooth()
    b.tone(lambda co, n: 0.62 + 0.36 * max(0.0, math.hypot(co.x - cx, co.y - cy) - 1.14) / 0.13)
    b.use("Timber").turned([(1.1, 2.72, 0.4), (1.58, 2.74, 0.6), (1.72, 2.86, 0.9), (1.72, 3.18, 0.9), (1.56, 3.32, 0.98), (0.72, 3.34, 0.9), (0.62, 3.1, 0.1), (0, 3.08, 0.05)], (cx, cy, z), sides=22)

    ceiling(b, zr)
    under = lambda x, y: main_z(y) - 0.58
    for s in (-1, 1):
        for t in (-1, 1):
            soffit(b, under, *sorted((s * (W / 2 + 0.28), s * (half - 0.16))), *sorted((0, t * (ye - 0.14))), "y", 2)
        soffit(b, under, -W / 2 - 0.2, W / 2 + 0.2, *sorted((s * (D / 2 + 0.05), s * (ye - 0.12))), "x", 4)
        for y0, y1 in ((GY + 0.03, yf - 0.3), (yf + 0.27, FRONT)):
            soffit(b, lambda x, y: peak - 0.56 - (peak - GZ) * abs(x) / (GH * 0.985), *sorted((0, s * (GH * 0.985 - 0.05))), y0, y1, "x", 2)

    # Boards that close the line between the ceiling and the walls below it.
    b.use("Timber")
    for s in (-1, 1):
        b.board((W - 2 * T + 0.1, 0.3, 0.9), (0, s * (D / 2 - T - 0.25), H - 0.02), bevel=0.06, row=1 + s)  # its top edge ends inside the roof, for the same reason

    # Two open trusses, for whoever looks up from the street.
    for x in (-9.5, 9.5):
        b.board((0.5, D - 1.0, 0.6), (x, 0, H - 0.1), bevel=0, row=1)
        b.board((0.5, 0.5, zr - H - 1.0), (x, 0, H + 0.4), bevel=0, row=0)
    return b.finish()


# ---- signs ------------------------------------------------------------------

BOARD = (0.0, 12.53, 4.7, 1.18)  # centre x, centre z, half width, half height
FACE = GY + 1.45  # street face of the entrance gable
PLAQUE = (0.0, FACE - 0.24, 9.95)  # Open or Closed, on the board over the door


def sign(look, glass):
    """The name board, empty: the game writes the name on it. Its right half is the
    mirror of its left, and it is fixed to the gable by two battens and rests on the beam."""
    b = arch.Build("Sign", pick(look, "Trim Accent Timber Metal"), seed=9)
    cx, cz, sw, sh = BOARD
    b.use("Timber")
    for s in (-1, 1):
        b.board((0.5, 0.42, 2.75), (cx + s * 2.9, FACE - 0.36, 11.05), bevel=0.07, row=1)
    half = []  # superellipse from the bottom middle round to the top middle
    n = 12
    for i in range(1, n):
        t = -math.pi / 2 + math.pi * i / n
        c0, s0 = math.cos(t), math.sin(t)
        half.append((abs(c0) ** 0.42, math.copysign(abs(s0) ** 0.55, s0)))
    ring = [(0.0, -1.0)] + half + [(0.0, 1.0)] + [(-x, z) for x, z in reversed(half)]
    for ch, k, y, d, base in (("Trim", 0.0, FACE - 0.62, 0.34, 0.84), ("Accent", 0.24, FACE - 0.78, 0.30, 0.70)):
        b.use(ch).cutout([(x * (sw - k), z * (sh - k)) for x, z in ring], d, at=(cx, y, cz), bevel=0.08)
        b.coat(base, 0.99, thin=0.15)
    for s in (-1, 1):  # round-headed pegs hold the board to its battens
        b.use("Metal").p.sphere(r=0.11, detail=1, at=(cx + s * (sw - 0.52), FACE - 0.96, cz), color="").smooth()
        b.tone(lambda co, q: 0.75 + 0.2 * q.z)
    return b.finish()


def open_sign(look, glass):
    """A small empty plaque on the board over the door: the game writes Open or Closed."""
    b = arch.Build("OpenSign", pick(look, "Trim Accent Metal"), seed=9)
    x, y, z = PLAQUE
    ring = lambda w, h: [(math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)) * w, math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t)) * h) for t in (math.tau * (i + 0.5) / 20 for i in range(20))]
    for ch, w, h, dy, base in (("Accent", 1.72, 0.50, 0.0, 0.72), ("Trim", 1.58, 0.38, -0.12, 0.88)):
        b.use(ch).cutout(ring(w, h), 0.16, at=(x, y + dy, z), bevel=0.05)
        b.coat(base, 0.99, thin=0.09)
    for s in (-1, 1):
        b.use("Metal").p.sphere(r=0.07, detail=1, at=(x + s * 1.36, y - 0.2, z), color="").smooth()
        b.tone(lambda co, q: 0.75 + 0.2 * q.z)
    return b.finish()


# ---- folding doors ----------------------------------------------------------


def door_leaf(look, glass):
    """One panel, the same from both sides: glazed above, panelled below, hinges at its +x edge."""
    b = arch.Build("DoorLeaf", pick(look, "Accent Trim Metal"), seed=3)
    w, t, h, _ = LEAF
    w -= 0.03
    b.use("Accent")
    for e in (-1, 1):
        b.board((0.38, t, h), (e * (w / 2 - 0.19), 0, 0.12), bevel=0.05).coat(0.80, thin=0.09)
    for z, hh in ((0.12, 0.6), (3.2, 0.42), (h - 0.38, 0.5)):
        b.board((w - 0.64, t - 0.02, hh), (0, 0, z), bevel=0.05).coat(0.80, thin=0.09)
    b.board((w - 0.7, 0.08, 2.6), (0, 0, 0.66), bevel=0).coat(0.70)
    b.board((w - 1.06, 0.15, 1.9), (0, 0, 1.0), bevel=0.05).coat(0.80, thin=0.09)
    b.use("Trim").board((0.12, 0.12, h - 3.9), (0, 0, 3.6), bevel=0).coat(0.86)
    b.board((w - 0.7, 0.12, 0.12), (0, 0, 6.2), bevel=0).coat(0.86)
    b.use("Metal")
    for z in (1.2, 4.6, 8.0):
        b.p.cylinder(r=0.085, h=0.5, sides=6, at=(w / 2 + 0.01, 0, z), color="")
        b.tone(0.8)
    return b.finish()


def door_pull(look, glass):
    """Round knobs on both faces, at the free edge (-x) of the third panel."""
    b = arch.Build("DoorPull", pick(look, "Metal"), seed=3)
    for s in (-1, 1):
        b.use("Metal").p.sphere(r=0.17, detail=1, at=(-LEAF[0] / 2 + 0.24, s * 0.2, 4.2), color="").smooth()
        b.tone(lambda co, n: 0.75 + 0.2 * n.z)
    return b.finish()


def door_poses(k):
    """Where the six panels stand: [(side, number, matrix)], k 0 closed .. 1 folded away.
    The pins sit on the faces that meet, so folded panels lie flat against each other.
    The game does the same sums in src/shared/Rules/Doors.luau."""
    out = []
    w, t, _, n = LEAF
    for side in (-1, 1):
        M = Matrix.Identity(4)
        for i in range(n):
            pin = Vector((side * (RAIL[0] - i * w), RAIL[1] + (t if i % 2 else 0), 0))
            turn = side * (90 if i == 0 else -180 if i % 2 else 180) * k
            M = M @ Matrix.Translation(pin) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-pin)
            home = Matrix.Translation((side * (RAIL[0] - (i + 0.5) * w), RAIL[1] + t / 2, 0)) @ Matrix.Rotation(0 if side > 0 else math.pi, 4, "Z")
            out.append((side, i + 1, M @ home))
    return out


def pavement_sign(look, glass):
    """Folding board: two equal leaves that meet at the top, the same bear on both faces."""
    b = arch.Build("PavementSign", pick(look, "Primary Accent Tile Bear Snout Ink"), seed=3)
    lean, high, foot = 13.0, 3.3, 0.78
    dome = lambda w, z, r, n: [(w * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for s in (-1, 1):
        m = b.mark()
        b.use("Primary").cutout([(-0.80, 0.0), (-0.72, 0.34), (0.72, 0.34), (0.80, 0.0), (1.08, 0.0)] + dome(1.08, 2.7, 0.55, 10) + [(-1.08, 0.0)], 0.18, at=(0, 0, 0), bevel=0.05, row=1)
        b.use("Accent").cutout([(-0.86, 0.52), (0.86, 0.52)] + dome(0.86, 2.62, 0.42, 10), 0.06, at=(0, -0.10, 0), bevel=0.02)
        b.coat(0.74, 0.95, thin=0.07)
        b.use("Tile").cutout([(-0.74, 0.64), (0.74, 0.64)] + dome(0.74, 2.54, 0.36, 10), 0.05, at=(0, -0.14, 0), bevel=0.0)
        b.tone(0.88)

        def disc(ch, x, z, rx, rz, lift, u, n=20):
            y = -0.175 - lift
            V = [(x + rx * math.cos(math.tau * i / n), y, z + rz * math.sin(math.tau * i / n)) for i in range(n)]
            b.use(ch).raw(V, [tuple(range(n))], [u] * n, out=(0, -1, 0))

        z = 1.62
        for e in (-1, 1):
            disc("Bear", e * 0.40, z + 0.44, 0.20, 0.20, 0.000, 0.80)
            disc("Snout", e * 0.40, z + 0.44, 0.10, 0.10, 0.012, 0.86)
        disc("Bear", 0, z, 0.56, 0.50, 0.024, 0.88, 28)
        disc("Snout", 0, z - 0.17, 0.24, 0.18, 0.036, 0.95)
        disc("Ink", 0, z - 0.09, 0.085, 0.06, 0.048, 0.5, 14)
        for e in (-1, 1):
            disc("Ink", e * 0.23, z + 0.08, 0.055, 0.065, 0.036, 0.5, 14)
        # the leaf leans back so that both tops meet over the middle
        M = Matrix.Translation((0, -foot, 0)) @ Matrix.Rotation(math.radians(-lean), 4, "X")
        b.place(m, (Matrix.Rotation(math.pi, 4, "Z") if s > 0 else Matrix.Identity(4)) @ M)
    b.use("Primary").p.cylinder(r=0.09, h=1.1, sides=8, at=(-0.55, 0, high * math.cos(math.radians(lean)) - 0.3), rot=(0, 90, 0), color="")
    b.tone(0.6)
    return b.finish()


# ---- floors -----------------------------------------------------------------

INSIDE = ("Planks", "Parquet", "Checker", "Carpet")
PATIO = ("Pavers", "Deck", "Brick", "Checker")


def inside_floor(style, look, glass):
    b = arch.Build("Inside" + style, pick(look, "Floor Joint Tile"), seed=4)
    q = (-W / 2 + T - 0.02, W / 2 - T + 0.02, FRONT + T, D / 2 - T + 0.02)
    b.use("Joint").ground(*q, z=-0.05)
    b.use("Floor")
    if style == "Planks":
        b.planks(*q)
    elif style == "Parquet":
        b.parquet(*q)
    elif style == "Checker":
        b.checker(*q, ("Floor", "Tile"), cell=2.9)
    else:  # carpet: one soft field inside a plain border
        n, k = 12, 10
        P = [(q[0] + (q[1] - q[0]) * i / n, q[2] + (q[3] - q[2]) * j / k) for j in range(k + 1) for i in range(n + 1)]
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
        b.raw([(x, y, 0) for x, y in P], F, [0.66 + b.rng.uniform(-0.05, 0.05) for _ in P], [b.rng.random() for _ in P], out=(0, 0, 1))
        for r, ch, u in ((1.3, "Tile", 0.86), (1.75, "Floor", 0.84)):
            a, c, e, g, t = q[0] + r, q[1] - r, q[2] + r, q[3] - r, 0.22
            for x0, x1, y0, y1 in ((a, c, e, e + t), (a, c, g - t, g), (a, a + t, e + t, g - t), (c - t, c, e + t, g - t)):
                b.use(ch).ground(x0, x1, y0, y1, z=0.012, tone=u)
    return b.finish()


def patio_column(style, look, glass):
    """x -3..3, y -12..0 from the shop front; the stone edge towards the street is part of it."""
    b = arch.Build("Patio" + style, pick(look, "Patio Grout Tile Stone"), seed=7)
    q = (-COLUMN / 2, COLUMN / 2, -DEEP + 0.5, 0.0)
    b.use("Grout").ground(-COLUMN / 2, COLUMN / 2, -DEEP, 0, z=-0.07)
    b.use("Patio")
    if style == "Pavers":
        b.paving(*q, seed=5)
    elif style == "Deck":
        b.planks(*q, wide=0.96, along="x", lengths=(6.0,), gap=0.04)
    elif style == "Brick":
        b.bricks(*q)
    else:
        b.checker(*q, ("Patio", "Tile"), cell=1.92)
    front_edge(b)
    return b.finish()


def front_edge(b):
    b.use("Stone")
    for i in range(3):
        a = -COLUMN / 2 + 2 * i
        b.slab(a + 0.03, a + 1.97, -DEEP + 0.02, -DEEP + 0.47, 0.0, tone=0.8)


def lawn_column(look, glass):
    """Ground the owner has not bought yet: flat grass, taken away when the patio grows."""
    b = arch.Build("Lawn", pick(look, "Grass Stone Grout Leaf Rose Butter White"), seed=12)
    b.use("Grout").ground(-COLUMN / 2, COLUMN / 2, -DEEP, -DEEP + 0.5, z=-0.07)
    b.use("Grass")
    n, k = 4, 7
    P = [(-COLUMN / 2 + COLUMN * i / n, -DEEP + 0.5 + (DEEP - 0.5) * j / k) for j in range(k + 1) for i in range(n + 1)]
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
    edge = lambda x: abs(abs(x) - COLUMN / 2) < 0.01  # equal shades where columns meet
    b.raw([(x, y, 0) for x, y in P], F, [0.72 if edge(x) else 0.72 + b.rng.uniform(-0.06, 0.06) for x, _ in P], [0.5 if edge(x) else b.rng.random() for x, _ in P], out=(0, 0, 1), smooth=True)
    front_edge(b)
    for x, y in ((-2.2, -2.9), (0.4, -3.2), (2.3, -2.7), (-1.0, -6.4), (1.9, -8.8)):
        b.tuft((x, y, 0), h=0.55, blades=5)
    for x, y, c in ((-1.7, -2.7, "Rose"), (-1.1, -3.1, "White"), (0.9, -2.8, "Butter"), (1.5, -3.1, "Rose"), (1.4, -8.6, "White")):
        b.flower((x, y, 0), 0.32, c, "Butter" if c != "Butter" else "White", lean=(b.rng.uniform(-0.2, 0.2), -0.2), stem=0.6)
    return b.finish()


def patio_side(look, glass):
    b = arch.Build("PatioSide", pick(look, "Stone"), seed=2)
    b.use("Stone")
    for i in range(6):
        b.slab(0.02, 0.38, -DEEP + 2 * i + 0.03, -DEEP + 2 * i + 1.97, 0.025, tone=0.8, low=0.04)  # over the grass beside it
    return b.finish()


# ---- street -----------------------------------------------------------------


def garden(look, glass):
    """Planting in the six studs on each side of the shop, and the public sidewalk. The
    ground in front of the shop (x -18..18, y -27..-15) belongs to the patio: keep it free."""
    names = "Path Grout Stone Grass Leaf LeafDark Soil Rose Butter White Lilac Timber Metal Lamp Accent Bark"
    b = arch.Build("Garden", pick(look, names), seed=11)
    rng = random.Random(5)
    x1, y0, y1 = PITCH_X / 2, FRONT - DEEP, D / 2
    b.use("Grout").ground(-x1, x1, y0 - 6, y0, z=-0.08, tone=0.55)
    b.use("Path").paving(-x1, x1, y0 - 6, y0, seed=3)
    for s in (-1, 1):
        a, c = sorted((s * 18.4, s * x1))
        b.use("Grass")
        X, Y = [a + (c - a) * i / 3 for i in range(4)], [y0 + (y1 - y0) * j / 14 for j in range(15)]
        F = [(j * 4 + i, j * 4 + i + 1, (j + 1) * 4 + i + 1, (j + 1) * 4 + i) for j in range(14) for i in range(3)]
        b.raw([(x, y, 0) for y in Y for x in X], F, [0.72 + rng.uniform(-0.06, 0.06) for _ in range(60)], [rng.random() for _ in range(60)], out=(0, 0, 1), smooth=True)
        kerb(b, [(a, y0 + 0.25), (c, y0 + 0.25)], h=0.22)
        for i in range(10):
            b.tuft((rng.uniform(a + 0.5, c - 0.5), rng.uniform(-14, 13), 0), h=rng.uniform(0.45, 0.75), blades=5)
    # +x: a tree with a bench under it. -x: a lamp, a hedge and a bed of flowers.
    tree(b, (21.9, -20.4, 0.0))
    bench(b, (21.2, -24.6, 0.0))
    lamp(b, (-19.7, -25.4, 0))
    hedge(b, -23.7, -18.9, -17.0, rng)
    a, c, y = -23.6, -19.0, -20.6
    b.use("Soil").ground(a, c, y, -18.3, z=0.10, tone=0.5)
    kerb(b, [(a, -18.3), (a, y), (c, y), (c, -18.3)])
    for i in range(8):
        k = ("Rose", "White", "Butter", "Lilac")[i % 4]
        x = a + 0.55 + 0.52 * i
        b.flower((x, -19.9 + 0.6 * (i % 2), 0.10), 0.36, k, "Butter" if k != "Butter" else "White", lean=(rng.uniform(-0.25, 0.25), -0.2), stem=0.75 + 0.3 * (i % 2))
        if i % 2 == 0:
            b.tuft((x + 0.25, -19.5, 0.10), h=0.7, blades=6)
    return b.finish()


def kerb(b, pts, w=0.5, h=0.34):
    b.use("Stone")
    for a, c in zip(pts, pts[1:]):
        a, c = Vector((*a, 0)), Vector((*c, 0))
        L = (c - a).length
        d = (c - a).normalized()
        n = max(1, round(L / 1.9))
        for i in range(n):
            m = a + d * (L * (i + 0.5) / n)
            b.p.box((L / n - 0.07, w, h + b.rng.uniform(-0.03, 0.04)), (m.x, m.y, 0), rot=(0, 0, math.degrees(math.atan2(d.y, d.x))), color="").bevel(0.09)
            t = b.rng.uniform(0.62, 0.74)
            b.tone(lambda co, q, t=t: t + 0.22 * max(0, q.z))


def tree(b, at):
    x, y, z = at
    st = [((x, y, z - 0.3), 1.15, 1.05), ((x, y, z + 0.5), 0.78, 0.74), ((x + 0.15, y, z + 3.4), 0.62, 0.6), ((x - 0.05, y, z + 7.0), 0.5, 0.5)]
    b.use("Bark")
    rings = [[(c[0] + r * math.cos(math.tau * i / 9), c[1] + q * math.sin(math.tau * i / 9), c[2]) for i in range(9)] for c, r, q in st]
    b.p.loft(rings, color="").smooth()
    b.tone(lambda co, n: 0.55 + 0.04 * (co.z - z), lambda co: 0.5 + 0.5 * math.sin(math.atan2(co.y - y, co.x - x) * 3))
    for dx, dy, dz, r in ((0, 0, 9.0, 3.2), (-1.7, -0.7, 8.1, 2.2), (1.9, -0.4, 8.0, 2.4), (0.2, 1.9, 7.9, 2.3), (0.3, -0.4, 11.0, 2.2)):
        b.foliage((x + dx, y + dy, z + dz), (r, r * 0.95, r * 0.82), int(26 * r), 1.35)


def lamp(b, at):
    x, y, z = at
    b.use("Stone").p.lathe([(0.85, 0), (0.9, 0.12), (0.9, 0.36), (0.72, 0.5)], sides=8, at=at, color="")
    b.tone(lambda co, n: 0.66 + 0.2 * max(0, n.z))
    b.use("Accent").p.lathe([(0.5, 0.45), (0.46, 0.8), (0.24, 1.05), (0.19, 1.3), (0.17, 7.0), (0.30, 7.15), (0.30, 7.32), (0.16, 7.45), (0.14, 7.9)], sides=8, at=at, color="").smooth()
    b.tone(lambda co, n: 0.70 + 0.12 * n.z)
    lantern(b, (x, y, z + 7.8), 1.75)


def bench(b, at):
    x, y, z = at
    z += 0.1
    for s in (-1, 1):
        b.use("Accent")
        b.beam([((x + s * 2.3, y - 0.8, z), 0.17, 0.17), ((x + s * 2.3, y - 0.72, z + 1.65), 0.17, 0.17)], (1, 0, 0), (0, 1, 0), bevel=0.05).coat()
        b.beam([((x + s * 2.3, y + 0.75, z), 0.17, 0.17), ((x + s * 2.3, y + 0.70, z + 1.6), 0.17, 0.17), ((x + s * 2.3, y + 1.15, z + 3.9), 0.17, 0.15)], (1, 0, 0), (0, 1, 0), bevel=0.05).coat()
        b.board((0.3, 1.75, 0.26), (x + s * 2.3, y, z + 1.42), bevel=0.05).coat()
        b.beam([((x + s * 2.3, y - 0.95, z + 2.62), 0.2, 0.11), ((x + s * 2.3, y + 0.95, z + 2.72), 0.2, 0.11)], (1, 0, 0), (0, 0, 1), bevel=0.05).coat()
        b.board((0.26, 0.26, 0.95), (x + s * 2.3, y - 0.72, z + 1.62), bevel=0.04).coat()
    b.use("Timber")
    for i in range(3):
        b.board((5.4, 0.55, 0.2), (x, y - 0.62 + 0.6 * i, z + 1.66), bevel=0.06, row=i)
    for i in range(2):
        q = z + 2.55 + 0.72 * i
        b.beam([((x - 2.7, y + 0.78 + 0.15 * i, q), 0.1, 0.26), ((x + 2.7, y + 0.78 + 0.15 * i, q), 0.1, 0.26)], (0, 1, -0.2), (0, 0.2, 1), bevel=0.06, row=i + 1)


def hedge(b, x0, x1, y, rng):
    n = max(2, round((x1 - x0) / 1.9))
    for i in range(n):
        b.foliage((x0 + (x1 - x0) * (i + 0.5) / n, y, 1.15), (1.4, 1.05, 1.15), 80, 0.75, low=-0.6)


# ---- what the game needs ----------------------------------------------------


def build(look, glass, want=None):
    """Every group as {name: (object, report)}. want: only these names."""
    make = {"WallFront": wall_front, "WallBack": wall_back, "WallMinusX": lambda k, g: wall_side("WallMinusX", 90, k, g), "WallPlusX": lambda k, g: wall_side("WallPlusX", -90, k, g),
            "Roof": roof, "Sign": sign, "OpenSign": open_sign, "DoorLeaf": door_leaf, "DoorPull": door_pull, "Garden": garden, "Lawn": lawn_column, "PatioSide": patio_side, "PavementSign": pavement_sign}
    make.update({"Inside" + s: (lambda k, g, s=s: inside_floor(s, k, g)) for s in INSIDE})
    make.update({"Patio" + s: (lambda k, g, s=s: patio_column(s, k, g)) for s in PATIO})
    return {n: f(look, glass) for n, f in make.items() if want is None or n in want}


BUILDING = ("WallFront", "WallBack", "WallMinusX", "WallPlusX", "Roof", "Sign", "OpenSign")
LOOSE = ("PavementSign", "DoorLeaf", "DoorPull")  # built round their own origin, placed by the game


def columns(n):
    """Middles of the bought columns, in Blender's x: two at the door, then in turn right
    and left of it as seen from the street."""
    order = [-3.0, 3.0, 9.0, -9.0, 15.0, -15.0]
    return order[:n], order[n:]


def collision():
    """Boxes (centre, size): walls with a real doorway, and the few garden pieces that
    stop a player. Floors are the game's own."""
    side = (W - DOOR) / 2
    out = [((0, D / 2 - T / 2, H / 2), (W, T, H))]
    for s in (-1, 1):
        out += [((s * (W / 2 - T / 2), 0, H / 2), (T, D, H)), ((s * (DOOR / 2 + side / 2), FRONT + T / 2, H / 2), (side, T, H))]
    out += [((0, FRONT + T / 2, 10.3), (DOOR, T, 1.4)), (((BAY[0] + BAY[1]) / 2, FRONT - 0.95, 4.4), (8.4, 1.9, 8.8))]
    out += [((-19.7, -25.4, 4), (1.6, 1.6, 8)), ((21.9, -20.4, 4), (1.6, 1.6, 8)), ((21.2, -24.6, 1.0), (5.4, 1.9, 2.0)), ((-21.3, -17.0, 1.1), (5.0, 2.0, 2.2))]
    return out


# The game's walkers, in Blender's axes (Roblox x and z turned): from the public
# sidewalk over the patio to the door, the stand, the queue at the checkout, and out.
ROUTES = {
    "in": [(4, -30), (0, -17), (0, -12), (-10, -1)],
    "queue": [(-10, -1), (10, -8)],
    "out": [(10, -8), (0, -12), (0, -17), (-4, -30)],
}
SIGN = {"at": (BOARD[0], FACE - 1.10, BOARD[1]), "size": (2 * (BOARD[2] - 0.95), 2 * (BOARD[3] - 0.38))}  # where the name goes
OPEN = {"at": (PLAQUE[0], PLAQUE[1] - 0.22, PLAQUE[2]), "size": (2.5, 0.66)}  # where Open or Closed goes
