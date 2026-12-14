"""The white pit balconies, limestone villas and branching shade canopies at Lusail."""

from itertools import groupby
from math import sin, tau

import studio as s
from floodlights import bank
from trackside import Z, attribute, footing
from workshop import Pit

STONE = s.mat("Lusail · honed limestone", "d8bda2", grain=2.8)
BONE = s.mat("Lusail · ivory composite", "ede9db", 0.36, 0.13)
SILVER = s.mat("Lusail · satin nickel", "ccd0cf", 0.32, 0.48)
DARK = s.mat("Lusail · soffit", "32303a", 0.52)
GOLD = s.mat("Lusail · anodised gold", "c5a362", 0.41, 0.59)
WINE = s.mat("Al Adaam", "84153c")
TINT = s.mat("Glazing · indigo", "2a3647", 0.18, 0.53)
GLOW = s.neon("Spectrum · rose", "fd2041", 2.4)
AMBER = s.neon("Spectrum · soft gold", "e6ac61", 2.8)
DISPLAY = s.neon("Spectrum · display", "9ed8e1", 1.9)
# FIA garage plan, 1 to 50 from the pit entrance. The three vehicle
# passages between numbered doors occupy a full pitch each.
# fmt: off
DOORS = [
    "FOM", "FOM", "FIA", "FIA", "FIA", "FIA",
    0, 0, 0, (0,1), 1, 1, 1, 2, 2, 2, (2,3), 3, 3, 3,
    4, 4, 4, (4,5), 5, 5, 5, 6, 6, 6, 6, 7, 7, 7,
    8, 8, 8, (8,9), 9, 9, 9, "FIA VIP", "WALK", "FIA VIP", "FIA VIP", "FIA VIP",
    "VIP", "VIP", "VIP", "VIP",
]
# fmt: on
STOPS = [30, 53, 80, 105, 131, 158, 184, 201, 235, 260]
PITCH = 6.88
U = s.unit(s.pt(0.48, 0.877))
V = s.left(U)
A = s.line[0].copy()
A.z = 0.0


def q(k, y, z=0):
    return A - U * k + V * y + Z * z


def block(k, y, z, w, d, h, m):
    s.box(q(k, y, z), w, d, h, m, U)


def banner(p, size=1.44):
    """The serrated line has nine white points, including the two half edges."""
    u = s.unit(s.pt(0.77, -0.44))
    v = s.left(u)
    uv = []

    def piece(a, b, i, j, material):
        face = []
        for x, y in [(a[i], i / 18), (b[i], i / 18), (b[j], j / 18), (a[j], j / 18)]:
            wave = sin(6 * x + 0.68 * y) * x**0.7
            face.append(p + size * (u * x * 2.545 + v * wave * 0.21 - Z * (y + 0.073 * x)))
            uv.append((x, y))
        s.poly(face, material)

    columns = [[0.294 + 0.087 * (i % 2) for i in range(19)]]
    for i in range(1, 9):
        columns.append([x + (1 - x) * i / 8 for x in columns[0]])
    for j in range(18):
        piece([0] * 19, columns[0], j, j + 1, BONE)
        for a, b in zip(columns, columns[1:]):
            piece(a, b, j, j + 1, WINE)
    attribute(s.flush("Al Adaam · nine point flag"), uv, "Flags")


def workshops(v, lane, pit):
    centers = [-28.9 + PITCH * (j + 0.5 + sum(j >= p for p in [4, 22, 40])) for j in range(50)]

    def group(item):
        j, team = item
        return team, j >= 4, j >= 22, j >= 40

    for (entry, *_), bays in groupby(enumerate(DOORS), group):
        if not isinstance(entry, int):
            continue
        index = [j for j, _ in bays]
        k = (centers[index[0]] + centers[index[-1]]) / 2
        h = lane(682 + round(k), 0).z - 0.024
        pit.garage(entry, q(k, 27.1, h), U, PITCH * len(index) - 0.11, reach=6.3, doors=len(index))

    for j, entry in enumerate(DOORS):
        k = centers[j]
        h = lane(682 + round(k), 0).z
        block(k, 31.6, h - 0.76, PITCH, 9.39, 1.39, s.concrete)
        block(k, 28.5, (h + 3.99 + 6.84) / 2, PITCH, 3.08, 6.84 - h - 3.93, DARK)
        if not isinstance(entry, int) and entry != "WALK":
            block(k, 31.6, h + 2.2, PITCH, 9.1, 4.5, DARK)
            for z in range(12):
                block(k, 26.96, h + 0.14 + z * 0.274, PITCH - 0.18, 0.14, 0.26, SILVER)
            if isinstance(entry, str):
                s.label(entry, q(k, 26.83, h + 3.68), U, 0.71, BONE)
            else:
                for sign, team in zip((-1, 1), entry):
                    v.graphics.panel(q(k + sign * 1.66, 26.81, h + 3.7), U, 3.25, 0.7, f"team{team}")
                    block(k + sign * 1.66, 26.87, h + 3.21, 3.34, 0.08, 0.16, pit.trim[team])
        block(k - PITCH * 0.5, 26.68, h + 1.92, 0.38, 0.89, 4.01, BONE)
        block(k - PITCH * 0.5, 26.2, h + 3.61, 0.79, 0.12, 0.62, DARK)
        s.label(f"{j + 1:02d}", q(k - PITCH * 0.5, 26.13, h + 3.6), U, 0.49, s.white)
        block(k, 26.67, h + 4.06, PITCH - 0.27, 0.34, 0.102, s.pearl)
        block(k, 25.16, h + 0.018, 0.094, 3.39, 0.012, s.white)
    s.flush("Fifty numbered bays · sills and shutters")

    for team, k in enumerate(STOPS):
        pit.desk(team, v.road.roadside(k, 1, 0.22), U, 2.51)
        j = 682 + k
        p = lane(j, 4.92, 0.029)
        s.box(p, 6.81, 2.74, 0.012, s.slate, U)
        for side in (-1, 1):
            x = p + U * (1.82 * side) + Z * 0.009
            s.box(x, 0.174, 2.74, 0.01, pit.trim[team], U)
            for d in (-1, 1):
                s.box(x + V * 1.29 * d, 0.89, 0.15, 0.014, s.white, U)
        s.box(p + V * 1.92, 5.17, 0.19, 0.01, pit.trim[team], U)
        s.flush(f"Crew {team} · tyre marks and box")


def galleries(v, lights):
    v.exclude(q(132, 41), U, 406, 36)
    block(132, 45.9, 2.6, 402, 21.86, 8.84, STONE)
    block(132, 44.7, 11.43, 400, 22.4, 10.7, DARK)
    block(132, 55.6, 9.44, 402, 2.1, 7.97, BONE)
    # A white edge and a deep reveal wrap around each slender slab.
    for floor, h in enumerate([6.79, 11.91, 17.21]):
        front = [24.38, 23.55, 22.72][floor]
        block(132, (57 + front) / 2, h - 0.31, 402.0, 57 - front, 0.62, BONE)
        block(132, front - 0.14, h - 0.13, 402.2, 0.22, 0.38, BONE)
        block(132, front - 0.21, h - 0.58, 402.1, 0.17, 0.113, SILVER)
        s.flush("Paddock Club · cantilevered floor")["support_layer"] = f"balcony{floor}"
        if floor == 2:
            break
        for j in range(52):
            k = -69 + (j + 0.5) * 402 / 52
            for x in [-2.58, 0, 2.58]:
                pane = q(k + x, front + 0.08, h + 0.64)
                s.box(pane, 2.51, 0.099, 1.24, TINT, U)
                s.box(pane - U * 1.273, 0.064, 0.18, 1.27, SILVER, U)
                block(k + x, 29.87, h + 2.23, 2.52, 0.34, 4.42, s.rooms[(j + floor) % 4] if j % 4 else TINT)
                block(k + x + 1.25, 29.63, h + 2.23, 0.12, 0.22, 4.47, SILVER)
            block(k, front + 0.047, h + 1.27, 7.74, 0.18, 0.074, SILVER)
            block(k, front + 0.94, h + 4.5 + 0.18 * floor, 6.93, 0.31, 0.152, s.pearl)
            block(k, front + 0.74, h + 2.31, 0.29, 0.39, 4.71, BONE)
            block(k, 56.9, h + 1.88, 7.49, 0.68, 3.7, TINT)
            block(k, 57.27, h + 3.49, 7.7, 0.09, 0.13, AMBER)
            if k > 283:
                # Red uplight under the open, V-braced north terrace.
                for side in [-1, 1]:
                    s.rod(q(k, front + 0.49, h), q(k + 1.58 * side, front + 0.49, h + 4.9), 0.298, BONE, 9)
                block(k, front + 0.46, h + 0.14, 0.85, 0.73, 0.1, GLOW)
            if j % 3 == 0 and floor == 0:
                v.graphics.panel(q(k, front - 0.27, h - 0.36), U, 7.61, 0.55, "city")
            if floor == 0:
                v.graphics.panel(q(k, 57.4, h + 1.92), -U, 7.42, 2.78, f"team{(j // 5) % 10}")
        for j in range(16):
            k = -56 + 25 * j
            v.crowd.row(q(k, front + 1.32, h + 0.003), U, 22.7, 0.8, True, f"balcony{floor}")
            if floor == 1 and k >= 269:
                lights.pool(q(k, 24.6, h + 2.1), 4.5, 19, (1.0, 0.039, 0.022), size=7.9)
        s.flush("Hospitality · rear video walls and front rails")
    for i in range(24):
        k = -62 + 16.74 * i
        block(k, 45, 17.89, 9.91, 5.98, 1.35, SILVER)
        for t in range(7):
            block(k, 42, 17.46 + t * 0.145, 9.66, 0.07, 0.05, DARK)
        p = q(k, 24, 17.12)
        s.rod(p, p + Z * 3.16, 0.072, BONE, 6)
        bank(p + Z * 3.1, -V, cols=5)
        if i % 2 == 0:
            lights.pool(q(k, 25.4, 9.32), 3.64, 25.0, (1, 0.854, 0.67), size=12)
    s.flush("Service plant and roof luminaires")
    for k in range(-55, 331, 27):
        p = q(k, 32, 17.1)
        s.rod(p, p + Z * 6, 0.064, SILVER, 7)
        s.flush("Balcony · roof mast")
        banner(p + Z * 5.97, 1.72)


def race_control(v):
    """Bronze end tower, glazed timing gallery and external stair drum."""
    for j in range(4):
        h = 4.44 + 4.32 * j
        block(-53, 42, h - 1.6, 32.14, 32.8, 4.37, STONE)
        block(-53, 26, h - 0.6, 32.6, 4.63, 2.48, TINT)
        block(-53, 26, h + 0.79, 33.14, 5.02, 0.55, BONE)
        for k in range(-68, -35, 3):
            block(k, 23.58, h - 0.6, 0.15, 0.36, 2.86, GOLD)
        block(-53, 23.37, h + 0.78, 33.25, 0.19, 0.09, AMBER)
    block(-51, 47.4, 14.69, 14.17, 10.34, 28.49, STONE)
    for i in range(4):
        h = 17.38 + 3.22 * i
        block(-51, 44.22, h, 14.55, 8.22, 2.71, TINT)
        block(-51, 43.9, h + 1.42, 15.62, 10.23, 0.32, BONE)
    for j in range(2):
        p = q(-54 + 6 * j, 48, 28.84)
        s.rod(p, p + Z * (6 + 2 * j), 0.13, SILVER, 6)
        s.rod(p + Z * (5.98 + 2 * j), p + Z * (6.33 + 2 * j), 0.153, s.hot, 7)
    block(-52.4, 23.02, 8.87, 24.1, 2.33, 4.52, DARK)
    v.graphics.panel(q(-52.4, 21.81, 8.87), U, 23.98, 4.21, "city")
    s.flush("Race control · timing tower")
    spiral(v, q(337.3, 44), 4.7, 17.12)
    # Pit exit clock and a marshal signal, clear of the fast lane.
    k = 395
    p = v.road.at(k, 10.15)
    a = p.copy()
    a.z = v.floor(p) - 0.16
    s.rod(a, p + Z * 6.18, 0.163, SILVER)
    center = p + V * 5.94 + Z * 5.86
    s.box(center, 12.23, 0.57, 1.94, s.green, V)
    for d in [-1, 1]:
        v.graphics.panel(center + d * U * 0.307, V * d, 12.15, 1.87, "time", 2)
    s.box(p + Z * 1.52, 0.36, 0.37, 1.7, s.black, V)
    s.rod(p + Z * 1.78 + U * 0.164, p + Z * 1.78 + U * 0.238, 0.15, DISPLAY, 10)
    footing(s.flush("Pit exit · timekeeper"), "clock support", [a])


def spiral(v, p, radius, top):
    base = v.floor(p)
    p.z = base - 0.16
    h = top - p.z
    s.rod(p, p + Z * h, 0.54, BONE, 14)
    count = round(h / 0.18)
    for j in range(count):
        u = s.az(j * tau / 33)
        e = s.az((j + 1) * tau / 33)
        a = p + Z * (h * j / count)
        b = p + Z * (h * (j + 1) / count)
        row = [a + u * 0.39, a + u * radius, a + e * radius, a + e * 0.39]
        s.solid(row, [c + Z * 0.15 for c in row], BONE)
        s.panel(a + u * radius, b + e * radius, 1.19, BONE)
        s.rod(a + u * radius + Z * 1.19, b + e * radius + Z * 1.19, 0.054, GOLD, 5)
    footing(s.flush("Club · spiral staircase"), "stair foundations", [p])


def parasol(v, c, radius, height, lights):
    """Branch twice to carry an open triangular grille, with a scalloped rim."""
    c.z = v.floor(c) - 0.14
    s.rod(c, c + Z * (height - 0.4), 0.38, BONE, 10, 0.25)
    prev = []
    for i, (frac, n, rise) in enumerate([(0.14, 6, -2.68), (0.41, 12, -0.99), (0.72, 24, -0.23), (1, 48, 0)]):
        tips = []
        for j in range(n):
            t = tau * (j + 0.31) / n
            p = c + s.az(t) * (radius * frac) + Z * (height + rise + 0.16 * sin(t * 6))
            tips.append(p)
            if not i:
                s.rod(c + Z * (height - 4.85), p, 0.19, BONE, 6)
            else:
                s.rod(prev[j // 2], p, 0.135 - 0.02 * i, BONE, 5)
                if j % 2:
                    s.rod(prev[(j // 2 + 1) % len(prev)], p, 0.104 - 0.015 * i, BONE, 5)
        for a, b in s.ring(tips):
            s.rod(a, b, 0.127 if i == 3 else 0.072, BONE, 5)
        prev = tips
    s.rod(c + Z * (height - 3.1), c + Z * (height - 2.78), 0.45, AMBER, 9)
    footing(s.flush("Plaza · branching shade"), "shade bases", [c])
    lights.pool(c + Z * (height - 3.4), 4.64, 23, (1.0, 0.69, 0.34), size=10)
    v.exclude(c, U, 2.33, 2.33)


def villas(v, lights):
    """Four banks of four hospitality villas across the shaded promenade."""
    s.group("04   /   Hospitality villas")
    for a, b in [(-38.2, 40.3), (50, 121.8), (145, 216.5), (224, 296.8)]:
        width = (b - a) / 4
        v.exclude(q((a + b) / 2, 85), U, b - a + 2, 27)
        for j in range(4):
            k = a + (j + 0.5) * width
            z = v.floor(q(k, 82))
            block(k, 85, z + 4.12, width - 0.43, 22.1, 10.11, STONE)
            block(k, 73.72, z + 3.62, width - 1.88, 1.54, 6.84, TINT)
            for h in (z + 3.63, z + 8.5):
                block(k, 74.87, h, width, 7.23, 0.63, BONE)
                block(k, 71.23, h - 0.33, width, 0.11, 0.11, AMBER)
                for dx in range(-6, 7, 3):
                    block(k + dx, 73.01, h - 2.31, 0.17, 0.59, 3.53, GOLD)
            block(k, 71.9, z + 4.64, width - 0.21, 0.11, 1.29, s.glass)
            block(k, 71.83, z + 5.27, width - 0.2, 0.17, 0.053, BONE)
            block(k, 91, z + 9.29, width - 3.92, 8.72, 1.53, BONE)
        s.flush("Limestone villas and glazed loggias")
        for k in (a + 10, b - 10):
            parasol(v, q(k, 64.4), 7.21, 10.4, lights)
    # Elevated walk over the public plaza linking the two hospitality wings.
    block(132, 85, 8.67, 11.2, 58.7, 4.14, TINT)
    for h in (6.44, 10.9):
        block(132, 85, h, 11.8, 59.1, 0.47, BONE)
        for d in (-1, 1):
            block(132 + 5.93 * d, 85, h, 0.17, 58.7, 0.14, AMBER)
    for y in range(58, 114, 4):
        block(132, y, 8.73, 11.55, 0.14, 4.2, SILVER)
    s.flush("Skywalk from hospitality")
    for k in (-43, 134, 315):
        parasol(v, q(k, 64.37), 8.87, 15.7, lights)


def build(v, lane, lights):
    s.group("03   /   Pit building · 402 metres")
    pit = Pit(v)
    workshops(v, lane, pit)
    galleries(v, lights)
    race_control(v)
    villas(v, lights)
    return pit.staff
