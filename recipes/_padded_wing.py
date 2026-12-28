"""Shared by the winged shelf plushies (bat, dragon, moth); no recipe of its own.

wing() grows one padded sheet out of a pod.Pod whose outline is drawn by hand: an
upper and a lower edge with the same number of points. pod.grow alone can only
make tubes, so a wing grows as a straight tube first and every row of it is then
laid between its two edge points. scallops() draws a row of round lobes.
"""
import math

import bmesh
from mathutils import Vector

from lowpoly import pod


def cloths(p, **ramps):
    """Cloths only this toy uses, from the shaded to the lit end; the shared palette stays as it is."""
    p.palette.painted = {**p.palette.painted, **ramps}


def along(points, n):
    """n points at even distances on a smooth line through `points`."""
    line = pod.curve(points, 12)
    far = [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + (b - a).length)
    out = []
    for k in range(n):
        s = far[-1] * k / (n - 1)
        i = next((i for i in range(1, len(far)) if far[i] >= s - 1e-9), len(far) - 1)
        out.append(line[i - 1].lerp(line[i], (s - far[i - 1]) / ((far[i] - far[i - 1]) or 1)))
    return out


def scallops(cusps, bulge, steps, centre, normal):
    """An edge of round lobes between the cusps, swelling away from `centre`."""
    cusps, out = [Vector(c) for c in cusps], [Vector(cusps[0])]
    for a, b in zip(cusps, cusps[1:]):
        d = (b - a).cross(Vector(normal)).normalized()
        if d.dot((a + b) / 2 - Vector(centre)) < 0:
            d = -d
        for j in range(1, steps + 1):
            t = j / steps
            out.append(a.lerp(b, t) + d * bulge * (b - a).length * math.sin(math.pi * t) ** 0.8)
    return out


def wing(b, part, at, cells, seat, upper, lower, thick, normal, tip, collar=1.2):
    """thick(t): half thickness, t from 0 at the root to 1; tip: the closing point."""
    n, at = len(upper), Vector(at)
    upper, lower = [Vector(c) for c in upper], [Vector(c) for c in lower]
    t = ((upper[0] + lower[0]) / 2 - at).normalized()
    s = upper[0] - lower[0]
    s = (s - t * s.dot(t)).normalized()
    u, normal = t.cross(s), Vector(normal).normalized()
    normal = normal if normal.dot(u) > 0 else -normal
    before = set(b.bm.verts)
    b.grow(part, at=at, cells=cells, path=[at + t * i for i in range(n + 1)], radii=[1.0] * (n + 1), side=s, seat=seat, tip=1.0, collar=collar)
    rows = {}
    for v in set(b.bm.verts) - before:
        d = v.co - at
        i = round(d.dot(t))
        if i > n:
            v.co = Vector(tip)
        elif i > 0:
            rows.setdefault(i, []).append((v, math.atan2(d.dot(u), d.dot(s))))
    step = math.tau / len(rows[n])
    off = rows[n][0][1]
    off -= round(off / step) * step  # turned so that one corner lies exactly on either edge
    for i, row in rows.items():
        hi, lo = upper[i - 1], lower[i - 1]
        for v, a in row:
            v.co = (hi + lo) / 2 + (hi - lo) / 2 * math.cos(a - off) + normal * thick((i - 1) / (n - 1)) * math.sin(a - off)


def outward(look):
    """Keep the skin right side out. Prop.finish guesses the outside from the corner farthest
    from the middle; on the moth that is a thin wing edge and the guess comes out wrong, so the
    toy would show its inside. The enclosed volume tells, checked just before the painting."""
    bake = look.bake

    def checked(obj, name):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        part = bm.faces.layers.int["lp_part"]
        skin = [f for f in bm.faces if f[part]]
        volume = sum(a.co.dot(b.co.cross(c.co)) for f in skin for a, b, c in ((f.verts[0], f.verts[i], f.verts[i + 1]) for i in range(1, len(f.verts) - 1)))
        if volume < 0:
            bmesh.ops.reverse_faces(bm, faces=skin)
            bm.to_mesh(obj.data)
        bm.free()
        return bake(obj, name)

    look.bake = checked
    return look
