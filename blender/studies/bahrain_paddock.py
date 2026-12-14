"""The BIC pit row, open hospitality loggia, race control and team villas."""

import studio as s
from bahrain_tower import COOL, DARK, GOLD, IVORY, SILVER, TINT, WHITE, flag, tent
from floodlights import bank
from trackside import Z, footing
from workshop import Pit, transporters

STONE = s.mat("Sakhir · limestone", "d1af73", grain=3)
WALL = s.mat("Sakhir · render", "eddfbe", grain=2)
PERF = s.mat("Sakhir · mesh shade", "796955", 0.64, 0.27)
U = s.unit(s.line[0] - s.line[315])
V = s.left(U)
A = s.line[0].copy()
A.z = 0

# Door numbers run away from control. FIA pit allocation, including five
# intermediate passages and the much broader central crossover.
DOORS = ((4,), (2, 1), (4,), (1, 2), (4,), (4,), (2, 1), (4,), (1, 2), (3,))
PITCH = 7.31
FIRST = 22.0
# Pit box positions on the registered local straight, from 2024 race stops.
STOPS = (38, 68, 99, 128, 161, 190, 219, 249, 279, 309)
BOX_DISTANCE = 5.66


def q(k, y, z=0):
    return A - U * k + V * y + Z * z


def block(k, y, z, w, d, h, m):
    s.box(q(k, y, z), w, d, h, m, U)


def service(v, lane, pit):
    s.scene["box_distance"] = BOX_DISTANCE
    number = 0
    for team, groups in enumerate(DOORS):
        index = 4 * team + (team >= 5)
        for count in groups:
            center = FIRST + (index + count * 0.5) * PITCH
            h = lane(321 + round(center), 0).z - 0.024
            pit.garage(team, q(center, 26.51, h), U, count * PITCH - 0.1, reach=5.54, doors=count)
            for n in range(count):
                k = FIRST + (index + n) * PITCH
                block(k, 26.05, h + 2.06, 0.45, 0.97, 4.29, IVORY)
                block(k, 25.53, h + 3.52, 0.7, 0.19, 0.66, DARK)
                s.label(str(number), q(k, 25.41, h + 3.51), U, 0.5, IVORY)
                block(k + PITCH / 2, 25.51, h + 4.1, PITCH - 0.52, 0.5, 0.103, COOL)
                number += 1
            index += count + 1
            s.flush("Pit boxes · numbered garage piers")
        k = STOPS[team]
        j = 321 + k
        pit.desk(team, v.road.roadside(k, 1, 0.18), U, 2.56)
        c = lane(j, BOX_DISTANCE, 0.023)
        s.box(c, 6.38, 2.69, 0.014, s.slate, U)
        for side in (-1, 1):
            a = c + U * 1.855 * side + Z * 0.01
            s.box(a, 0.17, 2.74, 0.011, pit.trim[team], U)
            for y in (-1.264, 1.264):
                s.box(a + V * y, 0.87, 0.18, 0.014, s.white, U)
            p = c + U * side * 3.6
            s.box(p, 0.154, 3.31, 0.014, s.white, U)
            s.box(p + V * 1.58 - U * side * 0.72, 1.51, 0.156, 0.017, s.white, U)
        s.box(c + V * 2.17, 5.6, 0.22, 0.01, pit.trim[team], U)
        s.flush("Pit boxes · floor paint")
    if number != 35:
        raise ValueError("Recheck the Sakhir garage plan")
    # Official bays A–C on the entry apron and the last shutter, number 35.
    for index, title in [(-3, "A"), (-2, "B"), (-1, "C"), (40, "35")]:
        k = FIRST + (index + 0.5) * PITCH
        block(k, 31, 2.18, PITCH, 9.2, 5.5, DARK)
        for j in range(15):
            block(k, 26.38, 0.12 + j * 0.237, PITCH - 0.58, 0.11, 0.225, SILVER)
        block(k - PITCH / 2, 26.11, 1.98, 0.45, 0.84, 4.38, WHITE)
        s.label(title, q(k, 26.32, 3.91), U, 0.59, IVORY)
    s.flush("Scrutineering, FOM and FIA shutters")


def loggia(v, lights):
    v.exclude(q(161, 37.6), U, 328, 29)
    for k, w in ((84.1, 157.7), (248.73, 146.46)):
        block(k, 42.3, 2.86, w, 14.72, 9.53, WALL)
    block(161, 33.1, 4.78, 321.85, 14.74, 0.67, IVORY)
    block(171.8, 25.61, 4.87, 301.3, 0.35, 1.42, DARK)
    for i in range(50):
        v.graphics.panel(q(24.17 + i * 6.022, 25.414, 4.92), U, 6.016, 1.21, "depot")
    block(161, 37.64, 5.63, 322, 24.8, 0.49, WHITE)
    s.flush("Paddock Club · terrace")["support_layer"] = "loggia"
    block(161, 41.1, 7.83, 321.6, 17.42, 4.21, DARK)
    block(161, 42.2, 10.25, 322, 17.47, 0.41, WHITE)
    for j in range(107):
        k = 1.5 + 3 * j
        block(k, 25.41, 6.51, 2.97, 0.068, 1.24, TINT)
        block(k - 1.5, 25.42, 6.54, 0.063, 0.124, 1.32, WHITE)
        block(k, 25.42, 7.18, 3.016, 0.15, 0.072, WHITE)
        block(k, 32.37, 7.93, 2.85, 0.32, 3.64, TINT if j % 7 else s.rooms[j % 4])
        block(k + 1.5, 32.18, 7.93, 0.12, 0.18, 4.03, SILVER)
        block(k, 49.86, 7.97, 2.81, 0.15, 3.8, s.rooms[(j + 1) % 4] if j % 6 else TINT)
        if j % 2 == 0:
            block(k, 28.44, 9.01, 0.28, 4.66, 0.119, COOL)
    for j in range(11):
        k = 14.625 + 29.26 * j
        v.crowd.row(q(k, 26.46, 5.88), U, 25.8, 0.8, True, "loggia")
    s.flush("Trackside loggia · glass balustrades and seating")
    for j in range(22):
        k = (j + 0.5) * 322 / 22
        tent(q(k, 36.97, 10.36), U, 322 / 22, 24.6, 3.61)
        for side in (-1, 1):
            a = q(k + side * 322 / 44, 25.21, 10.33)
            b = q(k, 34, 10)
            s.rod(b - Z * 3.5, a, 0.089, WHITE, 6)
            s.rod(a, q(k, 37, 13.96), 0.068, IVORY, 5)
            s.rod(a, a + Z * 1.04, 0.071, WHITE, 6)
        block(k, 24.75, 9.63, 14.61, 0.26, 0.39, WHITE)
        block(k, 24.71, 9.47, 14.36, 0.38, 0.043, GOLD)
        if j % 2 == 0:
            lights.pool(q(k, 25, 8.24), 4.37, 24, (1, 0.829, 0.591), size=9)
        s.flush("Twenty-two cable-stayed roofs · covered lounge")
    # Six warm sandstone cores with red lattice cages behind the membrane.
    for j in range(6):
        k = FIRST + PITCH * (6.5 + 7 * j) if j < 5 else 0.38
        is_center = j == 2
        for side in (-1, 1):
            block(k + side * 2.38, 33.34, 5.32, 0.58, 15.04, 12.6, STONE)
        block(k, 39.3, 9.42, 5.27, 15.45, 7.53, STONE)
        if not is_center:
            block(k, 25.66, 5.03, 4.72, 2.82, 10.58, STONE)
        block(k, 26.55, 9.17, 5.36, 5.12, 3.13, WALL)
        for z in (7.75, 10.66):
            block(k, 26.49, z, 5.71, 5.6, 0.34, WHITE)
            block(k, 23.67, z - 0.15, 5.58, 0.18, 0.13, GOLD)
        if j % 2 == 0 or j == 3:
            for p in (q(k, 43.12), q(k, 46.24)):
                for x in (-1.81, 1.81):
                    a = p + U * x + Z * 11.57
                    s.rod(a, a + Z * 6.11, 0.103, PERF, 6)
                for h in range(13, 18):
                    a = p + Z * h
                    s.rod(a - U * 1.81, a + U * 1.81, 0.068, PERF, 5)
                    s.rod(a - U * 1.81, a + U * 1.81 + Z * 0.92, 0.043, SILVER, 5)
                s.box(p + Z * 12.51, 4.61, 0.23, 0.16, GOLD, U)
        s.flush("Paddock Club · limestone cores")
    # Two arms on each head, just forward of the scalloped fabric line.
    for i in range(12):
        k = i * 29.21
        p = q(k, 24.73, 5.44)
        b = p + Z * 9.24
        s.rod(p, b, 0.164, SILVER, 7, 0.093)
        for t in (-1, 1):
            head = b + U * t * 1.47 - V * 0.47 + Z * 0.79
            s.rod(b - Z * 0.49, head, 0.096, WHITE, 6)
            bank(head, -V, cols=3)
        if i in (2, 5, 8, 10):
            screen = p + Z * 6.21 - V * 1.24
            s.rod(p + Z * 6.27, screen, 0.16, SILVER, 6)
            s.box(screen, 6.31, 0.43, 3.56, DARK, U)
            v.graphics.panel(screen - V * 0.233, U, 6.07, 3.28, "video")
    s.flush("Pit lighting · twin arms and suspended screens")


def control(v, lights):
    """The stepped race offices and round communications stair at pit entry."""
    v.exclude(q(-39, 44), U, 71, 32)
    for k, width, y, depth, floors in ((-53.8, 26.32, 45.4, 26.64, 4), (-22.3, 23.2, 42.6, 23.82, 3)):
        block(k, y, 5.02, width, depth, 13.85, STONE)
        for level in range(floors):
            h = 4.82 + 3.53 * level
            block(k, y, h, width + 0.36, depth + 0.4, 3.54, WALL)
            block(k, y - depth * 0.5, h + 0.2, width + 0.47, 1.58, 2.45, TINT)
            for j in range(10):
                block(k + width * (j / 9 - 0.5), y - depth * 0.5 - 0.82, h + 0.2, 0.16, 0.29, 2.66, SILVER)
            block(k, y, h + 1.73, width + 1.65, depth + 2.13, 0.31, IVORY)
            block(k, y - depth * 0.5 - 1.1, h + 1.66, width + 1.32, 0.13, 0.094, GOLD)
        for t in (-1, 1):
            p = q(k + width * t * 0.42, y + 1, h + 1.67)
            s.rod(p, p + Z * 5, 0.087, SILVER, 7)
            s.rod(p + Z * 4.91, p + Z * 5.26, 0.108, s.hot, 7)
        lights.pool(q(k, 28.7, h), 3.99, 29, (1, 0.757, 0.502), size=16)
    for i in range(6):
        a = q(-73, 44.73, 3.32 * i)
        s.rod(a - Z * 1.2, a + Z * 3.37, 3.46, STONE, 18)
        s.rod(a + Z * 2.05, a + Z * 2.93, 3.48, TINT, 18)
        s.rod(a + Z * 3.06, a + Z * 3.36, 3.76, WHITE, 18)
    s.rod(q(-73, 44.73, 19.93), q(-73, 44.73, 25.86), 0.132, SILVER, 7, 0.077)
    block(-6.2, 31.4, 6.77, 10.42, 9.36, 1.01, IVORY)
    block(-6.2, 31.5, 9.21, 11.77, 0.91, 4.79, DARK)
    block(-6.2, 26.86, 7.42, 10.73, 0.53, 1.56, DARK)
    v.graphics.panel(q(-6.2, 26.58, 7.45), U, 10.49, 1.52, "years")
    block(-6.2, 30.46, 11.58, 12.86, 9.32, 0.44, WHITE)
    for x in (-10.68, -1.72):
        s.rod(q(x, 26.85, 6.97), q(x, 26.85, 11.57), 0.142, WHITE, 7)
    v.graphics.panel(q(-6.2, 31, 9.77), U, 11.42, 3.15, "event")
    s.flush("Race control · stair drum, galleries and rostrum")
    flag(q(-73, 44.73, 25.83))
    # Slim timing pylon visible down the straight.
    p = q(340, 26.6)
    p.z = v.floor(p) - 0.19
    v.exclude(p, U, 4.7, 4.9)
    s.box(p + Z * 9.02, 3.63, 3.67, 18.14, WHITE, U)
    for x in (-1, 1):
        a = p + U * x * 1.91
        s.box(a + Z * 12, 3.67, 0.32, 16.61, DARK, V)
        for i in range(14):
            v.graphics.panel(a + U * x * 0.17 + Z * (4.92 + i * 0.982), V * x, 3.61, 0.89, "timing")
        v.graphics.panel(a + U * x * 0.17 + Z * 18.94, V * x, 3.6, 1.78, "city")
    s.box(p + Z * 20.3, 4.31, 4.37, 0.32, WHITE, U)
    s.rod(p + Z * 20.4, p + Z * 24.16, 0.091, SILVER, 7)
    footing(s.flush("Pit exit · graphic timing pylon"), "timing pylon", [p])
    flag(p + Z * 24.1, 1.62)
    # The yellow sponsor fascia over the pit lane adjoins the dark Gulf Air span.
    for y in (10.54, 24.84):
        a = q(264.13, y, 0)
        s.rod(a, a + Z * 9.61, 0.166, WHITE, 8)
        s.rod(a + Z * 4.26, q(264.13, 17.44, 8.14), 0.127, SILVER, 7)
    block(264.13, 17.72, 8.75, 0.62, 14.94, 1.98, s.gold)
    for sign in (-1, 1):
        v.graphics.panel(q(264.13 + 0.34 * sign, 17.72, 8.75), -V * sign, 14.87, 1.94, "tyre")
    s.flush("Pit lane · Pirelli span")


def villas(v, lights):
    """Three modules per row on each of the six mapped paddock blocks."""
    for j, ident in enumerate([417, 415, 413, 418, 412, 411]):
        outline = [s.pt(*p) for p in s.data["landmarks"][str(187123000 + ident)][:-1]]
        center = (max(p.x for p in outline) + min(p.x for p in outline)) * 0.5
        c = s.V((center, (max(p.y for p in outline) + min(p.y for p in outline)) * 0.5, 0))
        c.z = v.floor(c)
        v.exclude(c, U, 44.72, 15.58)
        for part in (-1, 0, 1):
            a = c + U * (part * 14.5)
            s.box(a + Z * 2.43, 14.5, 14.2, 8.93, WALL, U)
            for h in (1.91, 5.37):
                for d in (-1, 1):
                    b = a + Z * h + V * d * 7.04
                    s.box(b, 13.51, 0.5, 2.76, TINT, U)
                    for t in range(-3, 4):
                        s.box(b + U * t * 2.18, 0.13, 0.73, 2.81, WHITE, U)
                    s.box(b + Z * 1.33, 13.12, 0.67, 0.14, GOLD, U)
                s.box(a + Z * (h + 1.68), 14.6, 15.06, 0.37, IVORY, U)
            for side in (-1, 1):
                s.box(a + U * 6.95 * side + Z * 4, 0.67, 15.62, 8.66, STONE, U)
            tent(a + Z * 7.66, U, 14.42, 14.85, 2.84, cables=False)
            v.graphics.panel(
                a - V * 7.55 + Z * 3.58, U, 7.11, 0.85, f"team{min(9, (3 * j + part + 1) * 10 // 18)}"
            )
        lights.pool(c - V * 9 + Z * 8.76, 3.38, 25, (1, 0.78, 0.43))
        s.flush("Team villas · block " + str(j + 1))
    # Broadcast compound at the south end of the service lane.
    c = q(-38, 82.88)
    c.z = v.floor(c)
    v.exclude(c, U, 58.8, 30.1)
    s.box(c + Z * 3.02, 57.8, 29.7, 9.23, STONE, U)
    s.box(c + Z * 6.11, 58.1, 29.89, 2.31, TINT, U)
    s.box(c + Z * 7.86, 59, 30.4, 0.44, WHITE, U)
    for k in (-2, -1, 0, 1, 2):
        a = c + U * k * 10.41 + Z * 8.04
        s.box(a, 5.18, 4.41, 2.37, SILVER, U)
        normal = (V + Z * 1.13).normalized()
        s.rod(a + Z * 1.18, a + Z * 1.18 + normal * 1.29, 0.59, WHITE, 13, 2.19)
    s.flush("Media compound · satellite links")


def build(v, lane, lights):
    s.group("04   /   Pit lane and paddock")
    pit = Pit(v)
    service(v, lane, pit)
    loggia(v, lights)
    control(v, lights)
    villas(v, lights)
    transporters(v, pit, [(j // 2, q(17 + j * 14.96, 62), -V) for j in range(20)])
    return pit
