"""Moor the shared yachts using the local pier plan."""

from math import ceil

import studio as s
from trackside import Z, attribute


def boats(name):
    for j, (x, y, dx, dy, length) in enumerate(s.data["moorings"]):
        p = s.pt(x, y, -0.84)
        u = s.unit(s.pt(dx, dy))
        v = s.left(u)
        s.yacht(x, y, u, length)
        h = length / 40
        if length >= 35:
            # Folded radar fins and an awning above the sky lounge.
            top = p + u * length * 0.448 + Z * 10.47 * h
            s.box(top, length * 0.245, length * 0.121, 0.19, s.white, u)
            for side in (-1, 1):
                for end in (-1, 1):
                    q = top + length * (u * side * 0.107 + v * end * 0.048)
                    s.rod(q - Z * h * 2.25, q, 0.069, s.chrome, 5)
                s.box(top - Z * 0.125 + v * length * side * 0.054, length * 0.19, 0.084, 0.08, s.lamp, u)
        elif length <= 23 and j % 3 == 0:
            mast = p + u * length * 0.41
            tip = mast + Z * length * 1.14
            s.rod(mast + Z * 4 * h, tip, 0.114, s.white, 6, 0.038)
            s.rod(tip, p + u * length * 0.91 + Z * 3.4 * h, 0.018, s.steel, 4)
            s.rod(tip, p + u * length * 0.06 + Z * 3.4 * h, 0.018, s.steel, 4)
            s.rod(tip, tip + Z * 0.16, 0.092, s.lamp, 6)
        for side in (-1, 1):
            c = p + v * length * side * 0.078 + u * length * 0.096 + Z * 5.55 * h
            s.box(c, 0.22 * length, 0.095, 0.07, s.lamp, u)
        pivot = p + u * length * 0.46
        hull = s.flush(f"{name} · berth {j + 1:03d}")
        attribute(hull, [(pivot.x, -pivot.y)] * len(hull.data.vertices), "Yachts")


def pontoons(stone, fender):
    for tri in s.data["pier_decks"]:
        s.poly([s.pt(x, y, 0.014) for x, y in reversed(tri)], s.cedar)
    for ring in s.data["piers"]:
        for a, b in zip(ring, ring[1:]):
            p, q = s.pt(*a), s.pt(*b)
            s.panel(p - Z * 1.09, q - Z * 1.09, 1.11, s.steel)
            if (p - q).length < 3.58:
                continue
            s.rod(p + Z * 0.052, q + Z * 0.052, 0.081, stone, 5)
            if (p - q).length >= 11:
                count = ceil((p - q).length / 16.45)
                for j in range(count):
                    c = p.lerp(q, (j + 0.5) / count)
                    s.rod(c - Z * 1.46, c + Z * 0.98, 0.132, fender, 7)
                    s.rod(c + Z * 0.96, c + Z * 1.14, 0.148, s.lamp, 7)
    s.flush("Finger piers · floats and bollards")
