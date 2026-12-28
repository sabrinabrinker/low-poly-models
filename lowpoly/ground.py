"""Seamless ground pictures for Build a Plushie Factory: grass with soft triangle marks, packed
dirt and worn grass. Three pictures; the lighter meadow and the darker shade are tints of the
grass, set in a terrain slot. Our own pattern: a loose triangle lattice of which only drifting
patches show, in two quiet tones.

    ground.write()  -> games/cozy_bakery/nature/{Grass,Dirt,Worn}.png       ground.TINT, ground.STUDS
"""
import hashlib
import math
import os
import tempfile

import numpy as np

from .nature import FOLDER, _png, ease, rgb

PX = 1024
STUDS = 14.0  # one picture covers this many studs
TINT = {"Grass": "#FFFFFF", "Meadow": "#FFF6CF", "Shade": "#D3E3D2", "Dirt": "#FFFFFF", "Worn": "#FFFFFF"}
PICTURE = {"Grass": "Grass", "Meadow": "Grass", "Shade": "Grass", "Dirt": "Dirt", "Worn": "Worn"}


def drift(u, v, n, seed):
    """Smooth periodic 0..1 noise, n waves of cells across the picture."""
    g = np.random.default_rng(seed).random((n, n))
    x, y = u * n, v * n
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    f, h = x - i, y - j
    f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    at = lambda a, b: g[(j + b) % n, (i + a) % n]
    return at(0, 0) * (1 - f) * (1 - h) + at(1, 0) * f * (1 - h) + at(0, 1) * (1 - f) * h + at(1, 1) * f * h


def clouds(u, v, n, seed):
    return 0.6 * drift(u, v, n, seed) + 0.3 * drift(u, v, 2 * n, seed + 1) + 0.1 * drift(u, v, 4 * n, seed + 2)


def grid():
    q = (np.arange(PX) + 0.5) / PX
    return np.meshgrid(q, q)


def triangles(u, v, cols, seed, small=(0.48, 0.86)):
    """Rounded triangles on a loose lattice: how much each point is covered, and each mark's own number."""
    rows = round(cols / (math.sqrt(3) / 2) / 2) * 2
    rng = np.random.default_rng(seed)
    jx, jy = rng.uniform(-0.10, 0.10, (2, rows, 2 * cols))
    size, own, turn = rng.uniform(*small, (rows, 2 * cols)), rng.random((rows, 2 * cols)), rng.uniform(-0.16, 0.16, (rows, 2 * cols))
    hgt = 1.0 / rows * cols  # a row's height, counted in triangle sides
    X, Y = u * cols, v * rows
    r = np.floor(Y).astype(int)
    cover, number = np.zeros_like(u), np.zeros_like(u)
    base = np.floor(X * 2).astype(int)
    for d in (-1, 0, 1, 2):
        k = base + d
        rr, kk = r % rows, k % (2 * cols)
        upward = (k + r) % 2 == 0
        cx, cy = k * 0.5 + 0.0 + jx[rr, kk], r + np.where(upward, 1 / 3, 2 / 3) + jy[rr, kk]
        px, py = X - cx, (Y - cy) * hgt * np.where(upward, 1, -1)
        a = turn[rr, kk]
        px, py = px * np.cos(a) - py * np.sin(a), px * np.sin(a) + py * np.cos(a)
        s = size[rr, kk] * 0.5  # half a side; the corners are round
        ro = s * 0.22
        q = s - ro * 1.732
        x, y = np.abs(px) - q, py + q / 1.732
        over = x + 1.732 * y > 0
        x, y = np.where(over, (x - 1.732 * y) / 2, x), np.where(over, (-1.732 * x - y) / 2, y)
        x = x - np.clip(x, -2 * q, 0)
        e = -np.hypot(x, y) * np.sign(y) - ro
        c = 1 - ease(-0.03, 0.035, e)
        new = c > cover
        cover, number = np.where(new, c, cover), np.where(new, own[rr, kk], number)
    return cover, number


def grass():
    u, v = grid()
    base = clouds(u, v, 3, 11)
    fine = clouds(u, v, 12, 21)
    col = rgb("#7FB257") * (1 - base[..., None]) + rgb("#90C062") * base[..., None]
    col = col + (fine[..., None] - 0.5) * 0.030
    c, own = triangles(u, v, 26, 5)
    where = ease(0.40, 0.62, clouds(u, v, 4, 31))  # patches of marks with calm grass between them
    lightm = c * (own > 0.66) * where
    darkm = c * (own < 0.27) * where
    col = col + (rgb("#A9D274") - col) * (0.46 * lightm)[..., None] + (rgb("#6BA04E") - col) * (0.42 * darkm)[..., None]
    c2, own2 = triangles(u, v, 40, 8, (0.45, 0.75))  # a finer echo where the big marks rest
    col = col + (rgb("#9CC96B") - col) * (0.26 * c2 * (own2 > 0.72) * (1 - where))[..., None]
    return col


def dirt():
    u, v = grid()
    base = clouds(u, v, 3, 41)
    col = rgb("#C79C6D") * (1 - base[..., None]) + rgb("#D8B183") * base[..., None]
    col = col + (clouds(u, v, 14, 47)[..., None] - 0.5) * 0.035
    c, own = triangles(u, v, 22, 15)
    where = ease(0.45, 0.65, clouds(u, v, 4, 51))
    col = col + (rgb("#B98B5E") - col) * (0.34 * c * (own < 0.28) * where)[..., None] + (rgb("#E3C197") - col) * (0.36 * c * (own > 0.72) * where)[..., None]
    rng = np.random.default_rng(61)  # flat little stones, pressed in
    for x, y, r, a, q in zip(rng.random(34), rng.random(34), rng.uniform(0.005, 0.0125, 34), rng.uniform(0, 3.1, 34), rng.random(34)):
        dx, dy = (u - x + 0.5) % 1 - 0.5, (v - y + 0.5) % 1 - 0.5
        ex, ey = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        d = np.hypot(ex, ey * 1.45) / r
        rim = np.clip(1 - np.abs(d - 1.05) / 0.3, 0, 1) * (dy > -r)
        col = col + (rgb("#AC8159") - col) * (0.5 * rim)[..., None]
        col = col + (ramp2(q) - col) * ((1 - ease(0.85, 1.05, d)) * 0.9)[..., None]
    return col


def ramp2(q):
    return rgb("#CDBFA9") * (1 - q) + rgb("#E5D9C2") * q


def worn():
    """Tired grass whose bare soil shows in uneven patches with short tufty edges."""
    u, v = grid()
    g, d = grass() * 0.6 + rgb("#A3B862") * 0.4, dirt()
    c, own = triangles(u, v, 30, 25, (0.7, 1.0))
    n = clouds(u, v, 5, 71) + 0.055 * (c * own - 0.35) + 0.05 * (clouds(u, v, 20, 77) - 0.5)  # the triangles nibble at the border
    m = ease(0.500, 0.535, n)
    lip = np.clip(1 - np.abs(n - 0.545) / 0.035, 0, 1)  # soil is a little darker right under the grass
    col = g * (1 - m[..., None]) + d * m[..., None]
    return col + (rgb("#A87E55") - col) * (0.40 * lip * m)[..., None]


MADE = {}


def pictures():
    if not MADE:  # kept in the temporary folder while this file stays as it is
        with open(__file__, "rb") as f:
            path = os.path.join(tempfile.gettempdir(), "lowpoly-ground-" + hashlib.sha1(f.read()).hexdigest()[:16] + ".npz")
        if not os.path.exists(path):
            np.savez(path, Grass=grass().astype(np.float32), Dirt=dirt().astype(np.float32), Worn=worn().astype(np.float32))
        with np.load(path) as q:
            MADE.update({k: q[k] for k in ("Grass", "Dirt", "Worn")})
    return MADE


def write():
    out = {}
    for n, c in pictures().items():
        out[n] = os.path.join(FOLDER, f"Ground{n}.png")
        _png(out[n], c)
    return out
