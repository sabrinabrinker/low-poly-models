"""Wooden crate: beveled box with a darker frame on every edge."""


def build(lp, p, seed, size=4.0, plank_color="wood", frame_color="wood_dark"):
    s = size
    t = s * 0.1  # frame thickness
    p.box(size=(s - t, s - t, s - t), at=(0, 0, t / 2), color=plank_color)
    # Frame: 4 vertical posts and 8 horizontal rails.
    h = s / 2 - t / 2
    for x in (-h, h):
        for y in (-h, h):
            p.box(size=(t, t, s), at=(x, y, 0), color=frame_color)
    for z in (0, s - t):
        for y in (-h, h):
            p.box(size=(s, t, t), at=(0, y, z), color=frame_color)
        for x in (-h, h):
            p.box(size=(t, s - 2 * t, t), at=(x, 0, z), color=frame_color)
