"""Sepang · garage doors, hospitality levels and glazed race control."""

from math import pi, sin

import studio as s
from trackside import Z, footing
from workshop import Pit, transporters

# X increases towards the first garage, Y towards the delivery yard.
U = s.unit(s.pt(1, -0.0905))
V = s.left(U)
A = s.pt(278.4, -48.1, 13.19)
PITCH = 8.88
WIDTH = 33 * PITCH
WINDOW = [s.mat("Pit glazing", c, 0.24, 0.46) for c in ("344247", "263138", "192c35", "465963")]
ALLOY = s.mat("Extruded alloy", "a2a9ae", 0.33, 0.47)
CREAM = s.mat("Roof skin", "d7d4cc", 0.75)
STAIR = s.mat("Stair enclosure", "e2e1dc", grain=4)
TEAL = s.mat("Paddock Club · trim", "009484")
STEEL = s.mat("Tube frames", "d1d3d2", 0.36, 0.22)
CEMENT = s.mat("Concrete · pier", "b5b2aa", grain=5)
DARK = s.mat("Rubber joints", "1e2226")


def pt(x, y, h=0):
    return A + U * x + V * y + Z * h


def block(x, y, z, w, d, h, material):
    s.box(pt(x, y, z), w, d, h, material, U)


# FIA sheet 3. Shared half bays are separated from the open workshops
# so the booms, crews and cars occupy full-width working bays.
DOORS = [
    "FOM",
    "FIA",
    "FIA",
    "FIA",
    "FIA",
    3,
    3,
    3,
    1,
    1,
    (1, 0),
    0,
    0,
    2,
    2,
    (2, 6),
    6,
    6,
    7,
    7,
    (7, 4),
    4,
    4,
    9,
    9,
    (9, 8),
    8,
    8,
    5,
    5,
    (5, 10),
    10,
    10,
]


def doorways(v, pit):
    # Each of the 11 constructors has a working booth opposite its team bays.
    for team in range(11):
        bays = [i for i, entry in enumerate(DOORS) if entry == team]
        pitch = 2.19
        x = -(sum(bays) / len(bays) + 0.5) * PITCH
        pit.garage(team, pt(x, 0), U, len(bays) * PITCH, 4.17, len(bays))
        k = (round(260.4 - (A.x + x))) % s.N
        pit.desk(team, v.road.roadside(k, 1, 0.18), -s.heading(k), pitch)
    for j, entry in enumerate(DOORS):
        x = -(j + 0.5) * PITCH
        if not isinstance(entry, int):
            block(x, 4.4, 1.87, PITCH, 9.21, 5.83, s.iron)
            for i in range(9):
                block(x, -0.24, 0.21 + i * 0.36, 8, 0.131, 0.306, ALLOY)
            if isinstance(entry, str):
                s.label(entry, pt(x, -0.229, 3.74), U, 1.04, s.white)
            else:
                for dx, n in zip([2.03, -2.03], entry):
                    v.graphics.panel(pt(x + dx, -0.322, 3.75), U, 3.89, 0.85, "team" + str(n))
                    block(x + dx, -0.304, 2.83, 3.91, 0.124, 0.12, pit.trim[n])
        block(x - PITCH / 2, -0.11, 2.07, 0.49, 1.06, 4.26, s.white)
        block(x - PITCH / 2, -0.713, 3.56, 0.84, 0.21, 0.74, s.iron)
        s.label(str(j + 1), pt(x - PITCH / 2, -0.831, 3.55), U, 0.52, s.white)
        block(x - PITCH / 2, -2.18, 0.071, 0.11, 3.6, 0.018, s.white)
    s.flush("Pit lane · numbered openings")


def suites(v):
    mid = -WIDTH / 2
    v.exclude(pt(mid, 11), U, WIDTH + 3, 30)
    block(mid, 16.17, 1.74, WIDTH, 15.75, 6.22, ALLOY)
    block(mid, 12, 6.36, WIDTH, 24.6, 3.95, s.iron)
    for z in [4.83, 9.67]:
        block(mid, 10, z - 0.42, WIDTH + 0.56, 29, 0.84, STAIR)
        block(mid, -4.51, z - 0.42, WIDTH + 0.7, 0.27, 0.86, ALLOY)
    s.flush("Hospitality · floors")["support_layer"] = "suites"
    for j in range(33):
        x = -(j + 0.5) * PITCH
        block(x, -4.64, 4.29, PITCH - 0.12, 0.19, 0.88, DARK)
        v.graphics.panel(pt(x, -4.756, 4.29), U, PITCH - 0.15, 0.86, "gulf")
        block(x, -4.66, 9.01, PITCH - 0.12, 0.12, 0.8, ALLOY)
        for z in [4.83, 9.67]:
            v.crowd.row(pt(x, -2.3, z), U, PITCH - 0.84, 0.86, True, "suites")
            for b in range(4):
                u = x + (b - 1.5) * (PITCH / 4)
                if z < 8:
                    block(u, -0.44, z + 2, PITCH / 4 - 0.09, 0.29, 4, WINDOW[(j + b) % 4])
                    block(u - 1.11, -0.64, z + 2, 0.083, 0.18, 4.03, ALLOY)
                block(u, -4.17, z + 0.56, 2.16, 0.09, 1.14, WINDOW[3])
                block(u - 1.08, -4.22, z + 0.62, 0.064, 0.075, 1.21, STEEL)
            block(x, -4.24, z + 1.23, PITCH, 0.082, 0.05, ALLOY)
        block(x, 23.76, 2.01, PITCH - 0.34, 0.41, 4.15, WINDOW[1])
        block(x, 24.49, 1.81, 7.11, 0.72, 3.63, ALLOY)
        block(x + PITCH / 2, 23.76, 5.25, 0.36, 0.86, 10.77, s.white)
        block(x, 24.26, 6.49, PITCH - 0.06, 0.29, 2.81, WINDOW[j % 3])
        block(x, 24.52, 8.17, PITCH - 0.02, 0.37, 0.5, s.white)
        if j % 3 == 0:
            block(x, 11.5, 10.94, 13.41, 9.63, 2.54, STAIR)
            for step in range(6):
                block(x, 6.65, 10.2 + 0.25 * step, 6.6, 0.14, 0.101, ALLOY)
    s.flush("Paddock Club · twin terraces")


def rooftop():
    """White saddle panels and steel lattice above the observation terrace."""

    def roof(x, y):
        h = 14.53 + 0.91 * sin(-pi * x / (PITCH * 2)) ** 2 + 0.035 * abs(y - 1)
        return pt(x, y, h)

    for j in range(33):
        x = -j * PITCH
        for k in range(6):
            a = x - k * PITCH / 6
            b = a - PITCH / 6
            for y, t in [(-5.53, 1.04), (1.04, 7.01)]:
                s.poly([roof(a, y), roof(a, t), roof(b, t), roof(b, y)], CREAM)
            for y in (-5.53, 1.0, 7.01):
                a1, b1 = roof(a, y), roof(b, y)
                s.rod(a1, b1, 0.107, STEEL, 6)
                s.rod(a1 - Z * 0.5, b1 - Z * 0.5, 0.064, STEEL, 6)
                s.rod(a1 - Z * (k % 2 * 0.5), b1 - Z * ((k + 1) % 2 * 0.5), 0.063, STEEL, 5)
        for y in (-0.1, 5.9):
            c = pt(x, y, 9.64)
            s.rod(c, c + Z * 3.06, 0.114, STEEL, 6)
            for tip in (-5.53, 1.0) if y < 0 else (1.0, 7.01):
                s.rod(c + Z * 1.53, roof(x, tip) - Z * 0.29, 0.081, STEEL, 6)
        for z in (0.11, 0.48):
            s.rod(roof(x, -5.55) - Z * z, roof(x, 7) - Z * z, 0.069, STEEL, 6)
    s.flush("Pit terrace · tension roof")


def control(v):
    """Projecting glazed corners, the stair tower and race control balcony."""
    feet = []
    for x, sign in [(16, 1), (-WIDTH - 10, -1)]:
        w = 30 if sign > 0 else 20
        v.exclude(pt(x, 10), U, w + 2, 32)
        for i in [-1, 1]:
            for y in (2, 23):
                a = pt(x + 0.46 * w * i, y)
                a.z = v.floor(a) - 0.18
                feet.append(a)
                s.rod(a, pt(x + 0.46 * w * i, y, 15), 0.34, CEMENT, 7)
        block(x, 12, 6.79, w - 1, 23.6, 15.82, STAIR)
        block(x + sign * (w * 0.48), 14.54, 8.81, 5.23, 10.48, 19.7, ALLOY)
        for j in range(3):
            h = 3.81 + j * 4.74
            block(x, 6, h + 1.6, w, 17, 3.85, WINDOW[1])
            block(x, 6, h + 3.76, w + 0.4, 18, 0.63, STAIR)
            for i in range(-4, 5):
                a = x + i * w / 9
                block(a, -2.58, h + 1.66, 0.12, 0.17, 3.69, ALLOY)
            for a in (-1, 1):
                block(x + w * 0.5 * a, 4.8, h + 1.66, 0.11, 1.35, 3.67, ALLOY)
        if sign > 0:
            v.graphics.panel(pt(x, -3.094, 5.36), U, w - 0.08, 3.44, "gp", 2)
            for y in (2, 10):
                for side in [-1, 1]:
                    a = pt(x + 7 * side, y, 17.31)
                    s.rod(a, a + Z * 6.28, 0.22, STEEL, 8)
            block(x, 5.93, 21.9, 16, 8.14, 3.58, WINDOW[0])
            block(x, 5.93, 23.87, 18.8, 10.1, 0.58, s.black)
            s.label("SEPANG", pt(x, 1.815, 21.84), U, 2.06, s.white)
        else:
            a = pt(x, 9.45, 1)
            s.rod(a - Z * 1.95, a + Z * 17.5, 5.78, STAIR, 28)
            for i in range(15):
                d = s.az(-pi + i * pi / 14)
                s.rod(a + d * 5.79, a + d * 5.79 + Z * 17.2, 0.17, STEEL, 6)
    footing(s.flush("Race control · projecting tiers"), "race control feet", feet)


def build(v):
    s.group("04   /   Pit dan Paddock")
    pit = Pit(v)
    pit.trim[8] = s.mat("Audi trim", "f01635")
    pit.trim.append(s.mat("Cadillac trim", "b2b7ba"))
    doorways(v, pit)
    suites(v)
    rooftop()
    control(v)
    transporters(v, pit, [(i, pt(-13.61 - 25.63 * i, 38.21), V) for i in range(11)])
    return pit.staff


def scoreboard(v, center):
    """Back-to-back lattice timing tower. Static labels carry no replay order."""
    u = V
    root = center.copy()
    root.z = v.floor(center) - 0.21
    v.exclude(root, u, 6.7, 3.8)
    for d in (-1, 1):
        a = root + u * (2.84 * d)
        for col in [-0.87, 0.87]:
            q = a + U * col
            s.rod(q, q + Z * 18.9, 0.128, STEEL, 7)
            s.box(q + Z * 0.44, 0.64, 0.64, 1.08, CEMENT)
        for i in range(17):
            b = a + Z * (i * 1.1)
            s.rod(b - U * 0.87, b + U * 0.87, 0.089, ALLOY, 5)
            s.rod(b - U * 0.87, b + U * 0.87 + Z * 1.1, 0.064, ALLOY, 5)
    s.box(root + Z * 9.26, 5.54, 1.51, 13.89, DARK, u)
    for k in range(11):
        p = root + Z * (14.26 - k * 1.06)
        for d in [-1, 1]:
            t = u * d
            a = p - s.left(t) * 0.783
            s.label(str(k + 1), a - t * 1.78, t, 0.92, s.white)
            s.label(str(k + 12), a + t * 0.49, t, 0.92, s.white)
            s.box(a - Z * 0.52, 5.21, 0.03, 0.039, ALLOY, t)
    for d in [-1, 1]:
        p = root + Z * 15.51 - s.left(u) * d * 0.78
        v.graphics.panel(p, u * d, 5.49, 1.31, "city")
    for i in range(3):
        p = root + Z * (17 + i * 0.75)
        s.rod(p - u * 2.89, p + u * 2.89, 0.086, ALLOY, 6)
    footing(s.flush("Timing · lattice pylon"), "pylon feet", [root])


def south(v):
    """South support paddock. Three modules of six double-fronted bays."""
    s.group("07   /   Paddock Selatan")
    c = s.pt(133.59, 150.12, 13.22)
    u = s.unit(s.pt(-1, 0.183))
    n = s.left(u)
    feet = []
    v.exclude(c + n * 8, u, 178, 23)
    for i in range(18):
        q = c + u * ((i - 8.5) * 8.12)
        for y, status in [(-0.06, 1), (13.94, -1)]:
            a = q + n * y
            s.box(a + Z * 1.96, 8.11, 0.21, 4.28, WINDOW[1], u)
            for k in range(12):
                s.box(a + Z * (0.04 + 0.322 * k) - n * (0.15 * status), 7.66, 0.091, 0.287, STAIR, u)
            p = a - u * 4.03
            foot = p.copy()
            foot.z = v.floor(foot) - 0.13
            feet.append(foot)
            s.rod(foot, p + Z * 9.4, 0.165, DARK, 8)
            s.box(p + Z * 2.24, 0.52, 0.77, 4.88, ALLOY, u)
            for k in range(4):
                t = a + u * ((k - 1.5) * 2) + Z * 5.17
                s.box(t, 1.94, 0.12, 1.27, WINDOW[0], u)
                s.box(t + u, 0.064, 0.22, 1.34, STEEL, u)
        s.box(q + n * 6.91 + Z * 4.26, 8.12, 14.68, 0.52, ALLOY, u)
        for d in (-1, 1):
            p = q + n * (6.92 + 7.07 * d) + Z * 8.84
            s.rod(p - u * 4.06, p + u * 4.06, 0.11, TEAL, 7)
            s.rod(p - u * 4.06, p + u * 4.06 + Z * 0.54, 0.082, ALLOY, 7)
    footing(s.flush("18 garages · support paddock"), "south columns", feet)
    for i in range(3):
        a = c + u * (48.72 * (i - 1)) + n * 6.93 + Z * 9.53
        s.box(a, 48.69, 16.78, 0.44, WINDOW[1], u)
        s.box(a + Z * 0.29, 48.68, 16.82, 0.16, ALLOY, u)
    for i, d in enumerate([-1, 1]):
        q = c + u * (79.74 * d) + n * 6.3
        s.box(q + Z * 2, 13.91, 16.82, 5.91, STAIR, u)
        s.box(q + Z * 6.82, 14.53, 18.84, 3.84, WINDOW[i], u)
        s.box(q + Z * 9.04, 15.24, 19.32, 0.74, ALLOY, u)
        s.box(q + Z * 4.82, 15.24, 19.24, 0.39, ALLOY, u)
        for j in range(10):
            a = q + u * (j - 4.5) * 1.44
            s.box(a - n * 9.46 + Z * 6.87, 0.069, 0.17, 4.23, ALLOY, u)
        v.graphics.panel(q - n * 8.44 + Z * 3, u, 13.44, 2.44, "petronas")
    s.flush("South race office and terraces")
    scoreboard(v, s.pt(232, 128))
    scoreboard(v, s.pt(332, -61))
