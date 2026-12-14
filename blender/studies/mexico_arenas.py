"""The three neighbouring sports roofs at La Magdalena Mixiuhca."""

from math import asin, cos, pi, sin, tan

import studio as s
from mexico_pits import BONE, DARK, GLASS, GREY, STEEL
from trackside import Z, footing

ALU = s.mat("Arenas · aluminium", "dadcda", 0.32, 0.33)
SNOW = s.mat("Tridente · PTFE", "f3f3ed", 0.47)
METAL = s.mat("Diablos · steel", "555860", 0.45, 0.3)
SCREEN = s.mat("Diablos · scoreboard", "1a1a22")
CLAY = s.mat("Diablos · diamond", "bb774a", grain=5)
FIELD = s.mat("Turf · outfield", "689645", grain=5)
SCARLET = s.mat("Diablos · red", "ae2332")
CRIMSON = s.mat("Diablos · lower bowl", "781627")
STONE = s.mat("Diablos · volcanic stone", "514749", grain=5)
COPPER = [
    s.mat("Palacio · weathered copper", col, 0.54, 0.34)
    for col in ("776553", "907562", "957966", "67574f", "735f52")
]
PATINA = s.mat("Palacio · seams", "51473e", 0.52, 0.28)


def cylinder(c, u, rx, ry, start, stop, side, top, count=64):
    ring = [
        c
        + u * (rx * cos(i * 2 * pi / count))
        + s.left(u) * (ry * sin(i * 2 * pi / count))
        for i in range(count)
    ]
    s.solid([p + Z * start for p in ring], [p + Z * stop for p in ring], side, top)


def palace(v, footprint):
    """Palacio de los Deportes. Divide the steel cap by two families of great circles."""
    ring = [s.pt(*p) for p in footprint]
    centre = sum(ring, s.V()) / len(ring)
    u = s.unit(ring[12] - ring[0])
    n = s.left(u)
    v.exclude(centre, u, 179, 179)
    radius = 104
    angle = asin(67.05 / radius)

    def cap(i, j):
        ray = Z + u * tan(angle * (2 * i / 11 - 1)) + n * tan(angle * (2 * j / 11 - 1))
        return centre + Z * (46.35 - radius) + ray.normalized() * radius

    cylinder(centre, u, 89.9, 89.9, -2.6, 4.31, BONE, GREY, 88)
    cylinder(centre, u, 76.4, 76.4, 4.31, 7.3, DARK, STEEL, 88)
    s.flush("Palacio · podium")["support_layer"] = "palacio"
    feet = []
    for i in range(11):
        for j in range(11):
            a, b, c, d = cap(i, j), cap(i + 1, j), cap(i + 1, j + 1), cap(i, j + 1)
            # Four ruled, doubly curved panels share a raised copper apex.
            # Interpolate each from its outer chord to the crown ridge.
            center = (a + b + c + d) * 0.25
            normal = (b - a).cross(d - a).normalized()
            top = center + 2.94 * normal
            for k, (p, q) in enumerate(s.ring([a, b, c, d])):
                side = (p + q) * 0.5
                before = [a, b, c, d][k - 1]
                other = (p + before) * 0.5

                def patch(f, g, p=p, side=side, other=other, top=top):
                    return p.lerp(side, f).lerp(other.lerp(top, f), g)

                mat = COPPER[(i * 3 + j + k) % len(COPPER)]
                for x in range(4):
                    for y in range(4):
                        s.poly(
                            [
                                patch((x + dx) / 4, (y + dy) / 4)
                                for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
                            ],
                            mat,
                        )
                s.rod(top, side, 0.077, PATINA, 5)
                s.rod(p, q, 0.092, PATINA, 5)

    for face in range(4):

        def edge(t, face=face):
            return (cap(t, 0), cap(11, t), cap(11 - t, 11), cap(0, 11 - t))[face]

        for j in range(11):
            p, q = edge(j), edge(j + 1)
            s.poly([s.V((p.x, p.y, 6.1)), s.V((q.x, q.y, 6.1)), q, p], GLASS[j % 4])
            s.rod(p, q, 0.42, ALU, 7)
            a = centre + s.unit((p + q) * 0.5 - centre) * 83.9 + Z * 4.31
            feet.append(a)
            for high in (p, q):
                s.rod(a, high, 0.874, ALU, 7, 0.49)
            s.rod(a - Z * 1.23, a + Z * 1.03, 1.44, BONE, 8)
    ob = s.flush("Palacio · struts and 121 copper bays")
    ob["copper_bays"] = 121
    # Keep the base of each perimeter V attached to the podium ring.
    for a in feet:
        s.rod(a, a + Z * 0.31, 1.67, STEEL, 8)
    footing(s.flush("Palacio · base shoes"), "dome springers", feet, layer="palacio")


def trident(v, roof):
    """Estadio Alfredo Harp Helú. Use the actual steps of the Tridente outline."""
    points = [s.pt(*p) for p in roof]
    origin = points[-1]
    n = s.unit(points[9] - origin)
    u = -s.left(n)

    def pos(x, y, z):
        return origin + u * x + n * y + Z * z

    def local(i):
        p = points[i] - origin
        return p.dot(u), p.dot(n)

    v.exclude(pos(0, -42, 0), u, 185, 175)
    v.exclude(pos(0, 56, 0), u, 45, 128)

    # Four ribs per side meet the central keel. Each panel tapers to a
    # fork over the seating and has its own pitch and fully exposed web.
    feet = []
    for k, (first, last) in enumerate(
        [(2, 3), (4, 5), (6, 7), (8, 9), (9, 10), (11, 12), (13, 14), (15, 16)]
    ):
        x1, y1 = local(first)
        x2, y2 = local(last)

        def at(sx, sy, x1=x1, x2=x2, y1=y1, y2=y2):
            x = x1 + (x2 - x1) * sx
            y = -abs(x) * 0.977 * (1 - sy) + (y1 + (y2 - y1) * sx) * sy
            h = 25.81 + abs(x) * 0.084 - y * 0.084 + 2.61 * abs(sx * 2 - 1)
            return pos(x, y, h)

        front, rear = (at(0.5, t) for t in (0, 1))
        for i in range(2):
            for j in range(12):
                x, y = i * 0.5, j / 12
                a, b, c, d = (
                    at(x, y),
                    at(x + 0.5, y),
                    at(x + 0.5, y + 1 / 12),
                    at(x, y + 1 / 12),
                )
                s.poly([a, b, c, d], SNOW if (k + i) % 2 else ALU)
                s.rod(a, b, 0.076, STEEL, 5)
                s.rod(a, d, 0.144, METAL, 6)
                s.rod(b, c, 0.144, METAL, 6)
                a0 = a - Z * (2.78 * sin(y * pi))
                d0 = d - Z * (2.78 * sin((y + 1 / 12) * pi))
                s.rod(a0, d0, 0.163, STEEL, 6)
                s.rod(a0 if j % 2 else a, d if j % 2 else d0, 0.122, ALU, 5)
                if not j:
                    s.rod(a - Z * 0.17, b - Z * 0.17, 0.18, ALU, 6)
        for a, b in [(at(0, 0.07), at(1, 0.96)), (at(0, 0.96), at(1, 0.07))]:
            s.rod(a, b, 0.174, METAL, 6)
        # Inclined backstays lift from paired feet on the volcanic plinth.
        for sign in (-1, 1):
            a = front.lerp(rear, 0.55) + u * (sign * 5.17)
            a.z = v.floor(a) - 0.08
            feet.append(a)
            s.rod(a, at(0.5, 0.34) - Z * 0.56, 0.61, METAL, 8, 0.29)
            s.rod(a, at(0.5, 0.73) - Z * 0.79, 0.58, METAL, 8, 0.31)
            s.rod(a, a + Z * 5.7, 0.77, STONE, 7)
    footing(s.flush("Alfredo Harp Helú · Tridente"), "Tridente anchors", feet)

    # Construct the fan of fair territory around home plate, with the
    # arching outfield wall on the southeast side of the park.
    home = pos(0, -32, 1.96)

    def radial(a, d, z=0):
        return home + u * (d * sin(a)) - n * (d * cos(a)) + Z * z

    def radius(a):
        return 123 - 22 * abs(a / (pi / 4)) ** 2

    v.exclude(home - n * 103, u, 166, 71)
    for j in range(48):
        a, b = (pi / 2 * (k / 48 - 0.5) for k in [j, j + 1])
        r0, r1 = radius(a), radius(b)
        p, q = radial(a, r0), radial(b, r1)
        s.poly([home, p, q], FIELD)
        s.poly([home + Z * 0.016, radial(a, 31, 0.016), radial(b, 31, 0.016)], CLAY)
        s.poly([p, q, radial(b, r1 + 5), radial(a, r0 + 5)], CLAY)
        p, q = radial(a, r0 + 5), radial(b, r1 + 5)
        s.poly([p - Z * 4, q - Z * 4, q + Z * 1.4, p + Z * 1.4], DARK)
        if j in (0, 47):
            side = a if j == 0 else b
            edge = radial(side, radius(side) + 5)
            tail = radial(side, radius(side) + 17)
            s.poly([home, edge, edge - Z * 4, home - Z * 4], STONE)
            s.poly([edge + Z, tail + Z * 6.7, tail - Z * 4, edge - Z * 4], CRIMSON)
        for i in range(12):
            p, q = (
                radial(a, r0 + 5 + i, 1.4 + 0.51 * i),
                radial(b, r1 + 5 + i, 1.4 + 0.51 * i),
            )
            r, t = (
                radial(a, r0 + 6 + i, 1.4 + 0.51 * i),
                radial(b, r1 + 6 + i, 1.4 + 0.51 * i),
            )
            s.poly([p, q, t, r], SCARLET if j % 6 else BONE)
            s.poly([p - Z * 0.53, q - Z * 0.53, q, p], CRIMSON)
        s.poly([r, t, t - Z * 12, r - Z * 12], STONE)
        if j % 4 == 0:
            p = radial(a, r0 + 9, 7.7)
            s.rod(p - Z * 5, p + Z * 2.36, 0.22, GREY)
            if j in (12, 32):
                lateral = u * cos(a) + n * sin(a)
                s.box(p + Z * 3, 16, 1.58, 7, SCREEN, lateral)
                for k in [-1, 1]:
                    s.rod(
                        p + lateral * (5 * k) + Z * 4,
                        p + lateral * (5 * k) - Z * 3,
                        0.3,
                        STEEL,
                    )
    cylinder(home - n * 18.74, u, 2.7, 2.7, 0.012, 0.087, CLAY, CLAY, 24)
    corners = [
        home + Z * 0.054,
        radial(pi * 0.25, 27.43, 0.054),
        radial(0, 38.79, 0.054),
        radial(-pi * 0.25, 27.43, 0.054),
    ]
    for a, b in s.ring(corners):
        s.span(a, b, 0.35, 0.05, s.white)
        s.box(a, 0.69, 0.69, 0.12, s.white, u)
    for sign in (-1, 1):
        out = radial(sign * pi * 0.25, 103)
        s.span(home + Z * 0.057, out + Z * 0.057, 0.32, 0.04, s.white)
        s.rod(out, out + Z * 17.2, 0.131, s.gold, 6)
        start = pos(0, -20, 1.87)
        end = pos(sign * 78, -104, 1.87)
        direction = s.unit(end - start)
        rear = s.left(direction) * sign
        # Connect the warning track and the sloped terracing to the park.
        a, b = radial(sign * pi * 0.25, 101), radial(sign * pi * 0.25, 106)
        s.poly([home, a, b, end, start][::sign], FIELD)
        s.poly([b, end, end - Z * 4, b - Z * 4], STONE)
        for p in (start, end):
            q = p + rear * 25.2
            s.poly([p, q + Z * 13.1, q - Z * 4, p - Z * 4], CRIMSON)
        s.poly([start - Z * 4, end - Z * 4, end + Z * 0.06, start + Z * 0.06], STONE)
        for j in range(32):
            p = start + rear * (j * 0.8) + Z * (j * 0.421)
            q = end + rear * (j * 0.8) + Z * (j * 0.421)
            s.span(p, q, 0.83, 0.46, SCARLET if j % 7 else BONE)
        for j in range(5):
            p = start.lerp(end, (j + 0.5) / 5) + rear * 31
            s.box(p + Z * 6.3, 21.6, 16.82, 17.42, STONE, direction)
            s.box(p + Z * 14.9, 22, 17.15, 0.53, ALU, direction)
            s.box(p + Z * 9.3, 22.17, 17.14, 0.73, SCARLET, direction)
    s.flush("Diablos Rojos · diamond and red bowl")


def velodrome(v):
    # The long axis lies at a slight angle to the back straight. The older
    # optical survey resolves the eaves at 7 m and the crest at 22.6 m.
    c = s.pt(264.28, 386.6)
    u = s.unit(s.pt(0.988, 0.154))
    n = s.left(u)
    v.exclude(c, u, 120, 75)
    cylinder(c, u, 59.58, 37.02, -1.4, 7.14, BONE, GLASS[1])

    def p(i, j):
        t = i * 2 * pi / 52
        f = j / 10
        return (
            c
            + u * (60 * f * cos(t))
            + n * (37.18 * f * sin(t))
            + Z * (22.63 - 15.42 * f * f)
        )

    for i in range(52):
        for j in range(10):
            row = [p(i, j), p(i, j + 1), p(i + 1, j + 1), p(i + 1, j)]
            s.poly(row if j else row[:3], STEEL if i % 13 else ALU)
            s.rod(row[0], row[1], 0.1, GREY, 5)
        rail = p(i, 10)
        s.rod(rail, rail - Z * 6.49, 0.171, ALU, 7)
        s.rod(rail, p(i + 1, 10), 0.22, ALU)
    s.flush("Centro Nacional de Alto Rendimiento · velódromo")


def build(v):
    s.group("07   /   Ciudad Deportiva · arenas")
    shells = dict(s.data["shells"])
    palace(v, shells[1527624820])
    trident(v, shells[828705077])
    velodrome(v)
