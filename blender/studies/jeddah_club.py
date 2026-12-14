"""The two track-spanning hospitality buildings at the first chicane."""

from math import ceil, cos, pi, sin

import studio as s
from jeddah_paddock import ALLOY, COVE, FRAME
from trackside import Z, footing

BRONZE = s.mat("Passage · satin bronze", "99795d", 0.42, 0.41)
STONE = s.mat("Passage · warm travertine", "664e44", grain=4)
LENS = s.neon("Spectrum · balcony lighting", "ffd9ac", 3.8)
BRASS = s.mat("Passage · balustrade", "9f8c75", 0.34, 0.64)


def rectangle(c, u, width, depth, r):
    """Light strips and the glazing have a shared radius at the four corners."""
    v = s.left(u)
    points = []
    for j, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        p = c + u * (width / 2 - r) * a + v * (depth / 2 - r) * b
        for k in range(9):
            t = (j + k / 8) * pi / 2
            points.append(p + (u * cos(t) + v * sin(t)) * r)
    return points


def shell(path, h, thickness, mat):
    s.solid([p + Z * h for p in path], [p + Z * (h + thickness) for p in path], mat)


def band(path, z, height, mat):
    for a, b in s.ring(path):
        s.panel(a + Z * z, b + Z * z, height, mat)


def terrace(v, c, u, width, depth, *, bridge=False, levels=2):
    r = min(4.25, depth * 0.28, width * 0.28)
    outside = rectangle(c, u, width, depth, r)
    rail = rectangle(c, u, width - 0.44, depth - 0.44, r - 0.21)
    inset = rectangle(c, u, width - 3.7, depth - 3.7, r - 1.11)
    v.exclude(c, u, width, depth)
    if not bridge:
        shell(rail, -1.83, 9.28, STONE)
        for z in (1.7, 3.73, 5.91):
            band(outside, z, 0.137, LENS)
            band(outside, z + 0.137, 0.21, BRONZE)
    else:
        shell(rail, 6.86, 0.63, BRONZE)
        for i in range(round(width / 4)):
            p = c + u * (i * 4 + 2 - width / 2) + Z * 6.804
            s.box(p, 0.164, depth - 2.92, 0.144, COVE, u)
            s.box(p + u * 0.29, 0.29, depth - 2.92, 0.16, FRAME, u)
    for level in range(levels + 1 if levels else 0):
        z = 7.3 + 4.83 * level
        shell(outside, z, 0.417, BRONZE)
        band(outside, z + 0.427, 0.133, LENS)
        if level == levels:
            shell(rail, z + 0.52, 0.15, s.stone)
            # Narrow rooftop lounge, with illuminated edging visible from
            # the pit bridge and the far side of the chicane.
            if bridge:
                for d in (-1, 1):
                    edge = c + s.left(u) * (d * (depth / 2 - 1.2))
                    s.box(edge + Z * (z + 1.28), width - 8.41, 0.13, 1.26, s.nightglass, u)
                    s.box(edge + Z * (z + 1.93), width - 8.33, 0.17, 0.067, LENS, u)
                    v.crowd.row(
                        edge - s.left(u) * d * 0.84 + Z * (z + 0.67),
                        -u * d,
                        width - 13,
                        0.61,
                        True,
                        "balconies",
                    )
                for j in range(-3, 4):
                    p = c + u * j * 10.7
                    for d in (-1, 1):
                        s.box(p + u * 4.23 * d + Z * (z + 1.62), 0.24, 4.44, 1.89, FRAME, u)
                    s.box(p + Z * (z + 2.67), 9.31, 5.15, 0.33, s.iron, u)
                    s.box(p + Z * (z + 2.51), 9.36, 5.17, 0.053, COVE, u)
            break
        band(rail, z + 0.33, 1.28, s.glass)
        band(rail, z + 1.62, 0.069, BRASS)
        shell(inset, z + 0.34, 4.74, s.nightglass)
        for a, b in s.ring(inset):
            n = ceil((b - a).length / 2.63)
            face = s.unit(b - a)
            for j in range(n):
                p = a.lerp(b, j / n)
                s.rod(p + Z * (z + 0.37), p + Z * (z + 4.85), 0.097, BRASS, 6)
                m = s.rooms[0] if (n + level + 2 * j) % 9 < 2 else s.glasses[0]
                if n > 1:
                    s.box(
                        p + face * ((b - a).length / (2 * n)) - s.left(face) * 0.02 + Z * (z + 2.66),
                        (b - a).length / n - 0.186,
                        0.082,
                        3.76,
                        m,
                        face,
                    )
        for a, b in s.ring(rail):
            n = ceil((b - a).length / 3.51)
            for j in range(n):
                p = a.lerp(b, j / n)
                s.rod(p + Z * (z + 0.35), p + Z * (z + 1.64), 0.042, BRASS, 5)
    deck = s.flush("Hospitality · ribbon windows and illuminated soffits")
    if bridge:
        deck["support_layer"] = "balconies"


def video(v, lights, p, u, w, base=6.2):
    """Square, four-sided video towers shared by neighbouring straights."""
    p.z = v.floor(p) - 0.17
    v.exclude(p, u, w + 1, w + 1)
    c = p + Z * (base + w * 0.28)
    axes = [u, s.left(u), -u, -s.left(u)]
    legs = [p + (a - s.left(a)) * w * 0.31 for a in axes]
    for a, b in s.ring(legs):
        s.rod(a, a + Z * (base + 0.17), 0.14, s.iron)
        for j in range(3):
            k = j * base / 3
            s.rod(a + Z * k, b + Z * (k + base / 3), 0.053, s.steel, 5)
            s.rod(b + Z * k, a + Z * (k + base / 3), 0.053, s.steel, 5)
    s.box(p + Z * 0.66, w * 0.83, w * 0.83, 1.62, s.iron, u)
    s.box(c, w, w, w * 0.56, s.black, u)
    for a in axes:
        edge = c - s.left(a) * (w * 0.5 + 0.048)
        v.graphics.panel(edge, a, w - 0.24, w * 0.56 - 0.37, "video")
        for k in (-1, 1):
            s.box(edge + Z * (k * (w * 0.28 - 0.087)), w, 0.12, 0.123, ALLOY, a)
    lights.pool(c + Z * (w * 0.27), 2.36, 22, (0.63, 0.53, 1), size=w)
    footing(s.flush("LED cube · superstructure"), "display footings", [p])


def build(v, lights):
    s.group("05   /   Jeddah Club")
    # The footprint of the south building ends west of the start straight,
    # above the pit exit. The northern one spans BOTH runs of the track.
    for key in ("1257884698", "1257884705"):
        corners = [s.pt(*p) for p in s.data["landmarks"][key]]
        a, b = (corners[0], corners[6]) if key == "1257884698" else (corners[0], corners[4])
        u = s.unit(b - a)
        c = (a + b) / 2 + s.left(u) * 10.91
        terrace(v, c, u, (b - a).length, 21.82, bridge=True)
        for j in range(-2, 3):
            lights.pool(c + u * j * 19 + Z * 6.46, 4.93, 18, (0.94, 0.9, 0.86), size=11)
    # Crossings land on solid cores, separated by service passages.
    for x, y, w, d, angle, levels in [
        (-203, -294, 22, 20, 0.074, 0),
        (-137, -299, 26, 20, 0.074, 0),
        (-217, -521, 12, 19, 0, 0),
        (-168, -521, 13, 18, 0, 0),
        (-253, -521, 12, 19, 0, 0),
        (-223, -473, 12, 86, -0.134, 1),
        (-158.6, -489, 70, 20, 1.86, 2),
        (-131, -456, 42, 15, 0.27, 2),
        (-262.1, -468, 68, 14, 1.332, 1),
        (-280, -402, 51, 25, 1.34, 2),
    ]:
        terrace(v, s.pt(x, y), s.az(angle), w, d, levels=levels)
    video(v, lights, s.pt(-178, -442), s.az(0.65), 11.8, 6.5)
    for x, y in ((-190, -428), (-148, -431), (-233, -445), (-213, -478), (-228, -544)):
        lights.pool(s.pt(x, y, 10), 3.61, 25, (1, 0.67, 0.41), size=10)
