"""Decorative bat: a plump little body sitting upright, a round head with two
large ears, and padded wings half open to the sides, each with three round
scallops along its lower edge. Two small feet. The pale chest, the rosy inner
ears and the darker wing panels are painted. Static: no rig, no clips.
Velvet Bat is the same model with cloth="wine".
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet
from recipes._padded_wing import along, cloths, outward, scallops, wing

SHEET = "decor"
SKINS = {  # fur, wing, chest, inner ear
    "heather": ("heather", "iris", "lilac", "blossom"),
    "wine": ("wine", "garnet", "petal", "petal"),
}


def build(lp, p, seed, length=1.36, cloth="heather"):
    plush.begin(p, "plush_decor")
    cloths(p, heather=["#7E6CA6", "#9C89C2", "#BCABD9", "#D5C8EA", "#ECE4F6"], iris=["#64528F", "#7D6AAA", "#9985C4", "#B6A4DA", "#D3C6EC"],
           wine=["#5E3558", "#7F4F76", "#A8789F", "#C99CBD", "#EBCDDF"], garnet=["#4A2746", "#663C5F", "#875A80", "#A97BA0", "#CFA6C5"], petal=["#A86C84", "#C68C9E", "#DDAEB9", "#EDCBD0", "#F9E5E4"])
    skin, web, light, lining = SKINS[cloth]
    head = Vector((0, -0.05, 0.585))

    def form(q):
        f = sewn.blend(sewn.egg(q, (0, 0.02, 0.23), (0.245, 0.225, 0.3)), sewn.egg(q, head, (0.29, 0.25, 0.235)), 0.05)
        f = sewn.blend(f, sewn.egg(q, head + Vector((0, -0.195, -0.07)), (0.11, 0.07, 0.066)), 0.07)  # short muzzle
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, 0, 0.42), pole=(0, -0.15, 1), sides=28, rings=(0, 15, 30, 45, 59, 72, 85, 97, 109, 121, 134, 149, 166, 180))
    for s in (-1, 1):
        def at(x, z, y=0.0):
            return Vector((s * x, 0.05 + y, z))
        low = scallops([at(0.27, 0.235), at(0.405, 0.2, -0.01), at(0.53, 0.25, -0.035), at(0.645, 0.375, -0.07)], 0.44, 4, at(0.42, 0.45), (0, 1, 0))
        top = along([at(0.27, 0.4), at(0.36, 0.52, -0.005), at(0.47, 0.6, -0.02), at(0.58, 0.555, -0.045), at(0.665, 0.43, -0.07)], len(low))
        wing(b, "wing", at=(s * 0.225, 0.04, 0.315), cells=(3, 2), seat=(0.085, 0.05), upper=top, lower=low, normal=(0, 1, 0), tip=at(0.68, 0.385, -0.073),
             thick=lambda t: (0.032 + 0.024 * abs(math.sin(3 * math.pi * t))) * (1 - 0.35 * t))
        outer = along([(s * 0.275, -0.03, 0.69), (s * 0.355, -0.05, 0.79), (s * 0.375, -0.06, 0.895), (s * 0.345, -0.055, 0.985)], 6)
        inner = along([(s * 0.065, -0.03, 0.805), (s * 0.1, -0.045, 0.9), (s * 0.19, -0.055, 0.985), (s * 0.29, -0.055, 1.015)], 6)
        wing(b, "ear", at=(s * 0.17, -0.05, 0.76), cells=(2, 4), seat=(0.105, 0.052), upper=outer, lower=inner, normal=(0, 1, 0), tip=(s * 0.33, -0.055, 1.02),
             thick=lambda t: 0.05 - 0.018 * t)
        foot = pod.pad([(s * 0.1, -0.15, 0.078), (s * 0.115, -0.215, 0.06), (s * 0.12, -0.255, 0.052)], [(0.058, 0.048), (0.066, 0.054), (0.064, 0.05)], rows=2, cap=0.7, dome=(45,))
        b.grow("feet", at=(s * 0.1, -0.16, 0.085), cells=(2, 2), side=(1, 0, 0), seat=(0.058, 0.048), collar=1.2, **foot)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.125, 0.0, 0.029)
    face.button(0, -0.045, (0.026, 0.018, 0.018), "ink", sides=8, light=(0.05, 0.4))
    face.line([(-0.045, -0.09), (-0.024, -0.105), (0, -0.095), (0.024, -0.105), (0.045, -0.09)], 0.0065, lift=0.4, sides=4, steps=2)

    np = velvet.np
    look = outward(velvet.Look(p, parts))
    look.cloth(["body", "ear"], skin, low=0.28, span=0.44)
    look.cloth("body", light, low=0.38, span=0.42, where=lambda q: np.where(q.y < -0.05, 0.16 * (1 - np.hypot(q.x / 0.155, (q.z - 0.2) / 0.185)), -1.0))
    look.cloth(["wing", "feet"], web, low=0.28, span=0.44)
    for s in (-1, 1):
        look.cloth("ear", lining, low=0.36, span=0.36, where=lambda q, s=s: np.where(q.n[:, 1] < -0.15, 0.08 * (1 - np.hypot(((q.x * s - 0.24) * 0.87 - (q.z - 0.875) * 0.5) / 0.08, ((q.z - 0.875) * 0.87 + (q.x * s - 0.24) * 0.5) / 0.11)), -1.0))
        look.blush((s * 0.195, -0.24, 0.52), 0.08, "#EE93A6", 0.6)
    look.glow(head + Vector((0, 0, 0.23)), (0.26, 0.24, 0.13), 0.07)
    p.scale(length, piece="all")
    plush.stand(p)
