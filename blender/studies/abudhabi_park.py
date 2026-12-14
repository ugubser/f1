"""The glass funnel, three-winged red canopy and skyline above the North stand."""

from math import pi

import studio as s
from abudhabi_paddock import BONE, CABLE, DARK, GREEN, IVORY, LED, TINT
from trackside import Z, footing

RED = s.mat("Fiorano · lacquer", "ca101a", 0.25, 0.36)
LIP = s.neon("Spectrum · leading edge", "ee1716", 1.05)
GOLD = s.mat("Fiorano · ochre", "f7d421")
RAIL = s.mat("Flying Aces · track", "762316", 0.54, 0.37)


def funnel(center, ring):
    # A trumpet of sloping glass, tied diagonally back to the rim.
    nave = [(p - center).normalized() for p in ring]
    row = [center + u * 8.5 for u in nave]
    for j in range(1, 16):
        t = j / 15
        outer = [center + u * (8.5 + 41.5 * t**2.65) + Z * (48 * (1 - (1 - t) ** 1.78)) for u in nave]
        for (a, b), (c, d) in zip(s.ring(row), s.ring(outer)):
            s.poly([a, b, d, c], TINT)
            s.rod(a, d, 0.098, CABLE, 5)
            s.rod(b, c, 0.098, CABLE, 5)
            s.rod(c, d, 0.115, IVORY if j in (7, 15) else BONE, 5)
        row = outer
    # The vertical return of Turbo Track through the opening.
    p = center + s.pt(-7.4, -4.01)
    s.rod(p - Z * 2, p + Z * 64, 1.24, RED, 9, 0.73)
    s.rod(p + Z * 64, p + Z * 64.65, 0.61, LIP, 6)
    s.flush("Ferrari World · funnel and spike")


def colors(center):
    # Original yellow field and tricolour. No borrowed badge art.
    f = s.unit(s.pt(-0.296, 0.955))
    u = s.left(f)

    def panel(x, y):
        d = 136 + y
        return center + u * x + f * d + Z * (48.46 - 42 * ((d - 88) / 353) ** 1.59)

    for i in range(14):
        t = i / 14
        a, b = t * 51 - 26, (t + 1 / 14) * 51 - 26
        w = 22 * (1 - t**3)
        r = 22 * (1 - (t + 1 / 14) ** 3)
        mat = [GREEN, BONE, RED][i] if i < 3 else GOLD
        points = [panel(-w, a), panel(w, a), panel(r, b)]
        if r > 0:
            points.append(panel(-r, b))
        s.poly(points, mat)
        for side in (-1, 1):
            s.rod(panel(w * side, a), panel(r * side, b), 0.72, DARK, 5)
    s.flush("Ferrari World · racing colours")


def park(v, lights):
    s.group("07   /   Northern skyline")
    data = s.data["canopy"]
    center = s.pt(*data["center"])
    rim = [s.pt(*p) for p in data["rim"]]
    for panel in data["panels"]:
        points = [s.pt(*p) for p in panel]
        if (points[1] - points[0]).cross(points[2] - points[0]).z < 0:
            points.reverse()
        s.poly(points, RED)
    feet = []
    for i, (p, q) in enumerate(s.ring(rim)):
        # White aluminium returns, charcoal soffits and glowing thin lips.
        p0 = p - Z * min(3.1, p.z * 0.21)
        q0 = q - Z * min(3.1, q.z * 0.21)
        s.poly([p, q, q0, p0], BONE)
        s.rod(p, q, 0.43, LIP, 5)
        a, b = p0.lerp(center, 0.068), q0.lerp(center, 0.068)
        s.poly([p0, q0, b, a], DARK)
        if i % 6 == 0 and (p - center).xy.length < 330:
            right = a.lerp(center, 0.054)
            right.z = v.floor(right) - 0.25
            if a.z > right.z + 2:
                s.rod(right, a, 0.72, CABLE, 7, 0.32)
                feet.append(right)
    footing(s.flush("Ferrari World · three red wings"), "roof piers", feet)
    for j in range(90):
        a, b = [center + s.az(i * 2 * pi / 90) * 138 for i in [j, j + 1]]
        s.poly([a - Z * 5, b - Z * 5, b + Z * 38, a + Z * 38], TINT)
        s.rod(a - Z * 3, a + Z * 38, 0.48, CABLE, 5)
        for h in (4, 12, 22):
            s.rod(a + Z * h, b + Z * h, 0.18, LED if h == 12 else CABLE, 5)
    s.flush("Ferrari World · curved curtain wall")
    funnel(center, [s.pt(*p) for p in data["opening"]])
    colors(center)
    for j in range(12):
        p = center + s.az(j * pi / 6) * 188 + Z * 76
        lights.pool(p, 10.4, 119, (1.0, 0.79, 0.67), size=37, watts=49500)
    for name, run in s.data["rides"].items():
        ride = [s.pt(*p) for p in run]
        wing = name == "Flying Aces"
        feet = []
        for j, (a, b) in enumerate(zip(ride, ride[1:])):
            s.rod(a, b, 1.16 if wing else 0.83, RAIL if wing else RED, 6)
            s.rod(a + Z * 0.86, b + Z * 0.86, 0.24, IVORY if j % 22 == 0 else CABLE, 4)
            if j % 5 == 0:
                p = a.copy()
                p.z = v.floor(p) - 0.19
                if p.z + 0.15 < a.z:
                    s.rod(p, a, 0.67 if wing else 0.47, CABLE, 6)
                    feet.append(p)
                    if a.z - p.z > 27:
                        q = p + s.left(s.unit(b - a)) * 9.4
                        q.z = v.floor(q) - 0.2
                        s.rod(q, a - Z * 2, 0.58, CABLE, 5)
                        feet.append(q)
        footing(s.flush(name + " · skyline"), "ride piers", feet)
