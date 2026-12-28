"""Where the new plants stand in the market, and what the ground is made of there.

    scripts/blender_queue.sh --python scripts/town.py     -> exports/glb/cozy_bakery/TownNature.json
    then build-a-plushie-factory/tools/nature_config.py

No meshes are made: the plants are those of NatureSample.glb. Paths, rooms, hedges, trees and
beds keep the places of architecture/garden.py; only what grows there is new. Rows are
[plant, x, z, y above the ground, turn, scale, petal colour, extra]; extra pieces are left out in Low.
"""
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import garden  # noqa: E402
from mathutils import Vector  # noqa: E402

from lowpoly import nature  # noqa: E402

RNG = random.Random(23)
rows, taken = [], []  # taken: x, y, r


def put(plant, x, y, yaw=None, k=1.0, tint=None, up=0.0, extra=False):
    yaw = RNG.uniform(0, 360) if yaw is None else yaw
    rows.append([plant, round(-x, 2) + 0.0, round(y, 2), round(up, 2), round(yaw % 360), round(k, 2), (tint or nature.PETALS.get(plant, "")).lstrip("#"), extra])


def local(x, y, yaw, dx, dy):
    a = math.radians(yaw)
    return x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)


# a bed's or room's colour -> which flower carries it, never a flower in a colour it does not grow in
RAINBOW = {"Red": ("Tulip", "#E9707A"), "Orange": ("Tulip", "#F2A56B"), "Honey": ("Tulip", "#F4CF73"), "Green": ("Daisy", None), "Blue": ("Hyacinth", "#8FA8E6"), "Purple": ("Lavender", None), "Pink": ("Rose", "#EE9FB0")}
ROOM = {"cotton": ("Daisy", None, "Rose", "#FFF3E2"), "rainbow": ("Rose", "#EE9FB0", "Tulip", "#F4CF73"), "specialty": ("Tulip", "#F08C93", "Daisy", None), "dreamy": ("Pansy", None, "Hyacinth", "#B7A6E6")}


def bed(x, y, yaw, k, one, two):
    """Three plants shoulder to shoulder over leaves, inside the stone rim that stays."""
    for i, dx in enumerate((-1.05, 0.0, 1.05)):
        name, tint = one if i != 1 else two
        px, py = local(x, y, yaw, dx * k, (0.18 if i == 1 else -0.08) * k)
        put(name, px, py, None, k * RNG.uniform(0.80, 0.92) * (0.86 if name in ("Rose", "Pansy", "Daisy") else 1), tint, 0.14)
    for dx in (-0.55, 0.55):
        px, py = local(x, y, yaw, dx * k, 0)
        put("Cover", px, py, yaw, 0.72 * k, None, 0.12)


def free(x, y, r, path=0.45):
    return garden.on_path(x, y) > path and y < 14.2 and all(math.hypot(x - a, y - b) > r + c for a, b, c in taken)


def drift(x, y, plants, n, r):
    """A cluster: plants close together, tighter in the middle, with tufts at its rim."""
    # the roomiest spot near the one asked for
    room = lambda a, b: min([garden.on_path(a, b) - 0.4, 14.2 - b] + [math.hypot(a - p, b - q) - t for p, q, t in taken])
    x, y = max(((x + i * 0.6, y + j * 0.6) for i in range(-9, 10) for j in range(-9, 10)), key=lambda q: min(room(*q), r) - 0.12 * math.hypot(q[0] - x, q[1] - y))
    placed = 0
    for i in range(n * 30):
        if placed == n:
            break
        a, d = RNG.uniform(0, 2 * math.pi), r * RNG.random() ** 0.7
        px, py = x + d * math.cos(a), y + 0.8 * d * math.sin(a)
        if not free(px, py, 0.55):
            continue
        name, tint = plants[placed % len(plants)]
        put(name, px, py, None, RNG.uniform(0.92, 1.18), tint)
        taken.append((px, py, 0.45))
        placed += 1
    for i in range(max(2, n // 2)):
        a = RNG.uniform(0, 2 * math.pi)
        px, py = x + (r + 0.8) * math.cos(a), y + (r + 0.6) * math.sin(a)
        if free(px, py, 0.35, 0.25):
            put("Tuft", px, py, None, RNG.uniform(1.1, 1.45), extra=i % 2 == 1)
            taken.append((px, py, 0.4))
    return placed


# Two wide crowns hid Rainbow Threads and Dreamy Goods from the shops: planted first, then moved with their boxes.
MOVED = {(30.5, -26.6): (14.6, -23.4), (-30.5, -3.0): (-20.6, -3.0)}  # where garden.py has them: where they were
old = [(p, *MOVED.get((x, y), (x, y)), *rest) if p == "Tree" else (p, x, y, *rest) for p, x, y, *rest in garden.layout()]
looks = {json.dumps(v, sort_keys=True): n for n, v in garden.ROOM_LOOK.items()}
seven, trees = list(RAINBOW.values()), []
for piece, x, y, yaw, k, tint, where in old:
    r = {"Hedge": 1.7, "Tree": 1.9, "Bush": 2.1, "Bed": 2.3, "Lamp": 1.2, "Bench": 3.0, "Gate": 4.4, "CottonPlant": 1.4, "Topiary": 1.3, "StarLamp": 0.8, "Lavender": 1.3}.get(piece)
    if r:
        taken.append((x, y, r))
n_rain = 0
for piece, x, y, yaw, k, tint, where in old:
    if piece == "Hedge":
        put("Hedge", x, y, yaw, k)
    elif piece == "Tree":
        turn = RNG.uniform(0, 360)
        trees.append((x, y, k))
        put("TreeTrunk", x, y, turn, k)
        put("TreeCrown", x, y, turn, k)
    elif piece == "Bush":
        put("Bush", x, y, yaw, k)
        one, a, two, b = ROOM[looks.get(json.dumps(tint, sort_keys=True), "cotton")]
        for i, g in enumerate((RNG.uniform(200, 240), RNG.uniform(270, 300))):
            px, py = x + 2.15 * k * math.cos(math.radians(g)), y - 1.85 * k * math.sin(math.radians(g))
            if garden.on_path(px, py) > 0.5:
                put(one if i == 0 else two, px, py, None, 0.95, a if i == 0 else b)
    elif piece == "Bed":
        if where == "rainbow":
            bed(x, y, yaw, k, seven[n_rain], seven[n_rain])
            n_rain += 1
        else:
            one, a, two, b = ROOM[where or looks.get(json.dumps(tint, sort_keys=True), "cotton")]
            bed(x, y, yaw, k, (one, a), (two, b))
    elif piece == "Lavender":
        for dx, dy, s in ((-0.75, 0.1, 1.15), (0.7, 0.25, 1.25), (0.05, -0.55, 1.05)):
            px, py = local(x, y, yaw, dx, dy)
            put("Lavender", px, py, None, s, "#A78DD6")
        put("Cover", x, y, yaw, 1.0, extra=True)
    elif piece == "CottonPlant":  # its bolls and stem stay, the leaves are a small bush
        put("Bush", x, y, yaw, 0.60 * k, up=0.35)
    elif piece == "Topiary":  # pot, bow and stem stay; two clipped balls
        put("TreeCrown", x, y, yaw, 0.185 * k, up=0.36 * k)
        put("TreeCrown", x, y, yaw + 90, 0.125 * k, up=2.42 * k)

T = lambda c: ("Tulip", c)
D, L, P, R, H = ("Daisy", None), ("Lavender", None), ("Pansy", None), ("Rose", None), ("Hyacinth", None)
DRIFTS = [  # x, y (Blender), flowers, how many, radius
    (9.6, 11.4, (T("#F08C93"), P), 7, 2.2), (-9.4, 11.2, (D,), 6, 2.1), (19.5, 3.6, (D,), 7, 2.6), (-18.4, 3.2, (P, H), 8, 2.4),
    (28.5, 8.6, (T("#F4CF73"), D), 8, 2.8), (-27.0, 9.6, (D,), 7, 2.8), (39.0, 3.0, (D,), 6, 2.8), (-37.5, 1.2, (L,), 6, 2.2),
    (7.4, -13.6, (T("#F2A56B"),), 5, 1.6), (-7.4, -11.4, (H, P), 6, 1.8), (14.8, -19.6, (D,), 5, 1.7), (12.6, -27.6, (R, P), 5, 1.6),
    (-12.2, -34.6, (T("#F08C93"),), 5, 1.6), (4.6, -42.0, (H,), 5, 1.7), (3.2, -47.6, (D,), 6, 2.0), (-14.6, -14.0, (L, P), 6, 1.8),
    (35.0, -26.0, (D,), 6, 2.4), (-32.0, -38.0, (D,), 6, 2.4), (22.5, -24.5, (T("#F08C93"),), 5, 1.7), (-24.6, -7.0, (D,), 5, 1.8),
]
found = [drift(*d) for d in DRIFTS]

# Tufts: at the paths' edges in groups, at trunks, at the hedges' feet. Pebbles where the soil is bare.
edge, tufts = 0, 0
for _ in range(9000):
    if edge >= 96:
        break
    x, y = RNG.uniform(-44, 44), RNG.uniform(-58, 14)
    d = garden.on_path(x, y)
    if 0.2 < d < 1.3 and math.sin(x * 0.45 + 1.1) * math.cos(y * 0.38) > 0.12 and free(x, y, 0.35, 0.2):
        put("Tuft", x, y, None, RNG.uniform(1.05, 1.5), extra=edge % 3 > 0)
        taken.append((x, y, 0.55))
        edge += 1
for x, y, k in trees:
    for i in range(3):
        a = RNG.uniform(0, 2 * math.pi)
        px, py = x + 1.9 * k * math.cos(a), y + 1.9 * k * math.sin(a)
        if garden.on_path(px, py) > 0.3:
            put("Tuft", px, py, None, RNG.uniform(1.1, 1.5), extra=i > 0)
stones = 0
for _ in range(4000):
    if stones >= 22:
        break
    x, y = RNG.uniform(-40, 40), RNG.uniform(-55, 14)
    if 0.3 < garden.on_path(x, y) < 2.6 and free(x, y, 0.5, 0.3):
        put("Pebbles", x, y, None, RNG.uniform(0.9, 1.4), extra=True)
        taken.append((x, y, 1.5))
        stones += 1


# ---- the ground, one letter for each 4-stud point of the terrain (Roblox x, z at voxel centres)
BARE = [(8.4, 1.8, 3.4, 2.2), (-8.2, 1.4, 3.0, 2.2), (-15.4, -25.0, 2.6, 3.4), (9.6, -31.0, 3.2, 2.6), (-7.6, -39.4, 2.8, 2.4), (13.4, -14.6, 2.6, 2.4)]


def kind(x, y):
    d = garden.on_path(x, y)
    n = math.sin(x * 0.31 + 2) * math.cos(y * 0.27)
    m = min(math.hypot((x - a) / p, (y - b) / q) for a, b, p, q in BARE)
    if m < 0.9:
        return "D"
    if m < 1.6 or d < 0.4 or (d < 2.4 and n > 0.12):
        return "W"
    if any(math.hypot(x - a, y - b) < 4.6 * k for a, b, k in trees) or any(garden.room(q, x, y) < 1.8 for q in garden.COURT):
        return "H"
    return "M" if n > 0.35 else "G"


X0, Z0, NX, NZ = -66, -82, 34, 25  # first point, points along x and z; the shops' own ground follows at z 15
cells = ["".join(kind(-(X0 + 4 * i), Z0 + 4 * j) for i in range(NX)) for j in range(NZ)]

for new, was in MOVED.items():
    for q in rows:
        if q[0][:4] == "Tree" and (q[1], q[2]) == (-was[0], was[1]):
            q[1], q[2] = -new[0], new[1]
    trees = [(*new, k) if (x, y) == was else (x, y, k) for x, y, k in trees]
# Nothing small grows through a stand's floor or in the fountain's water.
FLOOR = {"cotton": (7.0, 4.4), "rainbow": (7.0, 4.4), "specialty": (7.0, 4.2), "dreamy": (6.4, 6.4)}  # half sizes


def indoors(x, y):
    if math.hypot(x - garden.HEART[0], y - garden.HEART[1]) < garden.R_POND + 0.4:
        return True
    for n, (sx, sy, yaw) in garden.STAND.items():
        a = math.radians(yaw)
        dx, dy = (x - sx) * math.cos(a) + (y - sy) * math.sin(a), (y - sy) * math.cos(a) - (x - sx) * math.sin(a)
        if (math.hypot(dx, dy) < FLOOR[n][0] + 0.35) if n == "dreamy" else (abs(dx) < FLOOR[n][0] + 0.35 and abs(dy) < FLOOR[n][1] + 0.35):
            return True
    return False


rows = [q for q in rows if not (q[3] == 0 and q[0] in ("Tuft", "Pebbles", "Cover", "Daisy") and indoors(-q[1], q[2]))]
# Trees in groups on the hills all round, x, z in Roblox: middle of a group, how many. The game finds their height.
hills = []
for cx, cz, n in ((-84, -70, 3), (-60, -104, 3), (-26, -98, 2), (6, -110, 4), (38, -100, 2), (66, -108, 3), (92, -72, 3), (104, -34, 2), (88, 4, 3), (106, 42, 2), (90, 82, 3), (54, 122, 3), (8, 128, 2), (-40, 124, 3), (-88, 90, 3), (-104, 44, 2), (-90, 8, 3), (-106, -30, 2)):
    for i in range(n):
        a = 2 * math.pi * i / n + RNG.uniform(-0.5, 0.5)
        hills.append([round(cx + 8.5 * math.cos(a), 1), round(cz + 7.5 * math.sin(a), 1), RNG.randrange(360), round(RNG.uniform(1.0, 1.4), 2)])

names = {}
for r in rows:
    names[r[0]] = names.get(r[0], 0) + 1
with open(os.path.join(ROOT, "exports", "glb", "cozy_bakery", "NatureSample.json"), encoding="utf-8") as f:
    meshes = json.load(f)["meshes"]
wet = [r for r in rows if r[0] not in ("Hedge",) and garden.on_path(-r[1], r[2]) < 0 and r[3] == 0]
with open(os.path.join(ROOT, "exports", "glb", "cozy_bakery", "TownNature.json"), "w", encoding="utf-8") as f:
    json.dump({"name": "TownNature", "rows": rows, "cells": cells, "hills": hills, "at": [X0, Z0], "meshes": {n: m for n, m in meshes.items() if n[:4] != "Path"}, "grout": "#D3AC7E"}, f)
print("TOWN", len(hills), "hill trees,", len(rows), "plants", names, "| extra", sum(r[7] for r in rows), "| triangles", sum(meshes[r[0]]["tris"] for r in rows), "| drifts", found, "| on the path", [(r[0], r[1], r[2]) for r in wet])
print("\n".join(cells))
