"""Mexico City · sports fields, urban trees and the Line 9 viaduct."""

import itertools
from math import ceil, cos, pi, sin

import studio as s
from architecture import city
from autodrome import equipment, street_lamps
from equipment import Visitors
from mexico_pits import BONE, DARK, GLASS, GREY, STEEL
from park import Park, broadleaf
from trackside import Z, attribute, footing

GREEN = s.mat("Flag · verde", "006744")
RED = s.mat("Flag · rojo", "cf2634")
OCHRE = s.mat("Flag · águila", "926338")
VERMILION = s.mat("STC · orange", "ea531b")
COFFEE = s.mat("STC · Línea 9", "643e2c")
FLY = s.unit(s.pt(0.62, -0.8))


def flag(v, p, size):
    base = p.copy()
    base.z = v.floor(p) - 0.11
    top = base + Z * (size * 4.58)
    s.rod(base, top + Z * 0.18, 0.05 * size, STEEL, 9, 0.017 * size)
    s.rod(base, base + Z * 0.82, 0.118 * size, BONE, 8)
    footing(s.flush("Bandera · asta"), "flag bases", [base])
    v.exclude(base, s.X, 1.25, 1.25)
    uv = []
    across = s.left(FLY)

    def panel(points, mat, lift=0):
        verts = []
        for x, y in points:
            flutter = sin(10 * x + y * 0.88) * (x**0.63) * 0.19
            verts.append(
                top
                + size
                * (FLY * (x * 1.75) + across * (flutter + lift) - Z * (y + x * 0.067))
            )
            uv.append((x, y))
        s.poly(verts, mat)

    for i in range(30):
        for j in range(12):
            panel(
                [
                    ((i + a) / 30, (j + b) / 12)
                    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))
                ],
                (GREEN, s.white, RED)[i // 10],
            )
    # Small embroidered eagle and laurel, rigged to the same moving cloth.
    for side in (-1, 1):
        for j in range(18):

            def p(k, r):
                a = k * pi / 12
                return 0.5 - r * cos(a - pi / 4) / 1.75, 0.48 + r * sin(a - pi / 4)

            panel(
                [p(j, 0.16), p(j, 0.195), p(j + 1, 0.195), p(j + 1, 0.16)],
                GREEN,
                side * 0.012,
            )
        for tri in [
            [(0.431, 0.412), (0.507, 0.376), (0.524, 0.435)],
            [(0.482, 0.418), (0.531, 0.346), (0.57, 0.528)],
            [(0.456, 0.571), (0.493, 0.386), (0.538, 0.515)],
            [(0.465, 0.547), (0.542, 0.487), (0.556, 0.6)],
        ]:
            panel(tri, OCHRE, side * 0.022)
    attribute(s.flush("México · bandera"), uv, "Flags")


def pitches(v):
    """Repaint the mapped courts on the actual terrain triangles."""

    def line(a, b):
        n = ceil((b - a).length / 1.9)
        wing = s.left(s.unit(b - a)) * 0.098
        prior = None
        for j in range(n + 1):
            c = a.lerp(b, j / n)
            pair = [p + Z * (v.floor(p) + 0.054) for p in (c - wing, c + wing)]
            if prior:
                s.poly([*prior, *pair[::-1]][::-1], s.white)
            prior = pair

    for kind, ring in s.data["fields"]:
        if len(ring) != 4 or kind not in (
            "soccer",
            "basketball",
            "volleyball",
            "tennis",
        ):
            continue
        corners = [s.pt(*p) for p in ring]
        c = sum(corners, s.V()) / 4
        if any(s.nearest(p)[1] < 32 or v.occupied(p, 2) for p in [c, *corners]):
            continue
        u = s.unit(max([b - a for a, b in s.ring(corners)], key=lambda q: q.length))
        n = s.left(u)
        a, b = [min(abs((p - c).dot(vec)) for p in corners) - 0.6 for vec in (u, n)]
        if min(a, b) < 2:
            continue
        v.exclude(c, u, 2 * a, 2 * b)

        def pt(x, y, c=c, u=u, n=n):
            return c + u * x + n * y

        for d in (-1, 1):
            line(pt(-a, d * b), pt(a, d * b))
            line(pt(d * a, -b), pt(d * a, b))
            if kind == "soccer":
                for length, width in ((0.30, 0.61), (0.097, 0.27)):
                    p, q = (pt(a * d * (1 - length), b * width * e) for e in (-1, 1))
                    line(p, q)
                    for corner in (p, q):
                        line(corner, corner + u * (a * length * d))
            if kind == "tennis":
                line(pt(-a, d * b * 0.74), pt(a, d * b * 0.74))
                line(pt(d * a * 0.54, -b * 0.74), pt(d * a * 0.54, b * 0.74))
        line(pt(0, -b), pt(0, b))
        if kind == "tennis":
            line(pt(-a * 0.54, 0), pt(a * 0.54, 0))
        elif kind != "volleyball":
            radius = min(b * 0.285, a * 0.17)
            for p, q in s.ring([c + s.az(k * pi / 16) * radius for k in range(32)]):
                line(p, q)
    s.flush("Ciudad Deportiva · líneas de cancha")


def metro(v):
    """Línea 9 runs above the Viaducto. Set the cars back from the island platform."""
    feet = []
    spans = sorted((pts for _, pts in s.data["metro"]), key=lambda pts: pts[0][0])
    path = [s.pt(*p, 10.76) for run in spans for p in run[:-1]]
    path.append(s.pt(*spans[-1][-1], 10.76))
    for a, b in itertools.pairwise(path):
        u = s.unit(b - a)
        n = s.left(u)
        length = (b - a).length
        v.exclude((a + b) * 0.5, u, length, 9.65)
        s.span(a - Z * 0.79, b - Z * 0.79, 8.57, 1.54, GREY)
        s.span(a - Z * 1.64, b - Z * 1.64, 6.44, 0.78, BONE)
        for d in (-1, 1):
            for offset in (1.31, 2.75, 4.11):
                p = n * (d * offset)
                s.span(
                    a + p,
                    b + p,
                    0.21 if offset < 4 else 0.36,
                    0.24 if offset < 4 else 1.34,
                    STEEL,
                )
        for j in range(ceil(length / 28)):
            top = a.lerp(b, (j + 0.5) / ceil(length / 28)) - Z * 1.9
            base = top.copy()
            base.z = v.floor(base) - 0.35
            feet.append(base)
            s.box((top + base) * 0.5, 1.94, 1.87, (top - base).z, BONE, u)
            s.box(top, 2.13, 7.62, 1.37, BONE, u)
    footing(s.flush("Metro · viaducto"), "viaduct piers", feet)
    # The station is on the long tangent, reached by two footbridges.
    for a, b in itertools.pairwise(path):
        if a.x <= 320 < b.x:
            break
    u = s.unit(b - a)
    n = s.left(u)
    c = a + u * ((319 - a.x) / u.x)
    v.exclude(c, u, 164, 15.6)
    s.box(c + Z * 5.61, 164, 14.62, 1.56, COFFEE, u)
    for d in (-1, 1):
        lip = c + n * (5.43 * d)
        s.box(lip + Z * 0.43, 164, 3.54, 1.32, BONE, u)
        s.box(lip + n * d * 1.46 + Z * 2.6, 164, 0.42, 3.71, GLASS[1], u)
        for j in range(33):
            s.box(
                lip + n * d * 1.69 + u * ((j - 16) * 5.06) + Z * 2.64,
                0.57,
                0.45,
                5,
                STEEL,
                u,
            )
        p = c + n * (d * 38.92)
        s.span(c + Z * 0.08, p + Z * 0.08, 8.5, 1.78, BONE)
        s.span(c + Z * 4.77, p + Z * 4.77, 8.5, 0.72, COFFEE)
        s.box(
            p + Z * (v.floor(p) - p.z) * 0.5, 9, 7.21, p.z - v.floor(p) + 1.81, BONE, u
        )
        for side in (-1, 1):
            lift = Z * 2.73 + u * (side * 4.08)
            s.span(c + lift, p + lift, 0.28, 3.71, GLASS[0])
    s.flush("Estación Ciudad Deportiva")
    # Sample the elevated alignment at the centre of each carriage.
    for j in range(9):
        x = 476.4 + j * 17.84
        a, b = next((a, b) for a, b in itertools.pairwise(path) if a.x <= x < b.x)
        u = s.unit(b - a)
        n = s.left(u)
        c = a.lerp(b, (x - a.x) / (b.x - a.x)) + n * 2.03
        s.box(c + Z * 0.49, 16.96, 2.24, 0.91, DARK, u)
        s.box(c + Z * 2.09, 17.43, 2.84, 2.98, VERMILION, u)
        s.box(c + Z * 3.64, 17.45, 2.86, 0.19, BONE, u)
        for side in (-1, 1):
            for k in range(8):
                p = c + n * (side * 1.433) + u * (2.14 * (k - 3.5))
                s.box(p + Z * 2.31, 1.68, 0.024, 1.16, GLASS[1], u)
                if k % 2 == 0:
                    s.box(p + Z * 1.99, 0.12, 0.056, 2.72, DARK, u)
            if j in (0, 8):
                s.box(c + u * (8.72 * side) + Z * 2.37, 0.053, 2.46, 1.43, DARK, u)
    s.flush("Metro · tren naranja")


def avenues(v):
    """Allow for additional event planting, and keep the trident approaches open."""
    grove = Park(v, broadleaf)
    for x, y, h in [
        (-31, 251, 17),
        (-18, 251, 13.4),
        (289, 9, 16.8),
        (309, 13, 13.3),
        (408, 89, 16.1),
        (895, 68, 18.7),
        (734, 553, 18),
        (127, 339, 16.7),
    ]:
        grove.plant(s.pt(x, y), h, palm=True)
    for a, b, d, gap, interval, h in [
        (308, 464, -1, 7, 9, 14),
        (371, 549, 1, 14, 9, 16),
        (516, 598, -1, 6.8, 9, 13),
        (547, 795, 1, 7, 8, 16),
        (779, 1035, -1, 7, 9, 13.6),
        (823, 1093, 1, 7, 9, 15.2),
        (1354, 1519, 1, 9, 8, 13.4),
        (1409, 1764, -1, 6.6, 12, 14.7),
        (1520, 1826, 1, 7.4, 8, 13),
        (1712, 1798, -1, 14, 8, 14),
        (2313, 2481, 1, 7.1, 12, 12.5),
        (2331, 2514, -1, 7.3, 10, 12),
        (2517, 2592, 1, 12, 10, 15),
        (2611, 2848, 1, 10.7, 12, 13),
        (2747, 2899, -1, 8.7, 11, 14.4),
        (2888, 3121, 1, 7.1, 9, 15.9),
        (2989, 3160, -1, 7.3, 14, 14.7),
        (3141, 3334, 1, 7.9, 8, 15.1),
        (3246, 3492, -1, 7, 17, 12.7),
        (3469, 3578, 1, 7, 9, 12.8),
        (3573, 3632, -1, 18, 10, 14),
        (3901, 4001, -1, 26, 9, 11.6),
    ]:
        grove.avenue(a, b, d, gap, interval, h)
        if interval < 11:
            grove.avenue(a + 4, b, d, gap + 8, interval + 2, h * 1.07)
            grove.undergrowth(a, b, d, gap - 1, 6)
    for x, y, h in s.data["crowns"]:
        grove.plant(s.pt(x, y), h)
    for x, y, _ in s.data["trees"]:
        grove.plant(s.pt(x, y), s.uniform(7.4, 16.22))
    s.bpy.data.orphans_purge(do_recursive=True)


def services(v, staff):
    for k, d, offset, w, yaw in [
        (358, 1, 29, 14, 0.86),
        (798, -1, 24, 12, 0.63),
        (1100, 1, 27, 12, 0.59),
        (1468, -1, 28, 13, 0.71),
        (1873, 1, 29, 12, 0.82),
        (2282, 1, 41, 12, 0.94),
        (2501, -1, 39, 12, 0.52),
        (2792, 1, 48, 10, 0.72),
        (3204, -1, 28, 10, 0.81),
        (3481, 1, 25, 12, 0.61),
    ]:
        p = v.road.at(k, d * offset)
        if not v.occupied(p, w * 0.5) and v.road.outside(p, w * 0.57):
            v.screen(k, d, offset, w, yaw)
    street_lamps(
        v,
        [
            (372, 556, 1, 44),
            (1321, 1845, -1, 55),
            (2462, 2559, 1, 46),
            (2797, 3188, -1, 49),
            (3253, 3586, -1, 47),
        ],
        height=13.2,
    )
    equipment(
        v,
        staff,
        [
            (318, -1),
            (437, 1),
            (557, -1),
            (690, 1),
            (874, -1),
            (1016, 1),
            (1108, -1),
            (1173, 1),
            (1285, -1),
            (1403, 1),
            (1624, 1),
            (1765, -1),
            (1928, 1),
            (2025, -1),
            (2148, 1),
            (2231, -1),
            (2386, 1),
            (2511, -1),
            (2637, 1),
            (2756, -1),
            (2859, 1),
            (2988, -1),
            (3131, 1),
            (3284, -1),
            (3469, 1),
            (3543, -1),
            (3666, 1),
            (3847, -1),
            (3899, 1),
            (4034, -1),
        ],
        [
            (360, -1),
            (758, 1),
            (955, -1),
            (1178, -1),
            (1257, 1),
            (1375, -1),
            (1582, 1),
            (1865, -1),
            (1983, -1),
            (2090, 1),
            (2222, 1),
            (2496, -1),
            (2581, 1),
            (2691, -1),
            (2822, 1),
            (2927, -1),
            (3053, 1),
            (3218, -1),
            (3437, -1),
            (3563, -1),
            (3816, 1),
            (3948, -1),
        ],
        [
            (381, 1, 14),
            (732, -1, 32),
            (1015, 1, 19),
            (1394, -1, 12),
            (1610, 1, 14),
            (1929, 1, 12),
            (2168, -1, 17),
            (2337, 1, 8),
            (2751, -1, 12),
            (2976, 1, 11),
            (3112, 1, 14),
            (3300, -1, 11),
            (3517, 1, 16),
            (3995, -1, 25),
        ],
    )
    for k, d, offset, size in [
        (336, 1, 12, 3.7),
        (816, -1, 13, 3.9),
        (1114, 1, 16, 4.2),
        (1287, -1, 42, 5.7),
        (1534, -1, 17, 3.1),
        (1934, 1, 22, 3.9),
        (2308, 1, 17, 3.8),
        (2780, 1, 14, 4.8),
        (3147, -1, 14, 3.8),
        (3525, 1, 14, 3.4),
        (3947, -1, 23, 4.1),
    ]:
        p = v.road.roadside(k, d, offset)
        if not v.occupied(p, 2.2) and v.road.outside(p, 5):
            flag(v, p, size)


def districts(v):
    # Simplified groups are only used beyond the mapped park and off
    # known footprints. Use local terrain beneath each individual skirt.
    plaster = [
        s.mat("Barrio · walls", col)
        for col in (
            "9f7665",
            "d4c9b8",
            "94969a",
            "bfb2a0",
            "d7c7bd",
            "aa947f",
            "ded9cd",
        )
    ]
    roofs = [
        s.mat("Barrio · roof", col)
        for col in (
            "9f654c",
            "8a8a88",
            "77645b",
            "90867a",
            "b1a698",
            "dcd2c7",
            "b19a83",
            "bfc6c9",
        )
    ]
    feet = []
    for h, *xy in s.data["blocks"]:
        pts = [s.pt(xy[k], xy[k + 1]) for k in range(0, 8, 2)]
        if (pts[1] - pts[0]).cross(pts[-1] - pts[0]).z < 0:
            pts.reverse()
        heights = [v.floor(p) for p in pts]
        start = min(heights) - 0.22
        end = sum(heights) / 4 + h
        feet.append(pts[heights.index(min(heights))] + Z * start)
        s.solid(
            [p + Z * start for p in pts],
            [p + Z * end for p in pts],
            s.choice(plaster),
            s.choice(roofs),
        )
        if len(feet) == 512:
            footing(s.flush("Iztacalco · distant roofs"), "district bases", feet)
            feet = []
    if feet:
        footing(s.flush("Iztacalco · distant roofs"), "district bases", feet)


def build(v, staff):
    s.group("08   /   Circuit services and parkland")
    services(v, staff)
    pitches(v)
    metro(v)
    s.group("09   /   Iztacalco")
    city(
        v,
        omit=(
            217345529,
            377679570,
            377679564,
            736211981,
            1315400019,
            1351270226,
            1191966988,
            1309442839,
            828705070,
            828705072,
        ),
        replacements=((s.pt(-574, 105), 89), (s.pt(943, 290), 86)),
    )
    visitors = Visitors(v)
    for x, y, dx, dy, width, rows in [
        (-565, 306, 1, 0.115, 63, 3),
        (-475, 15, -0.092, 1, 20, 2),
        (256, 154, -0.123, 1, 29, 3),
        (371, 519, 0.976, 0.249, 26, 2),
        (344, 411, -0.168, 0.989, 28, 2),
        (163, -150, -0.14, 0.98, 50, 2),
        (368, -151, -0.14, 0.98, 20, 2),
        (1255, -28, -0.19, 0.96, 17, 2),
        (-408, 21, 0.103, -0.975, 19, 3),
        (50, 371, -0.118, 1, 25, 1),
        (45, -144, -0.16, 1, 31, 2),
    ]:
        visitors.field(s.pt(x, y), s.unit(s.pt(dx, dy)), width, rows, 0.79)
    s.group("10   /   Magdalena Mixiuhca · arbolado")
    avenues(v)
    districts(v)
