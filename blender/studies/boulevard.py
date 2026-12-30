"""The Baku skyline, Azneft and the shore of the Caspian."""

from math import cos, sin, pi
import studio as s
from trackside import footing, Z
from azadliq import U, V
from architecture import fanlight
from baku_facades import SILL, CREAM, LINTEL
from baku_streets import landing_spans, on_quay, steps

GLASS = [
    s.mat("Reflective curtain wall · bay %d" % i, color, 0.18, 0.48)
    for i, color in enumerate(
        ("425e79", "456b84", "38647d", "58798d", "7096a9", "387389", "5f8da5", "477890")
    )
]
INDIGO = s.mat("Reflective curtain wall · shade", "22445f", 0.24, 0.54)
ALLOY = s.mat("Brushed aluminium", "9eb1bb", 0.32, 0.49)
GILT = s.mat("Gold leaf", "d3a551", 0.3, 0.65)
GOLD = s.mat("Filarmoniya · ochre", "eeb451", grain=3)
CORN = s.mat("Filarmoniya · render", "ecd59a", grain=3)


def ring(a, b, material):
    for i, ((x, y), (p, q)) in enumerate(zip(s.ring(a), s.ring(b))):
        s.poly([x, y, q, p], material(i) if callable(material) else material)


def flame(v, x, y, dx, dy, height, wide, thin, floors):
    c = s.pt(x, y)
    c.z = v.floor(c) - 0.14
    u = s.unit(s.pt(dx, dy))
    n = s.left(u)

    # Each plan is a flared, blunt-ended teardrop. Narrow the curtain
    # wall along its *own* major axis and cut it with an inclined crown.
    def outline(t, pad=0):
        width = wide * (1 + 0.102 * sin(pi * t * 1.48) - 0.58 * t**3.8)
        depth = thin * (1 + 0.083 * sin(pi * t) - 0.48 * t**2.9)
        centre = c + u * (15.7 * t**2.4 - 4 * sin(pi * t)) + n * (5.9 * t**3.6)
        row = []
        for i in range(44):
            phi = 2 * pi * i / 44
            dx = cos(phi)
            dy = sin(phi) * (1 - 0.34 * dx)
            h = height * t * (1 - t**4.5 * 0.153 * (0.5 - 0.5 * dx))
            row.append(centre + u * dx * (width + pad) + n * dy * (depth + pad) + Z * h)
        return row

    base = outline(0)
    low = [p + Z * (min(v.floor(p) for p in base) - c.z - 0.48) for p in base]
    s.solid(low, outline(0.089), s.slate)
    for j in range(floors):
        t = j / floors
        a = outline(t)
        b = outline((j + 0.964) / floors)
        line = (j + 1) / floors
        ring(
            a,
            b,
            lambda i: (
                INDIGO
                if j in (floors // 2, floors * 4 // 5)
                else GLASS[(i // 7 + 2) % len(GLASS)]
            ),
        )
        ring(b, outline(line), s.steel if j % 2 else GLASS[4])
        if j in (2, floors // 2, floors * 4 // 5):
            ring(outline(t, 0.23), outline(line, 0.23), INDIGO)
    for i in (0, 1, 19, 21, 23, 25, 43):
        previous = outline(0, 0.12)[i]
        for j in range(1, 23):
            q = outline(j / 22, 0.12)[i]
            s.rod(previous, q, 0.12, s.chrome, 4)
            previous = q
    s.poly(outline(1), GLASS[2])
    footing(s.flush("Alov qüllələri · sloping glass curtain"), "Flame Tower bases", [c])


def skyline(v):
    s.group("08   /   Alov qüllələri")
    # The three different azimuths follow the long axes of the
    # footprint polygons on the ridge.
    flame(v, -2239, 1506, -0.39, -1, 181.8, 36.6, 22.5, 46)
    flame(v, -2262, 1343, 0.24, -1, 160.8, 33.5, 20.7, 39)
    flame(v, -2327, 1421, 1, 0.02, 164.6, 34.1, 21.2, 41)
    p = s.pt(-2281, 1424)
    p.z = v.floor(p) - 0.26
    s.box(p - Z * 1.5, 105, 151, 22.7, s.glasses[0], U)
    for k in range(3):
        s.box(p + Z * (k * 3.94 + 2.7), 108.33, 154, 0.88, s.plaster, U)
    footing(s.flush("Podium · Flame Towers"), "skyline bases", [p])
    # The TV mast stands on the next ridge beyond the Flame Towers.
    c = s.pt(-2536, 2371)
    c.z = v.floor(c) - 0.14
    s.rod(c, c + Z * 206, 10.9, s.plaster, 24, 4.4)
    for z, r, end, h, m in [
        (149, 6.4, 9.4, 11, s.ivory),
        (160, 9.4, 13.1, 5, INDIGO),
        (165, 13.5, 13.5, 4, s.ivory),
        (169, 13.38, 15.1, 8, GLASS[2]),
        (177, 15.3, 16.7, 4, s.steel),
        (181, 16.7, 16.7, 4.5, s.glass),
        (185.5, 17.8, 10, 7, s.ivory),
        (192.5, 9.8, 5.7, 3, s.steel),
        (195.5, 4.36, 3.32, 32, s.iron),
        (227, 3.32, 2.07, 38, s.white),
        (265, 2.07, 0.72, 45, s.steel),
    ]:
        s.rod(c + Z * z, c + Z * (z + h), r, m, 20, end)
    for k in range(5):
        s.rod(c + Z * (230 + k * 16), c + Z * (238 + k * 16), 3.55 - 0.43 * k, s.red, 8)
    footing(
        s.flush("Televiziya Qülləsi · observation ring and mast"), "skyline bases", [c]
    )


def crescent(v):
    """Hollow hotel on its own quay and the faceted high-rise near T1."""
    c = s.pt(440, 99)
    c.z = v.floor(c) - 0.21
    u = s.unit(s.pt(166, 59))
    n = s.left(u)

    def section(i, r):
        phi = i * pi / 74
        dx = cos(phi)
        p = c + u * dx * (86.7 if r else 55.2)
        p += Z * ((166 if r else 114) * sin(phi))
        depth = (13.68 if r else 17.16) * (1 + sin(phi) * 0.204)
        return [p - n * depth, p + n * depth]

    for j in range(74):
        a, b = section(j, 1), section(j + 1, 1)
        x, y = section(j, 0), section(j + 1, 0)
        s.poly([*a, *b[::-1]], ALLOY)
        s.poly([*y, *x[::-1]], INDIGO)
        for side in (0, 1):
            s.poly(
                [a[side], b[side], y[side], x[side]][:: 1 - 2 * side],
                GLASS[3 + (j // 7) % 2],
            )
            s.rod(a[side], b[side], 0.46, s.plaster, 6)
            s.rod(x[side], y[side], 0.47, s.steel, 6)
            for k in range(5):
                s.rod(
                    x[side].lerp(a[side], k / 5),
                    y[side].lerp(b[side], k / 5),
                    0.087,
                    ALLOY,
                    4,
                )
            if j % 2 == 0:
                s.rod(a[side], x[side], 0.105, s.steel, 5)
    feet = []
    for sign in (-1, 1):
        p = c + u * sign * 70.7
        p.z = v.floor(p) - 0.18
        feet.append(p)
        s.box(p + Z * 3.86, 39.8, 39.8, 8.3, INDIGO, u)
        s.box(p + Z * 7.93, 42.52, 42.52, 1.18, s.steel, u)
    footing(s.flush("Crescent · open arch"), "Crescent bases", feet)
    # Asymmetric six-sided glass companion. Retain its narrow end-on
    # profile as seen looking down the start grid.
    p = s.pt(393, -87)
    p.z = v.floor(p) - 0.18
    plan = [(-18, 16), (-20, -1), (-5, -17), (26, -22), (20, 6), (-2, 20)]

    def crown(t):
        return [
            p
            + s.pt(x, y) * (1.01 - t**7 * 0.22)
            + s.X * (t**6 * 6.6)
            + Z * t * (208 + 0.28 * x * t**9)
            for x, y in plan
        ]

    for i in range(52):
        ring(
            crown(i / 52),
            crown((i + 0.94) / 52),
            lambda k: GLASS[(k * 3) % 8] if i % 15 else INDIGO,
        )
        ring(crown((i + 0.94) / 52), crown((i + 1) / 52), ALLOY)
    for a, b in zip(crown(0), crown(1)):
        s.rod(a, b, 0.31, s.chrome, 5)
    s.poly(crown(1), s.slate)
    footing(s.flush("Crescent City · faceted office tower"), "Crescent bases", [p])


def hilton(v):
    """Hotel and circular rooftop bar just behind pit entry."""
    c = s.pt(-311, 64)
    c.z = v.floor(c) - 0.18
    v.exclude(c, U, 25, 91)
    s.box(c + Z * 9, 26, 89, 19.21, s.ivory, U)
    for level in range(23):
        z = level * 3.47
        for axis in [-1, 1]:
            p = c + U * 11.4 * axis
            s.box(p + Z * (z + 1.63), 1.16, 82, 3.36, GLASS[4], U)
            s.box(p + Z * (z + 3.32), 1.48, 83, 0.39, SILL, U)
        s.box(c + Z * (z + 1.71), 22.8, 81.25, 3.49, GLASS[2], U)
        s.box(c + Z * (z + 3.33), 23.18, 82, 0.35, SILL, U)
    for x in [-1, 1]:
        for j in range(-5, 6):
            s.box(
                c + U * x * 11.87 + V * 7.56 * j + Z * 39.75,
                0.96,
                0.57,
                80.14,
                s.ivory,
                U,
            )
    d = c - V * 21
    for z, h, r, mat in [
        (80, 2, 15, s.white),
        (82, 4.01, 13.4, INDIGO),
        (86, 0.9, 14.27, s.white),
    ]:
        s.rod(d + Z * z, d + Z * (z + h), r, mat, 36)
    s.label("Hilton", c - V * 41.12 + Z * 76.73, U, 4.71, SILL)
    footing(s.flush("Hotel · circular bar"), "hotel bases", [c])


def onion(c, u, r, h, mat):
    stages = [(0, 1), (0.17, 1), (0.4, 0.87), (0.62, 0.68), (0.77, 0.33), (1, 0.065)]
    for (a, x), (b, y) in zip(stages, stages[1:]):
        s.rod(c + Z * (a * h), c + Z * (b * h), x * r, mat, 20, y * r)
    for j in range(12):
        ray = u * cos(pi * j / 6) + s.left(u) * sin(pi * j / 6)
        for (a, x), (b, y) in zip(stages, stages[1:]):
            s.rod(
                c + Z * (a * h) + ray * (x * r),
                c + Z * (b * h) + ray * (y * r),
                0.042,
                s.bronze,
                5,
            )


def filarmoniya(v):
    """The concert hall where the wall turns downhill at T15."""
    s.group("09   /   Filarmoniya")
    u = s.unit(s.pt(0.899, 0.438))
    n = s.left(u)
    c = s.pt(-1845, 954, 21.56)
    v.exclude(c + u * 10, u, 70, 47.6)
    dark = s.mat("Enclosed gallery · timber", "522b21")
    p = c - u * 8.92
    feet = []

    def bottom(b):
        q = b.copy()
        q.z = v.floor(q) - 0.22
        feet.append(q)
        return q

    # The gold roof sits above the round, double-height concert hall.
    bottom(p)
    s.rod(p - Z * 7, p + Z * 14.04, 15.26, GOLD, 48)
    for h, r, z, mat in [
        (0.86, 15.64, 0.51, SILL),
        (6.87, 16.15, 0.35, CREAM),
        (7.35, 16.74, 0.24, SILL),
        (13.62, 15.71, 0.45, SILL),
        (14.1, 16.12, 0.35, SILL),
    ]:
        s.rod(p + Z * h, p + Z * (h + z), r, mat, 48)
    onion(p + Z * 14.38, u, 14.86, 5.72, GILT)
    s.rod(p + Z * 18.49, p + Z * 20.17, 1.82, dark, 12)
    onion(p + Z * 20.14, u, 1.93, 1.24, s.bronze)
    for i in range(18):
        a = pi * (0.5 + i / 17)
        d = u * cos(a) + n * sin(a)
        b = p + d * 15.34
        f = s.left(d)
        s.rod(b + Z * 0.66, b + Z * 6.93, 0.26, SILL, 9, 0.208)
        for h in (1.14, 6.49, 7.38):
            s.box(b + Z * h, 0.68, 0.83, 0.31, SILL, f)
        if i % 2 == 0:
            fanlight(b + Z * 8.4, f, 2.02, 4.13, s.plaster, SILL)
        else:
            s.box(b + Z * 4.26, 1.39, 0.24, 3.11, dark, f)
    # Twin square lanterns punctuate a gallery of dark timber and glass.
    for sign in (-1, 1):
        b = p + n * sign * 13.83 + u * 0.55
        low = bottom(b)
        s.box((low + b + Z * 22.94) * 0.5, 4.62, 4.59, 22.94 + b.z - low.z, GOLD, u)
        for h, sz in [
            (8, 4.94),
            (14.16, 4.91),
            (19.08, 5.24),
            (23.06, 5.34),
            (23.56, 5.07),
        ]:
            s.box(b + Z * h, sz, sz, 0.44, SILL, u)
        for f in [u, n, -u, -n]:
            q = b - s.left(f) * 2.37
            fanlight(q + Z * 19.35, f, 2.02, 3.27, s.glass, SILL)
            s.box(q + Z * 15.34, 0.73, 0.16, 3.38, s.glass, f)
        for j in range(8):
            q = b + s.az(j * pi / 4) * 1.51
            s.rod(q + Z * 23.61, q + Z * 26.25, 0.13, SILL, 7)
        s.rod(b + Z * 26.22, b + Z * 26.61, 1.97, SILL, 10)
        onion(b + Z * 26.58, u, 1.62, 1.86, GILT)
        s.rod(b + Z * 28.2, b + Z * 29.7, 0.22, s.bronze, 7, 0.056)
    a = c + u * 17.56 + n * 1.68
    bottom(a)
    s.box(a + Z * 3.6, 49.61, 47.2, 22.4, GOLD, u)
    for height in (-1.02, 7.12, 14.68):
        s.box(a + Z * height, 50.42, 48.11, 0.56, SILL, u)
    for f, w, d in [(u, 49.61, 47.2), (n, 47.2, 49.61), (-n, 47.2, 49.61)]:
        out = -s.left(f)
        b = a + out * (d / 2 + 0.21)
        for j in range(13):
            q = b + f * w * ((j + 0.5) / 13 - 0.5)
            s.box(q + Z * 3.22, 1.86, 0.26, 2.78, dark, f)
            s.box(q + out * 0.17 + Z * 3.26, 1.57, 0.16, 2.38, s.glass, f)
            s.box(q + Z * 1.85, 2.32, 0.65, 0.25, CREAM, f)
            fanlight(q + out * 0.36 + Z * 8.88, f, 2.64, 4.38, s.glasses[1], dark)
            s.box(q + out * 0.12 + Z * 10.94, 3.78, 0.26, 6.85, dark, f)
        for j in [-1, 1]:
            q = b + f * j * (w * 0.5 - 2.57)
            s.box(q + Z * 11.44, 5.08, 1.72, 8.14, GOLD, f)
            s.box(q + Z * 15.73, 5.43, 2.36, 0.55, SILL, f)
            fanlight(q + out * 0.89 + Z * 8.62, f, 2.95, 5.13, s.glass, SILL)
    footing(s.flush("Concert hall · lanterns and loggia"), "Philharmonic bases", feet)


def promenade(v):
    """Quay, parapets, landings and four mapped piers on the bay."""
    s.group("09   /   Dənizkənarı · quay")
    points = [s.pt(*q) for q in s.data["promenade"]]
    access = list(landing_spans())
    top = []
    bases = []
    for i, p in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        inland = -s.left(s.unit(b - a))
        toe = p + inland * 2.25
        toe.z = v.floor(toe) - 0.16
        bases.append(toe)
        q = p + Z * max(0.2, toe.z + 0.32)
        top.append(q)
        if any(first + 1 < i < last - 1 for first, last in access):
            continue
        s.box(q + Z * 0.43, 0.38, 0.36, 1.06, SILL, inland)
        if i % 9 == 0:
            lamp = toe + inland * 2.49
            lamp.z = v.floor(lamp) - 0.11
            bases.append(lamp)
            s.rod(lamp, lamp + Z * 6.61, 0.094, s.iron, 6, 0.053)
            for d in (-1, 1):
                b = lamp + Z * 6.6 + inland * d * 0.61
                s.rod(lamp + Z * 5.68, b, 0.065, s.iron, 5)
                s.rod(b, b + Z * 0.55, 0.16, s.pearl, 7, 0.32)
                s.rod(b + Z * 0.55, b + Z * 0.85, 0.39, s.iron, 7, 0.056)
    for first, last in access:
        steps(top, first, last)
    for i, (a, b) in enumerate(zip(top, top[1:])):
        s.poly([a - Z * 4.1, b - Z * 4.1, b, a], LINTEL)
        inward = -s.left(s.unit(b - a))
        s.poly([a, b, b + inward * 2.82, a + inward * 2.82], SILL)
        if any(first + 1 <= i < last - 1 for first, last in access):
            continue
        for z in (0.31, 0.79, 0.94):
            s.rod(a + Z * z, b + Z * z, 0.038 if z < 0.9 else 0.071, s.iron, 4)
    footing(s.flush("Baku Boulevard · quay and lamps"), "quay footings", bases)
    deck = s.mat("Landing · tile", "baa994", grain=4)
    for j, ring in enumerate(s.data["piers"]):
        row = [s.pt(*q, 0.57) for q in ring]
        s.solid([p - Z * 0.31 for p in row], row, LINTEL, deck)
        for i, (a, b) in enumerate(s.ring(row)):
            if on_quay(ring[i], ring[(i + 1) % len(ring)]):
                continue
            count = max(1, int((b - a).length / 8.1))
            if (b - a).length < 0.11:
                continue
            for i in range(count):
                p = a.lerp(b, i / count)
                s.rod(p - Z * 2.64, p + Z * 0.35, 0.43, s.steel, 7)
            s.rod(a + Z * 0.12, b + Z * 0.12, 0.13, s.white, 5)
        s.flush("Pier %02d" % (j + 1))
    # Craft are static set dressing alongside the two long landing stages.
    for x, y, h, w in s.data["moorings"]:
        s.yacht(x, y, s.az(-pi * h / 180), w)
    s.flush("Caspian · boats")


def azneft(v):
    """Four Seasons, the chamfered block facing the long left at T16."""
    from random import Random
    from baku_facades import street

    u = s.unit(s.pt(0.899, 0.438))
    n = s.left(u)
    c = s.pt(-1552, 1024) + u * 3.47 + n * 7.24
    low = v.floor(c) - 0.21
    v.exclude(c, u, 44.82, 92.44)
    w, d = 42.96, 91.62
    z = 0.55
    h = 31.21
    s.box(c + Z * (z + (h - 0.91) * 0.5), w, d, h + 0.91, s.ivory, u)
    rng = Random(190583)
    for f, length, depth, style in [
        (u, w, d, 1),
        (-u, w, d, 3),
        (n, d, w, 1),
        (-n, d, w, 4),
    ]:
        out = -s.left(f)
        b = c + out * depth * 0.5
        street(
            b - f * length * 0.5,
            b + f * length * 0.5,
            z,
            h,
            4101,
            17.6 if f != -n else 41.0,
            rng,
            style,
            s.ivory,
        )
        for q in [-1, 1]:
            p = b + f * q * (length / 2 - 5.22)
            for dx in [-1, 1]:
                a = p + out * 0.36 + f * dx * 1.52
                s.rod(a + Z * 6.4, a + Z * 24.68, 0.45, CREAM, 9)
                for k in (6.83, 24.47):
                    s.box(a + Z * k, 1.19, 1.15, 0.7, SILL, f)
        for hh in (2.68, 6.03, 25.21, 29.64, 31.9):
            s.box(b + Z * hh, length, 1.07, 0.3, SILL, f)
    s.box(c + Z * 32.46, w + 0.57, d + 0.61, 1.08, SILL, u)
    s.box(c + Z * 35.24, w - 3.68, d - 4.06, 4.84, s.teal, u)
    s.box(c + Z * 37.86, w - 4.22, d - 4.73, 0.49, s.slate, u)
    for a in [-1, 1]:
        for b in [-1, 1]:
            p = c + u * a * (w / 2 - 4.84) + n * b * (d / 2 - 4.96)
            s.rod(p - Z * 0.4, p + Z * 32.91, 5.85, CREAM, 26)
            for k in range(1, 8):
                s.rod(p + Z * (4 * k), p + Z * (4 * k + 0.37), 6.12, SILL, 26)
                for j in range(4):
                    ray = s.unit(u * a * cos(j * pi / 6) + n * b * sin(j * pi / 6))
                    t = s.left(ray)
                    q = p + ray * 5.91 + Z * (k * 4 + 0.47)
                    fanlight(q, t, 1.74, 3, s.glass, SILL)
            onion(p + Z * 32.7, u, 6.15, 6.62, s.teal)
            s.rod(p + Z * 38.74, p + Z * 42.08, 1.36, SILL, 10)
            onion(p + Z * 42.08, u, 1.61, 2.05, s.teal)
    entrance = c + u * 21.46
    s.box(entrance + Z * 6.01 + n * 0.2, 14.74, 9.25, 0.79, SILL, n)
    for x in (-6.7, -5.43, 5.43, 6.7):
        p = entrance + u * 3.86 + n * x
        s.rod(p - Z * 0.34, p + Z * 6.2, 0.48, SILL, 10)
    footing(
        s.flush("Azneft · copper domes and balconies"), "hotel bases", [c + Z * low]
    )


def absheron(v):
    """Large apartment bays and city graphic directly above the T1 escape."""
    c = U * 334 + V * 69.45
    c.z = v.floor(c) - 0.18
    v.exclude(c, U, 57.3, 87.65)
    s.box(c + Z * 6.15, 57.83, 89.72, 15.44, CREAM, U)
    for z in (4.28, 9.23, 13.7):
        s.box(c + Z * z, 58.61, 91.14, 0.56, SILL, U)
    s.box(c + Z * 44.26, 43.2, 56.04, 73.36, GLASS[3], U)
    for end in (-1, 1):
        a = c + V * end * 31.84
        s.box(a + Z * 45.94, 47.62, 18.73, 65.45, LINTEL, U)
        for j in range(18):
            level = a + Z * (14.3 + j * 3.62)
            s.box(level, 48.16, 19.02, 3.46, INDIGO, U)
            s.box(level + Z * 1.67, 50.36, 20.56, 0.42, CREAM, U)
            for k in range(-2, 3):
                s.box(level - U * 24.18 + V * k * 3.55, 0.41, 0.46, 3.48, ALLOY, U)
        s.box(a + Z * 79.51, 51, 21.21, 1.1, SILL, U)
        for x in (0.02, 20.1, -19.9):
            s.box(a + U * x + V * 9.91 * end + Z * 46.5, 1.66, 1.62, 64.28, SILL, U)
    for sign in (-1, 1):
        s.box(c + U * sign * 22.51 + Z * 45, 2.1, 35, 75, CREAM, U)
        s.box(c + U * sign * 23.82 + Z * 46.87, 0.58, 29.33, 63.6, s.navy, U)
    s.box(c + Z * 82, 44.8, 41.81, 1.64, CREAM, U)
    s.box(c + Z * 84.1, 32.2, 32.77, 4.01, s.slate, U)
    # Independent race illustration instead of a cropped advertisement.
    p = c - U * 24.24 + Z * 45.31
    for j, mat in enumerate((s.azure, s.red, s.green)):
        for k in range(23):

            def point(t, w):
                return (
                    p
                    + V * (1.5 - j * 5.31 + 7.24 * t + w + 1.32 * sin(pi * 2 * t))
                    + Z * (t * 25.3 - 12)
                )

            s.poly(
                [
                    point(k / 23, 0),
                    point(k / 23, 3.96),
                    point((k + 1) / 23, 3.96),
                    point((k + 1) / 23, 0),
                ],
                mat,
            )
    s.label("BAKU", p + Z * 20.62, -V, 7.11, SILL)
    v.graphics.panel(p - Z * 19, -V, 26.24, 5.06, "event")
    footing(s.flush("Absheron · hotel and corner towers"), "hotel bases", [c])


def park_bulvar(v):
    """Two glazed entrances protrude through the ribbed shopping centre."""
    c = -342 * U - 77 * V
    c.z = v.floor(c) - 0.18
    v.exclude(c, U, 172, 68)
    s.box(c + Z * 7.24, 137.1, 60.51, 16.76, INDIGO, U)
    for end in (-1, 1):
        p = c + U * (end * 60.36)
        s.rod(p - Z * 1.5, p + Z * 14.38, 23.99, GLASS[2], 38)
        for z in (3.76, 7.55, 11.26, 14.22):
            s.rod(p + Z * z, p + Z * (z + 0.53), 24.16, s.chrome, 38)
    for i in range(31):
        x = (i - 15) * 4.23

        def profile(dx):
            p = c + U * (x + dx)
            return [
                p + V * 31.68 * cos(pi * j / 18) + Z * (7.1 + 18.87 * sin(pi * j / 18))
                for j in range(19)
            ]

        a, b = profile(-2.11), profile(2.11)
        for j in range(18):
            s.poly(
                [a[j], a[j + 1], b[j + 1], b[j]],
                GLASS[2] if (j < 2 or j > 15) else ALLOY,
            )
            s.rod(a[j], a[j + 1], 0.094, s.steel, 5)
    for end in (-1, 1):
        p = c + U * end * 64.94

        def atrium(t):
            return [
                p
                + U * end * 19.46 * t
                + V * (26.24 - 9 * t * t) * cos(pi * k / 15)
                + Z * (28.4 - 11.76 * t * t) * sin(pi * k / 15)
                for k in range(16)
            ]

        for j in range(12):
            a, b = atrium(j / 12), atrium((j + 1) / 12)
            for k in range(15):
                s.poly([a[k], a[k + 1], b[k + 1], b[k]], GLASS[5])
                s.rod(a[k], b[k + 1], 0.079, s.white, 4)
                s.rod(a[k + 1], b[k], 0.067, s.chrome, 4)
        s.poly(atrium(1), GLASS[3])
    for sign in (-1, 1):
        s.box(c + V * sign * 31.9 + Z * 7, 138, 1.2, 1.1, s.white, U)
        for i in range(-13, 14):
            s.box(
                c + U * i * 5.1 + V * 31.8 * sign + Z * 3.5, 0.21, 0.44, 7.2, ALLOY, U
            )
    s.label("PARK  BULVAR", c + V * 32.21 + Z * 10.2, -U, 4.06, s.white)
    footing(s.flush("Park Bulvar · glass and silver vaults"), "mall bases", [c])
