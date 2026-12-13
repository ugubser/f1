"""Terrain-following spectator banks and steel transmission towers."""

from itertools import pairwise

import studio as s
from events import enclosure
from trackside import Z, footing


def base(v, p, depth=0.12):
    q = p.copy()
    q.z = v.floor(p) - depth
    return q


def towers(v, route, cap, name):
    """Follow a mapped high-voltage line with tapered legs and sag between insulators."""
    terminals, feet = [], []
    ceramic = s.mat("Insulators", "acc4b9", 0.23)
    for j, point in enumerate(route):
        u = s.unit(route[min(j + 1, len(route) - 1)] - route[max(0, j - 1)])
        w = s.left(u)
        p = base(v, point)
        v.exclude(p, u, 10, 10)
        corners = [u + w, -u + w, -u - w, u - w]
        prev = [base(v, point + d * 3.75) for d in corners]
        for a in prev:
            s.box(a + Z * 0.21, 1.32, 1.32, 0.65, s.concrete, u)
        feet += prev
        for k in range(1, 12):
            ring = [p + d * (0.76 + 2.99 * (1 - min(k / 8, 1)) ** 1.42) + Z * (4.12 * k) for d in corners]
            for i, b in enumerate(ring):
                s.rod(prev[i], b, 0.101, cap, 5)
                s.rod(b, ring[i - 1], 0.064, cap, 4)
                s.rod(prev[i], ring[i - 1], 0.043, s.steel, 4)
                s.rod(prev[i - 1], b, 0.043, s.steel, 4)
            prev = ring
        tips = []
        for k, reach in enumerate((7.3, 6.6, 5.4)):
            center = p + Z * (31.5 + k * 6.3)
            for side in (-1, 1):
                end = center + w * (side * reach)
                for e in (1, -1):
                    a = center + u * (e * 0.76)
                    s.rod(a, end, 0.08, cap, 5)
                    s.rod(a + Z * 2.24, end, 0.076, cap, 5)
                s.rod(end, end - Z * 1.74, 0.116, ceramic, 6)
                tips.append(end - Z * 1.74)
        terminals.append(tips)
    footing(s.flush(name + " · transmission towers"), "pylons", feet)
    for left, right in pairwise(terminals):
        for a, b in zip(left, right):
            prev = a
            for k in range(1, 17):
                f = k / 16
                q = a.lerp(b, f) - Z * (0.12 * (a - b).length * f * (1 - f))
                s.rod(prev, q, 0.023, s.iron, 4)
                prev = q
    s.flush(name + " · suspended conductors")


def banks(v, a, b, side, rows, seam, flag, name, shift=4, *, width=17.6):
    """Follow the local hillside at each row. The width leaves access lanes."""
    for k in range(a, b, round(width + 3.7)):
        u = s.heading(k, 9) * -side
        n = s.left(u)
        c = v.road.roadside(k, side, shift)
        step = 1.04
        tests = [c + u * dx + n * y for dx in (-width / 2, 0, width / 2) for y in (0, rows * 0.5, rows * step)]
        if any(not v.road.outside(x, 1.8) or v.occupied(x, 1.01) for x in tests):
            continue
        v.exclude(c + n * (rows * 0.52), u, width, rows * step)
        places = []
        for i in range(rows):
            p = c + n * i * step
            heights = [v.floor(p + u * j * width / 4) for j in range(-2, 3)]
            p.z = max(max(heights) + 0.18, places[-1].z + 0.225 if places else -100)
            places.append(p)
            h = p.z - min(heights) + 0.62
            s.box(p - Z * h * 0.5, width, step, h, v.road.grass, u)
        frame = enclosure(s.flush(name + " enclosure"), c + n * ((rows - 1) * 0.52), u, width, rows * step)
        frame["support_layer"] = "seats"
        for p in places:
            v.crowd.row(p, u, width, 0.8, True)
        for d in (-1, 1):
            s.rod(
                places[0] + u * d * (width * 0.5) - Z * 0.19,
                places[-1] + u * d * (width * 0.5) - Z * 0.19,
                0.052,
                seam,
                5,
            )
        if k % 4 == 0:
            flag(places[-1] + u * 0.45 * width, u, k % 8 == 0)
        s.flush(name + " · bank edges")
