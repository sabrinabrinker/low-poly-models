"""One small biped skeleton for every walking plush, its body parts, its Walk
and Idle clips, its Wave and Cheer, and the checks that they really work.

All bones point straight up with no roll, on every species. A bone's rest is
then only a position, so a clip is a list of rotations that means the same
thing on a bear and a fox, and Roblox gets the neutral joints it asks for.

    Root (not weighted) > Body > Head > Ear.L/R
                               > UpperArm.L/R > Forearm.L/R
                               > Thigh.L/R > Shin.L/R > Foot.L/R
                               > Tail

The legs are solved from the feet: a clip says where each foot is (planted,
rolling over the toe, lifted) and the hip, knee and ankle follow. A planted
foot therefore travels backwards at one steady speed, which is the speed the
game must move the toy at (clip["speed"], studs per second).

Lengths inside this file are shares of the toy's standing height H.
"""

import cmath
import json
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from . import config, plush

FPS = 30
JOINTS = {
    "Root": (0, 0, 0), "Body": (0, 0, 0.23), "Head": (0, 0, 0.53), "Ear": (0.2, 0.01, 0.9),
    "UpperArm": (0.16, 0, 0.478), "Forearm": (0.25, -0.01, 0.39),
    "Thigh": (0.105, 0, 0.228), "Shin": (0.108, 0, 0.149), "Foot": (0.112, 0, 0.074), "Tail": (0, 0.16, 0.25),
    "Charm": (0.078, -0.158, 0.499),  # what the toy wears: scarf ends, a bow, a bag
}
PARENT = {"Body": "Root", "Head": "Body", "Ear": "Head", "UpperArm": "Body", "Forearm": "UpperArm",
          "Thigh": "Body", "Shin": "Thigh", "Foot": "Shin", "Tail": "Body", "Charm": "Body"}
PAIRED = ("Ear", "UpperArm", "Forearm", "Thigh", "Shin", "Foot")
TOE, HEEL = Vector((0.112, -0.116, 0)), Vector((0.112, 0.04, 0))  # ends of the flat sole


# ---- setup --------------------------------------------------------------------

TURN = 9  # degrees the feet point outwards (lowpoly/sewn.py)


def done(p, height):
    """Scale to studs and keep the ground point between the feet as the origin."""
    p.scale(height, piece="all")
    p.keep_origin = True
    p.meta["height"] = height


# ---- skeleton ----------------------------------------------------------------


def joints(overrides=None):
    """Every bone's rest position, left and right, in shares of H."""
    out = {}
    for name, at in {**JOINTS, **(overrides or {})}.items():
        if name in PAIRED:
            for side, s in (("L", 1), ("R", -1)):
                out[f"{name}.{side}"] = Vector((at[0] * s, at[1], at[2]))
        else:
            out[name] = Vector(at)
    return out


def parent_of(bone):
    base, _, side = bone.partition(".")
    up = PARENT.get(base)
    return f"{up}.{side}" if up in PAIRED else up


def armature(obj, height, overrides=None):
    """Make the skeleton for a skinned plush and attach it."""
    J = joints(overrides)
    data = bpy.data.armatures.new(f"{obj.name}_Rig")
    arm = bpy.data.objects.new(f"{obj.name}_Rig", data)
    obj.users_collection[0].objects.link(arm)
    data.display_type = "STICK"
    arm.show_in_front = True
    view = bpy.context.view_layer
    for o in view.objects:
        o.select_set(False)
    view.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, at in J.items():
        b = data.edit_bones.new(name)
        b.head = at * height
        b.tail = b.head + Vector((0, 0, 0.07 * height))
        b.roll = 0
        b.use_deform = name != "Root"
    for name in J:
        if parent_of(name):
            data.edit_bones[name].parent = data.edit_bones[parent_of(name)]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    obj.parent = arm
    mod = obj.modifiers.new("Skin", "ARMATURE")
    mod.object = arm
    arm["lp_height"] = height
    arm["lp_joints"] = {k: list(v) for k, v in (overrides or {}).items()}
    arm.select_set(False)
    return arm


# ---- clips ------------------------------------------------------------------

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rot(axis, degrees):
    return Quaternion(axis, math.radians(degrees))


def solve_leg(J, side, body_q, body_t, foot_at, foot_q):
    """Hip, knee and ankle turns that put the ankle at foot_at. Also returns
    how far short of it a straight leg falls (0 when it reaches)."""
    hip, knee, ankle = (J[f"{b}.{side}"] for b in ("Thigh", "Shin", "Foot"))
    a, b = knee - hip, ankle - knee
    base = J["Body"]
    hip_now = base + body_t + body_q @ (hip - base)
    d = body_q.inverted() @ (foot_at - hip_now)
    lo, hi = 0.0, 150.0
    for _ in range(40):  # the more the knee bends, the shorter the leg
        mid = (lo + hi) / 2
        if (a + rot(X, mid) @ b).length > d.length:
            lo = mid
        else:
            hi = mid
    bend = rot(X, lo)
    reach = a + bend @ b
    thigh = reach.rotation_difference(d)
    foot = (body_q @ thigh @ bend).inverted() @ foot_q
    return thigh, bend, foot, max(0.0, d.length - reach.length)


def foot_pose(J, side, y, lift, pitch, long=1.0, turn=0.0):
    """Ankle position for a foot whose sole is `y` along the ground, `lift` up
    and pitched (positive rolls onto the toe, negative lands on the heel).
    long is the recipe's foot length, so the roll turns on the real toe; turn
    is how far the modelled feet point outwards, so it rolls along the foot."""
    s = 1 if side == "L" else -1
    pivot = (TOE if pitch > 0 else HEEL).copy()
    out = rot(Z, s * turn)
    pivot = Vector((pivot.x * s, 0, 0)) + out @ Vector((0, pivot.y * long, 0))
    q = out @ rot(X, pitch) @ out.inverted()
    return Vector((0, y, lift)) + pivot + q @ (J[f"Foot.{side}"] - pivot), q


# A toy's own way of walking: small changes to one shared gait. Optional secondary
# motion: ear_hz and tail_hz (nod, sideways) are how fast the ears' and tail's
# springs are, slower ones trail further behind; flop = (size, speed) factors for
# a folded left ear; perk and perk_late are the ears' hop in Cheer, in degrees and
# as a share of the clip.
GAITS = {
    # The collection's reference walk: short steps kept low, soft in the knees, a
    # calm head. Another toddler starts from these numbers and changes a few.
    "plush_walk_bear": {"cycle": 34, "stance": 0.63, "stride": 0.108, "drop": 0.0150, "bob": 0.0070, "twist": 5.0, "sway": 0.030, "lean": 5.0, "pitch": 1.5,
                        "arm": 12, "lift": 0.017, "land": 4, "push": 6.5, "ear": 3.0, "tail": 5.5, "charm": 4.0, "foot": 1.224, "turn": TURN},
    # Lighter and quicker: a little more bounce. The long ears nod gently, about a
    # sixth of a second after the body, the folded one later and lazier.
    "plush_walk_rabbit": {"cycle": 30, "stance": 0.61, "stride": 0.112, "drop": 0.0160, "bob": 0.0095, "twist": 4.0, "sway": 0.027, "lean": 4.0, "pitch": 1.0,
                          "arm": 11, "lift": 0.022, "land": 4, "push": 7.5, "ear": 7.0, "tail": 5.0, "charm": 4.0, "foot": 1.518, "turn": TURN,
                          "ear_hz": (2.4, 1.8), "flop": (1.25, 0.82), "perk": 7.0, "perk_late": 0.03},
    # Neat and lively: more turn in the hips, and a heavy brush that sweeps slowly
    # from side to side after them while its small ears stay alert.
    "plush_walk_fox": {"cycle": 31, "stance": 0.62, "stride": 0.118, "drop": 0.0155, "bob": 0.0070, "twist": 6.5, "sway": 0.027, "lean": 4.0, "pitch": 2.0,
                       "arm": 14, "lift": 0.018, "land": 4, "push": 7.0, "ear": 2.5, "tail": 11.0, "charm": 3.5, "foot": 1.285, "turn": TURN, "tail_hz": (2.2, 1.25)},
}


def trailing(signal, seconds, hz, damping, size, steps=48):
    """Delayed secondary motion that loops exactly: a soft spring (hz, damping)
    dragged by signal(t), t in 0..1 of a cycle, solved harmonic by harmonic.
    Returns how far the hanging thing is off its rest, scaled to peak at size."""
    xs = [signal(k / steps) for k in range(steps)]
    waves = []
    for n in range(1, 9):
        c = sum(x * cmath.exp(-1j * math.tau * n * k / steps) for k, x in enumerate(xs)) * 2 / steps
        r = n / seconds / hz
        waves.append((n, c * (1 / (1 - r * r + 2j * damping * r) - 1)))

    def at(t):
        return sum((c * cmath.exp(1j * math.tau * n * t)).real for n, c in waves)

    peak = max(abs(at(k / steps)) for k in range(steps)) or 1.0
    return lambda t: size * at(t) / peak


def toddle(g):
    """A plush toddle, as pose(J, t, g). The left foot lands at 0, the right at
    half. Weight rolls over the standing foot before the other one lifts; the
    knees give just after each landing and the body comes up slowly from it;
    hips turn a little into the step and the head steadies itself late. Arms,
    ears, tail and what the toy wears follow by springs, each at its own pace,
    so nothing turns round on the same frame."""
    P, sec = g["stance"], g["cycle"] / FPS

    def over(t):  # 1 with the weight on the left foot, -1 on the right; it lingers there
        c = math.cos(math.tau * (t - P / 2 - 0.005))
        return 1.18 * c - 0.18 * c**3

    def rise(t):  # -1 lowest (knees giving), 1 highest; drops faster than it rises
        a = 2 * math.tau * (t - 0.085)
        return -math.cos(a - 0.32 * (1 - math.cos(a)))

    def hips(t):
        return -g["twist"] * math.cos(math.tau * (t - 0.02))

    def swing(t):  # the left arm, back while the left foot is forward
        return math.cos(math.tau * (t - 0.07))

    elbow = trailing(swing, sec, 2.0, 0.55, 0.42 * g["arm"])
    nod_hz, tip_hz = g.get("ear_hz", (3.4, 2.6))
    ears = {}
    for side, (size, slow) in (("L", g.get("flop", (1.0, 1.0))), ("R", (1.0, 1.0))):
        ears[side] = trailing(rise, sec, nod_hz * slow, 0.35, size * g["ear"]), trailing(over, sec, tip_hz * slow, 0.4, 0.55 * size * g["ear"])
    lift_hz, wag_hz = g.get("tail_hz", (3.0, 1.9))
    tail_wag, tail_nod = trailing(hips, sec, wag_hz, 0.4, g["tail"]), trailing(rise, sec, lift_hz, 0.4, 0.4 * g["tail"])
    charm_side, charm_out = trailing(over, sec, 1.05, 0.5, g["charm"]), trailing(rise, sec, 2.4, 0.4, 0.6 * g["charm"])

    def pose_at(J, t, _):
        body_q = rot(Z, hips(t)) @ rot(Y, g["lean"] * over(t - 0.025)) @ rot(X, g["pitch"] - 0.9 * rise(t - 0.04))
        body_t = Vector((g["sway"] * over(t), 0.004 * rise(t + 0.06), -g["drop"] + g["bob"] * rise(t)))
        pose, short, S = {"Body": (body_q, body_t)}, 0.0, g["stride"]
        for side, shift, s1 in (("L", 0.0, 1), ("R", 0.5, -1)):
            u = (t + shift) % 1.0
            out = 0.0
            if u < P:
                s = u / P
                y, lift = -S / 2 + S * s, 0.0
                pitch = -g["land"] * (1 - plush.smoothstep(0, 0.2, s)) + g["push"] * plush.smoothstep(0.62, 1.0, s) ** 1.2
            else:
                s = (u - P) / (1 - P)
                v = S * (1 - P) / P  # leave and land at the ground's own speed
                h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
                y = S / 2 * h00 + v * h10 - S / 2 * h01 + v * h11
                lift = g["lift"] * math.sin(math.pi * s**0.88) ** 1.5  # up early, set down gently
                out = 0.007 * math.sin(math.pi * s) ** 2  # round the other fat leg
                pitch = g["push"] * (1 - plush.smoothstep(0, 0.7, s)) - g["land"] * plush.smoothstep(0.45, 1.0, s)
            at, q = foot_pose(J, side, y - 0.004, lift, pitch, g["foot"], g["turn"])
            at.x += s1 * out
            thigh, shin, foot, miss = solve_leg(J, side, body_q, body_t, at, q)
            pose[f"Thigh.{side}"], pose[f"Shin.{side}"], pose[f"Foot.{side}"] = (thigh, None), (shin, None), (foot, None)
            short = max(short, miss)
        for side, s1, k, late in (("L", 1, 1.0, 0.0), ("R", -1, 0.9, 0.012)):  # not quite a mirror image
            tt = t - late if side == "L" else t - late + 0.5
            free = max(0.0, -s1 * over(t - 0.06))  # the arm on the light side floats out for balance
            pose[f"UpperArm.{side}"] = (rot(Y, s1 * (6.0 - 5.0 * free)) @ rot(X, k * g["arm"] * swing(tt) - 4), None)
            pose[f"Forearm.{side}"] = (rot(X, -9 + k * elbow(tt)), None)
            pose[f"Ear.{side}"] = (rot(X, ears[side][0](t - late)) @ rot(Y, ears[side][1](t - late)), None)
        pose["Head"] = (rot(Z, -0.82 * hips(t - 0.04)) @ rot(Y, -0.82 * g["lean"] * over(t - 0.055)) @ rot(X, -0.6 * g["pitch"] + 0.8 * rise(t - 0.08)), None)
        pose["Tail"] = (rot(Z, tail_wag(t)) @ rot(X, tail_nod(t)), None)
        pose["Charm"] = (rot(Y, charm_side(t)) @ rot(X, -0.6 * g["charm"] - 1.5 + charm_out(t)), None)
        return pose, short

    return pose_at


def idle_pose(J, t, g, lean=0.0, dip=0.0):
    """Slow breathing with a small shift of weight; the feet stay put. lean
    (degrees to the toy's left) and dip (knees giving) are for gestures."""
    w = math.tau * t
    body_q = rot(Y, 1.1 * math.sin(w) + lean) @ rot(X, 0.8 * math.cos(2 * w))
    body_t = Vector((0.005 * math.sin(w), 0, -0.007 + 0.005 * math.cos(2 * w) - dip))
    pose = {"Body": (body_q, body_t)}
    short = 0.0
    for side in "LR":
        at, q = foot_pose(J, side, 0, 0, 0, g["foot"], g["turn"])
        thigh, shin, foot, miss = solve_leg(J, side, body_q, body_t, at, q)
        pose[f"Thigh.{side}"], pose[f"Shin.{side}"], pose[f"Foot.{side}"] = (thigh, None), (shin, None), (foot, None)
        short = max(short, miss)
        s = 1 if side == "L" else -1
        pose[f"UpperArm.{side}"] = (rot(Y, s * (5.5 - 1.8 * math.cos(2 * w - 0.5))) @ rot(X, -2), None)
        pose[f"Forearm.{side}"] = (rot(X, -5 - 1.5 * math.cos(2 * w - 0.9)), None)
        flick = plush.smoothstep(0.6, 0.66, t) * (1 - plush.smoothstep(0.68, 0.78, t)) if side == "R" else 0
        pose[f"Ear.{side}"] = (rot(X, 0.25 * g["ear"] * math.sin(2 * w - 0.6)) @ rot(Y, 7 * flick), None)
    pose["Head"] = (rot(Y, 2.2 * math.sin(w - 0.5)) @ rot(X, 1.3 * math.cos(2 * w - 0.6)), None)
    pose["Tail"] = (rot(Z, 0.6 * g["tail"] * math.sin(w - 0.8)), None)
    pose["Charm"] = (rot(Y, 0.3 * g["charm"] * math.sin(w - 1.0)) @ rot(X, -1.5 - math.cos(2 * w - 1.1)), None)
    return pose, short


def _hold(t, up, held, down, end):
    """0, a soft rise to 1 between up and held, a soft fall between down and end."""
    ease = lambda x: x * x * x * (x * (6 * x - 15) + 10)
    return ease(min(1.0, max(0.0, (t - up) / (held - up)))) * (1 - ease(min(1.0, max(0.0, (t - down) / (end - down)))))


def _toward(pose, bone, q, k):
    pose[bone] = (pose[bone][0].slerp(q, k), pose[bone][1])


def wave_pose(J, t, g):
    """One paw up beside the cheek, three small waves from the elbow, back down.
    Starts and ends on the Idle's first frame, so the two can be blended."""
    k = _hold(t, 0.04, 0.26, 0.74, 0.97)
    wag = math.sin(math.tau * 3 * (t - 0.24) / 0.52) * _hold(t, 0.2, 0.32, 0.68, 0.8)
    pose, short = idle_pose(J, t, g, lean=1.0 * k)
    _toward(pose, "UpperArm.R", rot(Y, 56 + 3 * wag) @ rot(X, -10), k)
    _toward(pose, "Forearm.R", rot(Y, 15 + 13 * wag) @ rot(X, -6), k)
    _toward(pose, "UpperArm.L", rot(Y, 8) @ rot(X, 3), k)
    _toward(pose, "Head", rot(Y, 5) @ rot(Z, -3) @ rot(X, -2), k)
    return pose, short


def cheer_pose(J, t, g):
    """Knees give, both paws go up, two small happy bobs, then down again."""
    k = _hold(t, 0.1, 0.32, 0.72, 0.96)
    bob = math.sin(math.tau * 2 * (t - 0.34) / 0.36 - math.pi / 2) * 0.5 + 0.5
    bob *= _hold(t, 0.32, 0.42, 0.62, 0.72)
    after = t - g.get("perk_late", 0.0)  # long ears hop a little after the body
    hop = (math.sin(math.tau * 2 * (after - 0.34) / 0.36 - math.pi / 2) * 0.5 + 0.5) * _hold(after, 0.32, 0.42, 0.62, 0.72)
    pose, short = idle_pose(J, t, g, dip=0.011 * _hold(t, 0.0, 0.13, 0.14, 0.32) + 0.008 * bob)
    for side, s in (("L", 1), ("R", -1)):
        _toward(pose, f"UpperArm.{side}", rot(Y, -s * (52 - 5 * bob)) @ rot(X, -8), k)
        _toward(pose, f"Forearm.{side}", rot(Y, -s * (17 + 5 * bob)) @ rot(X, -5), k)
        _toward(pose, f"Ear.{side}", rot(X, g.get("perk", 4) * hop), k)
    _toward(pose, "Head", rot(X, -5 + 2 * bob), k)
    # The chest swells under a raised arm, so what hangs from the neck lifts off it.
    _toward(pose, "Charm", rot(X, -8 - 3 * bob), k)
    return pose, short


# Expressive moves are clips of their own, never part of the walk.
GESTURES = {"Wave": (wave_pose, 78), "Cheer": (cheer_pose, 72)}


def clip(arm, name, pose_at, frames, gait):
    """Key a looping Action: `frames` steps, the last key equal to the first."""
    J, H = joints(arm.get("lp_joints") and {k: tuple(v) for k, v in arm["lp_joints"].items()}), arm["lp_height"]
    prefs = bpy.context.preferences.edit
    was, prefs.keyframe_new_interpolation_type = prefs.keyframe_new_interpolation_type, "LINEAR"
    act = bpy.data.actions.new(f"{arm.name[:-4]}_{name}")
    arm.animation_data_create().action = act
    basis = arm.data.bones["Root"].matrix_local.to_3x3().to_quaternion()  # the same for every bone
    last, short, keys = {}, 0.0, []
    for f in range(frames + 1):
        pose, miss = pose_at(J, (f % frames) / frames, gait)
        short = max(short, miss)
        row = {}
        for bone, (q, loc) in pose.items():
            pb = arm.pose.bones[bone]
            local = basis.inverted() @ q @ basis
            if bone in last and last[bone].dot(local) < 0:
                local.negate()
            last[bone] = local.copy()
            pb.rotation_quaternion = local
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
            row[bone] = [round(c, 5) for c in local]
            if loc is not None:
                pb.location = basis.inverted() @ (loc * H)
                pb.keyframe_insert("location", frame=f + 1)
                row[bone] += [round(c, 5) for c in pb.location]
        keys.append(row)
    act.use_frame_range, act.frame_start, act.frame_end, act.use_cyclic = True, 1, frames + 1, True
    act.use_fake_user = True
    prefs.keyframe_new_interpolation_type = was
    out = {"name": name, "action": act.name, "frames": frames, "fps": FPS, "seconds": round(frames / FPS, 3), "leg_short": round(short * H, 4), "keys": keys}
    if name == "Walk":
        out["stride_per_cycle"] = round(gait["stride"] / gait["stance"] * H, 4)
        out["speed"] = round(out["stride_per_cycle"] / (frames / FPS), 4)
    return out


def animate(arm, recipe):
    g = GAITS[recipe]
    return [clip(arm, "Walk", toddle(g), g["cycle"], g), clip(arm, "Idle", idle_pose, 72, g)] + [
        clip(arm, name, fn, frames, g) for name, (fn, frames) in GESTURES.items()]


# ---- checks ------------------------------------------------------------------


def _verts(obj):
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = ev.to_mesh()
    out = [obj.matrix_world @ v.co for v in m.vertices]
    ev.to_mesh_clear()
    return out


def _torso_faces(obj):
    parts = obj.data.attributes["lp_piece"].data
    torso = parts[0].value  # every recipe draws the torso first
    return [tuple(p.vertices) for p in obj.data.polygons if parts[p.index].value == torso]


def _groups(obj, least=0.6):
    """Vertex numbers held mostly by each bone."""
    names, out = [g.name for g in obj.vertex_groups], {}
    for v in obj.data.vertices:
        for g in v.groups:
            if g.weight > least:
                out.setdefault(names[g.group], []).append(v.index)
    return out


def _depth(co, faces, verts):
    """How far the deepest of verts lies inside the torso."""
    tree, deepest = BVHTree.FromPolygons(co, faces), 0.0
    for i in verts:
        hit, normal, _, dist = tree.find_nearest(co[i])
        if (co[i] - hit).dot(normal) < 0:
            deepest = max(deepest, dist)
    return deepest


# The brief's first-pass proportions, with the leg and muzzle limits opened just
# enough for the approved teddy; H is standing height without the ears.
RATIOS = {"head_height": (0.40, 0.48), "head_width": (0.48, 0.62), "torso_height": (0.30, 0.40), "torso_per_head": (0.62, 0.82),
          "leg_visible": (0.17, 0.26), "arm_length": (0.22, 0.32), "foot_width": (0.15, 0.23), "eye_per_head": (0.04, 0.10), "muzzle_per_head": (0.20, 0.42)}


def _panel(obj, verts, height):
    """Width of a muzzle that is sewn into the head: the head's faces in any
    colour but its main one."""
    tile = obj.data.attributes["lp_tile"].data
    mine = [(tile[f.index].value, f) for f in obj.data.polygons if f.vertices[0] in verts]
    count = {}
    for t, _ in mine:
        count[t] = count.get(t, 0) + 1
    main = max(count, key=count.get)
    xs = [obj.data.vertices[i].co.x / height for t, f in mine if t != main for i in f.vertices]
    return min(xs), max(xs)


def proportions(obj, height):
    """Measure the finished toy against RATIOS. The muzzle is every cloth piece
    on the front of the head below the eyes that is wider than an eye."""
    names = [g.name for g in obj.vertex_groups]
    owner = {v.index: names[max(v.groups, key=lambda g: g.weight).group].split(".")[0] for v in obj.data.vertices}
    side = {v.index: v.co.x > 0 for v in obj.data.vertices}
    pieces = {}
    for poly, part in zip(obj.data.polygons, obj.data.attributes["lp_piece"].data):
        pieces.setdefault(part.value, set()).update(poly.vertices)
    order = sorted(pieces)
    box = {}
    for k, vs in pieces.items():
        co = [obj.data.vertices[i].co / height for i in vs]
        box[k] = [(min(c[a] for c in co), max(c[a] for c in co)) for a in range(3)]
    size = {k: [b - a for a, b in box[k]] for k in box}
    torso = order[0]
    held = {k: max({owner[i] for i in pieces[k]}, key=lambda b: sum(owner[i] == b for i in pieces[k])) for k in order}
    on = {b: [k for k in order if held[k] == b] for b in ("Head", "UpperArm", "Forearm", "Thigh", "Shin", "Foot")}
    head = max(on["Head"], key=lambda k: size[k][0])
    H = box[head][2][1]
    eyes = [k for k in on["Head"] if k != head and 0.03 < size[k][2] < 0.065 and size[k][0] < 0.065 and box[k][2][0] > 0.7 and abs(sum(box[k][0])) > 0.15]
    low = min(box[k][2][0] for k in eyes)
    muzzle = [k for k in on["Head"] if k not in eyes and k != head and box[k][2][1] < low + 0.03 and size[k][2] > 0.07 and abs(sum(box[k][0]) / 2) < 0.08]
    spans = [box[k][0] for k in muzzle] or [_panel(obj, pieces[head], height)]
    foot = min(on["Foot"], key=lambda k: box[k][2][0])
    faces = [tuple(p.vertices) for p in obj.data.polygons if p.index >= 0]
    co = [v.co / height for v in obj.data.vertices]
    parts = obj.data.attributes["lp_piece"].data
    tree = BVHTree.FromPolygons(co, [f for f, q in zip(faces, parts) if q.value == torso])
    x = sum(box[foot][0]) / 2
    hit = tree.ray_cast(Vector((x, 0, -1)), Vector((0, 0, 1)))[0]
    # On one continuous skin the leg has no upper end: count it from the seat between the legs.
    hip = hit.z if hit else min(co[i].z for i in pieces[torso] if abs(co[i].x) < 0.01)
    arm = [i for k in pieces for i in pieces[k] if owner[i] in ("UpperArm", "Forearm") and side[i]]
    start = Vector((0.16, 0, 0.478))
    out = {"head_height": size[head][2] / H, "head_width": size[head][0] / H, "torso_height": size[torso][2] / H, "torso_per_head": size[torso][0] / size[head][0],
           "leg_visible": hip / H, "arm_length": max((co[i] - start).length for i in arm) / H, "foot_width": size[foot][0] / H,
           "eye_per_head": max(size[k][2] for k in eyes) / size[head][0],
           "muzzle_per_head": (max(b for _, b in spans) - min(a for a, _ in spans)) / size[head][0]}
    out = {k: round(v, 3) for k, v in out.items()}
    return {"standing_height": round(H * height, 3), **out, "out_of_range": [k for k, (a, b) in RATIOS.items() if not a <= out[k] <= b]}


def _middle(obj, co):
    """Centre of the stuffing: every closed piece as a solid, overlaps counted twice."""
    total, at = 0.0, Vector()
    for f in obj.data.polygons:
        a = co[f.vertices[0]]
        for i in range(1, len(f.vertices) - 1):
            b, c = co[f.vertices[i]], co[f.vertices[i + 1]]
            v = a.dot(b.cross(c)) / 6
            total, at = total + v, at + (a + b + c) * (v / 4)
    return at / total


def _jerk(obj, sc, n):
    """Change of speed across the loop point against the largest elsewhere in
    the loop: at or below 1, the restart is no more abrupt than the walk."""
    rows = []
    for f in range(n):
        sc.frame_set(1 + f)
        rows.append(_verts(obj))
    kick = [max((rows[(f + 1) % n][i] - 2 * rows[f][i] + rows[f - 1][i]).length for i in range(0, len(rows[0]), 7)) for f in range(n)]
    return max(kick[0], kick[-1]) / max(kick[1:-1]), max(kick)


def _worn(obj, skin):
    """Faces of what the toy wears, split into (all, the hanging ends)."""
    names, cloth, ends = [g.name for g in obj.vertex_groups], [], []
    mine = {i for f in skin for i in f}
    for f in obj.data.polygons:
        if f.vertices[0] in mine:
            continue
        bone = {names[max(obj.data.vertices[i].groups, key=lambda g: g.weight).group] for i in f.vertices}
        if bone <= {"Body", "Charm"}:
            cloth.append(tuple(f.vertices))
            if bone == {"Charm"}:
                ends.append(tuple(f.vertices))
    return cloth, ends


def _cuts(co, a, b):
    return len(BVHTree.FromPolygons(co, a).overlap(BVHTree.FromPolygons(co, b))) if a and b else 0


def check_rig(obj, arm):
    """Weights and rest pose, measured on the mesh."""
    names = [g.name for g in obj.vertex_groups]
    most, worst, root, loose = 0, 0.0, 0, 0
    for v in obj.data.vertices:
        w = [(names[g.group], g.weight) for g in v.groups if g.weight > 0]
        most, worst = max(most, len(w)), max(worst, abs(sum(x for _, x in w) - 1))
        root += any(n == "Root" for n, _ in w)
        loose += not w
    turned = max(abs(b.matrix_local.to_quaternion().rotation_difference(arm.data.bones["Root"].matrix_local.to_quaternion()).angle) for b in arm.data.bones)
    ok = most <= 4 and worst < 1e-4 and not root and not loose and turned < 1e-5 and arm.data.bones["Root"].head_local.length < 1e-6
    return {"ok": ok, "bones": len(arm.data.bones), "max_influences": most, "weight_error": round(worst, 6), "root_weighted": root,
            "unweighted": loose, "rest_turn": round(turned, 6),
            "arm_in_body": round(max(_depth([v.co for v in obj.data.vertices], _torso_faces(obj), _groups(obj).get(f"Forearm.{s}", [])) for s in "LR"), 4), "missing_bones": [n for n in names if n not in arm.data.bones]}


# Joints turned further than any clip turns them, to look for torn or pinched cloth.
EXTREMES = {
    "long stride": {"Thigh.L": ("X", -50), "Thigh.R": ("X", 40), "UpperArm.L": ("X", 45), "UpperArm.R": ("X", -45)},
    "high knee": {"Thigh.L": ("X", -60), "Shin.L": ("X", 80)},
    "arms up": {"UpperArm.L": ("Y", -75), "UpperArm.R": ("Y", 75), "Head": ("Y", 18)},
    "reaching": {"UpperArm.L": ("X", -85), "Forearm.L": ("X", -40), "UpperArm.R": ("X", 45), "Head": ("X", 20), "Tail": ("Z", 35)},
}


def pose(arm, turns):
    """Put the rig in one of EXTREMES; {} is the rest pose."""
    basis = arm.data.bones["Root"].matrix_local.to_3x3().to_quaternion()
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()
    for b, (axis, deg) in turns.items():
        arm.pose.bones[b].rotation_quaternion = basis.inverted() @ rot(globals()[axis], deg) @ basis
    bpy.context.view_layer.update()


def _skin(obj):
    """Faces of the largest connected sheet of cloth."""
    root = list(range(len(obj.data.vertices)))

    def find(i):
        while root[i] != i:
            root[i] = i = root[root[i]]
        return i

    for e in obj.data.edges:
        a, b = (find(i) for i in e.vertices)
        root[a] = b
    sheets = {}
    for f in obj.data.polygons:
        sheets.setdefault(find(f.vertices[0]), []).append(f.index)
    return max(sheets.values(), key=len)


def _rings(faces, n):
    """For every face, the verts within n rings of it."""
    touch, out = {}, [set(f) for f in faces]
    for k, f in enumerate(faces):
        for i in f:
            touch.setdefault(i, set()).update(f)
    for _ in range(n):
        out = [set().union(*(touch[i] for i in near)) for near in out]
    return out


def _crossings(co, faces, rings):
    """Pairs of faces of one skin that pass through each other. With wider
    rings, the inside of a bent knee (cloth folding on its neighbour) doesn't
    count and only a limb running into another part does."""
    tree = BVHTree.FromPolygons(co, faces)
    return [(a, b) for a, b in tree.overlap(tree) if a < b and not rings[a] & set(faces[b])]


def check_skin(obj, arm):
    """Is the toy one sewn skin, and does it bend like cloth? Measures the
    largest sheet: which limbs it holds, open edges, faces through each other
    at rest, the sharpest weight step along an edge, and with the joints turned
    to EXTREMES the longest stretch and the share of edges that double. A few
    short edges deep in an armpit or between the legs open up like a gusset;
    a wide band of doubled edges is torn-looking cloth."""
    faces = [tuple(obj.data.polygons[i].vertices) for i in _skin(obj)]
    mine, names = {i for f in faces for i in f}, [g.name for g in obj.vertex_groups]
    weight = {i: {names[g.group]: g.weight for g in obj.data.vertices[i].groups} for i in mine}
    main = {max(w, key=w.get) for w in weight.values()}
    limbs = {f"{b}.{s}" for b in ("Forearm", "Foot") for s in "LR"} | {"Body", "Head"}
    edges = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            edges[(min(a, b), max(a, b))] = edges.get((min(a, b), max(a, b)), 0) + 1
    step = max(sum(abs(weight[a].get(n, 0) - weight[b].get(n, 0)) for n in {*weight[a], *weight[b]}) / 2 for a, b in edges)
    arm.animation_data.action = None
    pose(arm, {})
    rest = _verts(obj)
    # Hair-short edges at a pole or a pit say nothing about the cloth.
    long = [(a, b, (rest[a] - rest[b]).length) for a, b in edges if (rest[a] - rest[b]).length > 0.012 * arm["lp_height"]]
    crossed, worst = len(_crossings(rest, faces, _rings(faces, 0))), {}
    for name, turns in EXTREMES.items():
        pose(arm, turns)
        co = _verts(obj)
        r = [(co[a] - co[b]).length / d for a, b, d in long]
        worst[name] = {"most": round(max(r), 2), "over_2x": round(sum(x > 2 for x in r) / len(r), 4)}
    pose(arm, {})
    whole, holes = limbs <= main, sum(n != 2 for n in edges.values())
    ok = not whole or (not holes and not crossed and step <= 0.6 and max(w["over_2x"] for w in worst.values()) <= 0.01)
    return {"ok": ok, "one_skin": whole, "faces": len(faces), "open_edges": holes, "crossed_at_rest": crossed, "weight_step": round(step, 2), "stretch": worst}


def check_clip(obj, arm, info, loops=3):
    """Play the clip and measure the loop seam, foot slide against the ground,
    how far a sole sinks, and how deep the mitts go into the body."""
    H, act, n = arm["lp_height"], bpy.data.actions[info["action"]], info["frames"]
    arm.animation_data.action = act
    sc = bpy.context.scene
    group, tpoly = _groups(obj), _torso_faces(obj)
    sole = {s: [i for i in group[f"Foot.{s}"] if obj.data.vertices[i].co.z < 0.002 * H] for s in "LR"}
    speed = info.get("speed", 0) / FPS
    track, sink, deepest, seam, first = {"L": [], "R": []}, 0.0, 0.0, 0.0, None
    before, roll, high = None, 0.0, []
    skin = [tuple(obj.data.polygons[i].vertices) for i in _skin(obj)]
    rings, hits = _rings(skin, 3), 0
    cloth, ends = _worn(obj, skin)
    arms = {i for b in ("UpperArm", "Forearm") for s in "LR" for i in group.get(f"{b}.{s}", [])}
    arms, scarf = [f for f in skin if set(f) <= arms], 0
    for f in range(n * loops + 1 if info["name"] == "Walk" else n + 1):
        sc.frame_set(1 + f % n if f < n * loops else 1 + n)
        co = _verts(obj)
        if f == 0:
            first = co
        if f in (n, n * loops):
            sc.frame_set(1 + n)
            seam = max(seam, max((a - b).length for a, b in zip(first, _verts(obj))))
        sink = min(sink, min(v.z for v in co))
        high.append((arm.matrix_world @ arm.pose.bones["Body"].head).z)
        for s in "LR" if before else "":  # rolling over heel and toe, the point that stays down must keep up with the ground
            i = min(sole[s], key=lambda i: co[i].z + before[i].z)
            if max(co[i].z, before[i].z) < 0.002 * H:
                roll = max(roll, math.hypot(co[i].x - before[i].x, co[i].y - before[i].y - speed))
        before = co
        if f < n:
            hits = max(hits, len(_crossings(co, skin, rings)))
            scarf = max(scarf, _cuts(co, ends, skin) + _cuts(co, cloth, arms))
        for s in "LR":
            low = min(co[i].z for i in sole[s])
            pts = [co[i] for i in sole[s]]
            flat = max(p.z for p in pts) < 0.004 * H
            mid = sum(pts, Vector()) / len(pts)
            track[s].append((f, flat, low, mid.y - speed * f, mid.x))
        deepest = max(deepest, _depth(co, tpoly, group["Forearm.L"] + group["Forearm.R"]))
    slide = 0.0
    for s in "LR":  # within each flat-footed stretch, how far the sole drifts over the ground
        run = []
        for f, flat, _, y, x in track[s] + [(0, False, 0, 0, 0)]:
            if flat:
                run.append((x, y))
            else:
                if len(run) > 1:
                    slide = max(slide, max(math.dist(a, b) for a in run for b in run))
                run = []
    # Weight transfer: while one foot carries the toy, how far the middle of its mass is from being over that sole.
    off, knees = [], []
    if info["name"] == "Walk":
        half = 0.5 * (max(obj.data.vertices[i].co.x for i in sole["L"]) - min(obj.data.vertices[i].co.x for i in sole["L"]))
        for f in range(n):
            sc.frame_set(1 + f)
            co, lows = _verts(obj), {s: track[s][f][2] for s in "LR"}
            knees.append([math.degrees(arm.pose.bones[f"Shin.{s}"].matrix_basis.to_quaternion().angle) for s in "LR"])
            if (lows["L"] > 0.008 * H) != (lows["R"] > 0.008 * H):
                s = "L" if lows["L"] < lows["R"] else "R"
                off.append(max(0.0, abs(_middle(obj, co).x - track[s][f][4]) - half) / H)
    walk = {}
    again, jolt = _jerk(obj, sc, n)
    if knees:
        snap = max(abs(knees[(f + 1) % n][k] - 2 * knees[f][k] + knees[f - 1][k]) for f in range(n) for k in (0, 1))
        walk = {"off_balance": round(max(off, default=0), 3), "off_balance_mid": round(min(off, default=0), 3), "seam_jerk": round(again, 2),
                "knee_bend": [round(min(map(min, knees))), round(max(map(max, knees)))], "knee_snap": round(snap)}
    bob = (max(high) - min(high)) / H
    lifted = {s: round(max(low for _, _, low, _, _ in track[s]), 3) for s in "LR"}
    sc.frame_set(1)
    ok = seam < 1e-3 * H and slide < 0.01 * H and sink > -0.01 * H and roll < 0.005 * H and deepest < 0.02 * H and info["leg_short"] < 0.003 * H and not hits and not scarf
    # A walk must also carry its weight, bob gently, never snap a knee straight and restart no harder than it moves.
    ok = ok and (not walk or (walk["off_balance"] < 0.05 and 0.01 <= bob <= 0.03 and walk["knee_snap"] <= 20 and walk["seam_jerk"] <= 1.05))
    return {"ok": ok, "clip": info["name"], "seconds": info["seconds"], "speed": info.get("speed"), "loop_seam": round(seam, 5),
            "foot_slide": round(slide, 4), "roll_slide_per_frame": round(roll, 4), "bob_of_height": round(bob, 4), "lowest_point": round(sink, 4), "mitt_in_body": round(deepest, 4), "foot_lift": lifted, "leg_short": info["leg_short"], "limb_hits": hits, "scarf_hits": scarf, "jolt": round(jolt / H, 4),
            **walk}


# ---- export ------------------------------------------------------------------


def export(obj, arm, clips, folder=None):
    """GLB and FBX of the bound toy, one of each per clip, and the clips as
    JSON (bone-local quaternion w x y z, plus Body's x y z in studs)."""
    game = obj.get("lp_game", "default")
    out = folder or os.path.join(config.EXPORTS_DIR, game)
    anim = os.path.join(config.REPO_ROOT, "exports", "anim", game)
    os.makedirs(out, exist_ok=True)
    os.makedirs(anim, exist_ok=True)
    view = bpy.context.view_layer
    for o in view.objects:
        o.select_set(o in (obj, arm))
    view.objects.active = arm
    files = []

    def write(path, action):
        arm.animation_data.action = action
        if action is None:
            for pb in arm.pose.bones:
                pb.matrix_basis = Matrix()
        bpy.context.scene.frame_set(1)
        bpy.ops.export_scene.gltf(
            filepath=path + ".glb", export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_skins=True,
            export_def_bones=False, export_all_influences=False, export_materials="EXPORT", export_image_format="NONE", export_cameras=False,
            export_lights=False, export_extras=False, export_animations=action is not None, export_animation_mode="ACTIVE_ACTIONS",
            export_frame_range=False, export_force_sampling=True, export_optimize_animation_size=False)
        files.append(path + ".glb")
        bpy.context.scene.frame_start, bpy.context.scene.frame_end = (1, int(action.frame_end)) if action else (1, 1)
        bpy.ops.export_scene.fbx(
            filepath=path + ".fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False,
            use_armature_deform_only=False, bake_anim=action is not None, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
            bake_anim_simplify_factor=0.0, path_mode="STRIP", mesh_smooth_type="OFF")
        files.append(path + ".fbx")

    write(os.path.join(out, obj.name), None)
    for c in clips:
        write(os.path.join(anim, f"{obj.name}_{c['name']}"), bpy.data.actions[c["action"]])
        with open(os.path.join(anim, f"{obj.name}_{c['name']}.json"), "w", encoding="utf-8") as f:
            json.dump({k: v for k, v in c.items() if k != "action"}, f, separators=(",", ":"))
    for o in (obj, arm):
        o.select_set(False)
    return files
