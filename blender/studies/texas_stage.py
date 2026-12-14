"""The red veil above Turns 16–18, the amphitheater and Grand Plaza."""

import itertools
from math import cos, pi, sin

import studio as s
from trackside import Z, footing

# Axis of the stage, based on the shape and heights of the USGS roof returns.
# Positive Y points from the tower toward the lawn. Heights are in survey space.
BASE = s.pt(170.8, -275.0)
U = s.unit(s.pt(0.819, -0.574))
V = s.left(U)
DECK = 81.22
TOP = 87.62
RED = s.mat("Tower · red tube steel", "cf2331", 0.35, 0.22)
WHITE = s.mat("Tower · structural steel", "eeeae1", 0.44, 0.31)
PANEL = s.mat("Tower · elevator core", "b6b6b1", 0.48, 0.19)
CHROME = s.mat("Tower · brushed stainless", "95999a", 0.31, 0.53)
GLASS = s.mat("Tower · laminated glass", "92a5b3", 0.16, 0.51)
BLACK = s.mat("Truss black", "1c1d21", 0.37, 0.31)
SCARLET = s.mat("Amphitheater · fixed seats", "9c2424", 0.61)
WARM = s.mat("Grand Plaza limestone", "c9b9a7", grain=5)
LIGHT = s.mat("Stage lights", "fff6df", glow=0.32)


def q(x, y, z=0):
    return BASE + U * x + V * y + Z * z


def box(x, y, z, w, d, h, m):
    s.box(q(x, y, z), w, d, h, m, U)


def tube(path, radius, material, n=6):
    for a, b in itertools.pairwise(path):
        s.rod(a, b, radius, material, n)


def stairs():
    """Two independent, interleaved stairs turn around a square lift core."""
    box(0, 1.36, 47.65, 3.51, 3.8, 74.57, PANEL)
    for dx in (-1.76, 1.76):
        box(dx, 1.36, 47.65, 0.143, 3.94, 74.57, WHITE)
    for i in range(15):
        box(0, -0.58, 12.92 + 4.87 * i, 3.46, 0.07, 0.073, CHROME)
    for half in (0, 2):
        for j in range(28):
            a = (half + j) * pi / 2
            u = U * cos(a) + V * sin(a)
            v = s.left(u)
            z = 11.09 + j * (DECK - 11.09) / 28
            rise = (DECK - 11.09) / 28
            start = q(0, 1.36, z) - v * 2.69 - u * 2.03
            s.box(start - u * 0.78 - Z * 0.094, 1.69, 1.52, 0.188, WHITE, u)
            for k in range(14):
                p = start + u * (k + 0.5) * (4.06 / 14) + Z * (k + 1) * rise / 14
                s.box(p - Z * 0.079, 0.306, 1.45, 0.159, WHITE, u)
                post = p - v * 0.72
                s.rod(post, post + Z * 1.02, 0.023, WHITE, 4)
            end = start + u * 4.06 + Z * rise
            for dx in (-0.72, 0.72):
                for h in (-0.13, -0.28):
                    s.rod(start + v * dx + Z * h, end + v * dx + Z * h, 0.119, WHITE, 5)
            tube(
                [p - v * 0.72 + Z * 1.12 for p in (start - u * 1.36, start, end, end + u * 1.36)],
                0.051,
                WHITE,
            )
            for k in (-1.32, -0.67, -0.07):
                p = start + u * k - v * 0.72
                s.rod(p, p + Z * 1.12, 0.035, WHITE, 4)
    s.flush("Tower · interleaved stair flights")
    for i in range(4):
        u = (U, V, -U, -V)[i]
        v = s.left(u)
        p = q(0, 1.36, 10.95) - v * 3.81
        for j in range(-3, 4):
            a = p + u * j * 1.27
            s.rod(a, a + Z * (DECK - 10.95), 0.088 if abs(j) == 3 else 0.052, WHITE, 6)
        for j in range(14):
            a = p + Z * (DECK - 10.95) * (j / 14)
            d = (-1) ** j
            for x in (-1.905, 1.905):
                s.rod(
                    a + u * (x + d * 1.905),
                    a + u * (x - d * 1.905) + Z * (DECK - 10.95) / 14,
                    0.08,
                    WHITE,
                    6,
                )
            s.rod(a - u * 3.83, a + u * 3.83, 0.042, WHITE, 4)
    s.flush("Tower · welded perimeter diagrid")


def deck(v):
    points = []
    for dx, dy, a in [
        (3.4, -6.94, -1),
        (3.4, 3.18, 0),
        (-3.4, 3.18, 1),
        (-3.4, -6.94, 2),
    ]:
        for i in range(7):
            angle = (a + i / 6) * pi / 2
            points.append(q(dx + 2.05 * cos(angle), dy + 2.05 * sin(angle), DECK))
    s.solid([p - Z * 0.31 for p in points], points, WHITE)
    s.flush("Tower · observation platform")["support_layer"] = "observation"
    for a, b in s.ring(points):
        s.poly([a, b, b + Z * 1.12, a + Z * 1.12], GLASS)
        s.rod(a + Z * 1.17, b + Z * 1.17, 0.041, CHROME)
        s.rod(a, a + Z * 1.17, 0.036, WHITE, 4)
    for i in range(-5, 6):
        box(i * 0.89, -2.03, DECK - 0.57, 0.19, 12.27, 0.56, WHITE)
        if abs(i) < 4:
            box(i * 0.88, -5.06, DECK + 0.026, 0.838, 4.09, 0.049, GLASS)
    for y in (-7.57, -4.78, -2.44, 2.24, 4.61):
        box(0, y, DECK - 0.41, 9.58, 0.23, 0.38, WHITE)
    for side in (-1, 1):
        for j in range(4):
            x = side * (3.44 + j * 0.225)
            s.rod(q(x, -1.22, DECK), q(x, -1.22, TOP - 0.37), 0.067, WHITE, 5)
        v.crowd.row(q(side * 4.46, -1.08, DECK), V * side, 5.5, 0.78, True, "observation")
    v.crowd.row(q(0, -8.13, DECK), U, 7.8, 0.93, True, "observation")
    s.flush("Tower · viewing deck and laminated floor")


def veil():
    # The eight-inch red pipes fan out toward the stage, then sweep over
    # the observation deck in a second curve, open at the front edge.
    runs = []
    for j in range(18):
        k = j / 8.5 - 1
        end = 72.7 - k * k * 15.67
        x = k * (30.22 - k * k * 1.67)
        path = []
        for i in range(17):
            t = i / 16
            y = end + (20 - end) * t
            path.append(q(x * (1 - t) + 8.46 * k * t, y, 28.24 + (y - 20) * 0.033))
        for i in range(1, 14):
            a = (i / 13) * pi * 0.5
            path.append(
                q(
                    k * (5.34 + 3.12 * (1 - sin(a))),
                    20 - 11.56 * sin(a),
                    39.8 - 11.56 * cos(a),
                )
            )
        for i in range(1, 13):
            path.append(q(5.34 * k, 8.44 - 2.38 * i / 12, 39.8 + (78.74 - 39.8) * i / 12))
        for i in range(1, 15):
            a = (i / 14) * pi * 0.5
            path.append(q(5.34 * k, -4.44 + 10.5 * cos(a), 78.74 + (TOP - 78.74) * sin(a)))
        path.append(q(5.34 * k, -11.95 + k**2 * 0.87, TOP))
        tube(path, 0.102, RED, 7)
        runs.append(path)
    for i in (1, 4, 7, 10, 13, 16, 21, 26, 30, 34, 38, 41, 44, 49, 54):
        tube([p[i] - Z * 0.19 for p in runs], 0.095, WHITE, 5)
    for i in (24, 30, 34, 38, 41, 44):
        for side in (-1, 1):
            p = runs[0 if side < 0 else -1][i]
            for offset in (0, 2.03):
                s.rod(p, q(side * 3.79, 5.14, p.z - offset), 0.081, WHITE, 5)
    s.flush("Observation Tower · red veil from canopy to deck")


def tower(v):
    v.exclude(BASE, U, 16.4, 20.7)
    legs = []
    for i in (-1, 1):
        for j in (-1, 1):
            p = q(i * 3.73, 1.36 + j * 3.73)
            p.z = v.floor(p) - 0.1
            legs.append(p)
            s.rod(p, q(i * 3.73, 1.36 + j * 3.73, 12), 0.44, s.concrete, 6)
    box(0, 1.18, 10.41, 14.48, 14.58, 1.36, WARM)
    footing(s.flush("Tower · base mat"), "tower piers", legs)
    stairs()
    deck(v)
    veil()


def amphitheater(v):
    # Front of the stage faces northwest. The roof spans a large change in
    # grade between the lawn behind it and the floor of the arena.
    v.exclude(q(0, 83), U, 111, 127)
    legs = []
    for x in (-19.45, -13.13, 13.13, 19.45):
        for y in (50, 67):
            p = q(x, y)
            p.z = v.floor(p) - 0.14
            legs.append(p)
            s.rod(p, q(x, y, 28.66), 0.247, WHITE, 7)
            s.rod(q(x, y, 25.19), q(x, y, 29.12), 0.152, BLACK, 6)
    for d in (-1, 1):
        for x, end in [(13.13, 19.45), (19.45, 13.13)]:
            s.rod(q(d * x, 67, 9.02), q(d * end, 67, 25.38), 0.145, WHITE)
            s.rod(q(d * x, 50, 10.1), q(d * end, 67, 25.38), 0.145, WHITE)
        box(16.3 * d, 68.23, 17.62, 6.3, 1.26, 15.43, BLACK)
        v.graphics.panel(q(16.3 * d, 68.9, 22.83), -U, 6.12, 3.66, "stage")
        for i in range(11):
            box(d * 12.05, 67.64, 23.51 - i * 0.67, 1.46, 1.4, 0.62, BLACK)
    footing(s.flush("Amphitheater · roof supports and line arrays"), "stage columns", legs)
    box(0, 59.6, 9.19, 39.8, 19.49, 2.56, BLACK)
    box(0, 59.63, 24.93, 40, 18.9, 0.37, CHROME)
    box(0, 53.4, 17.37, 25.94, 0.86, 14.64, BLACK)
    v.graphics.panel(q(0, 53.89, 17.48), -U, 22.68, 8.42, "stage")
    for y in (50.4, 56, 61.6, 67.2):
        for i in range(20):
            p = q(-19.38 + 1.94 * i, y, 25.31)
            dz = 0.13 if i % 2 else 3.48
            s.rod(p + Z * dz, p + U * 1.94 + Z * (3.61 - dz), 0.101, WHITE, 5)
            if i % 2:
                s.rod(p + Z * 3.4, p + Z * 3.91, 0.11, RED, 6)
            bulb = p + U * 0.98 - Z * 1.21
            s.rod(bulb, bulb + Z * 0.81, 0.25, BLACK)
            s.rod(bulb, bulb - Z * 0.11, 0.16, LIGHT)
        for z in (25.4, 28.7):
            box(0, y, z, 39.32, 0.28, 0.29, WHITE)
    for j in range(7):
        box(0, 69.92 + 0.34 * j, 10.4 - 0.24 * j, 12.84, 0.37, 0.24, CHROME)
    s.flush("Amphitheater · stage and lighting trusses")

    # Distinct inner and outer fans, with a level access aisle between them.
    # Seat strips sit directly on terraced arcs sampled from the local floor.
    for r0 in (22, 47):
        for j in range(21):
            radius = r0 + 0.89 * j
            for sector in range(-4, 4):
                a, b = (sector * 0.247 + 0.028, (sector + 1) * 0.247 - 0.028)
                u = U * cos((a + b) / 2) - V * sin((a + b) / 2)
                normal = s.left(u)
                c = q(0, 60) + normal * radius
                c.z = v.floor(c) + 0.23
                w = radius * (b - a)
                s.box(c, w + 0.26, 0.92, 0.69, s.concrete, u)
                s.box(c + Z * 0.6, w, 0.42, 0.16, SCARLET, u)
                s.box(c + normal * 0.24 + Z * 0.8, w, 0.107, 0.52, SCARLET, u)
                for sign in (-1, 1):
                    s.box(c + u * (sign * w * 0.49) + Z * 0.46, 0.15, 0.33, 0.56, BLACK, u)
    s.flush("Germania Insurance Amphitheater · raked seating")


def plaza(v):
    # Leave the mapped oval and its water unobstructed. Posts follow the
    # outer paving and are independently projected onto the pitched plaza.
    p = s.pt(-5.9, -555.1)
    v.exclude(p, U, 101, 87)
    feet = []
    for i in range(16):
        angle = pi * i / 8
        b = p + U * (47.1 * cos(angle)) + V * (40.25 * sin(angle))
        b.z = v.floor(b) - 0.09
        feet.append(b)
        s.rod(b, b + Z * 1.24, 0.168, WHITE, 6)
    footing(s.flush("Grand Plaza · promenade"), "plaza bollards", feet)
    feet = []
    for x in range(-36, 37, 12):
        for y in (203, 215):
            p = q(x, y)
            p.z = v.floor(p) - 0.08
            feet.append(p)
            top = p + Z * 10.11
            s.rod(p, top, 0.161, WHITE, 7)
            last = None
            for scale, rise in [(1.0, 3.49), (0.59, 5.06), (0.22, 7.12), (0.062, 9.74)]:
                corners = [
                    p + scale * 6.01 * (U * i + V * j) + Z * rise
                    for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ]
                if last:
                    for (a, b), (c, d) in zip(s.ring(last), s.ring(corners)):
                        s.poly([a, b, d, c], RED)
                        s.rod(a, c, 0.055, RED, 4)
                last = corners
    footing(s.flush("Grand Plaza · peaked red shade sails"), "plaza poles", feet)
    v.exclude(q(0, 209), U, 84, 24)
    for x in (-61.4, 57.2):
        for y in range(145, 342, 16):
            c = q(x, y)
            if v.occupied(c, 9) or not v.road.outside(c, 12):
                continue
            c.z = v.floor(c)
            v.tent(c, 14.76, 11.25, V, 4.10)
    s.flush("Grand Plaza · concourse kiosks")


def build(v):
    s.group("04   /   Observation Tower and Grand Plaza")
    tower(v)
    amphitheater(v)
    plaza(v)
