"""The Wing, the pit wall desks and the crossing to the Hamilton Straight hotel.

x follows the surveyed pit lane, y runs into the paddock. The garage floor
has a much gentler grade than the race surface on the other side of the wall.
"""

import studio as s
from trackside import Z, footing
from workshop import Pit, signal_bridge, transporters

origin = s.pt(*s.data["pit"][455])
U = s.unit(s.pt(*s.data["pit"][782]) - origin)
origin.z = 0
V = -s.left(U)

pearl = s.mat("Wing · enamel", "e9ecee", 0.24, 0.25)
zinc = s.mat("Wing · standing seam", "a9afb6", 0.4, 0.31)
lead = s.mat("Wing · powder coating", "272733", 0.3, 0.22)
blade = s.mat("Wing · vermilion", "d42233", 0.31, 0.21)
tint = s.mat("Wing · smoked glass", "243945", 0.17, 0.43)
sky = s.mat("Wing · upper lights", "62879b", 0.24, 0.37)
pv = s.mat("Roof collector", "25354a", 0.22, 0.37)
navy = s.mat("Hilton blue", "1d2e50", 0.32, 0.16)


def point(x, y, z=0):
    return origin + U * x + V * y + Z * z


def block(x, y, z, w, d, h, m):
    s.box(point(x, y, z), w, d, h, m, U)


def floor(x):
    return s.data["pit"][455 + round(x)][2] + 0.036


def garages(v):
    """Three service aisles interrupt the 41 numbered bays on the FIA plan."""
    staff = Pit(v)
    pitch = 7.81
    cells = [*range(1, 16), None, *range(16, 26), None, *range(26, 34), None, *range(34, 42)]
    teams = {7: 7, 10: 9, 13: 8, 17: 5, 20: 0, 23: 1, 28: 2, 31: 3, 34: 6, 37: 4}

    def x_of(number):
        return (cells.index(number) + 0.5) * pitch

    for first, n in teams.items():
        x = x_of(first + 1)
        staff.garage(n, point(x, 10.48, floor(x)), -U, pitch * 3 - 0.027, reach=4.36, doors=3)
    for j, number in enumerate(cells):
        x = (j + 0.5) * pitch
        h = floor(x)
        if number is None:
            block(x, 24.1, h + 4.51, pitch, 27.33, 0.6, lead)
            for side in [-1, 1]:
                block(x + side * 3.67, 24, h + 1.94, 0.43, 27.25, 4.26, zinc)
                for k in range(5):
                    block(x + side * 3.39, 10.59 + 5.87 * k, h + 3.9, 0.34, 0.81, 0.11, s.lamp)
            continue
        block(x, 28.53, h + 1.81, pitch, 19.48, 5.47, zinc)
        block(x, 38.37, h + 2.06, pitch - 0.55, 0.16, 4.02, lead)
        for k in range(7):
            block(x, 38.47, h + 0.32 + 0.534 * k, pitch - 0.78, 0.11, 0.48, s.steel)
        if not any(first <= number < first + 3 for first in teams):
            block(x, 14.48, h + 2.09, pitch, 8.36, 5.17, zinc)
            block(x, 10.25, h + 2.05, pitch - 0.36, 0.21, 4.03, lead)
            for k in range(9):
                block(x, 10.09, h + 0.22 + 0.369 * k, pitch - 0.74, 0.19, 0.345, s.steel)
            label = (
                "FOM"
                if number in (1, 2, 40, 41)
                else "FIA"
                if number <= 6
                else "PIRELLI"
                if number == 16
                else "APEX"
            )
            s.label(label, point(x, 10.11, h + 3.74), -U, 0.58)
        block(x, 8.64, h + 4.43, pitch, 0.77, 0.76, lead)
        block(x, 8.21, h + 4.4, 1.53, 0.12, 0.7, pearl)
        s.label(f"{number:02}", point(x, 8.11, h + 4.42), -U, 0.58, lead)
        block(x, 9.21, h + 4.7, pitch, 3.22, 0.4, zinc)
        block(x, 9.76, h + 4.15, pitch - 0.86, 0.13, 0.11, s.lamp)
    s.flush("International pits · shuttered ends, escape passages and numbered bays")
    # The desks follow the race side, including the change of grade.
    for k, n in zip([-12, 10, 31, 53, 73, 101, 126, 150, 175, 198], teams.values(), strict=True):
        staff.desk(n, v.road.roadside(k, 1, 0.69), -s.heading(k), pitch=2.67)
    trucks = [(n, point(x_of(i + 1) + dx, 49), V) for i, n in teams.items() for dx in (-7, -3, 1, 5)]
    transporters(v, staff, trucks)
    return staff


def folds(v):
    """Continuous glazed hall with a folded leading edge and shallow back slope."""
    v.exclude(point(163, 22), U, 374, 39)
    block(171.9, 23.22, 9.12, 344.1, 29.81, 7.82, lead)
    # A pair of continuous galleries. Break up the reflections with
    # projecting piers, solid spandrels and individual metal mullions.
    for z, y in [(5.75, 7.09), (10.33, 6.13)]:
        block(171.6, 21, z - 0.47, 344.07, 30.86, 0.56, zinc)
        block(171.85, y + 0.25, z + 1.89, 344.6, 0.47, 4.4, tint)
        for i in range(153):
            x = -0.15 + i * 2.251
            if i % 7 in [0, 1, 3]:
                block(x + 1.13, y - 0.028, z + 1.81, 2.233, 0.08, 3.65, sky)
            block(x, y - 0.09, z + 1.88, 0.092, 0.23, 3.9, pearl if i % 4 == 0 else lead)
            if i % 5 == 0:
                block(x, 38.25, z + 1.8, 8.77, 0.23, 2.72, tint)
        block(171.65, y - 0.15, z + 3.04, 344, 0.19, 0.081, zinc)
    # Standing galleries along the front, with labelled fascia boards.
    for x0, x1 in [(0.1, 112.1), (129.3, 224.3), (225.3, 343.3)]:
        x = (x0 + x1) / 2
        w = x1 - x0
        for z, front in [(6.08, 4.89), (10.67, 3.92)]:
            block(x, front + 2.1, z - 0.39, w, 4.32, 0.67, pearl)
            block(x, front - 0.12, z - 0.39, w, 0.27, 0.74, lead)
            block(x, front, z + 0.42, w, 0.08, 0.89, tint)
            for h in (0.19, 1.097):
                block(x, front - 0.13, z + h, w, 0.108, 0.082, s.steel)
            for j in range(round(w / 2)):
                block(x0 + j * 2 + 0.14, front - 0.12, z + 0.5, 0.065, 0.11, 1.29, zinc)
            if z < 7:
                v.graphics.panel(point(x, front - 0.266, z - 0.34), -U, w, 0.93, "depot", round(w / 5.61))
            else:
                v.graphics.panel(point(x, front - 0.266, z - 0.36), -U, w, 0.74, "air", round(w / 5.4))
    deck = s.flush("The Wing · executive suites and trackside galleries")
    deck["support_layer"] = "wing"
    for start, end in [(1, 111), (131, 223), (227, 342)]:
        for z, y in [(6.032, 5.87), (10.614, 5.09)]:
            v.crowd.row(point((start + end) / 2, y, z), -U, end - start, 0.72, standing=True, layer="wing")
    # Sample each fold at both eaves. Short cross panels keep the creases
    # sharp and allow a different pitch at the rear of the hangar.
    edge = [
        (-13, 2.55, 14.72, 15.61),
        (23, 1.91, 15.06, 16.38),
        (38, 0.42, 14.51, 15.82),
        (85, -0.29, 20.91, 16.98),
        (134, 1.13, 14.42, 16.58),
        (170, 0.39, 18.03, 15.84),
        (210, 1.37, 14.47, 16.22),
        (249, -0.16, 19.38, 16.78),
        (308, 1.54, 14.53, 16.63),
        (343.9, 0.73, 16.05, 16.33),
    ]
    for (a, ya, za, ra), (b, yb, zb, rb) in zip(edge, edge[1:]):

        def vertex(x, t, h=0):
            q = (x - a) / (b - a)
            y = ya + (yb - ya) * q
            z = za + (zb - za) * q
            back = ra + (rb - ra) * q
            return point(x, y + (39.7 - y) * t, z + (back - z) * t + h)

        def glass(x):
            e = vertex(x, 0)
            return [point(x, 6.09, 13.47), point(x, 5.8, e.z - 0.71)]

        count = round((b - a) / 2.13)
        for i in range(count):
            start = a + (b - a) * i / count
            end = a + (b - a) * (i + 1) / count
            p, q = glass(start), glass(end)
            s.poly([p[0], p[1], q[1], q[0]], sky if i % 5 == 1 else tint)
            s.rod(p[0], p[1], 0.084, lead, 5)
            for low, high, m in [(0, -0.87, pearl), (-0.87, -1.04, blade), (-1.04, -1.43, lead)]:
                s.poly(
                    [vertex(start, 0, low), vertex(end, 0, low), vertex(end, 0, high), vertex(start, 0, high)], m
                )
            for t0, t1, m in [(0, 0.37, zinc), (0.37, 1, zinc)]:
                s.poly([vertex(start, t0), vertex(start, t1), vertex(end, t1), vertex(end, t0)], m)
            s.poly(
                [
                    vertex(start, 0, -1.41),
                    vertex(end, 0, -1.41),
                    vertex(end, 0.26, -1.42),
                    vertex(start, 0.26, -1.42),
                ],
                lead,
            )
            s.rod(vertex(start, 0, 0.035), vertex(start, 1, 0.035), 0.039, pearl, 5)
            s.poly([vertex(start, 1), vertex(start, 1, -4.42), vertex(end, 1, -4.42), vertex(end, 1)], zinc)
            for j in range(6):
                t = 0.242 + j * 0.114
                if i % 8 == 0:
                    continue
                s.poly(
                    [
                        vertex(start + 0.092, t, 0.107),
                        vertex(start + 0.092, t + 0.105, 0.107),
                        vertex(end - 0.073, t + 0.105, 0.107),
                        vertex(end - 0.073, t, 0.107),
                    ],
                    pv,
                )
            if i % 3 == 1:
                s.rod(point(start, 5.78, 11.12), vertex(start, 0.04, -1.17), 0.17, pearl, 6)
                s.rod(point(start, 5.78, 11.12), vertex(min(end + 1.7, b), 0.09, -1.28), 0.103, zinc, 6)
    s.flush("The Wing · folded roof, soffit, clerestory and photovoltaic cassettes")
    # Tall upswept fin at Club. The black wedge projects beyond the
    # pale end wall, leaving a recessed chequered podium beneath it.
    tip = [(-24.7, 4.26, 32.14), (-18.3, 34.1, 27.11), (5.2, 39.56, 16.06), (3.6, 0.63, 15.91)]
    top = [point(*p) for p in tip]
    s.solid([p - Z * 1.05 for p in top], top, pearl, zinc)
    for a, b in s.ring(top):
        s.rod(a - Z * 0.85, b - Z * 0.85, 0.24, blade, 6)
        s.rod(a - Z * 1.11, b - Z * 1.11, 0.146, lead, 6)
    head = [
        point(-19.2, 6.17, 29.12),
        point(-15.8, 33.9, 25.14),
        point(-8.24, 36.41, 12.17),
        point(-11.1, 6.04, 11.38),
    ]
    s.solid(head, [p + U * 15.17 for p in head], zinc)
    for k in range(13):
        t = k / 13
        s.rod(head[0].lerp(head[1], t), head[3].lerp(head[2], t), 0.035, s.steel, 5)
    block(-3.81, 23.4, 6.21, 11.69, 26.78, 13.54, lead)
    for i in range(12):

        def tile(j, k):
            return point(-16.93 - 0.25 * k, 10.63 + j * 1.55 + 0.13 * k, 7.4 + 1.28 * k - 0.21 * j)

        for k in range(11):
            s.poly(
                [tile(i, k), tile(i + 1, k), tile(i + 1, k + 1), tile(i, k + 1)],
                lead if (i * 3 + k * 7) % 11 else s.iron,
            )
    s.poly([tile(0, 11), tile(12, 11), head[1], head[0]], lead)
    for j in [0, 12]:
        s.poly(
            [tile(j, 11), tile(j, 0), point(-8, 10.65 + 1.55 * j, 5.32), point(-8, 10.65 + 1.55 * j, 19.37)], lead
        )
    block(-14.22, 19.32, 4.51, 11.2, 17.72, 0.68, pearl)
    block(-10, 19.32, 6.26, 0.27, 17.54, 3.79, lead)
    for j in range(16):
        for i in range(3):
            block(-10.17, 11.07 + 1.09 * j, 5.34 + 1.08 * i, 0.12, 1.09, 1.08, pearl if (i + j) % 2 else lead)
    for j in (-1, 0, 1):
        block(-16.29, 19.51 + 2.68 * j, 4.93, 1.75, 2.07, 0.46 if j else 0.84, blade)
    v.graphics.panel(point(-19.86, 19.45, 4.5), V, 17.54, 0.91, "event", 3)
    v.graphics.panel(point(-19.55, 20.08, 15.45), V, 14.84, 3.24, "city")
    for d in (-1, 1):
        block(-12, 19.51 + d * 8.29, 1.72, 4.63, 1.87, 5.22, lead)
    # End cap above the exit road.
    block(344.05, 21.67, 8.78, 0.62, 34.89, 14.17, lead)
    v.graphics.panel(point(344.39, 21.5, 10.73), -V, 25, 5.65, "city")
    s.flush("Club end · fin, podium and race control")


def build(v):
    s.group("03   /   Silverstone Wing")
    staff = garages(v)
    folds(v)
    hotel(v)
    crossing(v)
    signal_bridge(v, 103, spans=(24.22, 10.97), height=7.24)
    # The maroon board hangs above the lights, just beyond the hotel crossing.
    u = v.road.right[103]
    v.graphics.panel(v.road.at(103, 0, 8.04) - s.left(u) * 0.91, u, 21.12, 2.23, "air")
    s.flush("Starting gantry · fascia")
    return staff


def hotel(v):
    """Hilton track-facing hotel. The glazed bar sits on open V-columns."""
    origin = point(126.5, -68.32)
    axis = s.unit(U + V * 0.073)
    normal = s.left(axis)

    def local(x, y, z=0):
        return origin + axis * x + normal * y + Z * z

    def box(x, y, z, w, d, h, m):
        s.box(local(x, y, z), w, d, h, m, axis)

    v.exclude(local(0, 9), axis, 124, 24)
    base = 3.36
    feet = []
    box(0, 9, 1.44, 116.7, 14.06, 4.8, tint)
    box(0, 9.44, 12, 122.63, 17.2, 16.68, navy)
    # Steel trestles and deep navy soffit above the public terrace.
    box(0, 9.12, 4.94, 123, 19.51, 1.27, lead)
    for i in range(-5, 6):
        x = i * 11.5
        foot = local(x, 0.68)
        foot.z = v.floor(foot) - 0.083
        feet.append(foot)
        for d in [-1, 1]:
            s.rod(foot, local(x + 1.75 * d, 0.68, base + 1.04), 0.231, pearl, 7)
    footing(s.flush("Garden Inn · arrival deck and V columns"), "hotel trestles", feet)
    for sign in (1, -1):
        y = 0.35 if sign > 0 else 18.4
        for k in range(4):
            z = 5.89 + k * 3.44
            box(0, y, z + 0.55, 121.66, 1.38, 1.04, zinc)
            box(0, y, z + 2.25, 121.66, 1.26, 2.29, tint)
            box(0, y - sign * 0.86, z + 0.16, 122.3, 1.03, 0.24, pearl)
            for i in range(31):
                x = (i - 15) * 3.86
                box(x, y - 0.66 * sign, z + 2.28, 3.65, 0.16, 2.11, sky if (i + 3 * k) % 5 in [0, 4] else tint)
                box(x + 0.47, y - 0.76 * sign, z + 2.28, 0.075, 0.08, 2.23, pearl)
                box(x - 1.87, y - 0.76 * sign, z + 2.19, 0.19, 0.22, 2.43, lead)
                if sign > 0:
                    box(x - 1.4, y - 0.72, z + 2.26, 0.41, 0.12, 2.09, zinc)
                    if i % 5 == 2:
                        box(x - 0.69, y - 0.83, z + 1.29, 1.51, 0.13, 0.32, blade)
            if sign > 0:
                box(0, y - 1.49, z + 0.8, 121.6, 0.087, 0.75, sky)
                box(0, y - 1.49, z + 1.26, 122.1, 0.114, 0.083, pearl)
                for i in range(64):
                    box((i - 31.5) * 1.907, y - 1.5, z + 0.65, 0.05, 0.083, 1.29, lead)
        box(0, y - sign * 0.7, 19.63, 122.1, 1.55, 0.86, pearl)
    for side in [-1, 1]:
        box(60.87 * side, 9, 12.73, 2.72, 20.26, 14.32, zinc)
        for k in range(4):
            box(62.26 * side, 12.34, 8.14 + 3.46 * k, 0.16, 7.14, 2.08, tint)
    box(0, 9, 20.23, 124.66, 21.14, 0.72, pearl)
    box(0, 9, 20.72, 123.28, 20.13, 0.29, lead)
    box(-17, 11.7, 22.37, 72, 12, 3.36, tint)
    box(-17, 11, 24.2, 74, 14.9, 0.49, zinc)
    for i in range(21):
        box(-51 + i * 3.4, 5.63, 22.41, 0.12, 0.16, 3.38, pearl)
    for x in (32, 42, 52):
        box(x, 12.36, 21.87, 7.28, 7.97, 2.64, zinc)
        for k in range(8):
            box(x, 8.31, 20.98 + k * 0.265, 6.67, 0.16, 0.18, lead)
    for x in (-42, 40):
        box(x, -1.27, 18.4, 15.73, 0.78, 3.67, navy)
        v.graphics.panel(local(x, -1.69, 18.4), axis, 15.12, 3.15, "bridge")
    s.flush("Hamilton Straight · hotel balconies and rooftop restaurant")


def crossing(v):
    """Enclosed pedestrian link across Hamilton Straight and the pit lane."""
    z = 10.86
    x = 121.6
    lo, hi = -69.5, 9
    mid = (lo + hi) / 2
    length = hi - lo
    feet = []
    for y in (-55.6, -10.34):
        for d in (-1, 1):
            p = point(x + 1.76 * d, y)
            p.z = v.floor(p) - 0.116
            feet.append(p)
            block(x + 1.76 * d, y, p.z + 0.61, 1.14, 2.12, 1.22, s.concrete)
            for j in (-1, 1):
                s.rod(p + Z * 0.4, point(x + 2.03 * d, y + 5.14 * j, z - 0.39), 0.31, pearl, 8)
    footing(s.flush("Bridge · paired trestles"), "skybridge feet", feet)
    block(x, mid, z, 5.26, length, 0.65, zinc)
    block(x, mid, z + 3.9, 5.32, length, 0.32, pearl)
    block(x, mid, z + 3.66, 5.16, length, 0.18, lead)
    for i in range(20):
        y = lo + length * (i + 0.5) / 20
        block(x, y, z + 3.47, 4.62, 0.13, 0.15, s.steel)
        block(x, y, z + 3.39, 2.44, 0.14, 0.08, s.lamp)
    for d in [-1, 1]:
        for top in (z + 0.21, z + 3.39):
            block(x + d * 2.47, mid, top, 0.19, length, 0.25, pearl)
        for i in range(32):
            y = lo + length * i / 32
            dy = length / 32
            a, b = [z + 0.22, z + 3.55][:: (-1 if i % 2 else 1)]
            block(x + 2.23 * d, y + dy * 0.5, z + 1.95, 0.08, dy - 0.032, 3.27, sky if i % 5 else tint)
            block(x + 2.48 * d, y, z + 1.84, 0.118, 0.123, 3.46, zinc)
            s.rod(point(x + 2.46 * d, y, a), point(x + 2.46 * d, y + dy, b), 0.118, pearl, 6)
    v.graphics.panel(point(x - 2.68, mid, z + 1.94), V, length, 3.36, "strip", 5)
    v.graphics.panel(point(x + 2.68, mid, z + 1.98), -V, length, 3.18, "strip", 5)
    s.flush("Covered pedestrian link · lattice and glass")
