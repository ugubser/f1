"""Club circuit, hospitality, service equipment and compressed city horizon."""

from math import cos, sin

import studio as s
from architecture import city
from autodrome import equipment
from equipment import Visitors
from floodlights import bank
from lusail_paddock import AMBER, BONE, DARK, GOLD, SILVER, STONE, TINT, U, V, WINE, q
from park import Park, broadleaf
from trackside import Z, footing

VIOLET = s.neon("Spectrum · concert", "8f28ec", 3.2)
BLUE = s.neon("Spectrum · track", "276bff", 3.7)
STEEL = s.mat("Lusail · sheet metal", "9f9d99", 0.46, 0.38)
BALLAST = s.mat("Lusail · strata", "977559", grain=4)


def hall(v, lights):
    """Long sand-coloured block with open bays on the rise out of T3."""
    a, b = s.pt(207, -679), s.pt(274, -754)
    u = s.unit(a - b)
    w = s.left(u)
    c = (a + b) * 0.5
    base = v.floor(c)
    width = (a - b).length
    v.exclude(c + w * 11, u, width + 3, 24)
    s.box(c + w * 12 + Z * (base + 3.07), width, 19.63, 9.75, STONE, u)
    for i in range(3):
        p = c + u * ((i - 1) * width / 3)
        h = [9.72, 10.8, 10.01][i]
        s.box(p + w * 10 + Z * (base + h - 0.89), width / 3 - 1.39, 18.5, 2.84, STONE, u)
        s.box(p + w * 1.07 + Z * (base + h - 2.39), width / 3 - 0.91, 0.93, 0.21, BONE, u)
        for j in range(5):
            t = p + u * ((j - 2) * width / 15)
            face = t + w * 2.11 + Z * (base + 2.74)
            s.box(face, 6.4, 0.61, 4.68, SILVER, u)
            s.box(face - w * 0.36, 5.67, 0.29, 3.91, DARK, u)
            for k in range(7):
                s.box(face - w * 0.54 + Z * (k * 0.5 - 1.47), 5.52, 0.14, 0.41, STEEL, u)
        if i == 1:
            s.box(p + w * 0.61 + Z * (base + h - 0.79), 20.34, 0.51, 2.49, TINT, u)
        lights.pool(p + Z * 12.38 - w * 6, 5.2, 33, (1, 0.9, 0.758), size=14)
    s.flush("T3 · club building")
    for i in range(-3, 4):
        p = c + u * i * 13.8 + w * 13.17 + Z * (base + 10.21)
        s.box(p, 6.39, 4.63, 2.72, SILVER, u)
        s.box(p + Z * 1.42, 6.75, 5.01, 0.18, BONE, u)
    s.flush("T3 · roof plant and housings")


def karting(v, lights):
    """The smaller, tighter course between the infield and the fast triple right."""
    route = [s.pt(*p) for p in s.data["karting"][:-1]]
    # Paired low barriers hug the smaller course, clear of the GP runoff.
    for side in (-1, 1):
        for i, (a, b) in enumerate(s.ring(route)):
            n = s.left(s.unit(b - a)) * side
            count = max(1, round((a - b).length / 3))
            for j in range(count):
                p = a.lerp(b, (j + 0.5) / count) + n * 4.6
                if not v.road.outside(p, 1) or v.occupied(p, 0.5):
                    continue
                p.z = v.floor(p) + 0.14
                s.box(
                    p, (a - b).length / count + 0.08, 0.53, 0.47, BONE if (i + j) % 2 else WINE, s.unit(b - a)
                )
    s.flush("Karting · low safety modules")
    feet = []
    for x, y in [(659, -184), (703, -218), (745, -186), (805, -219), (876, -211), (935, -269), (963, -159)]:
        p = s.pt(x, y)
        if not v.road.outside(p, 0.9):
            continue
        p.z = v.floor(p) - 0.12
        feet.append(p)
        top = p + Z * 11.27
        s.rod(p, top, 0.106, SILVER)
        bank(top, s.Y, cols=3)
        v.exclude(p, s.X, 1.2, 1.2)
        lights.pool(top, 2.58, 31.22, (0.74, 0.83, 1.0), size=16)
    footing(s.flush("Karting · paddock lights"), "small circuit lights", feet)


def south(v, lights):
    """The silver boxes behind the T15 barrier and the low tent line at T16."""
    x, y = s.pt(688, 354), s.pt(799, 413)
    u = s.unit(y - x)
    w = s.left(u)
    c = (x + y) * 0.5
    c.z = v.floor(c)
    v.exclude(c, u, 132, 40)
    s.box(c + Z * 3.3, 127, 24, 10.23, STEEL, u)
    for j in range(-8, 9):
        p = c + u * j * 7.34
        s.box(p + Z * 6.52 + w * 12.22, 6.51, 0.67, 1.84, TINT, u)
        s.box(p + Z * 8.22 + w * 12.18, 7.18, 1.17, 0.36, BONE, u)
        s.box(p + Z * 8.46, 7.15, 26, 0.4, DARK, u)
        s.box(p + Z * 8.71 + w * 13.01, 7.25, 0.36, 0.13, VIOLET, u)
        if j % 3 == 0:
            lights.pool(p + w * 13.41 + Z * 7.56, 3.0, 24.0, (0.52, 0.091, 0.97), size=15)
    s.flush("South · hospitality and support bays")
    for d in range(6):
        p = s.pt(585 - d * 14, 341 + d * 27)
        if v.occupied(p, 8) or not v.road.outside(p, 11.2):
            continue
        p.z = v.floor(p)
        v.tent(p, 10.4, 11.6, U, 3.7)
    for j, k in enumerate(range(4918, 5040, 14)):
        p = v.road.roadside(k, -1, 9.21)
        if not v.road.outside(p, 6.3) or v.occupied(p, 6.8):
            continue
        u = s.heading(k, 10)
        p.z = v.floor(p)
        v.tent(p, 11.7, 9.8, u, 3.6)
        if j % 2:
            lights.pool(p + Z * 7, 2.45, 20, (0.87, 0.91, 1.0), size=11)

    s.flush("T16 · service tents")


def panorama(v):
    """Preserve the angle and apparent size of the distant office towers."""
    s.group("10   /   Lusail and West Bay")
    center = s.pt(403, -158)
    for idx, h, ring in s.data["skyline"]:
        points = [s.pt(*p) for p in ring[:-1]]
        root = sum(points, s.V()) / len(points)
        distance = (root - center).length
        scale = min(1.0, (3030 + distance * 0.048) / distance)
        pivot = center.lerp(root, scale)
        ground = v.floor(pivot)
        plaza = 1100898653 <= idx <= 1100898656
        skin = s.glasses[idx % len(s.glasses)]
        levels = 9 if plaza else 1
        roof = ground + (h - 8) * scale

        def course(t):
            theta = (0.73 if idx % 2 else -0.73) * t if plaza else 0
            z = ground - 7 + (roof - ground + 7) * t
            row = []
            for p in points:
                d = (p - root) * scale
                row.append(
                    pivot + s.V((d.x * cos(theta) - d.y * sin(theta), d.x * sin(theta) + d.y * cos(theta), z))
                )
            return row

        low = course(0)
        for j in range(levels):
            high = course((j + 1) / levels)
            s.solid(low, high, skin)
            if plaza:
                for p, t in zip(low, high):
                    s.rod(p, t, 0.119, GOLD, 4)
            low = high
        tone = AMBER if plaza or idx % 4 else BLUE
        if plaza or idx % 3 == 0:
            for a, b in s.ring(low):
                s.panel(a, b, 0.58 if plaza else 0.27, tone)
        if h > 162:
            s.rod(low[0], low[0] + Z * 0.95, 0.23, s.hot, 5)
    s.flush("Lusail Plaza and skyline · reduced outlines")


def lamps(v):
    feet = []
    for width, road in s.data["boulevards"]:
        length = 0.0
        for a, b in zip(road, road[1:]):
            a, b = s.pt(*a), s.pt(*b)
            axis = s.unit(b - a)
            step = (b - a).length
            if step < 0.05:
                continue
            while length < step:
                p = a + axis * length + s.left(axis) * (0.66 * width + 1.0)
                length += 53
                if v.occupied(p, 1) or not v.road.outside(p, 9):
                    continue
                if any((p - other).xy.length < 16 for other in feet):
                    continue
                p.z = v.floor(p) - 0.17
                feet.append(p)
                top = p + Z * 12.6
                s.rod(p, top, 0.13, SILVER, 5, 0.071)
                for side in [-1, 1]:
                    head = top + s.left(axis) * side * 2.1 + Z * 0.66
                    s.rod(top, head, 0.075, SILVER, 5)
                    s.box(head, 0.66, 1.22, 0.29, AMBER, axis)
            length -= step
    footing(s.flush("Approach lights"), "highway lights", feet)


def marshals(v, staff):
    s.group("09   /   Marshal stations and club grounds")
    kit = equipment(
        v,
        staff,
        [
            (576, 1),
            (712, -1),
            (876, 1),
            (968, -1),
            (1038, 1),
            (1192, 1),
            (1314, 1),
            (1545, 1),
            (1674, -1),
            (1838, 1),
            (2012, -1),
            (2190, 1),
            (2375, -1),
            (2496, 1),
            (2693, -1),
            (2872, 1),
            (3032, 1),
            (3170, -1),
            (3278, 1),
            (3441, -1),
            (3719, 1),
            (3840, -1),
            (3953, 1),
            (4213, 1),
            (4403, -1),
            (4557, 1),
            (4758, -1),
            (5051, -1),
        ],
        [
            (536, -1),
            (692, 1),
            (944, -1),
            (1210, 1),
            (1593, 1),
            (1758, 1),
            (2072, 1),
            (2170, -1),
            (2553, -1),
            (2811, -1),
            (3087, 1),
            (3304, -1),
            (3608, -1),
            (3804, 1),
            (3985, -1),
            (4230, 1),
            (4494, 1),
            (4942, 1),
        ],
        [
            (618, -1, 6.12),
            (959, 1, 9.23),
            (1055, 1, 8.4),
            (1549, -1, 12.46),
            (1919, 1, 7.18),
            (2108, 1, 7.69),
            (2802, -1, 7.41),
            (3188, -1, 6.8),
            (3541, 1, 10.22),
            (4083, 1, 8.58),
            (4342, 1, 11.31),
            (4517, -1, 10.31),
        ],
    )
    for k, d in [
        (746, -1),
        (917, 1),
        (1290, -1),
        (1697, -1),
        (1843, 1),
        (2010, -1),
        (2146, -1),
        (2435, 1),
        (2586, -1),
        (3025, 1),
        (3148, -1),
        (3615, 1),
        (3804, -1),
        (4068, 1),
        (4257, -1),
        (4424, 1),
        (4641, -1),
        (4902, -1),
    ]:
        kit.place(kit.hoist, v.road.roadside(k, d, 7.06), s.heading(k, 7), 5.3, 2.85)


def grounds(v, lights):
    # Do not fill the infield with greenery. Planting clusters around
    # the hospitality promenade, the spectator mall and the main roads.
    s.group("11   /   Lusail planting and access")
    city(v, omit=[152483597, 1316236404, 1316027508, *range(1316027517, 1316027521)])
    lamps(v)
    cars = Visitors(v)
    for x, y, axis, cols, rows in [
        (-302, 28, U, 117, 13),
        (-141, 306, U, 85, 12),
        (36, 519, U, 45, 8),
        (303, 56, V, 59, 10),
        (357, 155, V, 39, 5),
        (228, -74, U, 24, 3),
    ]:
        cars.field(s.pt(x, y), axis, cols, rows, 0.67)
    trees = Park(v, broadleaf)
    for k in range(-38, 334, 10):
        for y in (60.3, 68.6):
            p = q(k, y)
            trees.plant(p, s.uniform(4.8, 7.5), palm=k % 3 == 2)
    for k in range(-177, 671, 11):
        for y in (-62.3, -99.05):
            trees.plant(q(k, y), s.uniform(8.4, 12.3), True)
        if k % 44 == -177 % 44:
            lights.pool(q(k, -64.3, 10.22), 2.9, 29, (1.0, 0.726, 0.526), size=17)
    for i in range(135):
        p = q(s.uniform(414, 608), s.uniform(34, 112))
        trees.plant(p, s.uniform(4.47, 10.22), i % 4 == 0)
    for offset in [5.3, 8.3, 14.1]:
        trees.undergrowth(505, 706, 1, offset, 3)
    for x, y, z in s.data["trees"]:
        p = s.pt(x, y, z)
        if (p - s.pt(325, -201)).xy.length > 1735:
            continue
        k, d = s.nearest(p)
        if d < 42 and 1420 < k < 4525:
            continue
        trees.plant(p, s.uniform(4.36, 8.91), palm=s.rng.random() < 0.28, minimum=8.2)


def lightbox(v, lights):
    """The green-to-blue screen facing drivers through T7."""
    p = s.pt(797, -672)
    p.z = v.floor(p)
    u = s.unit(s.pt(0.14, 1))
    w = s.left(u)
    width, height = 35.0, 5.6
    feet = []
    for i in range(-3, 4):
        root = p + u * (i * 5.4) + w * 0.78
        root.z = v.floor(root) - 0.12
        feet.append(root)
        for side in [-1, 1]:
            base = root + w * side * 1.07
            s.box(base + Z * 0.24, 1.26, 0.92, 0.66, s.concrete, u)
            s.rod(base, p + u * i * 5.4 + w * 0.65 + Z * 7.39, 0.133, STEEL)
    head = p + Z * 4.96
    s.box(head, width + 0.38, 1.21, height + 0.45, s.iron, u)
    v.graphics.panel(head - w * 0.63, u, width, height, "energy")
    for z in [-2.88, 2.88]:
        s.box(head - w * 0.58 + Z * z, width + 0.19, 0.23, 0.13, s.tube, u)
    for j in range(-6, 7):
        t = head + u * (2.7 * j)
        tone = (0.068, 0.87, 0.53) if j < 0 else (0.14, 0.56, 1.0)
        s.box(t + w * 0.68, 2.7, 0.29, height - 0.18, STEEL, u)
        lights.pool(t - w * 6.21, 2.8, 15.4, tone, size=9)
    lights.pool(head - w * 3.76, 8.9, 24.0, size=11.3)
    v.exclude(p, u, width + 3, 5)
    footing(s.flush("T7 · illuminated back straight display"), "lightbox feet", feet)


def terrace(v, lights):
    """Violet truss lights visible above the outer barrier on approach to T14."""
    p = s.pt(905, 373)
    p.z = v.floor(p)
    u = s.unit(s.pt(-1, 0.15))
    w = s.left(u)
    v.exclude(p, u, 70, 27)
    feet = []
    s.box(p + w * 7.0 + Z * 3.1, 62, 16, 9.9, DARK, u)
    for i in range(-4, 5):
        t = p + u * i * 7.65
        t.z = v.floor(t) - 0.19
        feet.append(t)
        top = p + u * i * 7.65 + Z * (14.1 - abs(i) * 1.06)
        s.rod(t, top, 0.146, STEEL)
        s.rod(t + w * 7, top, 0.13, STEEL)
        s.box(top + Z * 0.18, 7.69, 15.4, 0.28, DARK, u)
        s.box(top - w * 7.76, 7.6, 0.34, 0.24, VIOLET, u)
        for k in (-2, 0, 2):
            f = top + u * k - w * 7.62
            s.box(f - Z * 0.59, 0.84, 1.0, 1.28, s.iron, u)
            s.box(f - Z * 0.64 - w * 0.53, 0.54, 0.09, 0.52, VIOLET, u)
            s.box(
                p + u * (i * 7.65 + k) - w * 1.06 + Z * 4.14, 0.26, 0.12, 6.74, BLUE if k == 0 else VIOLET, u
            )
        lights.pool(top - w * 5.14 - Z * 3.33, 11.4, 33.0, (0.54, 0.053, 1.0), size=17)
    footing(s.flush("Club terrace · violet truss lights"), "club truss bases", feet)


def build(v, lights, staff):
    hall(v, lights)
    karting(v, lights)
    lightbox(v, lights)
    terrace(v, lights)
    south(v, lights)
    marshals(v, staff)
    panorama(v)
    grounds(v, lights)
