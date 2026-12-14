"""İçərişəhər · the double gates, castle climb, old walls and Maiden Tower."""

from math import ceil, cos, pi, sin
from random import Random

import studio as s
from trackside import footing, attribute

X, Y, Z = s.X, s.Y, s.Z
# Keep the masonry seed independent of changes to the crowds and park.
rng = Random(1542)
ASHLAR = [
    s.mat("Limestone", v, grain=5)
    for v in ("c2aa87", "c7af89", "ad977b", "bca892", "ccbd9f", "cab797", "b6a382")
]
MORTAR = s.mat("Limestone", "8e806a", grain=7)
RECESS = s.mat("Niche", "322a21")
BLUE = s.mat("Bayraq · mavi", "14a9d2")
RUBY = s.mat("Bayraq · qırmızı", "e81646")
GREEN = s.mat("Bayraq · yaşıl", "009460")
REPLACED = {1502989778, 1502989779, 299418016}


def standard(foot, u, size=1):
    """Horizontal tricolour, crescent and eight-pointed star in the central band."""
    s.rod(foot - Z * 0.18, foot + Z * 3.85 * size, 0.038 * size, s.steel, 7)
    s.flush("Bayraq · pole")
    v = s.left(u)

    def point(x, y):
        a = x / 36
        return foot + size * (
            u * (2.42 * a)
            + v * (0.135 * sin(a * 10 + y * 0.074) * a)
            + Z * (3.75 - y / 15 - a * 0.22 + 0.07 * a * sin(9 * a))
        )

    samples = []
    for j in range(18):
        for i in range(36):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            s.poly([point(a, b) for a, b in corners], (BLUE, RUBY, GREEN)[j // 6])
            samples.extend((a / 36, b / 18) for a, b in corners)
    for side in [-1, 1]:
        for i in range(16):

            def polar(j):
                angle = j * pi / 8
                radius = 1.55 if j % 2 == 0 else 0.72
                return (20.4 + radius * cos(angle), 9 + radius * sin(angle))

            def arc(j, r, x, phi):
                t = (j / 16 - 0.5) * 2 * phi + pi
                return x + r * cos(t), 9 + r * sin(t)

            star = [(20.4, 9), polar(i), polar(i + 1)]
            moon = [
                arc(i, 2.33, 16.7, 2.08),
                arc(i + 1, 2.33, 16.7, 2.08),
                arc(i + 1, 2.0, 17.43, 1.79),
                arc(i, 2.0, 17.43, 1.79),
            ]
            for shape in [star, moon]:
                s.poly([point(a, b) + v * (0.017 * side * size) for a, b in shape], s.white)
                samples.extend((a / 36, b / 18) for a, b in shape)
    attribute(s.flush("Bayraq · Azərbaycan"), samples, "Flags")


def merlon(p, u, width=0.77, depth=0.79, height=0.93):
    """Round the tops of the individual parapet teeth."""
    front = s.left(u)

    def profile(d):
        silhouette = [
            (-0.5, 0),
            (0.5, 0),
            (0.5, 0.62),
            (0.36, 0.81),
            (0.08, 1),
            (-0.08, 1),
            (-0.36, 0.81),
            (-0.5, 0.62),
        ]
        return [p + u * (x * width) + Z * (h * height) + front * (depth * d) for x, h in silhouette]

    s.solid(profile(0.5), profile(-0.5), rng.choice(ASHLAR))


def tower(v, x, y, r, top, feet, *, rings=True, flag=False):
    origin = s.pt(x, y)
    v.exclude(origin, X, 2.05 * r, 2.05 * r)
    base = v.floor(origin) - 0.17
    feet.append(origin + Z * base)
    n = max(24, round(2 * pi * r / 0.64))
    s.rod(origin + Z * base, origin + Z * top, r - 0.025, MORTAR, n)
    rows = ceil((top - base) / 0.33)
    for row in range(rows):
        z = base + row * (top - base) / rows
        step = 2 * pi / n
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * step

            def at(a, h):
                return origin + s.az(a) * r + Z * h

            # Slight open joints only on the external surface.
            a, b = t + 0.009, t + step - 0.009
            h = z + (top - base) / rows - 0.017
            s.poly([at(a, z), at(b, z), at(b, h), at(a, h)], rng.choice(ASHLAR))
    cap = origin + Z * top
    if rings:
        for i in range(n):
            axis = s.az(2 * pi * i / n)
            s.box(cap - Z * 0.87 + axis * r, 0.206, 0.47, 0.46, s.stone, s.left(axis))
            s.box(cap - Z * 1.07 + axis * r, 0.206, 0.29, 0.31, s.stone, s.left(axis))
        s.rod(cap - Z * 0.73, cap - Z * 0.54, r + 0.27, s.stone, n)
        s.rod(cap - Z * 0.55, cap, r + 0.18, s.stone, n)
    spots = round(2 * pi * r / 1.42)
    for k in range(spots):
        axis = s.az(2 * pi * k / spots)
        merlon(cap + axis * (r - 0.21), s.left(axis), height=0.88 if rings else 0.76)
    for k in range(7):
        axis = s.az(k * 2 * pi / 7)
        c = cap + axis * (r + 0.015) - Z * 2.93
        s.box(c, 0.36, 0.095, 0.9, RECESS, s.left(axis))
        for j in range(10):
            a, b = pi * j / 10, pi * (j + 1) / 10
            q = c + Z * 0.45
            s.poly(
                [
                    q,
                    q + (s.left(axis) * cos(a) + Z * sin(a)) * 0.18,
                    q + (s.left(axis) * cos(b) + Z * sin(b)) * 0.18,
                ],
                RECESS,
            )
    if flag:
        return cap


def curtain(v, a, b, feet, close=True):
    """The top is stepped while the base follows the ground on the slope."""
    u = s.unit(b - a)
    inward = s.left(u)
    length = (b - a).xy.length
    mid = (a + b) * 0.5
    v.exclude(mid, u, length, 1.84)
    base = min(v.floor(p) for p in (a, mid, b)) - 0.16
    feet.append(min([p.xy.to_3d() + Z * (v.floor(p) - 0.16) for p in (a, mid, b)], key=lambda p: p.z))
    edges = [a - inward * 0.71, b - inward * 0.71, b + inward * 0.71, a + inward * 0.71]
    s.solid([q.xy.to_3d() + Z * base for q in edges], edges, MORTAR if close else s.stone, s.stone)
    if close:
        n = round(length / 0.73)
        rows = ceil((max(a.z, b.z) - base) / 0.34)
        for j in range(rows):
            for i in range(-1, n):
                d = (j % 2) * 0.5
                t = max(0, (i + d + 0.012) / n)
                e = min(1, (i + d + 0.985) / n)
                if t >= e:
                    continue

                def point(f, h):
                    p = a.lerp(b, f) - inward * 0.73
                    p.z = base + (p.z - base) * h / rows
                    return p

                s.poly(
                    [point(t, j), point(e, j), point(e, j + 0.955), point(t, j + 0.955)],
                    rng.choice(ASHLAR),
                )
    n = round(length / 1.32)
    for i in range(n):
        p = a.lerp(b, (i + 0.5) / n) - inward * 0.26
        merlon(p, u)
        if close:
            s.box(p - inward * 0.474 - Z * 0.403, 0.187, 0.065, 0.265, RECESS, u)
    if close:
        s.span(a - Z * 0.53, b - Z * 0.53, 1.63, 0.158, s.stone)


def gateway(v, centre, feet):
    """Pair of pointed vaults recessed into the stretch between the flag towers."""
    # The wall is on the south side. The city can be seen through both portals.
    floor = centre.z
    radius = 1.79
    h = 9.51
    span = 4.68
    opening = centre + Z * 1.83

    def tip(t):
        return 2.34 * (1 - abs(t) ** 1.62) ** 0.56

    for j in range(22):
        a, b = -1 + j / 11, -1 + (j + 1) / 11
        x = opening + X * (a * radius) + Z * tip(a)
        y = opening + X * (b * radius) + Z * tip(b)
        upper = centre + Z * h
        inner = [x, y, upper + X * (b * radius), upper + X * (a * radius)]
        s.solid([p + Y * 0.98 for p in inner], [p - Y * 0.98 for p in inner], s.stone)

        # Wedge-shaped stone arch ring projects from the facade.
        def out(t):
            return opening + X * (t * (radius + 0.37)) + Z * (tip(t) * 1.19)

        s.poly([x + Y * 1.01, y + Y * 1.01, out(b) + Y * 1.01, out(a) + Y * 1.01], rng.choice(ASHLAR))
    for side in (-1, 1):
        a = centre + X * (side * radius)
        b = centre + X * (side * span)
        curtain(v, a + Z * h, b + Z * h, feet)
        column = centre + X * side * (radius + 0.176)
        s.box(column + Z * 0.83, 0.41, 2.08, 2.17, s.ivory)
        for j in range(5):
            s.box(column + Y * 1.05 + Z * (0.18 + j * 0.365), 0.38, 0.11, 0.32, rng.choice(ASHLAR))
    s.box(centre + Z * 6.14, 4.12, 2.2, 2.81, s.stone)
    for j in range(-4, 5):
        p = centre + X * (j * 0.487) + Y * 1.183
        for k in range(3):
            s.box(p + Y * (k * 0.116) + Z * (6.49 + 0.182 * k), 0.238, 0.57, 0.29, s.stone)
        if j % 2 == 0:
            s.box(p + Y * 0.374 + Z * 8.04, 0.184, 0.082, 0.39, RECESS)
    s.box(centre + Z * 8.21 + Y * 0.36, 4.83, 2.26, 2.34, s.stone)
    s.box(centre + Z * 7.15 + Y * 0.33, 4.92, 2.48, 0.233, s.ivory)
    for j in range(-1, 2):
        merlon(centre + X * (1.32 * j) + Y * 0.31 + Z * h, X)
    v.exclude(centre, X, span * 2, 3)
    # Cobbles on each side of the opening, level with the public square.
    for step in range(4):
        p = centre - Y * (1.43 + step * 1.3)
        p.z = max(floor - 0.03, v.floor(p) + 0.03)
        s.box(p, 3.64, 1.32, 0.09, s.ground)


def wall(v):
    feet = []
    flags = []
    # Corner of the old bathhouse and a turret immediately beside the racing wall.
    positions = [
        (-1349.8, 470, 11.05),
        (-1353, 456, 11.68),
        (-1369.64, 441.93, 12.21),
        (-1393.76, 437.53, 15.83),
        (-1423.52, 435.63, 19.88),
    ]
    # The wall runs east to west, so its dressed face looks north.
    for a, b in zip(positions, positions[1:]):
        curtain(v, s.pt(*a), s.pt(*b), feet)
    for x, y, r, z in [(-1369.64, 441.93, 3.14, 15.32), (-1393.76, 437.53, 2.91, 17.18)]:
        tower(v, x, y, r, z, feet)
    for x, y in [(-1423.52, 435.63), (-1453.12, 435.91)]:
        flags.append(tower(v, x, y, 3.16, 21.68, feet, flag=True))
    for x in [-1433.64, -1443]:
        gateway(v, s.pt(x, 435.8, 10.36), feet)
    curtain(v, s.pt(-1423.52, 435.63, 19.88), s.pt(-1428.96, 435.8, 19.87), feet)
    curtain(v, s.pt(-1447.68, 435.8, 19.87), s.pt(-1453.12, 435.91, 19.88), feet)
    # The mapped wall turns southwest above Sabir Garden.
    previous = s.pt(-1453.12, 435.91, 19.88)
    for i, (x, y) in enumerate(
        [
            (-1482, 435.65),
            (-1510, 444),
            (-1535, 456),
            (-1560, 469),
            (-1585, 480),
            (-1607, 488),
            (-1637, 494),
            (-1662, 499),
            (-1697, 510),
            (-1729, 532),
            (-1756, 557),
            (-1767, 599),
            (-1774, 638),
            (-1788, 687),
            (-1791, 738),
            (-1795, 787),
            (-1785, 829),
            (-1779, 878),
        ]
    ):
        top = v.floor(s.pt(x, y)) + 8.74
        nxt = s.pt(x, y, top)
        curtain(v, previous, nxt, feet, i < 3)
        if i < 4 or i % 2 == 0:
            tower(v, x, y, 2.89, top + 1.43, feet, rings=i < 4)
        previous = nxt
    footing(s.flush("Qoşa Qala · double gates and city walls"), "fortress bases", feet)
    for point in flags:
        standard(point, s.unit(s.X - s.Y * 0.21), 1.14)


def maiden(v):
    """Qız Qalası · the layered drum and a tapered spur pointing southeast."""
    c = s.pt(-1359.78, 728.38)
    base = v.floor(c)
    c.z = base
    u = s.unit(s.pt(18.12, 5.3))
    n = s.left(u)
    v.exclude(c + u * 5.46, u, 28.95, 19.1)
    feet = []
    rings = 68

    def radius(t):
        return 8.74 - 0.034 * t

    def profile(t):
        return [c + s.az(i * 2 * pi / rings) * radius(t) + Z * t for i in range(rings)]

    edge = profile(0)
    for q in edge:
        q.z = v.floor(q) - 0.175
    feet.extend(edge)
    s.solid(edge, profile(29.17), s.stone)
    foot = [c + u * x + n * y for x, y in [(5.84, -3.4), (18.5, -1.68), (18.5, 1.68), (5.84, 3.4)]]
    top = [p + Z * 29.17 for p in foot]
    for p in foot:
        p.z = v.floor(p) - 0.17
    feet.extend(foot)
    s.solid(foot, top, s.stone)
    # Horizontal projecting courses are confined to the top half.
    for i in range(29):
        h = 14.35 + i * 0.51
        s.rod(c + Z * h, c + Z * (h + 0.241), radius(h) + 0.22, s.ivory, rings)
        for side in (-1, 1):
            a, b = top[0:2] if side < 0 else top[3:1:-1]
            s.span(a + Z * (h - 29.04), b + Z * (h - 29.04), 0.37, 0.21, s.ivory)
        s.span(top[1] + Z * (h - 29.04), top[2] + Z * (h - 29.04), 0.37, 0.21, s.ivory)
    for angle in [-1.35, -0.74, 0.39]:
        for i in range(1, 8):
            h = 3.52 * i
            ray = s.az(angle + 0.036 * i)
            s.box(c + ray * (radius(h) + 0.23) + Z * h, 0.63, 0.164, 1.38, RECESS, s.left(ray))
    s.rod(c + Z * 29.18, c + Z * 29.55, 8.08, s.stone, rings)
    for i in range(32):
        a = c + s.az(i * pi / 16) * 7.72 + Z * 29.45
        b = c + s.az((i + 1) * pi / 16) * 7.72 + Z * 29.45
        s.rod(a, a + Z * 0.99, 0.039, s.steel, 5)
        s.rod(a + Z * 0.96, b + Z * 0.96, 0.041, s.steel, 5)
    footing(s.flush("Qız Qalası · tower and buttress"), "Maiden Tower bases", feet)


def bazaar(v):
    """Market court northwest of the Maiden Tower. An open arcade along three sides."""
    feet = []
    walk = [(-1381, 714), (-1381, 687), (-1354, 687), (-1354, 705)]
    for first, last in zip(walk, walk[1:]):
        a, b = s.pt(*first), s.pt(*last)
        u = s.unit(b - a)
        n = s.left(u)
        v.exclude((a + b) / 2, u, (b - a).length + 0.61, 2.47)
        bays = round((b - a).length / 3)
        for j in range(bays + 1):
            p = a + u * (j * 3)
            p.z = v.floor(p) - 0.18
            if j != bays or last == walk[-1]:
                feet.append(p)
                s.box(p + Z * 0.9, 0.62, 0.83, 1.81, s.stone, u)
                s.box(p + Z * 1.74, 0.71, 0.96, 0.22, s.ivory, u)
            if j == bays:
                break
            rise = v.floor(p + 3 * u) - v.floor(p)

            def point(t, h):
                return p + u * t + Z * (h + rise * t / 3)

            # Extruded voussoirs with a stepped, slightly pointed inner edge.
            for i in range(12):

                def edge(step):
                    x = step / 6 - 1
                    return point(1.5 + 1.19 * x, 1.82 + 1.42 * (1 - abs(x) ** 1.62) ** 0.57)

                profile = [edge(i), edge(i + 1), point((i + 1) * 0.25, 3.57), point(i * 0.25, 3.57)]
                s.solid(
                    [q + n * 0.42 for q in profile], [q - n * 0.42 for q in profile], rng.choice(ASHLAR)
                )
            s.span(point(0, 3.64), point(3, 3.64), 1.09, 0.21, s.ivory)
            s.span(point(0, 2.69) + 0.94 * n, point(3, 2.69) + 0.94 * n, 0.33, 2.14, s.stone)
            s.span(point(0, 1.02) + 0.94 * n, point(3, 1.02) + 0.94 * n, 0.33, 2.52, MORTAR)
            for t in (0.14, 2.86):
                s.box(point(t, 2.6), 0.33, 0.83, 1.85, s.stone, u)
    for y in (692, 698, 704, 710):
        for x in range(-1377, -1359, 4):
            p = s.pt(x, y)
            p.z = v.floor(p) - 0.18
            feet.append(p)
            s.box(p + 0.32 * Z, 1.97, 0.71, 0.64, rng.choice(ASHLAR))
            s.box(p + 0.74 * Z - 0.81 * X, 0.19, 0.68, 0.6, s.stone)
    footing(s.flush("Bazar meydanı · stone arcade"), "arcade bases", feet)


def build(v):
    s.group("03   /   İçərişəhər")
    wall(v)
    maiden(v)
    bazaar(v)
