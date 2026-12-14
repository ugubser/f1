"""Austin · the 2024 pit building, race control and timing pylon."""

from math import cos, pi, sin

import studio as s
from trackside import Z, footing
from workshop import Pit, pit_fences, transporters

# Coordinates along the control line and perpendicular toward the paddock.
U = s.unit(s.pt(0.789, 0.615))
V = s.left(U)
ORIGIN = s.pt(-223.91, -173.81, 3.64)
CENTRE = 142.3
LENGTH = 362.8
PITCH = 8.62
FIRST = CENTRE - 19.5 * PITCH
STEEL = s.mat("USGP · white steel", "dcdedc", 0.31, 0.27)
SILVER = s.mat("USGP · folded panels", "aaaeb3", 0.38, 0.43)
BONE = s.mat("USGP · sunlit concrete", "d2c9bb", grain=5)
BLADES = s.mat("USGP · fins", "63676d", 0.47, 0.22)
RED = s.mat("USGP · Texas red", "bd1e2f")
GLASS = [s.mat("Suite glass", col, 0.18, 0.49) for col in ("516474", "29363f", "384853", "202832")]
BLACK = s.mat("LED matrix", "16171b", 0.46)
GOLD = s.mat("Timing · amber", "ffb533", glow=0.53)
EMERALD = s.mat("Timekeeper green", "015334")


def pt(x, y, z=0):
    return ORIGIN + U * x + V * y + Z * z


def box(x, y, z, w, d, h, m):
    s.box(pt(x, y, z), w, d, h, m, U)


def garage(number):
    # Five unnumbered passages separate the banks of six doors on FIA sheet 3.
    i = number - 1
    return FIRST + (i + i // 6 + 0.5) * PITCH


def doors(v, pit):
    for team in range(10):
        x = garage(5 + 3 * team)
        pit.garage(team, pt(x, 28.12), U, 3 * PITCH, 5.9, 3)
        k = round(x) % s.N
        pit.desk(team, v.road.roadside(k, -1, 0.24), s.heading(k), 2.36)
    for j in range(1, 35):
        x = garage(j)
        if j in (1, 2, 3, 34):
            box(x, 32.6, 1.9, PITCH, 8.99, 5.77, s.iron)
            for k in range(10):
                box(x, 27.99, 0.18 + 0.34 * k, 8.09, 0.2, 0.32, SILVER)
            s.label("FIA" if j < 3 else "FOM", pt(x, 27.85, 3.68), U, 0.83)
        column = x - PITCH / 2
        box(column, 28.24, 2.07, 0.56, 1.17, 4.57, BONE)
        box(column, 27.41, 3.72, 0.91, 0.18, 0.9, STEEL)
        p = pt(column, 27.31, 3.72)
        s.rod(p, p - V * 0.052, 0.42, RED, 18)
        s.label(str(j), p - V * 0.07, U, 0.53)
        box(column, 25.12, 0.059, 0.089, 4.4, 0.025, s.white)
        if j % 6 == 0:
            passage = x + PITCH
            box(passage, 33.4, -0.3, PITCH, 13.4, 0.6, BONE)
            box(passage, 39, 2.2, PITCH, 1.48, 4.4, GLASS[3])
            box(passage, 28.24, 3.74, PITCH, 0.85, 0.65, BLADES)
            for side in (-1, 1):
                for k in range(12):
                    box(
                        passage + side * (3.75 - 0.25 * k),
                        28,
                        0.16 * k,
                        0.29,
                        1.62,
                        0.16,
                        s.concrete,
                    )
    s.flush("Austin · thirty-four numbered doors")


def terraces(v):
    v.exclude(pt(CENTRE, 44), U, LENGTH, 36)
    box(CENTRE, 47.6, 1.72, LENGTH, 21.3, 5.92, BONE)
    box(CENTRE, 44.3, 9.63, LENGTH, 25.61, 10.63, s.iron)
    for z in (4.78, 9.91, 15.04):
        box(CENTRE, 42.14, z - 0.38, LENGTH, 32.22, 0.76, STEEL)
    s.flush("Austin · slab edges")["support_layer"] = "suites"
    for j in range(42):
        x = CENTRE + (j - 20.5) * PITCH
        box(x, 25.94, 4.31, PITCH - 0.04, 0.24, 0.91, SILVER)
        v.graphics.panel(pt(x, 25.806, 4.31), U, PITCH - 0.021, 0.89, "tyre", 2)
        for z in (4.78, 9.91):
            box(x + PITCH / 2, 30.87, z + 2.27, 0.56, 1.67, 4.54, BONE)
            box(x, 26.22, z + 1.07, PITCH, 0.095, 0.105, SILVER)
            for a in range(4):
                k = x + (a - 1.5) * PITCH / 4
                box(k, 31.31, z + 2.17, 2.1, 0.27, 4.34, GLASS[(a + j // 2) % 4])
                box(k + 1.06, 31.08, z + 2.17, 0.062, 0.17, 4.34, STEEL)
                box(k, 26.24, z + 0.5, 2.083, 0.071, 0.93, GLASS[0])
                box(k, 56.98, z + 2.08, 2.08, 0.46, 4.24, GLASS[(a + j) % 3])
            v.crowd.row(pt(x, 26.92, z), U, PITCH, 0.93, True, "suites")
            v.crowd.row(pt(x, 28.22, z), U, PITCH, 0.78, True, "suites")
        box(x, 58.4, 1.82, 6.98, 0.41, 3.76, SILVER)
        box(x, 58.59, 3.32, 6.94, 0.14, 0.41, BLADES)
        box(x + PITCH / 2, 57.38, 7.23, 0.37, 2.3, 14.59, STEEL)
        if j % 3 == 1:
            box(x, 47.1, 15.79, 10.7, 6.31, 1.53, SILVER)
            for count in range(6):
                box(x, 43.93, 15.34 + 0.18 * count, 10.4, 0.2, 0.091, BLADES)
            for d in (-1, 1):
                p = pt(x + d * 2.27, 47.44, 16.5)
                s.rod(p, p + Z * 0.14, 1.84, BLADES, 16)
    for x in (-38.6, 7, 101, 193, 282, 323.1):
        box(x, 42, 9.37, 0.72, 31.8, 11.31, STEEL)
        box(x, 51.6, 15.81, 5.83, 7.19, 3.98, BONE)
    for side in (-1, 1):
        x = CENTRE + side * (LENGTH / 2 - 6.46)
        box(x, 31.7, 1.91, 12.88, 10.37, 5.88, BONE)
        box(x, 26.4, 2.65, 11.86, 0.41, 2.67, GLASS[2])
    s.flush("Austin · Paddock Club, glass balustrades and rooftop plant")
    center = pt(-94, 63)
    v.exclude(center, U, 71.3, 61.6)
    box(-94, 63, 3.54, 70.64, 60.3, 9.17, BONE)
    for k in range(4):
        box(-94, 40.4 + 15.07 * k, 8.23, 71.4, 14.76, 0.42, SILVER)
    for j in range(15):
        x = -94 + (j - 7) * 4.66
        box(x, 32.67, 5.62, 4.57, 0.49, 2.84, GLASS[j % 4])
        box(x, 32.73, 1.95, 3.98, 1.34, 4.22, s.iron)
        box(x, 31.92, 1.82, 3.76, 0.29, 3.75, SILVER)
        box(x, 83.43, 8.93, 3.15, 3.86, 1.02, STEEL)
    box(-94, 32.23, 4.56, 71.46, 2.97, 0.35, STEEL)
    box(-94, 32.17, 7.36, 71.46, 3.16, 0.46, STEEL)
    v.graphics.panel(pt(-94, 30.52, 6.04), U, 12.04, 2.13, "city")
    s.flush("Race control and service yard")


def timing(v):
    # The scoring pylon stands on the wedge between the two roads. Leave
    # positions blank so the architecture cannot reveal a result.
    c = v.road.roadside(342, -1, 0.65)
    s.box(c + Z * 4.9, 1.52, 1.58, 10.84, BLACK, U)
    s.box(c + Z * 14.34, 1.81, 4.54, 20.18, BLACK, U)
    for d in (-1, 1):
        u = d * V
        p = c + U * d * 0.94
        for i in range(10):
            q = p + Z * (17.23 - 1.31 * i)
            s.label(str(i + 1), q - u * 1.74, u, 1.11)
            s.box(q + u * 0.48, 3.26, 0.053, 1.18, s.iron, u)
            for j in range(4):
                s.box(q + u * 0.47 + Z * ((j - 1.5) * 0.213), 2.89, 0.097, 0.06, BLACK, u)
        s.label("LAP", p + Z * 18.86, u, 1.25)
        v.graphics.panel(p + Z * 22.58, u, 4.43, 1.77, "city")
        s.box(p + Z * 20.24, 4.37, 0.08, 0.078, RED, u)
    s.flush("Scoring pylon")
    box(0, 10.37, 4.12, 0.78, 0.74, 8.12, EMERALD)
    box(5.29, 10.37, 7.55, 11.29, 0.93, 3.35, EMERALD)
    for d in (-1, 1):
        u = U * d
        p = pt(5.34, 10.37 - d * 0.48, 7.96)
        for x in (-3.43, 3.43):
            v.graphics.panel(p + u * x, u, 3.57, 1.96, "time")
        s.label("UNITED STATES GRAND PRIX", p - Z * 1.24, u, 0.58, GOLD)
        w = -s.left(u)
        s.rod(p, p + w * 0.09, 1.059, GOLD, 34)
        s.rod(p + w * 0.09, p + w * 0.11, 0.934, s.white, 34)
        for i in range(12):
            a = u * sin(i * pi / 6) + Z * cos(i * pi / 6)
            q = p + w * 0.121
            s.rod(q + a * 0.75, q + a * 0.88, 0.032, BLACK, 4)
        for a in (u * 0.53 + Z * 0.34, Z * 0.76):
            s.rod(q, q + a, 0.037, BLACK, 5)
    s.flush("Control line clock")


def walls(v, lane):
    r = v.road
    pit_fences(
        v,
        [
            (
                [r.roadside(5134, -1)]
                + [
                    lane(j, -max(5.39, 6.56 - (j - 120) * 0.07, 0.26 * (j - 250)))
                    for j in range(121, 301)
                ],
                "tyre",
            ),
            (
                [lane(j, -max(4.84, 0.35 * (720 - j), 0.24 * (j - 727))) for j in range(683, 765)]
                + [r.roadside(406, -1)],
                "tyre",
            ),
        ],
    )
    for j, tile in [(310, "speed"), (691, "zone")]:
        p = lane(j, -4.29)
        base = p.copy()
        base.z = v.floor(p) - 0.12
        s.rod(base, p + Z * 3.04, 0.09, s.iron, 6)
        s.box(p + Z * 2.64, 0.92, 0.34, 1.37, BLACK, V)
        v.graphics.panel(p - U * 0.18 + Z * 2.67, -V, 0.82, 0.94, tile)
        footing(s.flush("Pit lane · speed limit"), "speed limit posts", [base])


def build(v, lane):
    s.group("03   /   USGP · pit building and pit road")
    pit = Pit(v)
    doors(v, pit)
    terraces(v)
    timing(v)
    walls(v, lane)
    bays = [(team, pt(garage(5 + team * 3) + dx, 70.5), V) for team in range(10) for dx in (-6, 0, 6)]
    transporters(v, pit, bays)
    for j in range(18):
        p = pt(-24 + j * 17.41, 89.52)
        p.z = v.floor(p)
        if v.road.outside(p, 12.3) and not v.occupied(p, 8.2):
            v.tent(p, 16.3, 12.1, U, 4.3)
    return pit.staff
