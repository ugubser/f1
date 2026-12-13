"""Continuous graded viaducts on an irregular landscape."""

from itertools import pairwise
from math import ceil

import studio as s
from trackside import Z, footing


def crossing(v, name, path, width, *, depth=1.2, piers=(), rail=s.steel, lanes=0, lights=False):
    """Sections meet on the bisector at each control. Pier indices denote bent centres."""
    spine = [s.pt(*p) for p in path]
    last = len(spine) - 1
    fwd = [s.unit(spine[min(i + 1, last)] - spine[max(i - 1, 0)]) for i in range(last + 1)]
    side = [s.left(u) for u in fwd]

    def ribbon(i, x, w, h, d, m):
        row = [spine[j] + side[j] * y + Z * h for j, y in [(i, x), (i + 1, x), (i + 1, x + w), (i, x + w)]]
        s.solid([p - Z * d for p in row], row, m)

    for i in range(last):
        a, b = spine[i : i + 2]
        v.exclude((a + b) * 0.5, s.unit(b - a), (a - b).length + 0.5, width + 0.65)
        ribbon(i, -width * 0.5, width, 0, depth, s.concrete)
        ribbon(i, -width * 0.44, width * 0.88, 0.043, 0.051, s.paving)
        for d in (-1, 1):
            x = d * (width * 0.5 - 0.21)
            ribbon(i, x - 0.18, 0.36, 0.57, 0.72, s.concrete)
            ribbon(i, x - 0.07, 0.14, 1.32, 0.105, rail)
            ribbon(i, x - 0.051, 0.102, 0.98, 0.09, rail)
            p = a + side[i] * x
            q = b + side[i + 1] * x
            count = ceil((q - p).length / 3.4)
            for j in range(count):
                leg = p.lerp(q, j / count)
                s.rod(leg + Z * 0.51, leg + Z * 1.32, 0.053, rail, 4)
                if lights and d == 1 and j % 12 == 0:
                    lamp = leg + Z * 8
                    s.rod(leg, lamp, 0.082, s.steel, 5)
                    s.rod(lamp, lamp - side[i] * 1.8 + Z * 0.6, 0.063, s.steel, 5)
                    s.box(lamp - side[i] * 2 + Z * 0.56, 0.42, 1.13, 0.23, rail, fwd[i])
        for k in range(1, lanes):
            ribbon(i, (k / lanes - 0.5) * width * 0.78, 0.143, 0.06, 0.034, s.white)
    s.flush(name + " · roadway and rails")
    feet = []
    for j in piers:
        p = spine[j] - Z * depth
        s.box(p - Z * 0.42, 3.2, width - 0.5, 1, s.concrete, fwd[j])
        for sign in (-1, 1):
            q = p + side[j] * (width * 0.31 * sign)
            foot = q.copy()
            foot.z = v.floor(q) - 0.155
            length = q.z - foot.z
            if length < 0.45:
                continue
            s.box((foot + q) * 0.5, 2.58, width * 0.16, length, s.concrete, fwd[j])
            s.box(foot + Z * 0.64, 3.88, width * 0.23, 1.42, s.stone, fwd[j])
            feet.append(foot)
    if feet:
        footing(s.flush(name + " · piers"), "viaduct piers", feet)
    return spine


def truss(a, b, width, rise, material, *, spacing=11.0, thickness=0.33):
    """An open steel truss with independently shaped upper chords on both sides."""
    u = s.unit(b - a)
    w = s.left(u)
    panels = ceil((b - a).length / spacing)
    for d in [-1, 1]:
        nodes = []
        for i in range(panels + 1):
            t = i / panels
            p = a.lerp(b, t) + w * d * width * 0.5
            q = p + Z * rise(t)
            nodes.append((p, q))
            s.rod(p, q, thickness, material, 5)
            if d == 1 and i % 2 == 0:
                s.rod(q, q - w * width, thickness, material, 5)
        for (p, q), (r, t) in pairwise(nodes):
            for c, e, scale in [(p, r, 1), (q, t, 1), (p, t, 0.68), (q, r, 0.68)]:
                s.rod(c, e, thickness * scale, material, 5)
