"""Mexico City · race control, three-door workshops and the Paddock Club."""

from math import sin

import studio as s
from trackside import Z, footing
from workshop import Pit, pit_fences, transporters

# Door numbers increase down the lane. Left when looking from the garage
# across the lane is right when looking at the fascia from the track.
U = s.unit(s.pt(300.2, 43.5))
V = -s.left(U)
BASE = s.pt(-71.05, 18.8, 0.79)
LENGTH = 303.32
PITCH = LENGTH / 38
STEEL = s.mat("Pit building · pearl steel", "d5d9d6", 0.39, 0.27)
GREY = s.mat("Pit building · perforated metal", "848b8e", 0.47, 0.32)
BONE = s.mat("Pit building · concrete", "c8c3bb", grain=5)
DARK = s.mat("Pit building · anthracite", "22252b")
BRONZE = s.mat("Pit building · gold fascia", "b79c58", 0.42, 0.31)
RED = s.mat("Pit building · rolled roofing", "9f423a", 0.62)
GLASS = [
    s.mat("Club glazing", col, 0.18, 0.46)
    for col in ("344255", "586474", "364256", "273343")
]
GREEN = s.mat("Pit exit · green lens", "49e27e", glow=1.26)


def pt(x, y=0, z=0):
    return BASE + U * x + V * y + Z * z


def box(x, y, z, w, d, h, m):
    s.box(pt(x, y, z), w, d, h, m, U)


def door(j):
    """Five unnumbered passages after 3, 9, 15, 21 and 27 on FIA sheet 3."""
    return (j - 0.5 + (j + 2) // 6) * PITCH


def garages(v, pit):
    for n in range(10):
        x = door(5 + 3 * n)
        pit.garage(n, pt(x), -U, 3 * PITCH, reach=5.84, doors=3)
        station, _ = s.nearest(pt(x))
        pit.desk(n, v.road.roadside(station, 1, 0.29), -s.heading(station), 2.33)
    for j in range(1, 34):
        x = door(j)
        if j <= 3:
            box(x, 4.52, 1.38, PITCH, 9, 6.1, DARK)
            for i in range(14):
                box(x, -0.026, 0.13 + 0.226 * i, PITCH - 0.45, 0.16, 0.207, GREY)
            s.label("FIA" if j <= 2 else "FOM", pt(x, -0.22, 3.74), -U, 0.8)
        jamb = x - PITCH / 2
        box(jamb, 0.04, 1.95, 0.62, 1.06, 4.9, BONE)
        box(jamb, -0.55, 3.59, 0.71, 0.113, 0.91, DARK)
        c = pt(jamb, -0.615, 3.59)
        a, b = U * 0.33, Z * 0.4
        v.graphics.quad(
            [c + a - b, c - a - b, c - a + b, c + a + b],
            "number",
            (30 * (j - 1)) / 992,
            30 * j / 992,
        )
        box(jamb, -2.68, 0.044, 0.12, 4.28, 0.021, s.white)
        if j in (3, 9, 15, 21, 27):
            opening = x + PITCH
            box(opening, 5, -0.38, PITCH, 12, 0.76, BONE)
            box(opening, 9.66, 1.83, PITCH, 0.67, 5, GLASS[3])
            box(opening, 0.25, 4.26, PITCH, 1.92, 0.74, STEEL)
            for side in (-1, 1):
                for k in range(15):
                    box(
                        opening + side * 2.21,
                        k * 0.29,
                        0.12 + 0.174 * k,
                        2.66,
                        0.32,
                        0.19,
                        GREY,
                    )
                box(opening + side * 2.21, 6.43, 2.61, 2.77, 4.47, 0.27, STEEL)
    s.flush("Hermanos Rodríguez · thirty-three numbered bays")


def club(v):
    # The mapped serrations on the back of the paddock are stair towers.
    centre = LENGTH * 0.5
    v.exclude(pt(centre, 15), U, LENGTH + 2, 36)
    box(centre, 17.3, 1.65, LENGTH, 17.66, 5.89, BONE)
    box(centre, 14.76, 9.69, LENGTH, 22.46, 10.38, DARK)
    for i, z in enumerate((4.67, 9.83, 14.99)):
        width = 31.42 if i < 2 else 30.17
        box(centre, 10.72, z - 0.32, LENGTH + 0.29, width, 0.64, STEEL)
        if i == 2:
            box(centre, 10.76, z + 0.055, LENGTH + 0.06, width - 0.2, 0.105, RED)
        box(
            centre,
            -4.94,
            z - 0.39,
            LENGTH + 0.5,
            0.22,
            0.77,
            BRONZE if i == 1 else GREY,
        )
        if i < 2:
            for d in (0, 1):
                box(centre, -4.83, z + 0.58 + d * 0.52, LENGTH, 0.058, 0.078, STEEL)
            box(centre, -4.73, z + 0.39, LENGTH, 0.084, 0.71, DARK)
    s.flush("Paddock Club · cantilevered galleries")["support_layer"] = "seats"

    for i in range(38):
        x = (i + 0.5) * PITCH
        for level in (4.67, 9.83):
            v.crowd.row(pt(x, -4.03, level), -U, PITCH - 0.74, 0.93, True)
            for k in range(4):
                dx = x + (k - 1.5) * PITCH / 4
                box(
                    dx,
                    0.28,
                    level + 2.16,
                    PITCH / 4 - 0.05,
                    0.13,
                    4.35,
                    GLASS[(i + k) % 4],
                )
                box(dx - 0.96, 0.16, level + 2.14, 0.075, 0.15, 4.48, STEEL)
                box(dx, -4.77, level + 0.61, 0.08, 0.08, 1.16, STEEL)
                box(
                    dx,
                    26.1,
                    level + 2.07,
                    PITCH / 4 - 0.04,
                    0.11,
                    3.9,
                    GLASS[(i + 3) % 4],
                )
            box(x - PITCH / 2, -4, level + 2.19, 0.26, 0.25, 4.52, STEEL)
            box(x - PITCH / 2, 26.22, level + 2.13, 0.51, 0.59, 5.3, BONE)
        for y in (-3.59, -0.15):
            box(x, y, 8.97, 2.54, 0.16, 0.065, s.lamp)
        v.graphics.panel(
            pt(x, -5.067, 4.46),
            -U,
            PITCH - 0.038,
            0.89,
            "zero" if i % 3 else "drive",
            2,
        )
        if i % 3 == 1:
            v.graphics.panel(pt(x, -5.06, 9.45), -U, PITCH * 2.91, 0.696, "paddock", 3)
    s.flush("Paddock Club · shaded balconies and timing windows")
    for x, w in [
        (15.9, 31.8),
        (48, 7.59),
        (96, 7.67),
        (144, 8.5),
        (192, 7.7),
        (240, 8.23),
        (294.6, 17.5),
    ]:
        box(x, 28.92, 7, w, 11.14, 17.26, BONE)
        for z in [3.32, 7.8, 12.5]:
            box(x, 34.51, z, w - 0.62, 0.11, 2.46, GLASS[1])
        box(x, 28.84, 15.73, w + 0.34, 11.98, 0.44, STEEL)
        box(x, 28.84, 16.05, w + 0.09, 11.59, 0.21, RED)
    for i in range(6):
        x = 21.52 + 50 * i
        box(x, 19.97, 16.13, 19.53, 9.26, 2.59, STEEL)
        for j in range(6):
            box(x + (j - 2.5) * 2.94, 15.25, 16.1, 2.72, 0.29, 2.04, GREY)
    # Glazed control room on top of the first three doors.
    box(13, 6.37, 16.25, 25.11, 16.39, 3.37, GLASS[2])
    box(13, 5.5, 18.03, 26.32, 18.7, 0.32, STEEL)
    for j in range(9):
        box(1 + j * 3, -1.87, 16.26, 0.105, 0.18, 3.37, STEEL)
    for x in [3, 8, 15, 21]:
        s.rod(pt(x, 8, 17.93), pt(x, 8, 20.74 + 2.22 * sin(x)), 0.092, GREY, 6)
    v.graphics.panel(pt(13, -1.94, 16.33), -U, 12.43, 2.41, "city")
    s.flush("Paddock · red roofs, stair towers and race control")


def walls(v, lane):
    r = v.road
    # This pit is on the right. Traverse its outer wall against the
    # direction of travel to keep the trackside artwork facing the lane.
    incoming = [
        lane(j, max(5.24, 6.99 - 0.13 * (j - 175), 0.32 * (j - 189)))
        for j in range(175, 238)
    ]
    outgoing = [
        lane(j, max(5.23, 0.37 * (584 - j), 0.25 * (j - 636))) for j in range(540, 643)
    ]
    pit_fences(
        v,
        [
            (incoming[::-1] + [r.roadside(4108, 1)], "sea"),
            ([r.roadside(332, 1)] + outgoing[::-1], "zero"),
        ],
    )
    for j in (211, 563):
        p = lane(j, 4.11)
        floor = p.copy()
        floor.z = v.floor(p) - 0.096
        s.rod(floor, p + Z * 3.68, 0.084, GREY, 7)
        s.box(p + Z * 2.57, 0.41, 0.97, 1.66, DARK, U)
        if j == 211:
            s.rod(p + Z * 2.67 - U * 0.21, p + Z * 2.67 - U * 0.27, 0.436, s.red, 24)
            s.rod(p + Z * 2.67 - U * 0.273, p + Z * 2.67 - U * 0.29, 0.361, s.white, 24)
            s.label("80", p + Z * 2.67 - U * 0.31, V, 0.36, DARK)
        else:
            for i in range(3):
                c = p + Z * (2.09 + i * 0.49)
                s.rod(c - U * 0.2, c - U * 0.284, 0.193, GREEN if not i else s.iron, 16)
        footing(s.flush("Pit lane · speed board and exit lamp"), "pit signs", [floor])


def build(v, lane):
    s.group("03   /   Pit straight")
    pit = Pit(v)
    garages(v, pit)
    club(v)
    walls(v, lane)
    bays = [
        (n, pt(door(5 + 3 * n) + dx, 46.62), V) for n in range(10) for dx in (-5, 0, 5)
    ]
    transporters(v, pit, bays)
    for i in range(14):
        p = pt(i * 20.2 + 14, 64.84)
        p.z = v.floor(p)
        if v.road.outside(p, 11.4) and not v.occupied(p, 6.12):
            v.tent(p, 16.93, 11.61, U, 4.68)
    s.flush("Paddock · delivery bays")
    return pit.staff
