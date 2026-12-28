"""Raised grass for the lawns: light pieces to scatter in loose groups, never in even rows.

    meadow.build("GrassTuft") -> object       PIECES lists them, USE says where each belongs

All on the painted nature sheet as it is (games/cozy_bakery/nature/nature.png, already in the game),
with the greens of the approved Tuft, so no new picture is needed. Leaves are single faces like the
approved plants': the game shows them DoubleSided and without shadows. Studs, Z up.
"""
import math

import bpy
from mathutils import Matrix, Vector

from lowpoly import nature

PIECES = ("GrassTuft", "GrassEdge", "CloverPatch", "MeadowWeeds")
PETALS = {"CloverPatch": "#FFF6EE", "MeadowWeeds": "#FFFDF5"}  # the petals' tint; the green keeps its own colour
WIND = {"GrassTuft": "Tuft", "GrassEdge": "Tuft", "CloverPatch": "Cover", "MeadowWeeds": "Flower"}
USE = {"GrassTuft": "open lawn, in groups of three to seven, sizes 0.8 to 1.4", "GrassEdge": "along paths, rocks and walls: leans to its front, the other side is flat",
       "CloverPatch": "flat patches in calm lawn, two or three side by side", "MeadowWeeds": "few, between tufts, at fences and trunks"}


def leaf(p, at, g, L, w, bend, tile="tuft", stiff=0.0):
    """One soft blade: rises, then bends over towards g; broad, with a rounded tip."""
    d, s = Vector((math.cos(g), math.sin(g), 0)), Vector((-math.sin(g), math.cos(g), 0))
    c = Vector(at)
    P = lambda t: c + d * L * bend * t * t + Vector((0, 0, L * (t - (0.30 * bend - stiff) * t * t)))
    rows = [(P(0), w * 0.62, 0, 0.0), (P(0.5), w, 0, 0.5), (P(0.80), w * 0.92, 0, 0.80), (P(0.95), w * 0.52, 0, 0.95), (P(1), 0, 0, 1.0)]
    p.petal(tile, rows, s, [Vector((d.x * 0.35, d.y * 0.35, 1)).normalized()] * 9)


def tuft(p):
    """Three little clumps grown into one another, one clearly the tallest."""
    for x, y, n, tall in ((0.0, 0.05, 13, 0.92), (0.42, -0.16, 9, 0.62), (-0.34, -0.24, 8, 0.50)):
        for i in range(n):
            g = i * 2.39996 + p.rng.uniform(-0.35, 0.35)
            q = math.sqrt((i + 0.2) / n)
            leaf(p, (x + 0.17 * q * math.cos(g), y + 0.15 * q * math.sin(g), -0.03), g, tall * p.rng.uniform(0.82, 1.1) * (1.08 - 0.38 * q), 0.052 + 0.03 * tall, 0.18 + 0.55 * q)


def edge(p):
    """Four unlike clumps side by side, with gaps, all leaning forward over the edge."""
    for x, y, n, tall, wide in ((-0.66, 0.03, 9, 0.66, 0.20), (-0.17, -0.05, 6, 0.42, 0.13), (0.30, 0.05, 10, 0.78, 0.21), (0.80, -0.02, 5, 0.50, 0.12)):
        for i in range(n):
            t = (i + 0.5) / n * 2 - 1  # from left to right in the clump
            back = i % 3 == 1
            g = math.radians(-90 + 62 * t) + p.rng.uniform(-0.25, 0.25)
            leaf(p, (x + wide * t, y + (0.10 if back else -0.04 * (1 - t * t)), -0.03), g, tall * p.rng.uniform(0.85, 1.1) * (1.12 - 0.34 * abs(t)) * (1.1 if back else 1.0), 0.050 + 0.032 * tall, 0.32 if back else p.rng.uniform(0.55, 0.78))


def clover(p):
    """Three round leaflets on each stalk, close to the ground, and three white heads."""
    spots = []
    for i in range(17):
        g, q = i * 2.39996 + p.rng.uniform(-0.3, 0.3), math.sqrt((i + 0.4) / 17)
        spots.append((0.86 * q * math.cos(g) * (1.0 + 0.18 * math.cos(2 * g + 0.6)), 0.70 * q * math.sin(g), 0.30 - 0.15 * q + p.rng.uniform(-0.03, 0.04), g))
    for i, (x, y, h, g) in enumerate(spots):
        lean = Vector((math.cos(g) * 0.25, math.sin(g) * 0.25, 1)).normalized()
        up, a, b = nature.frame(lean, p.rng.uniform(0, 2))
        r = p.rng.uniform(0.150, 0.195)
        c = Vector((x, y, h))
        tone = "pansyleaf0" if i % 3 else "pansyleaf1"
        for j in range(3):
            t = math.tau * j / 3
            d, s = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
            n = (up - d * 0.2).normalized()
            p.petal(tone, [(c + d * 0.01, 0.02, 0, 0.05), (c + d * r * 0.62 + up * 0.030, r * 0.50, 0, 0.5), (c + d * r + up * 0.025, r * 0.34, 0, 0.92)], s, [n] * 6)
        if i % 2 == 0:
            foot = Vector((x * 0.8, y * 0.8, -0.02))
            side = Vector((-math.sin(g), math.cos(g), 0))
            p.petal("stem", [(foot, 0.018, 0, 0.0), (c, 0.014, 0, 1.0)], side, [Vector((math.cos(g), math.sin(g), 0.6)).normalized()] * 4)
    for x, y, h, r in ((0.16, -0.20, 0.46, 0.105), (-0.42, 0.10, 0.38, 0.088), (0.48, 0.26, 0.34, 0.080)):
        p.tube("stem", [((x * 0.9, y * 0.9, 0), 0.020), ((x, y, h - r * 0.5), 0.018)], 3)
        p.blob("daisy", (x, y, h), (r, r, r * 0.88), 1, v=(0.0, 0.9))


def weeds(p):
    """Broad low leaves, upright blades, two seed stalks, three small daisies and a buttercup."""
    for i in range(8):  # rosette
        nature.blade(p, (0, 0, 0.0), i * 0.785 + p.rng.uniform(-0.25, 0.25), p.rng.uniform(0.42, 0.58), 0.105, 0.85, "blade_pale" if i % 3 == 0 else "blade", rise=0.50)
    for i in range(8):
        g = i * 2.39996 + 0.5
        leaf(p, (0.20 * math.cos(g), 0.18 * math.sin(g), -0.03), g, p.rng.uniform(0.62, 0.92), 0.060, p.rng.uniform(0.2, 0.42))
    for x, y, h, R, tile in ((-0.24, -0.20, 0.80, 0.150, "daisy"), (0.32, -0.10, 0.98, 0.165, "daisy"), (0.05, 0.28, 0.72, 0.135, "daisy"), (0.12, -0.36, 0.56, 0.105, "heart_pale")):
        top = Vector((x * 1.15, y * 1.15, h))
        p.tube("stem", [((x * 0.4, y * 0.4, 0), 0.022), (top, 0.017)], 3)
        up, a, b = nature.frame((x * 0.5, y * 0.5 - 0.35, 1.0), x * 5)
        n = 7 if tile == "daisy" else 5
        for j in range(n):
            t = math.tau * j / n
            d, s = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
            w = R * (0.36 if n == 7 else 0.52)
            p.petal(tile, [(top + d * R * 0.12 + up * 0.012, w * 0.5, 0, 0.1), (top + d * R * 0.72 + up * 0.035, w, 0, 0.7), (top + d * R * 1.02 + up * 0.02, w * 0.45, 0, 1.0)], s, [(up + d * 0.25).normalized()] * 6)
        c, k = top + up * 0.028, R * 0.32
        ring = [c + (a * math.cos(math.tau * q / 6) + b * math.sin(math.tau * q / 6)) * k for q in range(6)]
        p.add([c + up * k * 0.55] + ring, [(0, 1 + q, 1 + (q + 1) % 6) for q in range(6)], [p.tile("heart", 0.5, 0.95)] + [p.tile("heart", 0.5, 0.25)] * 6, [up] + [(up + (v - c) / k).normalized() for v in ring])
    for x, y, h in ((-0.10, 0.10, 1.12), (0.24, 0.16, 0.90)):  # plantain: a stalk with a slim seed head
        top = Vector((x * 1.7, y * 1.5, h))
        foot = Vector((x * 0.5, y * 0.5, 0))
        p.tube("stem", [(foot, 0.018), (top, 0.014)], 3)
        up = (top - foot).normalized()
        p.tube("sage1", [(top - up * 0.06, 0.010), (top + up * 0.03, 0.042), (top + up * 0.15, 0.036), (top + up * 0.22, 0.004)], 5)


MAKE = {"GrassTuft": tuft, "GrassEdge": edge, "CloverPatch": clover, "MeadowWeeds": weeds}


def build(name, seed=6):
    p = nature.Plant(name, seed)
    MAKE[name](p)
    o = p.finish()
    if name in PETALS:
        o.data.materials.clear()
        o.data.materials.append(nature.material(PETALS[name]))
    return o


def lawn():
    """The approved ground picture with the pieces on it, loosely grouped, to judge them together."""
    import os

    path = os.path.join(nature.FOLDER, "GroundGrass.png")
    me = bpy.data.meshes.new("Lawn")
    me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV")
    for l in me.loops:
        x, y, _ = me.vertices[l.vertex_index].co
        uv.data[l.index].uv = (x / 14, y / 14)
    m = bpy.data.materials.new("Lawn")
    m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path)
    q = m.node_tree.nodes["Principled BSDF"]
    q.inputs["Roughness"].default_value, q.inputs["Specular IOR Level"].default_value = 1, 0
    m.node_tree.links.new(t.outputs["Color"], q.inputs["Base Color"])
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Lawn", me))
    made = {n: build(n) for n in PIECES}
    stone = nature.build("Pebbles")
    import random
    rng = random.Random(3)

    def put(o, x, y, yaw, k):
        c = o.copy()
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(k, 4)
        for s in c.material_slots:
            s.material.use_backface_culling = False
    for cx, cy, n in ((-2.8, 0.4, 5), (3.4, 2.6, 6), (0.8, 8.5, 5), (-8, 6, 6), (9, -2, 4), (-5, -5, 3), (7, 11, 6)):
        for i in range(n):
            g, r = i * 2.4 + rng.uniform(-0.4, 0.4), 0.95 * math.sqrt(i) + rng.uniform(0, 0.2)
            put(made["GrassTuft"], cx + r * math.cos(g), cy + r * math.sin(g), rng.uniform(0, 360), rng.uniform(0.75, 1.3) * (1.15 - 0.09 * i))
    for x, y in ((0.4, -1.0), (1.9, -0.3), (-6.5, 1.5), (5.5, 6.5), (6.7, 7.1)):
        put(made["CloverPatch"], x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.3))
    for x, y in ((-1.4, 1.6), (4.6, 1.2), (2.2, 9.4), (-9.0, 7.2)):
        put(made["MeadowWeeds"], x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.15))
    for i in range(4):
        put(stone, -0.8 + 0.2 * i, -3.6 + 0.1 * i, 40 * i, 2.0 + 0.3 * i)
    for x, y, a in ((-1.6, -3.9, -30), (0.9, -4.1, 20)):
        put(made["GrassEdge"], x, y, a, 1.0)
    for o in list(made.values()) + [stone]:
        o.hide_render = True
