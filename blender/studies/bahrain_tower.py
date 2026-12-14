"""The stepped cylinder, seven display rings and cable stays beside Sakhir T10."""

from math import cos, pi, sin, tau

import studio as s
from trackside import Z, attribute, footing

IVORY = s.mat("Sakhir · porcelain", "f7f2e3", 0.36, 0.14)
WHITE = s.mat("Sakhir · coated metal", "d9d8ce", 0.31, 0.43)
SILVER = s.mat("Sakhir · alloy", "a5aeb0", 0.28, 0.66)
DARK = s.mat("Sakhir · louvres", "35373f", 0.36, 0.15)
TINT = s.mat("Glazing · charcoal", "202437", 0.21, 0.48)
GOLD = s.neon("Spectrum · honey", "f2b457", 2.29)
COOL = s.neon("Spectrum · ice", "f7f5ff", 3.22)
RED = s.mat("Sakhir · flag", "ce142e")
FABRIC = s.mat("Sakhir · tensile cloth", "f2e7cf", 0.71, 0.03, 0.16)
BANDS = [s.neon("Sakhir LED · " + c, c, 2.17) for c in ("139cdc", "e5f6ff", "3474f9", "274e9f", "e61638")]


def flag(top, h=2.3):
    # Five white points and the 3:5 proportions of the Bahraini flag.
    u = s.unit(s.pt(0.8, 0.59))
    coords = []
    for j in range(10):
        for i in range(8):
            face = []
            for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                seam = 0.264 + 0.132 * (y % 2)
                a = 0 if x == 0 else seam + (x - 1) * (1 - seam) / 7
                b = y / 10
                sway = 0.16 * a * sin(7.8 * a + 0.67 * b)
                face.append(top + h * (u * a * 5 / 3 + s.left(u) * sway - Z * (b + 0.082 * a)))
                coords.append((a, b))
            s.poly(face, IVORY if i == 0 else RED)
    attribute(s.flush("Bahrain · five-point ensign"), coords, "Flags")


def tent(c, u, width, depth, rise, cloth=FABRIC, *, cables=True):
    """Radial gores with a dipped hem and raised cap. Also used over the suites."""
    w = s.left(u)
    peak = c + Z * rise
    corners = [
        c + u * (a * width) + w * (b * depth) for a, b in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    ]
    for a, b in s.ring(corners):
        prev = None
        for j in range(7):
            d = j / 6
            p = a.lerp(b, d) - Z * (sin(pi * d) * rise * 0.164)
            row = [peak.lerp(p, i / 6) - Z * sin(pi * i / 6) * rise * 0.266 for i in range(7)]
            if prev:
                s.poly([peak, prev[1], row[1]], cloth)
                for i in range(1, 6):
                    s.poly([prev[i], prev[i + 1], row[i + 1], row[i]], cloth)
                if cables:
                    s.rod(prev[-1], row[-1], 0.049, WHITE, 4)
            prev = row
        if cables:
            s.rod(a, peak - Z * 0.23, 0.055, SILVER, 5)
    s.rod(peak - Z * 0.8, peak + Z * 0.47, 0.071, WHITE, 6, 0.04)
    return peak


def crown(c):
    # High and low points alternate around the rim. A second ring of posts
    # carries the tall pinnacles, leaving an opening around the flagstaff.
    count = 12

    def at(t, r, h):
        return c + s.az(t * tau / count) * r + Z * h

    def roof(t, r):
        peak = (0.5 + 0.5 * cos(tau * t)) ** 2.7
        h = 1.25 + 0.72 * r + peak * (0.84 + 3.94 * sin(pi * r)) - 0.71 * sin(pi * r)
        return at(t, 3.4 + r * 14.6, h)

    s.rod(c - Z * 0.46, c + Z * 0.09, 16.63, DARK, 72)
    for j in range(count):
        tip = roof(j, 0.55)
        s.rod(at(j, 11, 0), tip + Z * 4.53, 0.168, WHITE, 7, 0.067)
        s.rod(tip - Z * 0.12, tip + Z * 0.64, 0.39, IVORY, 10, 0.14)
        s.rod(at(j, 15.62, 0), roof(j + 0.5, 1), 0.089, WHITE, 6)
        for side in (-0.5, 0.5):
            s.rod(tip, roof(j + side, 1), 0.049, SILVER, 5)
            s.rod(at(j, 11, 0), roof(j + side, 1), 0.075, WHITE, 5)
        low = roof(j + 0.5, 1)
        s.box(low + Z * 0.17, 0.22, 0.33, 0.31, COOL)
        for k in range(10):
            t = j + k * 0.1
            for i in range(8):
                a, b = i / 8, (i + 1) / 8
                s.poly([roof(t, a), roof(t, b), roof(t + 0.1, b), roof(t + 0.1, a)], FABRIC)
            s.rod(roof(t, 1), roof(t + 0.1, 1), 0.07, IVORY, 5)
    s.rod(c, c + Z * 13, 0.172, WHITE, 9, 0.073)
    s.flush("Sakhir Tower · twelve fabric peaks and terrace")
    flag(c + Z * 12.96, 3.94)


def entrance(v, c, lights):
    """Double peaked canopy over the west arrival court."""
    u = s.unit(s.pt(0.38, 0.925))
    w = s.left(u)
    root = c - w * 23
    center = root + Z * 6.4
    feet = []
    for side in (-1, 1):
        p = center + u * side * 5.93
        tent(p, u, 11.86, 14.3, 5.41)
        for t in (-1, 1):
            upper = p + w * t * 7.15 + u * side * 5.89
            lower = upper - w * t * 1.45 - u * side * 1.7
            lower.z = v.floor(lower) - 0.17
            s.rod(lower, upper, 0.178, IVORY, 7, 0.104)
            feet.append(lower)
        lights.pool(p - Z * 1.78, 3.43, 14.1, (1.0, 0.76, 0.47), size=6.4)
    v.exclude(root, u, 26, 15)
    footing(s.flush("Sakhir Tower · porte cochère"), "canopy supports", feet)
    for d in (-1, 1):
        end = root - u * 15 * d - w * 2
        s.box(end + Z * 0.32, 1.86, 1.02, 1.08, s.concrete, u)
        s.rod(end + Z * 0.5, end + Z * 10, 0.11, WHITE, 7, 0.06)
        s.flush("Forecourt · mast")
        flag(end + Z * 9.96, 1.94)


def build(v, lights):
    s.group("03   /   Sakhir Tower")
    outline = [s.pt(*p) for p in s.data["landmarks"]["187123438"][:-1]]
    c = (min(p.x for p in outline) + max(p.x for p in outline)) / 2
    y = (min(p.y for p in outline) + max(p.y for p in outline)) / 2
    c = s.pt(c, -y)
    c.z = v.floor(c) + 0.31
    v.exclude(c, s.X, 41.25, 41.25)
    s.scene["sakhir_tower"] = [c.x, c.z, -c.y]
    n = 84

    def at(j, radius, height):
        return c + s.az(tau * j / n) * radius + Z * height

    legs = []
    for i in range(n):
        p = at(i, 14.83, 0)
        p.z = v.floor(p) - 0.17
        legs.append(p)
    s.solid(legs, [at(i, 14.83, 5.21) for i in range(n)], WHITE)
    for i in range(n):
        u = at(i, 14.85, 0)
        s.rod(legs[i], u + Z * 5.23, 0.034, DARK, 4)
        if 29 <= i <= 43:
            s.poly(
                [at(i, 14.95, 0.12), at(i + 1, 14.95, 0.12), at(i + 1, 14.95, 4.39), at(i, 14.95, 4.39)], TINT
            )
            s.rod(at(i, 15, 0), at(i, 15, 4.6), 0.099, WHITE, 5)
        s.rod(at(i, 14.83, 4.36), at(i, 18.05, 5.22), 0.086, SILVER, 5)
    s.rod(c + Z * 5.14, c + Z * 5.49, 18.1, WHITE, n)
    footing(s.flush("Sakhir Tower · entrance drum"), "tower footings", legs)

    for j in range(7):
        z = 5.45 + j * 4.44
        # The glass follows a shallower slope than the cantilevered sunshades.
        radius = 13.93 + j * 0.45
        rim = radius + 2.53
        s.rod(c + Z * z, c + Z * (z + 0.21), rim - 0.13, DARK, n)
        s.rod(c + Z * (z + 4.15), c + Z * (z + 4.42), rim, WHITE, n)
        for k in range(n):

            def strip(r, a, b, m, slope=0):
                s.poly(
                    [
                        at(k, r, z + a),
                        at(k + 1, r, z + a),
                        at(k + 1, r + slope, z + b),
                        at(k, r + slope, z + b),
                    ],
                    m,
                )

            hue = TINT if s.uniform(0, 1) < 0.94 else s.choice([s.glass, s.nightglass, s.steel])
            strip(radius, 0.19, 4.16, hue, 0.38)
            s.rod(at(k, radius, 0.18 + z), at(k, radius + 0.39, 4.21 + z), 0.069, SILVER, 5)
            strip(radius + 0.19, 1.24, 1.31, SILVER)
            strip(radius + 0.34, 3.15, 3.23, WHITE)
            if k % 3 == 1:
                s.rod(at(k, radius + 0.13, z + 3.47), at(k, rim - 0.1, z + 4.15), 0.083, SILVER, 5)
                s.rod(at(k, rim - 0.36, z + 0.16), at(k, rim - 0.36, z + 1.51), 0.048, WHITE, 4)
            strip(rim - 0.36, 1.39, 1.48, SILVER)
            for i in range(4):
                strip(rim - 0.05, 2.74 + i * 0.133, 2.811 + i * 0.133, DARK)
            strip(rim, 3.29, 4.37, BANDS[(k // 4 + j) % 4])
            strip(rim + 0.02, 3.8, 3.832, DARK)
        obj = s.flush("Sakhir Tower · gallery " + str(j + 1))
        obj["ribbon_panels"] = n
    terrace = c + Z * 36.53
    crown(terrace)
    for j in range(5):
        u = s.az(tau * j / 5)
        lights.pool(terrace + u * 11 + Z * 0.94, 3.1, 16.7, (0.26, 0.45, 1), size=7)
        lights.pool(c + u * 18 + Z * 14.2, 4.2, 19.4, (0.26, 0.56, 1), size=7)
    entrance(v, c, lights)
