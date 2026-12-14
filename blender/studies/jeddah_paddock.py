"""Jeddah race control, 45 garage openings and the two halves of the paddock."""

from math import sin, pi
import studio as s
from floodlights import bank
from trackside import Z
from workshop import Pit

U = s.unit(s.pt(-0.324, -0.946))
V = s.left(U)
A = s.pt(-3.904, 20.15)
PITCH = 5.55
# Stations on the pit road, from stationary 2024 race samples. The pit wall
# desks face the race. The garage frontage faces out across the fast lane.
STOPS = (337, 362, 386, 406, 431, 452, 475, 497, 519, 541)
BOX_DISTANCE = 5.35
ALLOY = s.mat("Corniche · pearl aluminium", "dbdddf", 0.37, 0.38)
FRAME = s.mat("Corniche · anodized", "616272", 0.45, 0.31)
COVE = s.neon("Spectrum · striplight", "ffd6a0", 2.1)
VINE = s.mat("Corniche · canopy", "284732", grain=1.9)
GLASS = s.mat("Corniche · blue smoke", "29384e", 0.21, 0.57)


def q(j, off=0, h=0):
    return A + U * (j - 316) + V * off + Z * h


def block(j, y, z, w, d, h, m):
    s.box(q(j, y, z), w, d, h, m, U)


def center(door):
    # The event plan splits the numbering at the crossing after McLaren.
    return 295 + (door - 0.5) * PITCH + (5.7 if door > 21 else 0)


def service(v, lane):
    pit = Pit(v)
    s.scene["box_distance"] = BOX_DISTANCE
    for n, j in enumerate(STOPS):
        door = 6 + n * 4
        x = center(door) + 1.5 * PITCH
        h = lane(round(x), 0).z - 0.024
        pit.garage(n, q(x, 11.25, h), U, 4 * PITCH - 0.095, reach=5.26, doors=4)
        pit.desk(n, v.road.roadside(j - 316, -1, 0.052), U, 2.39)
        c = lane(j, -BOX_DISTANCE, 0.022)
        s.box(c, 6.26, 2.58, 0.015, s.slate, U)
        for side in (-1, 1):
            a = c + U * 1.855 * side + Z * 0.011
            s.box(a, 0.15, 2.58, 0.012, pit.trim[n], U)
            for y in (-1.159, 1.159):
                s.box(a + V * y, 0.83, 0.153, 0.018, s.white, U)
            p = c + U * 3.56 * side
            s.box(p, 0.137, 2.81, 0.011, s.white, U)
            s.box(p + V * 1.34 - U * side * 0.65, 1.39, 0.136, 0.018, s.white, U)
        s.box(c + V * 2.04, 6.09, 0.21, 0.018, pit.trim[n], U)
        s.flush("Service · wheel marks")
    for door in range(1, 46):
        x = center(door)
        h = lane(round(x), 0).z
        if door <= 5:
            block(x, 15.7, h + 2.1, PITCH, 9.21, 5.33, s.iron)
            for j in range(16):
                block(x, 11.03, h + 0.116 + j * 0.232, PITCH - 0.61, 0.23, 0.221, s.steel)
        block(x - PITCH / 2, 11.16, h + 1.99, 0.45, 0.87, 4.25, FRAME)
        block(x - PITCH / 2, 10.67, h + 3.53, 0.69, 0.17, 0.634, s.black)
        s.label(str(door), q(x - PITCH / 2, 10.54, h + 3.53), U, 0.5, s.pearl)
        block(x, 10.61, h + 4.03, PITCH - 0.62, 0.28, 0.07, s.tube)
    # One continuous service strip, on the team side of the fast lane.
    for j in range(303, 567, 4):
        v.graphics.quad(
            [
                lane(j, -2.74, 0.028),
                lane(j + 4, -2.74, 0.028),
                lane(j + 4, -3.29, 0.028),
                lane(j, -3.29, 0.028),
            ],
            "energy",
        )
    s.flush("FIA, FOM and ten teams · garage plates")
    return pit.staff


def clubhouse(v, lights):
    # Broad floating plates, glazed central passage and screened stair cores.
    v.exclude(q(420, 23), U, 281, 27)
    block(420, 27.64, 1.93, 279.7, 15.41, 6.8, FRAME)
    for x, w in [(287.5, 15), (414.4, 5.7), (552.58, 14.77)]:
        block(x, 15.87, 1.96, w, 9.17, 6.06, GLASS)
        for j in range(7):
            block(x + w * (j - 3) / 7, 11.2, 2.88, 0.083, 0.21, 4.6, ALLOY)
    for j in range(44):
        x = 285.14 + 6.23 * j
        v.graphics.panel(q(x, 9.67, 5.29), U, 6.212, 1.01, "depot")
        block(x, 9.81, 5.27, 6.23, 0.21, 1.14, s.iron)
    s.flush("Race control · entrance and rear stores")
    for floor in range(3):
        z = 5.84 + 4.4 * floor
        edge = 9.72 + floor * 0.47
        block(420, 22.53, z - 0.319, 280, 2 * (22.53 - edge), 0.62, ALLOY)
        s.flush("Pit Club · observation level")["support_layer"] = "club"
        block(420, 25.8, z + 2.05, 278.4, 18.69, 4.36, s.nightglass)
        for j in range(100):
            x = 281.4 + j * 2.8
            block(x, edge + 0.045, z + 0.58, 2.77, 0.13, 1.19, GLASS)
            block(x - 1.4, edge, z + 0.63, 0.08, 0.17, 1.29, ALLOY)
            block(x, edge - 0.073, z + 1.21, 2.8, 0.12, 0.067, s.white)
            block(
                x,
                16.446,
                z + 1.95,
                2.64,
                0.21,
                3.54,
                s.rooms[(j + floor) % 4] if (j + 2 * floor) % 7 in (1, 2, 3) else GLASS,
            )
            block(x, 35.16, z + 2.03, 2.65, 0.19, 3.45, GLASS if j % 5 else s.rooms[2])
            if j % 2 == 0:
                block(x, 13, z + 3.85, 0.21, 5.89, 0.092, s.rooms[0])
                block(x, 13.91, z + 1.96, 0.31, 0.44, 3.98, ALLOY)
        block(420, edge - 0.051, z - 0.29, 279.65, 0.17, 0.079, COVE)
        block(420, 35.68 - floor * 0.47, z - 0.26, 280, 0.17, 0.097, s.ice)
        for j in range(14):
            x = 290 + j * 20
            v.crowd.row(q(x, edge + 1.08, z), U, 18, 0.74 - 0.11 * floor, True, "club")
        s.flush("Hospitality · recessed glazing, downlights and rails")
    block(420, 22.5, 18.76, 280, 26.8, 0.51, ALLOY)
    block(420, 9.068, 18.83, 279.8, 0.14, 0.13, s.pearl)
    for j in range(6):
        x = 286.6 + 53.37 * j
        block(x, 34.1, 9.19, 11.81, 6.35, 21.45, GLASS)
        for i in range(4):
            for k in (-1, 1):
                p = q(x - 4.48 * k, 37.35, 1.46 + i * 4.4)
                a = p + U * 8.96 * k + Z * 4.38
                s.rod(p, a, 0.23, ALLOY, 6)
                s.rod(p + Z * 1.01, a + Z * 1.01, 0.064, COVE, 5)
            block(x, 37.39, 1.11 + i * 4.4, 11.83, 0.87, 0.9, FRAME)
        for k in range(21):
            block(x + (k - 10) * 0.577, 38.12, 10.08, 0.15, 0.29, 20.15, s.steel)
    for j in range(14):
        p = q(286 + 20.61 * j, 9.69, 6.04)
        head = p + Z * 14.4
        s.rod(p, head, 0.15, ALLOY, 7, 0.093)
        bank(head, -V, cols=4)
        lights.pool(p - V * 0.32 + Z * 1.31, 4.24, 24, (1, 0.89, 0.71), size=12)
    s.flush("Stair towers · louvres, roof and pit lighting")


def terraces(v):
    # Reverse side of the pit street. A vine pergola links the terraces over
    # the pedestrian street at the end of each run of team suites.
    v.exclude(q(420, 58), U, 285, 25)
    for n in range(10):
        x = 294 + 28 * n
        block(x, 57.2, 1.21, 26.93, 15.33, 5.66, GLASS)
        for level in range(2):
            z = 4.08 + 4.19 * level
            block(x, 56.51, z - 0.17, 27.48, 17.61, 0.34, ALLOY)
            block(x, 47.74, z + 0.52, 27.37, 0.16, 1.08, GLASS)
            block(x, 47.69, z + 1.05, 27.44, 0.08, 0.085, COVE)
            for j in range(-4, 5):
                block(x + j * 3, 52.09, z + 1.76, 2.86, 0.3, 3.53, s.rooms[1] if (n + j) % 3 == 0 else GLASS)
                p = q(x + j * 3, 48.11, z - 0.04)
                s.rod(p, p + Z * 3.94, 0.088, ALLOY)
            block(x, 58.26, z + 1.64, 26.87, 12.33, 3.86, FRAME)
        block(x, 56.54, 12.07, 27.52, 17.89, 0.4, VINE)
        for j in range(23):
            block(x + 1.18 * (j - 11), 56.61, 12.28, 0.23, 18, 0.34, s.leaf[j % 6])
        for dx in (-7.5, 7.5):
            p = q(x + dx, 49.23, 8.23)
            for k in (-1, 1):
                s.rod(p, p + U * k * 3 + Z * 3.76, 0.172, VINE)
        s.flush("Team suites · terraces and arbour")
    for x in (281, 414, 558):
        for v0 in (37, 47):
            p = q(x, v0, 7.2)
            for j in range(11):
                a = pi * j / 5.5
                s.rod(p, p + Z * 5.01 + U * 4.98 * sin(a) + V * 5.22 * sin(a + pi / 2), 0.186, VINE, 6)
        block(x, 42, 12.41, 10.41, 20.83, 0.5, VINE)
        block(x, 42, 7.23, 9.6, 17.4, 0.81, ALLOY)
        for k in (-1, 1):
            block(x + k * 4.79, 42, 8.23, 0.21, 17.43, 1.22, GLASS)
            block(x + k * 4.82, 42, 8.89, 0.15, 17.45, 0.108, COVE)
    s.flush("Covered passages · branching columns")


def spurs(v, lane):
    from workshop import pit_fences

    r = v.road
    entry = [r.roadside(k, -1) for k in range(5800, 5871)]
    entry += [lane(j, -3.54 - max(0, j - 256) * 0.335) for j in range(73, 281)]
    outer = [lane(j, -3.82 - max(0, 619 - j) * 0.128) for j in range(561, 794)]
    outer += [r.roadside(k, -1) for k in range(501, 611)]
    pit_fences(v, [(entry, "city"), (outer[:-89], "city"), (outer[-90:], "tyre")])


def build(v, lane, lights):
    s.group("04   /   Pit building and team street")
    staff = service(v, lane)
    clubhouse(v, lights)
    terraces(v)
    spurs(v, lane)
    return staff
