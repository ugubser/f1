"""Spa's two paddocks · the Formula 1 building and the original Endurance pits."""

from itertools import groupby
from math import cos, pi, sin

import studio as s
from trackside import Z, footing
from workshop import Pit, signal_bridge, transporters

slate = s.mat("Ardennes · slate", "272a32", 0.39, 0.28)
vermilion = s.mat("Ardennes · oxide red", "be1d32", 0.35, 0.22)
enamel = s.mat("White enamel", "f0efed", 0.24, 0.22)
seam = s.mat("Galvanised seams", "adb5be", 0.34, 0.34)
smoke = s.mat("Pit windows · dark", "222e3b", 0.14, 0.48)
glass = s.mat("Pit windows · sky", "526b7a", 0.17, 0.47)
lead = s.mat("Pit doors · anthracite", "38383d", 0.41, 0.33)
green = s.mat("La Source · wall", "064d34", 0.71)
blue = s.mat("Wallonia blue", "185da0", 0.44)
brick = s.mat("Decorative brick", "993527", 0.72)
walnut = s.mat("Upper storey timbers", "3a302d", 0.58)

# The apron climbs about six metres over the length of the pit building.
P = s.pt(*s.data["pit"][262])
U = s.unit(s.pt(*s.data["pit"][560]) - P)
P.z = 0
V = -s.left(U)
PITCH = 6.28


def p(x, y, z=0):
    return P + U * x + V * y + Z * z


def box(x, y, z, a, b, h, color):
    s.box(p(x, y, z), a, b, h, color, U)


def surface(x):
    return s.data["pit"][round(262 + x)][2]


def garages(v):
    staff = Pit(v)
    slots = []
    for i in range(1, 43):
        slots.append(i)
        if i in (2, 8, 14, 21, 27, 33, 39):
            slots.append(None)
    # The 2024 service plan lists 42 numbered doors and seven gaps.
    # Assign the dominant occupant at shared doors. Keep all seven
    # through-aisles open under the terrace, including Ferrari's split.
    teams = {6: 0, 9: 1, 13: 2, 16: 3, 21: 4, 25: 5, 28: 9, 32: 6, 35: 8, 39: 7}
    allocation = {
        n: t
        for n, t in zip(
            range(6, 42),
            (
                0,
                0,
                0,
                1,
                1,
                1,
                1,
                2,
                2,
                2,
                3,
                3,
                3,
                3,
                9,
                4,
                4,
                4,
                5,
                5,
                5,
                5,
                9,
                9,
                9,
                9,
                6,
                6,
                6,
                8,
                8,
                8,
                8,
                7,
                7,
                7,
            ),
            strict=True,
        )
    }

    def centre(ix):
        return -14.8 + (ix + 0.5) * PITCH

    for team, run in groupby(enumerate(slots), lambda pair: allocation.get(pair[1])):
        if team is None:
            continue
        bays = list(run)
        x = (centre(bays[0][0]) + centre(bays[-1][0])) * 0.5
        staff.garage(team, p(x, 10.55, surface(x)), -U, PITCH * len(bays) - 0.04, reach=4.26, doors=len(bays))
    for ix, door in enumerate(slots):
        x = centre(ix)
        z = surface(x)
        if not door:
            for d in (-1, 1):
                box(x + d * 2.98, 23.6, z + 1.86, 0.31, 26.3, 5.31, seam)
                for y in [11.2, 15.6, 20.1, 24.6, 29.1, 33.6]:
                    box(x + d * 2.74, y, z + 4.07, 0.28, 1.1, 0.09, s.lamp)
            box(x, 23.6, z + 4.6, PITCH, 26.3, 0.41, slate)
            continue
        # Roller doors at the paddock and the officials' bays.
        box(x, 27.91, z + 1.6, PITCH, 18.64, 5.82, lead)
        box(x, 37.31, z + 1.95, PITCH - 0.41, 0.21, 4.03, slate)
        for j in range(8):
            box(x, 37.47, z + 0.19 + j * 0.475, PITCH - 0.79, 0.16, 0.453, seam)
        if door not in allocation:
            box(x, 14.25, z + 1.88, PITCH, 8.84, 5.47, lead)
            for j in range(9):
                box(x, 9.79, z + 0.23 + j * 0.44, PITCH - 0.51, 0.12, 0.41, seam)
            s.label("FIA" if 2 <= door <= 5 else "FOM", p(x, 9.67, z + 2.62), -U, 0.98, slate)
        box(x, 9.07, z + 4.74, PITCH, 3.25, 0.52, seam)
        box(x, 7.54, z + 4.61, PITCH, 0.37, 1.02, slate)
        box(x, 7.29, z + 4.62, 1.16, 0.21, 0.91, enamel)
        s.label(str(door), p(x, 7.16, z + 4.62), -U, 0.74, slate)
        box(x, 8.46, z + 4.39, 4.74, 0.51, 0.103, s.lamp)
        if door in allocation:
            box(x, 7.33, z + 4.26, PITCH - 0.17, 0.12, 0.114, staff.trim[allocation[door]])
    s.flush("Formula 1 pits · 42 doors and seven aisles")
    v.exclude(p(139, 22.6, 51), U, 317, 32)
    # Timing desks stand behind the wall, away from the narrower end.
    for k, n in zip([8, 27, 47, 66, 85, 104, 123, 142, 161, 180], teams.values(), strict=True):
        staff.desk(n, v.road.roadside(k, 1, 0.56), -s.heading(k), pitch=2.58)
    bays = [
        (team, p(centre(slots.index(number)) + dx, 46.62), V)
        for number, team in teams.items()
        for dx in (-3, 1, 5, 9)
    ]
    transporters(v, staff, bays)
    return staff


def roof(v):
    """A pitched white roof with ridgeline vents and open sides over the guests."""
    # Terrace columns and pitched, overlapping roof panels. Take the
    # grade from both ends of each panel to keep the seams closed.
    tints = (smoke, glass, smoke, smoke, lead, glass)
    eaves = (-15.26, 293.17)
    width = (eaves[1] - eaves[0]) / 49
    for i in range(49):
        a = eaves[0] + i * width
        b = a + width
        x = (a + b) * 0.5
        z = surface(x)
        front = 5.54 if 15 <= i < 28 else 7.16
        box(x, 22.17, z + 7.18, width, 29.68, 4.77, slate)
        for y in (front, 37.04):
            face = -1 if y < 20 else 1
            box(x, y, z + 7.21, width, 0.61, 4.36, smoke)
            for j in range(3):
                xx = a + (j + 0.5) * width / 3
                box(xx, y + face * 0.37, z + 7.68, width / 3 - 0.13, 0.11, 2.74, tints[(3 * i + j) % 6])
                box(xx - width / 6, y + face * 0.46, z + 7.65, 0.099, 0.1, 3.11, seam)
            box(x, y + face * 0.44, z + 8.68, width, 0.085, 0.079, enamel)
            box(x, y + face * 0.36, z + 6.23, width, 0.34, 0.18, lead)
            box(x, y + face * 0.53, z + 9.21, width, 0.36, 0.22, seam)
            box(a, y, z + 11.58, 0.211, 0.215, 4.91, enamel)
        box(x, 21.44, z + 9.65, width, 32.37, 0.51, enamel)
        box(x, 34.1, z + 11.36, width, 5.9, 3.55, lead)
        box(x, front - 0.96, z + 10.38, width, 0.09, 0.97, smoke)
        box(x, front - 1.07, z + 10.92, width, 0.11, 0.071, s.chrome)
        for k in range(4):
            box(a + k * width / 4, front - 1.01, z + 10.39, 0.052, 0.13, 1.17, seam)
        # Panels are flush to the slope, the long projecting advertising
        # facia runs in short steps immediately above the pit numbers.
        box(x, front - 0.93, z + 5.51, width, 0.62, 1.19, lead)
        v.graphics.panel(p(x, front - 1.251, z + 5.51), -U, width, 1.15, "depot")
        if 15 <= i < 28:
            box(x, front + 1.33, z + 6.87, width, 2.64, 3.48, glass)
            v.graphics.panel(p(x, front - 0.06, z + 8.35), -U, width, 1.14, "city")
        for k in range(2):
            xx = a + 1.62 + k * 3.13
            box(xx, front + 2.31, z + 10.31, 1.55, 1.44, 0.092, enamel)
            s.rod(p(xx, front + 2.31, z + 9.87), p(xx, front + 2.31, z + 10.28), 0.068, s.steel, 6)
            for offset in (-0.83, 0.83):
                box(xx + offset, front + 2.43, z + 10.18, 0.063, 0.65, 0.76, slate)

        def slope(xx, y, h):
            return p(xx, y, surface(xx) + h)

        panel = [(4.91, 13.92), (21.39, 17.03), (38.45, 13.92)]
        for (y, h), (yy, hh) in zip(panel, panel[1:]):
            quad = [slope(a, y, h), slope(a, yy, hh), slope(b, yy, hh), slope(b, y, h)]
            s.solid([q - Z * 0.21 for q in quad], quad, enamel)
            s.rod(quad[0], quad[1], 0.06, seam, 5)
            if i % 7 == 0:
                s.rod(quad[0] - Z * 0.24, quad[1] - Z * 0.24, 0.128, seam, 6)
        for y in (4.93, 38.43):
            s.rod(slope(a, y, 13.9), slope(b, y, 13.9), 0.146, seam, 6)
        if i % 7 == 2:
            box(x, 21.5, z + 17.17, 1.31, 7.26, 0.6, seam)
            box(x, 21.5, z + 17.47, 1.58, 7.37, 0.08, slate)
        if i in (0, 48):
            e = a if i == 0 else b
            s.poly([slope(e, y, h) for y, h in panel][:: 1 if i == 0 else -1], enamel)
        if i % 6 == 5:
            s.flush("Paddock Club · glass, terrace and roof")
    s.flush("Paddock Club · upper floor")
    for x, face in ((-15.25, -1), (293.21, 1)):
        h = surface(x)
        box(x + face * 1.56, 31.72, h + 7.39, 5.68, 9.54, 15.18, vermilion)
        box(x + face * 1.11, 23, h + 7.31, 4.31, 7.86, 14.53, enamel)
        for j in range(3):
            box(x + face * 3.38, 22.4, h + 2.65 + j * 4.04, 0.19, 6.87, 3.41, smoke)
            box(x + face * 3.51, 22.4, h + 2.98 + j * 4.04, 0.11, 6.76, 0.106, lead)
        box(x, 12.93, h + 8.54, 0.56, 14.76, 8.98, slate)
        v.graphics.panel(
            p(x + face * 0.31, 12.97, h + 7.34), -V * face, 14.61, 7.39, "strip" if face > 0 else "exchange"
        )
    s.flush("F1 pits · end stairs and banners")


def start(v):
    r = v.road
    signal_bridge(v, 97, spans=(14.21, 9.92), height=7.35)
    u = r.right[97]
    center = r.at(97, -2.17, 8.31) - s.left(u) * 0.94
    s.box(center, 24.45, 0.22, 2.81, green, u)
    v.graphics.panel(center - s.left(u) * 0.12, u, 24.4, 2.76, "time", 4)
    v.graphics.panel(center + s.left(u) * 0.12, -u, 24.4, 2.76, "time", 4)
    for j in (-1, 1):
        q = r.roadside(97, j, 0.61)
        q.z = v.floor(q) - 0.138
        s.box(q + Z * 1.09, 1.1, 1.67, 2.39, s.concrete, u)
    s.flush("Grand Prix · suspended timing line")


def build(v):
    s.group("03   /   Formula 1 pit straight")
    staff = garages(v)
    roof(v)
    start(v)
    historic_pits(v)
    return staff


def endurance_lane(v):
    """The 24-hour lane continues uphill beyond the original pit buildings."""
    from trackside import interpolate

    r = v.road
    keys = {}
    for x, y in s.data["endurance"]:
        p0 = s.pt(x, y)
        i, _ = s.nearest(p0)
        if 400 < i < 1600:
            keys[i] = (p0 - s.line[i]).dot(r.right[i])
    measured = interpolate(keys, s.N)

    def section(i):
        edge = r.barrier(i, 1) + 0.42
        offset = max(edge + 3.77, min(edge + 6.6, measured[i]))
        w = 3.49 if i > 947 else 3.94
        inner = max(edge + 0.04, offset - w)
        outer = offset + w
        top = r.at(i, outer + 0.07, -0.22)
        toe = top + r.right[i] * 1.03
        toe.z = v.floor(toe) - 0.13
        return [
            r.at(i, edge, -0.16),
            r.at(i, inner, -0.19),
            r.at(i, inner + 0.16, -0.19),
            r.at(i, outer - 0.16, -0.215),
            top,
            toe,
        ]

    feet = []
    for i in range(473, 1488):
        a, b = section(i), section(i + 1)
        for k, m in enumerate([r.pavement, s.white, s.asphalt, s.white, r.grass]):
            s.poly([a[k], a[k + 1], b[k + 1], b[k]], m)
        if i % 4 == 0:
            feet.append(a[-1])
        if i % 10 == 0:
            v.exclude(r.at(i, r.barrier(i, 1) + 4.68), s.heading(i), 10.4, 9.42)
        if 954 <= i < 1467:
            for z in (0.18, 0.51, 0.84):
                s.panel(a[-2] + Z * z, b[-2] + Z * z, 0.248, s.steel)
            if i % 3 == 0:
                s.rod(a[-2], a[-2] + Z * 1.16, 0.085, lead, 5)
    lane = s.flush("Separate Endurance lane · La Source to Kemmel")
    lane["exposed_surface"] = True
    # The outer turf slope meets the ground by design.
    lane["skirt_material"] = lane.data.materials.find(r.grass.name)
    footing(lane, "old lane shoulder", feet)


def historic_pits(v):
    """One long dark ribbon of garages, dropping in steps towards Eau Rouge."""
    s.group("04   /   Endurance straight")
    r = v.road
    endurance_lane(v)
    # Last part of the building is a series of projecting glazed bays
    # with a repeated pitched roof over a low covered terrace.
    for b in range(29):
        j = 624 + 10 * b
        u = -s.heading(j, 12)
        w = s.left(u)
        q = r.at(j, 19.2 if b < 17 else 19.61, -0.17)

        def point(x, y, z):
            return q + u * x + w * y + Z * z

        def block(x, y, z, dx, dy, dz, mat):
            s.box(point(x, y, z), dx, dy, dz, mat, u)

        v.exclude(point(0, 5, 0), u, 10.51, 12.3)
        low = min(v.floor(point(x, y, 0)) for x in (-5, 5) for y in (0, 10)) - 0.31 - q.z
        block(0, 5.57, (low + 3.89) * 0.5, 10.28, 11.04, 3.89 - low, lead)
        for x in [-2.52, 2.52]:
            block(x, -0.08, 1.84, 4.62, 0.14, 3.75, slate)
            for n in range(8):
                block(x, -0.19, 0.17 + 0.436 * n, 4.35, 0.078, 0.411, seam)
        block(0, 4.8, 3.98, 10.45, 12.94, 0.5, enamel)
        block(0, 7.13, 5.77, 10.29, 7.49, 3.71, smoke)
        for x in (-4.91, -2.48, 0, 2.48, 4.91):
            block(x, 3.29, 5.77, 0.115, 0.224, 3.51, lead)
        block(0, 3.05, 6.42, 10.23, 0.081, 0.076, seam)
        for y in (-1.49, 11.02):
            for h in (4.67, 5.18):
                block(0, y, h, 10.19, 0.09, 0.071, s.chrome)
            for k in range(7):
                block((k - 3) * 1.59, y, 4.67, 0.069, 0.075, 1.14, s.chrome)
        if b >= 17:
            block(0, 5.19, 7.71, 10.24, 11.74, 0.44, seam)
            block(0, 6.11, 9.08, 9.86, 9.87, 2.92, glass)
            for x in (-4.67, -3.14, -1.57, 0, 1.57, 3.14, 4.67):
                block(x, 1.06, 9.26, 0.108, 0.174, 2.53, lead)
            for side in (-1, 1):
                a, c, d = point(5.01 * side, -0.76, 10.37), point(0, -0.76, 12.81), w * 12.4
                quad = [a, c, c + d, a + d][::side]
                s.solid([p - Z * 0.19 for p in quad], quad, slate)
                s.rod(a, c, 0.096, seam, 5)
                s.rod(a, a + d, 0.099, lead, 5)
            s.poly([point(-4.87, -0.52, 10.32), point(4.87, -0.52, 10.32), point(0, -0.52, 12.7)], glass)
            for x in [-4.7, 4.7]:
                block(x, -0.28, 5.13, 0.33, 0.38, 10.84, slate)
        else:
            block(0, 4.97, 7.69, 10.52, 12.81, 0.39, enamel)
            block(0, -1.41, 7.57, 10.48, 0.2, 0.47, slate)
            for x in (-4.86, 4.86):
                s.rod(point(x, -0.93, 4.14), point(x, -0.93, 7.43), 0.099, seam, 7)
            for x in (-4.91, 4.91):
                block(x, 4.44, 7.98, 0.064, 11.36, 0.065, seam)
        block(0, -1.53, 4.1, 10.11, 0.22, 0.87, lead)
        v.graphics.panel(point(0, -1.66, 4.1), u, 10.15, 0.79, "air" if b >= 8 else "event", 3)
        if b % 5 == 4:
            s.flush("Endurance pits · stepped garages")
    s.flush("Endurance pits · guest lounges")
    tower(v)
    chalet(v)


def tower(v):
    """Red frame and splayed upper control room of the old timing tower."""
    u = -s.heading(924)
    w = s.left(u)
    p0 = v.road.at(924, 25.8)
    base = v.floor(p0) - 0.22
    p0.z = base
    v.exclude(p0, u, 17.4, 16.9)

    def ring(radius, h):
        return [
            p0 + (u * cos((j + 0.5) * pi / 4) + w * sin((j + 0.5) * pi / 4)) * radius + Z * h for j in range(8)
        ]

    s.solid(ring(6.48, 0), ring(6.48, 17.8), slate)
    for j in range(4):
        z = 2.24 + j * 3.49
        s.solid(ring(7.54, z - 0.2), ring(7.54, z + 2.92), glass if j % 2 else smoke)
        s.solid(ring(7.81, z + 2.94), ring(7.81, z + 3.26), enamel)
        for a, b in s.ring(ring(7.72, z)):
            for t in (0, 0.25, 0.5, 0.75):
                post = a.lerp(b, t)
                s.rod(post - Z * 0.31, post + Z * 2.95, 0.069, lead, 5)
            s.rod(a + Z * 1.1, b + Z * 1.1, 0.074, slate, 5)
    for a in ring(7.91, 0.12):
        s.rod(a, a + Z * 16.67, 0.19, vermilion, 6)
    for i in (2, 3):
        s.label("CIRCUIT DE SPA", p0 - w * 7.55 + Z * (1.85 + i * 3.49), u, 0.44)
    s.solid(ring(7.15, 16.28), ring(8.55, 19.92), glass)
    s.solid(ring(8.84, 19.91), ring(8.86, 20.26), slate)
    for i, (a, b) in enumerate(s.ring(ring(8.61, 19.92))):
        c, d = ring(7.27, 16.19)[i], ring(7.27, 16.19)[(i + 1) % 8]
        for t in (0, 0.25, 0.5, 0.75):
            s.rod(a.lerp(b, t), c.lerp(d, t), 0.086, slate, 5)
        for z in (20.48, 21.18):
            s.rod(a + Z * (z - 19.92), b + Z * (z - 19.92), 0.051, seam, 5)
        s.rod(a, a + Z * 1.31, 0.063, seam, 5)
    for n, h in [(-3.4, 3.2), (0, 6.1), (2.18, 2.16)]:
        a = p0 + u * n + Z * 20.16
        s.rod(a, a + Z * h, 0.071, s.steel, 5, 0.028)
    v.graphics.panel(p0 - w * 8.38 + Z * 20.96, u, 6.15, 0.97, "city")
    footing(s.flush("Endurance · octagonal control tower"), "control tower", [p0])


def chalet(v):
    """Tudor gables, stone plinth and terrace of the Salons de l'Eau Rouge."""
    u = s.unit(s.pt(16.1, 5.04))
    w = s.left(u)
    a = s.pt(352.8, 217.3)
    a.z = v.floor(a)

    def point(x, y, h):
        return a + u * x + w * y + Z * h

    def block(x, y, h, dx, dy, dz, c):
        s.box(point(x, y, h), dx, dy, dz, c, u)

    v.exclude(point(0, -10, 0), u, 41, 44)
    block(0, -10, 0.88, 31.2, 33.5, 5.16, slate)
    block(0, -3, 6.31, 30, 17.8, 7.74, enamel)
    block(0, 5.98, 3.14, 36, 5.31, 0.56, s.concrete)
    for x in range(-14, 15, 2):
        block(x, 6.01, 6.64, 0.131, 0.17, 7.42, walnut)
        block(x + 0.86, 6.03, 6.91, 1.33, 0.23, 3.62, smoke)
        block(x + 0.86, 6.04, 1.82, 1.39, 0.21, 2.11, glass)
        block(x, 8.47, 2.47, 0.12, 0.12, 4.41, walnut)
    for h in (3.48, 4.56, 7.86, 9.14):
        block(0, 8.52 if h < 5 else 6.16, h, 31.4, 0.12, 0.127, walnut)
    for k in range(-58, 59):
        block(k * 0.267, 8.51, 3.98, 0.038, 0.06, 1.04, s.iron)
    for y in (-12.97, 7.13):
        s.poly(
            [point(x, b, h) for x, b, h in [(-16, y, 9.46), (16, y, 9.46), (16, -3, 14.33), (-16, -3, 14.33)]],
            slate,
        )
    for x in (-11.1, 11.1):
        block(x, 3.8, 6.31, 7.32, 7.62, 7.49, enamel)
        s.poly([point(x + dx, 7.67, h) for dx, h in [(3.71, 9.98), (-3.71, 9.98), (0, 14.81)]], enamel)
        for d in (-1, 1):
            end = point(x + d * 4.01, 8.14, 9.73)
            peak = point(x, 8.14, 14.92)
            q = [end, peak, peak - w * 13, end - w * 13]
            s.solid([a - Z * 0.24 for a in q], q, slate)
            s.rod(end, peak, 0.14, walnut, 6)
            block(x + d * 1.3, 7.72, 7.84, 1.94, 0.17, 3.16, glass)
            block(x + d * 3.47, 7.72, 6.99, 0.2, 0.19, 6.06, walnut)
        block(x, 7.74, 9.46, 0.16, 0.16, 10.12, walnut)
    for y in [-11.4, -8.6, -5.8, -3, 0, 2.8]:
        block(15.05, y, 7.06, 0.17, 1.87, 4.04, smoke)
    s.flush("Eau Rouge · stone hotel and half-timbered gables")


def recovery(v, staff, kit):
    """La Source service island. All wheel and tripod contacts use the deck."""
    from circuit import ground_index, floor_at
    from trackside import instance

    index = ground_index([s.bpy.data.objects["La Source · paved island"]])

    def point(x, y):
        return s.pt(x, y, floor_at(index, x, -y))

    v.exclude(s.pt(-82, -187), s.X, 29, 41)
    # A pick-up, an officials' van and the compact recovery units have
    # to fit between the pit exit and the hairpin camera.
    for x, y, u in [(-89, -192, s.Y), (-76, -194, -s.Y)]:
        a = point(x, y)
        footing(instance(kit.vans[0], a, u), "rescue van", layer="recovery")
    feet = []
    amber = s.mat("Intervention · emergency yellow", "ffd01c", 0.41)
    for j in range(4):
        a = point(-89 + j * 3.12, -182.3 + j * 0.59)
        u = s.unit(s.pt(-0.212, 0.97))
        w = s.left(u)
        for dx in (-1.47, 1.47):
            for dy in (-1, 1):
                p0 = a + u * dx + w * dy
                ground = point(p0.x, -p0.y)
                feet.append(ground)
                p0 = ground + Z * 0.45
                s.rod(p0 - w * 0.165, p0 + w * 0.165, 0.47, slate, 14)
                s.rod(p0 - w * 0.183, p0 + w * 0.183, 0.281, seam, 13)
        s.box(a + Z * 0.83, 4.9, 2.09, 0.68, slate, u)
        s.box(a + Z * 1.33, 4.84, 2.18, 0.66, amber, u)
        s.box(a + u * 1.27 + Z * 2.16, 2.09, 2.16, 1.27, smoke, u)
        s.box(a + u * 1.27 + Z * 2.83, 2.24, 2.3, 0.19, amber, u)
        for d in (-1, 1):
            s.rod(a + u * 2.34 + w * d * 1.03 + Z * 1.54, a + u * 2.34 + w * d * 1.03 + Z * 2.83, 0.072, amber, 5)
            s.box(a + u * 2.44 + w * d * 0.75 + Z * 1.32, 0.122, 0.41, 0.26, s.lamp, u)
        s.box(a - u * 0.86 + Z * 1.85, 2.16, 2.04, 0.69, amber, u)
        s.box(a - u * 1.42 + Z * 2.27, 1.82, 1.6, 0.2, lead, u)
        s.rod(a + Z * 2.96 + u * 1.27 - w * 0.64, a + Z * 2.96 + u * 1.27 + w * 0.64, 0.128, vermilion, 6)
    footing(s.flush("La Source · intervention units"), "rescue tyres", feet, layer="recovery")
    a = point(-87, -202)
    s.box(a + Z * 0.29, 2.7, 1.85, 0.54, lead)
    s.rod(a, a + Z * 2.1, 0.23, slate, 7)
    u = s.unit(s.pt(-0.86, -0.5))
    n = s.left(u)
    b = a + Z * 1.89
    c = b + u * 10.19 + Z * 3.91
    d = b - u * 4.2 - Z * 1.13
    s.box(d, 1.17, 1.16, 0.91, slate, u)
    for side in (-1, 1):
        s.rod(d + n * side * 0.19, c + n * side * 0.19, 0.092, seam, 6)
        s.rod(b + n * side * 0.21 + Z * 0.76, c + n * side * 0.21, 0.025, slate, 5)
        s.rod(b + n * side * 0.21 + Z * 0.76, d + n * side * 0.21, 0.025, slate, 5)
    s.box(c - Z * 0.44, 0.95, 0.67, 0.62, slate, u)
    s.rod(c - Z * 0.43, c - Z * 0.43 + u * 0.73, 0.196, smoke, 8)
    footing(s.flush("La Source · television jib"), "jib base", [a], layer="recovery")
    for x, y in [(-85, -200), (-86, -201), (-87, -196), (-90, -196), (-76, -189), (-83, -185), (-77.7, -186.7)]:
        person = instance(staff.staff[s.choice(("oil-rig-worker", "engineer-in-hard-hat"))], point(x, y), u)
        footing(person, "recovery crew", layer="recovery")
