"""Albert Park waterfront and skyline. Map footprints are in east / south metres."""

from math import cos, pi, sin
import studio as s
from trackside import footing, Z
from architecture import city, rounded_tower


def arched_window(c, u, rise, radius, trim, glass):
    v = -s.left(u)
    axis = c + Z * rise
    points = [c - u * radius, c + u * radius]
    points.extend(axis + radius * (u * cos(i * pi / 12) + Z * sin(i * pi / 12)) for i in range(13))
    s.poly(points, glass)
    for a, b in s.ring(points):
        s.rod(a + v * 0.055, b + v * 0.055, 0.115, trim, 6)
    s.rod(c + v * 0.072, axis + Z * radius + v * 0.072, 0.055, s.steel, 5)
    s.rod(axis - u * radius + v * 0.062, axis + u * radius + v * 0.062, 0.068, s.white, 5)
    s.box(axis + Z * radius + v * 0.1, 0.34, 0.41, 0.5, trim, u)
    s.box(c, 0.24 + 2 * radius, 0.42, 0.25, trim, u)


def lakeside(v):
    s.group("07   /   Lakeside Oval and the old grandstand")
    brick = s.mat("Red brick", "ae5234", grain=8)
    plum = s.mat("Brick piers", "833b2d", grain=7)
    limestone = s.mat("String courses", "f5dfb1", grain=6)
    slate = s.mat("Corrugated zinc", "5f7072", 0.32, 0.45)
    milk = s.mat("Workshop gables", "efe7cb")
    points = [
        s.pt(x, y, 1.4) for x, y in [(-424, -1045), (-424, -1028), (-421, -1014), (-410, -997), (-392, -980)]
    ]
    feet = []
    # The western façade turns with the old oval. Alternate the paired arches
    # with plain panels, ventilators and dark ground-floor windows.
    for k, (a, b) in enumerate(zip(points, points[1:])):
        length = (b - a).length
        u = s.unit(b - a)
        w = s.left(u)

        def q(x, y, z):
            return a + u * x + w * y + Z * z

        v.exclude(q(length * 0.5, 8, 0), u, length + 2, 17)
        feet.append(q(0, 0, v.floor(a) - a.z - 0.17))
        base = [a - Z * 0.9, b - Z * 0.9, b + w * 18 - Z * 0.9, a + w * 18 - Z * 0.9]
        s.solid(base, [p + Z * 12.8 for p in base], brick, slate)
        s.box(q(length * 0.5, 8, 12.1), length + 2, 20, 0.46, slate, u)
        s.box(q(length * 0.5, 7, 12.46), length + 1.8, 19, 0.41, s.iron, u)
        for h in (0.46, 5.34, 10.44):
            s.span(a + Z * h, b + Z * h, 0.34, 0.215, limestone)
        bays = max(1, round(length / 4))
        for j in range(bays):
            t = length * (j + 0.5) / bays
            p = q(t, -0.077, 2.94)
            s.box(p, 2.47, 0.141, 3.54, limestone, u)
            s.box(p - w * 0.096, 2.22, 0.094, 3.27, s.glasses[0], u)
            for x in (-0.63, 0, 0.63):
                s.box(p + u * x - w * 0.152, 0.047, 0.07, 3.31, s.steel, u)
            for z in (-0.66, 0.54):
                s.box(p + Z * z - w * 0.16, 2.27, 0.12, 0.069, s.steel, u)
            if k in (1, 3) and abs(j - 0.5 * (bays - 1)) < 1:
                arched_window(q(t, -0.16, 6.26), u, 1.63, 1.41, limestone, s.glass)
            else:
                for x in (-0.32, 0, 0.32):
                    s.box(q(t + x, -0.079, 7.99), 0.11, 0.086, 1.93 - abs(x) * 1.76, plum, u)
            s.box(q(j * length / bays, -0.085, 5.6), 0.28, 0.204, 11.48, plum, u)
        s.box(q(0.14, -0.17, 5.9), 0.62, 0.51, 12.03, plum, u)
        for j in range(round(length / 0.36)):
            s.rod(q(j * 0.36, -2, 12.69), q(j * 0.36, 16.46, 12.69), 0.033, s.steel, 4)
    footing(s.flush("South Melbourne · 1926 grandstand"), "heritage footings", feet)
    # Pale, saw-tooth gables on the short run up to Turn 5.
    for j in range(5):
        p = s.pt(-423.6, -1049.5 - 8.18 * j, 1.48)
        s.box(p + s.X * 10 + Z * 3.34, 20.2, 8.18, 8, milk)
        a = p - s.Y * 4.09 + Z * 7.29
        b = p + s.Y * 4.09 + Z * 7.29
        peak = p + Z * 9.24
        s.poly([a, b, peak], milk)
        for edge in (a, b):
            s.poly([edge - s.X * 0.54, peak - s.X * 0.54, peak + s.X * 21, edge + s.X * 21], slate)
            s.rod(edge - s.X * 0.57, peak - s.X * 0.57, 0.084, s.white, 5)
        s.box(p - s.X * 0.17 + Z * 2.23, 0.19, 2.36, 4.46, s.concrete)
    v.exclude(s.pt(-414, -1063), s.X, 23, 47)
    s.flush("Albert Road · stepped gables")
    # Two long stands, an eight-lane athletics oval and the football pitch.
    c = s.pt(-291, -1044, 2.2)
    u = s.unit(s.pt(1, 0.409))
    w = s.left(u)
    blue = s.mat("Running track", "2c83b6", grain=7)
    court = s.mat("Pitch", "527544", grain=4)
    v.exclude(c, u, 191, 128)

    def oval(r, z):
        points = []
        for k in range(2):
            for j in range(37):
                t = (k - 0.5 + j / 36) * pi
                points.append(c + u * (42.2 * (-1 if k else 1) + r * cos(t)) + w * r * sin(t) + Z * z)
        return points

    s.solid(oval(49, -2.5), oval(49, 0), s.concrete, court)
    for j in range(8):
        a = oval(36.5 + j * 1.22, 0.053)
        b = oval(36.5 + (j + 1) * 1.22, 0.053)
        for (p, q), (x, y) in zip(s.ring(a), s.ring(b)):
            s.poly([p, x, y, q], blue)
            s.rod(p, q, 0.035, s.white, 4)
    for d in (-1, 1):
        s.box(c + Z * 0.046 + w * 33 * d, 104, 0.18, 0.06, s.white, u)
        s.box(c + Z * 0.046 + u * 52 * d, 0.18, 66, 0.06, s.white, u)
        s.box(c + Z * 1.18 + u * 52 * d, 2, 7.32, 2.38, s.white, u)
    s.box(c + Z * 0.04, 0.15, 66, 0.078, s.white, u)
    for j in range(40):
        a = j * pi / 20
        b = a + pi / 20
        s.rod(c + Z * 0.07 + 9.15 * s.az(a), c + Z * 0.07 + 9.15 * s.az(b), 0.068, s.white, 4)
    for x in (-1, 1):
        for y in (-1, 1):
            p = c + u * 68 * x + w * 45 * y
            s.rod(p - Z * 3, p + Z * 31, 0.41, s.steel, 9, 0.178)
            s.box(p + Z * 30.3, 5.1, 0.55, 2.66, s.iron, u)
            for k in range(8):
                s.box(p + Z * 30.3 + u * (k - 3.5) * 0.61 - w * 0.31, 0.45, 0.09, 2.22, s.white, u)
    for d in (-1, 1):
        p = c + w * d * 51
        for j in range(13):
            s.box(p + w * d * j * 0.79 + Z * (0.92 + j * 0.42), 99, 0.83, 0.65, blue if j % 3 else s.skyblue, u)
        s.box(p + w * d * 6.9 + Z * 12.64, 106, 17, 0.74, s.plaster, u)
        for j in range(-4, 5):
            s.rod(p + u * j * 12 + w * d * 11 - Z * 1.1, p + u * j * 12 + w * d * 11 + Z * 13, 0.26, s.iron, 5)
    s.flush("Lakeside Stadium · athletics")


def skyline(v):
    s.group("08   /   Queens Road, St Kilda and Southbank")
    # The glass crown of Eureka and the gold band of Australia 108 distinguish
    # the two adjacent towers. Their mapped footprints include smaller podiums.
    sites = [(s.pt(-410, -2961), 48), (s.pt(-361, -3136), 43)]
    bespoke = [
        (825, -224, 64, 36, 14),
        (925, -137, 54, 43, 21),
        (885, -7, 62, 49, 10),
        (945, -97, 53, 31, 16),
    ]
    sites.extend((s.pt(x, y), 0.54 * min(w, d)) for x, y, w, d, n in bespoke)
    city(
        v,
        omit={
            619251112,
            154181818,
            45381088,
            1135836112,
            321789092,
            321789093,
            321789094,
            321789095,
            321789097,
            993669986,
            26811587,
            270556995,
            45384591,
            306782097,
            270556884,
        },
        replacements=sites,
    )
    gold = s.mat("Gold curtain wall", "e0b664", 0.23, 0.74)
    glazing = s.mat("Glazing · Southbank", "26465b", 0.15, 0.53)
    for k, (p, _) in enumerate(sites[:2]):
        p.z = v.floor(p)
        h = (317, 298)[k]
        u = s.az(0.29 if k == 0 else -0.51)
        w = s.left(u)
        s.box(p + Z * (h * 0.5 - 0.5), 41, 36, h + 1, glazing, u)
        s.box(p + Z * (h * 0.5 - 0.5), 32, 46, h + 1, s.glasses[0], u)
        for j in range(1, int(h / 3.45)):
            s.box(p + Z * (j * 3.45), 41.4, 36.4, 0.39, s.steel if j % 4 else s.white, u)
        if k == 0:
            for j in range(8):
                a = s.az(j * pi * 0.25 + 0.174)
                s.box(p + a * 20 + Z * 232, 17, 16, 12.85, gold, a)
            s.box(p + Z * 318, 34, 34, 2.5, s.chrome, u)
        else:
            s.box(p + Z * 276, 42.8, 47.2, 37.5, gold, u)
            s.box(p - w * 23.3 + Z * 145 + u * 9, 2.1, 1.2, 293, s.red, u)
            s.box(p + Z * 297, 47, 9, 4.3, s.white, u)
    s.flush("Eureka Tower and Australia 108")
    for x, y, w, d, n in bespoke:
        p = s.pt(x, y)
        p.z = v.floor(p)
        rounded_tower(p, s.az(0.29), w, d, n, 7.25)
    # Low curved white terraces of the Powerhouse at the southern end.
    p = s.pt(751, 57, 2.18)
    u = s.unit(s.pt(0.408, 1))
    v.exclude(p, u, 74, 26)
    rounded_tower(p, u, 69, 23, 3, 8, s.glasses[1], s.plaster)


def waterfront(v):
    s.group("09   /   Promenades, pontoons and the lake footbridge")
    sand = s.mat("Stone bank", "827f72", grain=11)
    for points in s.data["shores"]:
        p = [s.pt(x, y, -0.92) for x, y in points]
        for a, b in s.ring(p):
            s.rod(a, b, 0.246, sand, 6)
    s.flush("Stone waterline and islands")
    r = v.road
    # The temporary crossing spans from the eastern avenue to the infield.
    # A shallow ramp connects the truss to the shores at the walking paths.
    a = r.roadside(2997, 1, 2.3, 6.26)
    b = s.pt(132, -261)
    b.z = v.floor(b) + 0.02
    u = s.unit(b - a)
    side = s.left(u)
    for j in range(42):

        def pier(k):
            p = a.lerp(b, k / 42)
            p.z = 1.6 + (a.z - 1.6) * max(0.0, 1 - k / 12)
            if k > 34:
                p.z += (b.z - 1.6) * (k - 34) / 8
            return p

        p = pier(j)
        q = pier(j + 1)
        for d in (-1, 1):
            v0 = side * d * 2.25
            for h in (0.05, 1.37):
                s.rod(p + v0 + Z * h, q + v0 + Z * h, 0.077, s.steel, 5)
            for k in range(4):
                s.rod(
                    p.lerp(q, k * 0.25) + v0 + Z * (k % 2) * 1.37,
                    p.lerp(q, (k + 1) * 0.25) + v0 + Z * ((k + 1) % 2) * 1.37,
                    0.041,
                    s.white,
                    4,
                )
            if j % 3 == 0:
                s.rod(p + v0 - Z * 8, p + v0, 0.19, s.iron, 6)
        s.poly([p - side * 2.42, q - side * 2.42, q + side * 2.42, p + side * 2.42], s.steel)
    s.flush("Temporary bridge · lake span")
    # Albert Sailing Club on the northern arm. Moorings stay away from the road.
    for i in range(4):
        c = s.pt(-76, -1083 + 44 * i, -0.44)
        s.box(c, 56, 2.33, 0.64, s.cedar)
        shore = s.pt((-118, -114, -112, -107)[i], -1083 + 44 * i)
        shore.z = v.floor(shore)
        # The short gangways climb from the floating dock to the bank.
        edge = c - s.X * 27.5
        s.poly([edge - s.Y, edge + s.Y, shore + s.Y, shore - s.Y], s.cedar)
        for d in (-1, 1):
            for j in range(5):
                p = edge.lerp(shore, j * 0.25) + s.Y * d
                s.rod(p, p + Z, 0.041, s.steel, 5)
            s.rod(edge + s.Y * d + Z, shore + s.Y * d + Z, 0.045, s.steel, 5)
        for k in range(7):
            for d in (-1, 1):
                p = c + s.X * (k * 7 - 20) + s.Y * d * 5.7
                hull = [
                    p + s.Y * 4.25,
                    p + s.X * 1.66,
                    p + s.X * 1.48 - s.Y * 3.43,
                    p - s.X * 1.48 - s.Y * 3.43,
                    p - s.X * 1.66,
                ]
                s.solid([p - Z * 0.94 for p in hull], [p + Z * 0.53 for p in hull], s.white, s.plaster)
                s.box(p + Z * 0.85, 2.1, 3.28, 0.7, s.glass)
                s.box(p + Z * 1.27, 2.3, 3.5, 0.16, s.white)
                s.rod(p + Z, p + Z * s.uniform(5.4, 10.1), 0.055, s.steel, 5)
    s.flush("Albert Sailing Club · pontoons")


def build(v):
    lakeside(v)
    skyline(v)
    waterfront(v)
