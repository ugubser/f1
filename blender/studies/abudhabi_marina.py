"""Race-week moorings, harbour master's tower and the two club pavilions."""

from math import ceil, cos, sin, tau

import studio as s
from trackside import Z, attribute

QUAY = s.mat("Quay · limestone", "bcaf9e", grain=3)
FENDER = s.mat("Fenders · rubber", "333137")
ICE = s.neon("Spectrum · promenade", "66b8fa", 1.24)
TINT = s.mat("Glazing · marina", "246b79", 0.19, 0.36)
PVC = s.mat("Club · roof", "eceae5", 0.45)


def seawall(lights):
    for row in s.data["quays"]:
        for a, b in zip(row, row[1:]):
            p, q = s.pt(*a, 0.52), s.pt(*b, 0.52)
            length = (p - q).length
            u = s.unit(q - p)
            s.span(p - Z * 1.67, q - Z * 1.67, 0.52, 3.34, QUAY)
            s.span(p, q, 0.66, 0.13, s.ivory)
            if length > 3.5:
                s.rod(p - Z * 0.24, q - Z * 0.24, 0.069, ICE, 5)
                count = ceil(length / 3.65)
                for j in range(count):
                    z = p.lerp(q, (j + 0.5) / count)
                    s.rod(z, z + Z * 1.09, 0.042, s.steel, 5)
                    if j % 5 == 0:
                        s.box(z - Z * 1.01, 0.43, 0.83, 1.65, FENDER, u)
                for height in (0.59, 1.09):
                    s.rod(p + Z * height, q + Z * height, 0.048, s.chrome, 4)
    s.flush("Basins · limestone walls and promenade")
    for tri in s.data["pier_decks"]:
        s.poly([s.pt(x, y, 0.014) for x, y in reversed(tri)], s.cedar)
    for ring in s.data["piers"]:
        for a, b in zip(ring, ring[1:]):
            p, q = s.pt(*a), s.pt(*b)
            s.panel(p - Z * 1.09, q - Z * 1.09, 1.11, s.steel)
            if (p - q).length < 3.58:
                continue
            s.rod(p + Z * 0.052, q + Z * 0.052, 0.081, QUAY, 5)
            if (p - q).length >= 11:
                count = ceil((p - q).length / 16.45)
                for j in range(count):
                    c = p.lerp(q, (j + 0.5) / count)
                    s.rod(c - Z * 1.46, c + Z * 0.98, 0.132, FENDER, 7)
                    s.rod(c + Z * 0.96, c + Z * 1.14, 0.148, s.lamp, 7)
    s.flush("Finger piers · floats and bollards")
    for x, y in [
        (47, 428),
        (149, 534),
        (263, 523),
        (227, 383),
        (331, 341),
        (285, 219),
        (195, 135),
        (84, 157),
    ]:
        lights.pool(s.pt(x, y, 15), 4.63, 58, (0.555, 0.695, 1), size=29)


def boats():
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
        hull = s.flush(f"Yas · berth {j + 1:03d}")
        attribute(hull, [(pivot.x, -pivot.y)] * len(hull.data.vertices), "Yachts")


def pavilion(v, lights, center, angle, rx, ry):
    u = s.az(angle)
    w = s.left(u)
    v.exclude(center, u, rx * 2.14, ry * 2.14)

    def cap(t, r):
        z = 13.91 + 4.03 * sin(3 * t + 1.31) * r**2 + 1.66 * cos(2 * t) * r**3
        return center + r * (u * rx * 1.17 * cos(t) + w * ry * 1.09 * sin(t)) + Z * z

    for i in range(72):
        t, a = tau * i / 72, tau * (i + 1) / 72
        p = center + u * rx * cos(t) + w * ry * sin(t)
        q = center + u * rx * cos(a) + w * ry * sin(a)
        s.panel(p - Z * 2, q - Z * 2, 10, TINT if i % 5 else s.rooms[1])
        s.rod(p, p + Z * 8, 0.124, s.white, 5)
        s.rod(p + Z * 4.3, q + Z * 4.3, 0.22, s.ivory, 5)
        s.rod(p + Z * 8, cap(t, 0.88), 0.13, PVC, 5)
        s.rod(cap(t, 1), cap(a, 1), 0.31, PVC, 5)
        if i % 3 == 0:
            s.rod(center + Z * 6.55, cap(t, 1), 0.115, s.chrome, 5)
        s.poly([cap(t, 0), cap(t, 0.1), cap(a, 0.1)], PVC)
        for j in range(1, 10):
            s.poly([cap(t, j / 10), cap(t, (j + 1) / 10), cap(a, (j + 1) / 10), cap(a, j / 10)], PVC)
    lights.pool(center + Z * 28, 13.77, 76, (1, 0.815, 0.648), size=22)


def club(v, lights):
    # The harbour master's smaller flared tower is on the restaurant
    # quay, separate from the rostrum in the axis of the pit straight.
    c = s.pt(406, 316)
    for base, top, r0, r1, mat in [
        (0, 14, 6.4, 5.1, QUAY),
        (14, 25, 5.1, 7.31, PVC),
        (25, 32, 7.34, 9.24, TINT),
        (32, 33, 9.27, 9.53, s.white),
        (33, 36, 9.53, 10.19, s.nightglass),
        (36, 37, 10.21, 10.3, s.ivory),
    ]:
        s.rod(c + Z * base, c + Z * top, r0, mat, 36, r1)
    for i in range(26):
        u = s.az(i * tau / 26)
        s.rod(c + u * 7.42 + Z * 25, c + u * 10.18 + Z * 36, 0.075, s.steel, 4)
    for center, angle, rx, ry in [(s.pt(389, 327), 0.41, 20, 44), (s.pt(416, 429), -0.23, 23, 39)]:
        pavilion(v, lights, center, angle, rx, ry)
    s.flush("Harbour control and twin pavilions")


def build(v, lights):
    s.group("06   /   Yas Marina")
    seawall(lights)
    boats()
    club(v, lights)
