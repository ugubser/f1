"""Cidade Dutra, waterworks and the wooded eastern slope of Interlagos."""

from math import pi, sin

import studio as s
from architecture import city
from autodrome import equipment, street_lamps
from equipment import Visitors
from interlagos_pits import BONE, GLASS, SHELL, STEEL, TAR
from park import Park, broadleaf, foliage
from trackside import Z, attribute, footing

BRAZIL = s.mat("Bandeira · verde", "009540")
YELLOW = s.mat("Bandeira · ouro", "ffde0c")
NIGHT = s.mat("Bandeira · azul", "1c378d")
RUST = s.mat("Edifícios · ochre", "bfa684")
PALE = s.mat("Edifícios · concrete", "e5ddc7", grain=3)
COBALT = s.mat("Sabesp · azul", "2d5c98")
LIGHT = s.mat("Sabesp · tanks", "dfdbbc", grain=4)
MAST = s.mat("Antena · metal", "828683", 0.33, 0.41)
RED = s.mat("Antena · warning", "c94b40")
FLY = s.unit(s.pt(0.56, -0.83))


def flag(v, p, size):
    """The diamond, globe, white arc and stars move with the wind mesh."""
    p.z = v.floor(p) - 0.12
    top = p + Z * (size * 4.27)
    s.rod(p, top + Z * 0.17, 0.042 * size, STEEL, 8, 0.017 * size)
    s.rod(p, p + Z * 0.72, 0.085 * size, BONE, 9)
    footing(s.flush("Mastro"), "flag bases", [p])
    v.exclude(p, s.X, 1.3, 1.3)
    uv = []
    across = s.left(FLY)

    def panel(points, mat):
        verts = []
        for x, y in points:
            flutter = sin(8 * x + 0.86 * y) * x**0.7 * 0.18
            verts.append(top + size * (FLY * (x * 10 / 7) + across * flutter - Z * (y + x * 0.054)))
            uv.append((x, y))
        s.poly(verts, mat)

    def colour(x, y):
        # Brazilian flag proportions in modules of 1/14 of the hoist.
        a, b = (x - 0.5) * 20, (y - 0.5) * 14
        if abs(a) / 8.3 + abs(b) / 5.3 > 1:
            return BRAZIL
        if a * a + b * b > 12.25:
            return YELLOW
        if abs(b - (0.035 * a * a + 0.215 * a - 0.48)) < 0.27:
            return s.white
        if any(
            (a - u) ** 2 + (b - w) ** 2 < 0.039
            for u, w in (
                (-2.6, -0.16),
                (-1.86, 0.61),
                (-1.26, 1.81),
                (-0.68, 0.2),
                (-0.18, 1.28),
                (0.3, 1.95),
                (0.4, 0.64),
                (1.53, -1.34),
                (1.18, 1.75),
                (1.95, 1.25),
                (2.38, 1.68),
                (1.54, 2.27),
            )
        ):
            return s.white
        return NIGHT

    for i in range(60):
        for j in range(42):
            panel(
                [((i + a) / 60, (j + b) / 42) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))],
                colour((i + 0.5) / 60, (j + 0.5) / 42),
            )
    attribute(s.flush("Brasil · bandeira"), uv, "Flags")


def waterworks(v):
    """Five reservoirs and the much taller concrete standpipe west of the climb."""
    roofs = {
        138542322: 48.4,
        138542323: 48.7,
        138542324: 48.7,
        138542325: 47.9,
        138542326: 48.3,
        138542327: 90.8,
    }
    for idx, pts in s.data["reservoirs"]:
        points = [s.pt(*p) for p in pts]
        p = sum(points, s.V()) / len(points)
        radius = sum((q - p).length for q in points) / len(points)
        base = min(points, key=v.floor)
        base.z = v.floor(base) - 0.23
        a = p + Z * base.z
        b = p + Z * roofs[idx]
        high = idx == 138542327
        s.rod(a, b, radius, LIGHT if radius < 20 else BONE, 36)
        s.rod(b - Z * 0.47, b + Z * 0.24, radius + 0.38, PALE if high else STEEL, 36)
        if high:
            s.rod(b - Z * 9, b, radius + 0.28, SHELL, 36)
            s.rod(b - Z * 9.85, b - Z * 8.9, radius + 0.36, COBALT, 36)
            for i in range(23):
                q = s.az(i * 2 * pi / 23) * radius
                s.rod(a + q, b + q - Z * 10, 0.13, PALE, 5)
        else:
            s.rod(b, b + Z * 1.27, radius, LIGHT if radius < 20 else TAR, 36, 0.52)
        for i in range(36):
            x = b + s.az(i * pi / 18) * radius + Z * 0.22
            y = b + s.az((i + 1) * pi / 18) * radius + Z * 0.22
            s.rod(x, x + Z, 0.047, STEEL, 5)
            s.rod(x + Z, y + Z, 0.045, STEEL, 5)
        footing(s.flush("Sabesp · reservatório"), "reservoir bases", [base])
        v.exclude(p, s.X, radius * 2.1, radius * 2.1)


def apartments(v):
    """The two slender apartment blocks framed by the exit from Pinheirinho."""
    u = s.unit(s.pt(0.887, 0.462))
    n = s.left(u)
    for x, y, height in [(46, -931, 56.9), (74, -984, 62.1)]:
        c = s.pt(x, y)
        base = min((c + u * i + n * j for i in (-9, 9) for j in (-9, 9)), key=v.floor)
        base.z = v.floor(base) - 0.23
        low = c + Z * base.z
        cap = c + Z * (v.floor(c) + height)
        h = cap.z - low.z
        s.box((low + cap) / 2, 16.81, 17.54, h, PALE, u)
        for axis in (u, n, -u, -n):
            out = s.left(axis)
            p = low + out * 8.95
            s.box(p + Z * (h / 2), 6.23, 1.74, h, RUST, axis)
            for i in range(18):
                q = p + Z * ((h - 55.2) + i * 3.06)
                s.box(q + out * 0.94 + Z * 1.45, 3.18, 0.32, 1.34, GLASS[0], axis)
                for side in (-1, 1):
                    a = q + axis * (5.83 * side)
                    s.box(a + Z * 1.51, 4.03, 1.56, 2.31, GLASS[i % 3], axis)
                    s.box(a + out * 0.47, 5.22, 2.13, 0.28, BONE, axis)
                    s.box(a + out * 1.49 + Z * 0.57, 5.23, 0.23, 0.97, SHELL, axis)
        s.box(cap + Z * 1.87, 8.95, 8.63, 4.03, PALE, u)
        s.rod(cap + Z * 3.24, cap + Z * 8.5, 0.102, MAST, 5)
        footing(s.flush("Torres · Cidade Dutra"), "apartment skirting", [base])
        v.exclude(c, u, 22, 22)


def antenna(v, p, height):
    """Narrow tapered steel masts around the media compound."""
    base = p.copy()
    base.z = v.floor(base) - 0.12
    count = round(height / 2.42)
    last = None
    for i in range(count + 1):
        mat = RED if (i // 3) % 2 and i > count * 0.44 else STEEL
        q = base + Z * (height * i / count)
        points = [q + s.az(j * 2 * pi / 3) * (1.46 - i / count * 0.91) for j in range(3)]
        if last:
            for j in range(3):
                s.rod(last[j], points[j], 0.083, mat, 5)
                s.rod(last[j], points[j - 1], 0.045, mat, 5)
                s.rod(points[j], points[j - 1], 0.044, mat, 5)
        else:
            s.rod(q - Z, q + Z * 0.62, 1.9, BONE, 9)
        if i in (count - 1, count - 4):
            for j in range(3):
                u = s.az(j * 2 * pi / 3)
                s.rod(q, q + u * 1.74, 0.11, MAST, 6)
                s.box(q + u * 1.75, 0.29, 0.58, 2.49, SHELL, u)
        last = points
    s.rod(q, q + Z * 4.5, 0.068, STEEL, 6)
    footing(s.flush("Antena · comunicações"), "mast bases", [base])
    v.exclude(base, s.X, 4.4, 4.4)


def services(v, staff):
    equipment(
        v,
        staff,
        [
            (133, 1),
            (269, 1),
            (383, 1),
            (514, 1),
            (620, 1),
            (767, 1),
            (987, -1),
            (1141, 1),
            (1290, 1),
            (1363, -1),
            (1450, -1),
            (1519, 1),
            (1582, -1),
            (1659, 1),
            (1877, -1),
            (1981, 1),
            (2072, -1),
            (2154, 1),
            (2288, 1),
            (2354, -1),
            (2445, -1),
            (2591, 1),
            (2697, -1),
            (2752, 1),
            (2883, -1),
            (2976, 1),
            (3100, 1),
            (3164, -1),
            (3232, -1),
            (3351, 1),
            (3483, -1),
            (3560, 1),
            (3698, -1),
            (3823, -1),
            (3943, 1),
            (4134, 1),
        ],
        [
            (184, 1),
            (392, 1),
            (490, 1),
            (810, 1),
            (915, -1),
            (1242, -1),
            (1347, -1),
            (1487, -1),
            (1555, 1),
            (1804, -1),
            (1951, 1),
            (2079, 1),
            (2308, 1),
            (2435, -1),
            (2619, 1),
            (2708, 1),
            (2800, -1),
            (2970, -1),
            (3169, 1),
            (3242, -1),
            (3489, 1),
            (3641, -1),
            (3876, 1),
            (4169, 1),
        ],
        [
            (385, 1, 16),
            (1014, -1, 12),
            (1410, 1, 8.4),
            (1531, -1, 7.2),
            (1712, 1, 9.7),
            (2040, 1, 9.6),
            (2319, 1, 7.8),
            (2622, 1, 8.9),
            (3070, 1, 12),
            (3150, -1, 11),
            (3355, 1, 9.3),
            (3837, -1, 7.9),
        ],
    )
    for x, y, height in [(117, -72, 39), (282, -126, 31), (102, 34, 26), (317, -753, 21)]:
        p = s.pt(x, y)
        if not v.occupied(p, 2) and v.road.outside(p, 4.6):
            antenna(v, p, height)
    for k, side, gap, size in [
        (236, 1, 4, 2.6),
        (342, 1, 9, 3.3),
        (440, 1, 12, 2.76),
        (687, 1, 5, 2.84),
        (892, -1, 9, 3.14),
        (1016, 1, 4, 2.6),
        (1298, -1, 11, 2.6),
        (1472, 1, 6, 2.6),
        (1718, -1, 8, 3.1),
        (1892, -1, 12, 3),
        (1972, -1, 11, 2.82),
        (2020, 1, 9, 2.6),
        (2410, -1, 5, 2.55),
        (2701, -1, 6, 2.5),
        (2980, -1, 11, 2.72),
        (3168, -1, 6, 3.4),
        (3249, 1, 6, 2.5),
        (3448, -1, 8, 2.92),
        (3845, 1, 3.3, 2.4),
    ]:
        p = v.road.roadside(k, side, gap)
        if not v.occupied(p, 1.62) and v.road.outside(p, 3):
            flag(v, p, size)
    street_lamps(
        v,
        [
            (590, 765, 1, 48),
            (1071, 1316, 1, 40),
            (3457, 3662, 1, 42),
            (3690, 3950, 1, 46),
            (3985, 4214, 1, 41),
        ],
        height=12.64,
    )
    visitors = Visitors(v)
    for x, y, dx, dy, count, rows in [
        (191, 103, 0.476, -0.879, 47, 4),
        (262, -12, 0.476, -0.879, 31, 3),
        (157, -1, 0.674, -0.739, 27, 3),
        (355, -228, -0.868, -0.498, 26, 3),
        (367, -285, -0.868, -0.498, 21, 2),
        (651, -688, -0.369, 0.93, 39, 2),
        (222, 353, 0.978, -0.177, 34, 1),
    ]:
        visitors.field(s.pt(x, y), s.unit(s.pt(dx, dy)), count, rows, 0.74)


def mata(index, leaf, trunks):
    """Broad, low-forked crowns and occasional taller eucalyptus."""
    if index == 5:
        return broadleaf(index, leaf, trunks)
    bark = trunks[index % len(trunks)]
    root = Z * (2.93 + 0.36 * (index % 4)) + s.az(1.46 * index) * 0.44
    top = Z * 11.1
    s.rod(-Z * 0.15, root, 0.349, bark, 8, 0.228)
    s.rod(root, top, 0.231, bark, 7, 0.061)
    clusters = [(top, 1.37, s.az(index))]
    for j in range(11):
        u = s.az(j * 2.399 + index)
        start = root.lerp(top, j / 19)
        spread = s.uniform(3.23, 4.83) * (1.1 - 0.61 * (j / 10) ** 3)
        fork = start + u * (spread * 0.51) + Z * 1.46
        crown = start + u * spread + Z * s.uniform(2.17, 3.34)
        s.rod(start, fork, 0.169, bark, 6, 0.111)
        s.rod(fork, crown, 0.132, bark, 6, 0.057)
        s.rod(fork, crown + s.left(u) * 1.37, 0.071, bark, 5)
        clusters.append((crown, s.uniform(1.11, 1.54), u))
    return foliage(index, leaf, clusters)


def trees(v):
    grove = Park(v, mata)
    for x, y, height in [(131, -558, 14.9), (158, -584, 12), (248, -543, 11), (384, -426, 12.6)]:
        grove.plant(s.pt(x, y), height, palm=True)
    # Dominant 2017 crown returns. Avoid tall outliers over buildings and
    # taper the sampling density on the distant residential hillsides.
    for j, (x, y, height) in enumerate(sorted(s.data["crowns"], key=lambda c: -c[2])):
        p = s.pt(x, y)
        _, gap = s.nearest(p)
        if height > 31 or (gap > 260 and j % 4) or (gap > 540 and j % 9):
            continue
        grove.plant(p, min(height, 22.4), minimum=5.24 if gap < 123 else 7.1)
    # The onboard shows a continuous belt above the long straight and
    # the left approach to Descida. Fill gaps between 2017 laser returns.
    for a, b, side, width, h in [
        (889, 1008, -1, 1, 12.8),
        (1009, 1314, -1, 3, 14.7),
        (1326, 1390, -1, 2, 10.4),
        (1511, 1665, -1, 2, 11.2),
        (2122, 2162, -1, 1, 11.4),
        (2258, 2323, -1, 2, 14.1),
        (2471, 2596, -1, 2, 13.8),
        (2649, 2709, -1, 1, 11.3),
        (3250, 3380, 1, 2, 13.6),
        (3401, 3540, 1, 1, 11.6),
        (3576, 3700, -1, 1, 9.7),
        (3871, 3920, 1, 1, 13.8),
    ]:
        for i in range(width):
            grove.avenue(a + i * 3, b, side, 8.6 + i * 8.7, 8 + i, h)
        grove.undergrowth(a, b, side, 6.45, 5)
    for x, y, _ in s.data["trees"]:
        grove.plant(s.pt(x, y), s.uniform(6, 13.4), minimum=6.2)
    s.bpy.data.orphans_purge(do_recursive=True)


def build(v, staff):
    s.group("07   /   Circuit services")
    services(v, staff)
    s.group("08   /   Cidade Dutra")
    waterworks(v)
    apartments(v)
    city(
        v,
        omit=(
            33779114,
            1262374301,
            1563340820,
            138433077,
            138433083,
            1484734010,
            138540007,
            619083686,
            619083865,
        ),
    )
    s.group("09   /   Bosque")
    trees(v)
