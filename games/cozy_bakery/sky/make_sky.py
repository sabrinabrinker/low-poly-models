"""The village's night sky: dark blue to lavender at the horizon, soft stars, a round friendly
moon. /usr/bin/python3 make_sky.py  (no packages) writes side.png, side_moon.png, up.png and
down.png here. The colour depends only on how high one looks, so all faces meet without a seam."""
import math, os, random, struct, zlib

N = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
# height above the horizon in degrees, colour
STOPS = [(-90, (58, 52, 92)), (-8, (104, 88, 140)), (0, (172, 144, 196)), (7, (146, 128, 190)),
         (18, (100, 100, 168)), (35, (62, 70, 134)), (60, (40, 48, 102)), (90, (30, 36, 82))]


EVENING = [(-90, (150, 116, 142)), (-8, (214, 160, 158)), (0, (255, 190, 166)), (8, (252, 178, 180)),
           (20, (238, 180, 206)), (38, (208, 184, 226)), (62, (184, 186, 234)), (90, (170, 182, 234))]


def sky(deg, stops):
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if deg <= b:
            t = max(0.0, (deg - a) / (b - a))
            return [p[i] + (q[i] - p[i]) * t for i in range(3)]
    return list(stops[-1][1])


def face(kind, stops=STOPS):
    """Rows of [r, g, b] floats. u, v run -1..1 over a cube face."""
    xs = [(i + 0.5) / N * 2 - 1 for i in range(N)]
    rows = []
    table = [sky(-90 + i * 0.05, stops) for i in range(3601)]
    for y in xs:
        row = []
        for x in xs:
            if kind == "side":
                deg = math.degrees(math.atan2(-y, math.hypot(1, x)))
            else:
                deg = math.degrees(math.atan2(1 if kind == "up" else -1, math.hypot(x, y)))
            row.append(table[int((deg + 90) * 20 + 0.5)][:])
        rows.append(row)
    return rows


def blend(rows, x, y, colour, a):
    if 0 <= x < N and 0 <= y < N and a > 0:
        p = rows[y][x]
        for i in range(3):
            p[i] += (colour[i] - p[i]) * min(1.0, a)


def dot(rows, cx, cy, r, colour, a, soft=1.0):
    k = int(r + soft + 1)
    for y in range(int(cy) - k, int(cy) + k + 1):
        for x in range(int(cx) - k, int(cx) + k + 1):
            d = math.hypot(x - cx, y - cy)
            blend(rows, x, y, colour, a * max(0.0, min(1.0, (r + soft - d) / soft)))


def stars(rows, seed, count, low):
    """Away from the edges, so none is cut; fewer and fainter towards the horizon (row `low`)."""
    rnd = random.Random(seed)
    for _ in range(count):
        x, y = rnd.uniform(12, N - 12), rnd.uniform(12, low)
        fade = min(1.0, (low - y) / 200)
        colour = rnd.choice([(255, 250, 232), (255, 232, 214), (224, 234, 255)])
        size = rnd.random()
        r = 0.6 + 1.6 * size ** 3
        a = (0.35 + 0.55 * rnd.random()) * fade
        dot(rows, x, y, r, colour, a, 1.2)
        if size > 0.93:  # a few twinkle
            dot(rows, x, y, r, colour, 0.22 * fade, 7)
            for i in range(-9, 10):
                for p, q in ((x + i, y), (x, y + i)):
                    blend(rows, int(p), int(q), colour, a * 0.5 * (1 - abs(i) / 10))


def moon(rows, cx, cy, r):
    cream, shade, ink, rose = (255, 244, 208), (246, 224, 172), (108, 84, 104), (248, 168, 160)
    dot(rows, cx, cy, r, (214, 196, 240), 0.22, r * 1.6)  # a wide glow
    dot(rows, cx, cy, r, (255, 236, 214), 0.35, r * 0.45)
    dot(rows, cx, cy, r, cream, 1.0, 1.5)
    for dx, dy, s in ((-0.45, -0.52, 0.16), (0.52, -0.3, 0.11), (0.3, 0.6, 0.13)):  # soft craters
        dot(rows, cx + dx * r, cy + dy * r, s * r, shade, 0.7, 3)
    for side in (-1, 1):
        dot(rows, cx + side * 0.5 * r, cy + 0.2 * r, 0.11 * r, rose, 0.6, 0.12 * r)
        for i in range(41):  # closed, smiling eyes
            t = math.pi * (0.12 + 0.76 * i / 40)
            dot(rows, cx + side * 0.34 * r - 0.15 * r * math.cos(t), cy - 0.02 * r - 0.1 * r * math.sin(t), 0.028 * r, ink, 0.9)
    for i in range(61):  # mouth
        t = math.pi * (0.18 + 0.64 * i / 60)
        dot(rows, cx - 0.17 * r * math.cos(t), cy + 0.17 * r + 0.12 * r * math.sin(t), 0.03 * r, ink, 0.9)


def cloud(rows, cx, base, w, seed):
    """Flat-coloured round puffs on a level bottom, peach underneath."""
    rnd = random.Random(seed)
    puffs = [(cx + w * f + rnd.uniform(-4, 4), base - w * r * 0.45, w * r * rnd.uniform(0.92, 1.08))
             for f, r in ((-0.34, 0.15), (-0.13, 0.23), (0.11, 0.27), (0.33, 0.16))]
    puffs += [(cx - w * 0.44, base - w * 0.05, w * 0.08), (cx + w * 0.45, base - w * 0.05, w * 0.08)]
    lift = w * 0.05

    def inside(x, y):
        d = max(r - math.hypot(x - px, y - py) for px, py, r in puffs)
        d = max(d, min(y - (base - w * 0.11), w * 0.44 - abs(x - cx)))  # the level middle
        return max(0.0, min(1.0, min(d, base - y) + 0.5))

    for y in range(int(base - w * 0.55), int(base) + 2):
        for x in range(int(cx - w * 0.6), int(cx + w * 0.6)):
            a = inside(x, y)
            if a > 0:
                line = base - lift - lift * 0.9 * abs(math.sin((x - cx) / w * 8.5))  # a scalloped underside
                top = max(0.0, min(1.0, line - y + 0.5))
                colour = [u + (t - u) * top for t, u in zip((255, 236, 232), (255, 196, 176))]
                blend(rows, x, y, colour, a * 0.96)


def save(name, rows):
    rnd = random.Random(7)
    noise = [rnd.random() - 0.5 for _ in range(4099)]  # dither: no bands in the dusk
    raw = bytearray()
    for y, row in enumerate(rows):
        raw.append(0)
        for x, p in enumerate(row):
            n = noise[(x * 31 + y * 1009) % 4099]
            raw += bytes(max(0, min(255, int(c + n + 0.5))) for c in p)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    with open(os.path.join(HERE, name + ".png"), "wb") as out:
        out.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
                  + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


for name, with_moon in (("side", False), ("side_moon", True)):
    rows = face("side")
    stars(rows, 11, 420, N * 0.48)
    if with_moon:
        moon(rows, N * 0.64, N * 0.25, 60)
    save(name, rows)
up = face("up")
stars(up, 23, 620, N - 12)
save("up", up)
save("down", face("down"))

# the evening (and morning): no sun disc, clouds clear of the edges so the four walls meet
rows = face("side", EVENING)
for cx, base, w, seed in ((215, 250, 250, 1), (690, 170, 190, 2), (810, 370, 270, 3), (420, 415, 150, 4), (100, 430, 110, 5)):
    cloud(rows, cx, base, w, seed)
save("evening_side", rows)
rows = face("up", EVENING)
for cx, base, w, seed in ((250, 300, 190, 6), (760, 640, 230, 7), (330, 820, 140, 8)):
    cloud(rows, cx, base, w, seed)
save("evening_up", rows)
save("evening_down", face("down", EVENING))
