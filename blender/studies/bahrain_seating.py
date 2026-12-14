"""The two permanent galleries and six separate demountable shelters at Sakhir."""

from math import pi, sin

import studio as s
from bahrain_paddock import STONE, WALL
from bahrain_tower import COOL, DARK, FABRIC, GOLD, IVORY, SILVER, TINT, WHITE
from floodlights import bank
from trackside import Z, footing


def edge(v, ident, start, end):
    """The order of the two front corners determines which way the seats face."""
    rim = s.data["landmarks"][str(ident)]
    a, b = s.pt(*rim[start]), s.pt(*rim[end])
    c = (a + b) * 0.5
    c.z = max(v.floor(a.lerp(b, i / 12)) for i in range(13)) + 0.21
    return c, s.unit(b - a), (a - b).length - 0.35


def shell(v, lights, c, u, length, rows, deck, rise, main):
    """Rear loges with scalloped fabric stretched over arched radial trusses."""
    w = s.left(u)
    depth = rows * 0.84 + (2.46 if main else 0)
    top = deck + rows * rise + (0.67 if main else 0)
    n = round(length / 12.6)
    bay = length / n
    back = depth + 0.9
    ledge = top + 4.52
    h = ledge + 1.62

    def point(x, y, z):
        return c + u * x + w * y + Z * z

    feet = []
    for i in range(n):
        x = bay * (i + 0.5) - length * 0.5
        a = point(x, back + 2.1, 0)
        foot = a.copy()
        foot.z = v.floor(foot) - 0.19
        feet.append(foot)
        cap = a + Z * (top + 4.66)
        s.box((foot + cap) * 0.5, bay, 5.32, cap.z - foot.z, STONE, u)
        s.box(point(x, back - 0.61, top + 2.07), bay, 0.43, 4.42, TINT, u)
        for j in range(5):
            t = x + bay * (j / 5 - 0.5)
            s.box(point(t, back - 0.94, top + 2.22), 0.136, 0.27, 4.44, SILVER, u)
            s.box(
                point(t + bay / 10, back - 0.88, top + 3.27),
                bay * 0.19,
                0.086,
                0.65,
                s.rooms[(i + j) % 4] if j % 3 else TINT,
                u,
            )
        s.box(point(x, back - 0.39, ledge), bay, 2.34, 0.49, IVORY, u)
        s.box(point(x, back - 1.65, ledge - 0.18), bay * 0.91, 0.19, 0.099, GOLD, u)
        s.box(point(x, back + 4.8, top + 2.1), bay - 0.74, 0.115, 3.41, TINT, u)
        s.box(point(x, back + 4.98, top + 3.83), bay - 0.45, 0.32, 0.24, WHITE, u)
        if i % 3 == 0:
            s.box(point(x, back + 4.96, top * 0.5), 3.77, 2.51, top * 1.34, WALL, u)
    footing(s.flush("Hospitality suites · glass boxes and stairwells"), "suite foundations", feet)
    v.exclude(c + w * (back + 2.61), u, length, 8.21)

    # At the open edge the points project forward of the flat hem. The
    # centre of each bay is pulled up between stays and slopes at the back.
    def rib(x, t, a=0):
        arc = sin(pi * t)
        bow = sin(pi * a)
        z = h + 1.53 * (1 - t) + arc * 1.73 + bow * (0.95 + 1.17 * arc)
        y = -2.22 + (back + 6.99) * t + bow * 2.73 * (1 - t) ** 4
        return point(x, y, z)

    for i in range(n + 1):
        x = i * bay - length * 0.5
        leg = point(x, back + 2.43, ledge)
        high = rib(x, 0.79) + Z * 1.83
        s.rod(leg, high, 0.17, WHITE, 7, 0.092)
        s.rod(high, rib(x, 0.22), 0.054, SILVER, 5)
        s.rod(high, rib(x, 1), 0.067, WHITE, 5)
        for j in range(12):
            a, b = rib(x, j / 12), rib(x, (j + 1) / 12)
            s.rod(a, b, 0.108, WHITE, 5)
            s.rod(a - Z * 0.97, b - Z * 0.97, 0.072, IVORY, 6)
            s.rod(a - Z * (j % 2 * 0.97), b - Z * ((j + 1) % 2 * 0.97), 0.045, WHITE, 5)
            if i < n:
                for k in range(6):
                    left = x + k * bay / 6
                    right = left + bay / 6
                    points = [
                        rib(left, j / 12, k / 6),
                        rib(right, j / 12, (k + 1) / 6),
                        rib(right, (j + 1) / 12, (k + 1) / 6),
                        rib(left, (j + 1) / 12, k / 6),
                    ]
                    s.poly(points, FABRIC)
                    if j == 0:
                        s.rod(points[0], points[1], 0.068, IVORY, 5)
                    if k == 2 and j in (3, 8):
                        s.rod(points[1], points[1] - Z * 0.96, 0.046, DARK, 5)
                        s.box(points[1] - Z * 0.95, 1.09, 0.69, 0.197, GOLD, u)
        s.rod(rib(x, 0.37) - Z * 0.89, leg, 0.11, SILVER, 6)
        s.rod(rib(x, 0.61) - Z * 0.89, leg, 0.15, SILVER, 6)
        lamp = rib(x, 0.152) - Z * 1.26
        s.box(lamp, 0.74, 0.73, 0.66, DARK, u)
        s.box(lamp - Z * 0.34, 0.67, 0.63, 0.078, COOL, u)
        if i % 2 == 0:
            head = rib(x, 0.108) + Z * 2.64
            s.rod(rib(x, 0.108) - Z * 0.26, head, 0.115, SILVER, 7)
            bank(head, -w, cols=4)
            lights.pool(point(x, depth * 0.47, h - 1.76), 7.68, 32, (1, 0.662, 0.284), size=18)
        if i < n:
            s.rod(rib(x, 0.41) - Z * 0.64, rib(x + bay, 0.41) - Z * 0.64, 0.049, SILVER, 5)
            s.rod(rib(x, 0.55) - Z * 0.88, rib(x + bay, 0.55) - Z * 0.88, 0.052, SILVER, 5)
        s.flush("Scalloped roof · cantilevers and illuminated hem")


def main_stand(v, lights):
    c, u, length = edge(v, 187123419, 3, 0)
    w = s.left(u)
    deck, rise = 2.65, 0.403
    v.plinth = WALL
    v.stand("Main · lower", 0, -1, 0, length, 11, deck=deck, rise=rise, footprint=(c, u), banner="gulf")
    upper = deck + 11 * rise + 0.67
    a = c + w * 9.24 + Z * (upper - 0.3)
    s.box(a + w * 1.23 - Z * 0.1, length, 2.54, 0.27, WHITE, u)
    for z in (0.6, 1.04):
        s.rod(a - u * length * 0.5 + Z * z, a + u * length * 0.5 + Z * z, 0.042, SILVER, 5)
    for i in range(156):
        b = a + u * (i / 155 - 0.5) * length
        s.rod(b - Z * 0.11, b + Z * 1.08, 0.038, SILVER, 6)
    s.flush("Main · cross aisle and handrails")
    v.stand("Main · upper", 0, -1, 0, length, 12, deck=upper, rise=rise, footprint=(c + w * 11.7, u))
    shell(v, lights, c, u, length, 23, deck, rise, True)
    v.plinth = None


def oasis(v, lights):
    c, u, length = edge(v, 187123414, 3, 0)
    w = s.left(u)
    deck, rise = 6.61, 0.42
    v.plinth = STONE
    v.stand("Beyon · Oasis", 0, 1, 0, length, 21, deck=deck, rise=rise, footprint=(c, u), banner="beyon")
    v.plinth = None
    # Support race workshops opening onto the strip, directly under the seating.
    for j in range(32):
        x = length * ((j + 0.5) / 32 - 0.5)
        p = c + u * x - w * 0.44
        floor = p.copy()
        floor.z = v.floor(p) - 0.26
        cap = p + Z * (deck - 1.68)
        s.box((floor + cap) * 0.5, length / 32, 0.95, cap.z - floor.z, IVORY, u)
        for i in range(9):
            z = floor.lerp(cap, (i + 0.5) / 9)
            s.box(z - w * 0.5, length / 32 - 0.53, 0.13, (cap.z - floor.z) / 9 - 0.026, SILVER, u)
        s.box(cap - w * 0.11, length / 32, 1.62, 0.47, WHITE, u)
        s.box(cap - w * 0.83 - Z * 0.43, 2.17, 0.48, 0.13, COOL, u)
    s.flush("Oasis · support pits and shutter fronts")
    shell(v, lights, c, u, length, 21, deck, rise, False)
    # The square lift block with horizontal black window bands is visible
    # end-on when looking south from University.
    for sign in (-1, 1):
        a = c + u * sign * (length * 0.5 + 4.9) + w * 10.5
        a.z = v.floor(a) - 0.38
        v.exclude(a, u, 10.23, 21.34)
        s.box(a + Z * 9.01, 9.86, 20.64, 18.82, WALL, u)
        for j in range(4):
            b = a + Z * (3.19 + j * 4.27)
            s.box(b, 10, 20.9, 2.12, TINT, u)
            s.box(b + u * 4.87 * sign, 1.2, 5.65, 4.33, IVORY, u)
            s.box(b + Z * 1.21, 10.32, 21.43, 0.32, WHITE, u)
        s.box(a + Z * 19.35, 5.23, 5.87, 3.77, STONE, u)
        s.rod(a + Z * 21.21, a + Z * 23.16, 0.19, SILVER, 7)
        bank(a + Z * 23.11, u * sign, cols=4)
        footing(s.flush("Beyon · lift tower"), "Beyon foundations", [a])


def scaffold(v, lights, name, ident, start, end):
    c, u, length = edge(v, ident, start, end)
    w = s.left(u)
    rows = 21
    rise = 0.406
    deck = 2.28
    depth = rows * 0.84
    v.stand(name, 0, -1, 0, length, rows, deck=deck, rise=rise, footprint=(c, u), banner="city")
    n = round(length / 8.56)
    pitch = length / n
    front = c + w * 0.64 + Z * (deck + rows * rise + 5.06)
    back = c + w * (depth + 0.86) + Z * (deck + rows * rise + 3.55)
    for j in range(n + 1):
        offset = u * pitch * (j - n * 0.5)
        a, b = front + offset, back + offset
        foot = c + offset + w * (depth - 0.33) + Z * (deck + rows * rise - 0.4)
        s.rod(foot, b + Z * 0.61, 0.129, SILVER, 6)
        s.rod(foot, a.lerp(b, 0.46) - Z * 0.83, 0.085, IVORY, 5)
        s.rod(a, b, 0.148, SILVER, 6)
        s.rod(a - Z * 0.89, b - Z * 0.89, 0.106, SILVER, 5)
        for t in range(11):
            s.rod(
                a.lerp(b, t / 11) - Z * 0.89 * (t % 2),
                a.lerp(b, (t + 1) / 11) - Z * 0.89 * ((t + 1) % 2),
                0.052,
                WHITE,
                4,
            )
        s.box(a - Z * 0.91, 1.38, 0.62, 0.29, COOL, u)
        if j == n:
            continue
        s.poly([a, a + u * pitch, b + u * pitch, b], FABRIC)
        s.rod(a, a + u * pitch, 0.17, WHITE, 6)
        s.rod(a - Z * 0.91, a + u * pitch - Z * 0.91, 0.095, IVORY, 6)
        s.box(b + u * pitch * 0.5 - Z * 1.31, pitch, 0.23, 2.71, WALL, u)
        if j % 3 == 1:
            lights.pool(a.lerp(b, 0.48) + u * pitch * 0.5 - Z * 1.18, 4.11, 25, (0.96, 0.911, 1), size=14)
    s.flush(name + " · shade trusses")


def build(v, lights):
    s.group("05   /   Main, Beyon and six temporary stands")
    main_stand(v, lights)
    oasis(v, lights)
    for spec in (
        ("First Turn", 271535967, 3, 2),
        ("University 1", 271535984, 2, 3),
        ("University 2", 271535959, 1, 2),
        ("University 3", 271535961, 2, 3),
        ("Victory 1", 271535964, 0, 1),
        ("Victory 2", 271535981, 3, 0),
    ):
        scaffold(v, lights, *spec)
    for k, d, width, yaw in [
        (612, 1, 12, 0.57),
        (871, 1, 10, 0.12),
        (2897, -1, 12, 0.29),
        (4592, 1, 9, 0.17),
        (4744, 1, 10, 0.09),
    ]:
        v.screen(k, d, v.road.barrier(k, d) + 10.21, width, yaw)
