"""Paint the changing red, white and blue escape roads of the 2024 USGP."""

from math import cos, pi, sin

import autodrome as track
import studio as s

RED = s.mat("Runoff paint · Texas red", "c52236", grain=4)
NAVY = s.mat("Runoff paint · Texas blue", "192955", grain=4)
SNOW = s.mat("Runoff paint · Texas white", "ece9e5", grain=4)
GREEN = s.mat("Runoff paint · race green", "11825a", grain=5)
TANGERINE = s.mat("Raised apex kerbs", "eb6325", grain=6)

# Width at the edge of the timed surface, and kerb blocks on both exits.
WIDTH = {
    0: 15,
    337: 15,
    424: 16,
    478: 16.2,
    532: 20,
    565: 23,
    593: 22,
    621: 17.6,
    655: 15.9,
    726: 14.9,
    819: 15,
    961: 14.6,
    1153: 14.3,
    1610: 14.8,
    1808: 15.2,
    2000: 14.35,
    2250: 15,
    2470: 17.8,
    2527: 16.0,
    2604: 14.85,
    2840: 14.3,
    3500: 14,
    3654: 16.1,
    3706: 18.2,
    3829: 15,
    4076: 14.3,
    4195: 16.2,
    4261: 15,
    4482: 14.8,
    4851: 15.2,
    5200: 15.8,
    5260: 16.5,
    5356: 15,
}
KERBS = [
    (391, 579, 1, 1.39),
    (605, 633, -1, 1.35),
    (661, 818, 1, 1.36),
    (840, 915, 1, 1.44),
    (911, 1062, -1, 1.3),
    (1078, 1149, -1, 1.41),
    (1180, 1246, 1, 1.32),
    (1274, 1338, -1, 1.4),
    (1389, 1466, 1, 1.33),
    (1501, 1600, 1, 1.26),
    (1631, 1696, -1, 1.42),
    (1773, 1848, 1, 1.42),
    (1881, 1932, -1, 1.44),
    (1951, 2013, 1, 1.32),
    (2084, 2154, -1, 1.29),
    (2127, 2274, 1, 1.43),
    (2308, 2480, 1, 1.39),
    (2496, 2526, -1, 1.39),
    (2543, 2700, 1, 1.38),
    (3434, 3679, 1, 1.32),
    (3692, 3722, -1, 1.4),
    (3732, 3864, 1, 1.4),
    (3850, 3918, -1, 1.37),
    (3924, 3950, 1, 1.32),
    (3963, 4031, 1, 1.42),
    (3950, 4021, -1, 1.35),
    (4063, 4139, -1, 1.26),
    (4130, 4196, 1, 1.31),
    (4201, 4234, -1, 1.34),
    (4246, 4341, 1, 1.35),
    (4353, 4410, -1, 1.37),
    (4394, 4475, 1, 1.33),
    (4497, 4554, 1, 1.32),
    (4596, 4689, 1, 1.31),
    (4662, 4833, -1, 1.45),
    (4829, 4933, 1, 1.53),
    (4938, 4978, -1, 1.4),
    (4987, 5153, 1, 1.43),
    (5216, 5242, 1, 1.2),
    (5242, 5275, -1, 1.38),
    (5284, 5385, 1, 1.31),
]
PAVED = {
    -1: {
        0: 8,
        461: 3,
        550: 2,
        590: 4.7,
        647: 3.64,
        669: 11,
        826: 14.2,
        866: 29,
        988: 14,
        1103: 5,
        1211: 14,
        1305: 7,
        1436: 19,
        1537: 16,
        1626: 3.89,
        1669: 4.2,
        1803: 18,
        1841: 19,
        1912: 3.5,
        2001: 4,
        2171: 4,
        2343: 1.64,
        2491: 5,
        2538: 3.1,
        2601: 2.32,
        2851: 2.7,
        3150: 2.35,
        3440: 1.88,
        3665: 2.17,
        3718: 5.2,
        3833: 6.09,
        3937: 22,
        4010: 18,
        4096: 9,
        4214: 4.1,
        4326: 4.88,
        4464: 28,
        4701: 32,
        4820: 22,
        4895: 6.2,
        4954: 4.3,
        5002: 5,
        5170: 2.73,
        5244: 6.3,
        5362: 6.9,
    },
    1: {
        0: 7,
        341: 9,
        416: 3,
        560: 4,
        600: 36,
        626: 40,
        668: 8,
        794: 3.54,
        960: 4,
        1086: 6.7,
        1152: 23,
        1190: 27,
        1246: 5,
        1316: 15,
        1442: 6,
        1511: 3.42,
        1653: 12,
        1701: 25,
        1792: 7,
        1845: 6,
        1920: 16,
        1994: 5,
        2081: 5,
        2153: 18,
        2241: 8,
        2392: 4,
        2480: 5,
        2512: 42,
        2561: 12,
        2724: 9,
        2849: 6.1,
        3033: 4.48,
        3301: 3.21,
        3669: 4.7,
        3697: 36,
        3714: 55,
        3727: 49,
        3751: 20,
        3846: 14,
        3926: 4,
        4116: 8,
        4183: 19,
        4231: 9,
        4372: 5.1,
        4491: 4.1,
        4685: 3.9,
        4910: 4,
        4977: 31,
        5140: 6,
        5191: 4,
        5254: 42,
        5314: 13,
        5341: 6,
    },
}


def decal(r, a, b, d, first, last, tile):
    """Warp one row of a pitched graphic along the apron, facing the grandstand."""
    for k in range(a, b):
        i, j, u = (k, k + 1, k - a) if d > 0 else (k + 1, k, b - k - 1)

        def border(t, x):
            return r.at(t, d * min(r.limit(t, d) + x, r.barrier(t, d) - 0.16), 0.042)

        r.graphics.quad(
            [border(i, last), border(j, last), border(j, first), border(i, first)],
            tile,
            u / (b - a),
            (u + 1) / (b - a),
        )


def apexes(r):
    # Short raised pads on the slow inside kerbs, tapered at both ends.
    for first, side, size in [
        (610, -1, 15),
        (1661, -1, 12),
        (2503, -1, 13),
        (3931, 1, 12),
        (4204, -1, 12),
        (4944, -1, 16),
        (5246, -1, 12),
    ]:
        previous = None
        for k in range(size + 1):
            end = max(0.0, sin(pi * k / size)) ** 0.5
            edge = r.limit(first + k, side) + 0.76
            row = [
                r.at(first + k, side * (edge + dx * end), 0.048 + z * end)
                for dx, z in ((-0.36, 0), (0, 0.067), (0.34, 0.075), (0.89, -0.019))
            ]
            if previous:
                for j in range(3):
                    s.poly(
                        [previous[j], previous[j + 1], row[j + 1], row[j]][::side],
                        TANGERINE,
                    )
            previous = row
    s.flush("Raised orange kerbs")


def star(r, k, d, offset, radius):
    """A ten-point outline projected onto the sloping outer apron."""
    c = r.at(k, d * (r.limit(k, d) + offset), 0.04)
    # Correct the apparent scale on the long outside arc of a hairpin.
    dx = (r.at(k + 1, d * (r.limit(k + 1, d) + offset), 0.04) - c).length

    def corner(i):
        angle = i * pi / 5
        size = radius if i % 2 == 0 else radius * 0.382
        station = k + size * sin(angle) / dx
        j = int(station)
        x = offset + size * cos(angle)
        a, b = (r.at(t, d * (r.limit(t, d) + x), 0.041) for t in (j, j + 1))
        return a.lerp(b, station - j)

    for i in range(10):
        s.poly([c, corner(i), corner(i + 1)][::d], SNOW)


def lone_star(r):
    """Project a 29 m star onto the sloping flag at the end of the back straight.

    Each metre of lap covers a different distance on the outside of the
    hairpin. Clip the triangles of the paint to a stencil in plan, retaining
    the interpolated height along each edge.
    """
    center = s.pt(250, -610)
    outline = [
        center + s.pt(-cos(i * pi / 5), sin(i * pi / 5)) * (14.5 if i % 2 == 0 else 5.54)
        for i in range(10)
    ]
    stencil = [[(p, s.left(q - p)) for p, q in s.ring([center, a, b])] for a, b in s.ring(outline)]

    def clip(points, p, normal):
        cut = []
        for a, b in s.ring(points):
            x, y = (a - p).dot(normal), (b - p).dot(normal)
            if x >= 0:
                cut.append(a)
            if x * y < 0:
                cut.append(a.lerp(b, x / (x - y)))
        return cut

    area = 0.0

    def paint(points, mat):
        nonlocal area
        if mat != NAVY:
            return s.poly(points, mat)
        for face in (points[:3], [points[0], *points[2:]]):
            s.poly(face, mat)
            for edges in stencil:
                cut = face
                for p, normal in edges:
                    cut = clip(cut, p, normal)
                    if len(cut) < 3:
                        break
                else:
                    area += 0.5 * sum((a - center).cross(b - center).z for a, b in s.ring(cut))
                    s.poly([v + s.pt(0, 0, 0.012) for v in cut], SNOW)

    track.stripes(
        r,
        1,
        [
            (3657, 1, 0, 0, 3, 0),
            (3684, 1, 1.7, 1.2, 5, 3),
            (3698, 1, 1.7, 5, 6, 21),
            (3714, 1.3, 2.1, 9, 3.3, 38),
            (3725, 1.3, 2.1, 10, 4, 32),
            (3737, 1.3, 2.1, 10, 6, 8),
            (3767, 1.4, 2, 8, 5, 0),
            (3837, 1.4, 1.64, 6, 2, 0),
            (3891, 1.4, 0, 0, 0, 0),
        ],
        [None, GREEN, SNOW, RED, NAVY],
        paint=paint,
    )
    target = 5 * 14.5 * 5.54 * sin(pi / 5)
    if abs(area - target) > 0.1:
        raise ValueError("Incomplete Lone Star on the Turn 12 apron")


def runoff(r):
    # The straight is asymmetric, with the wide shoulder opposite the pit lane.
    yellow = s.mat("Runoff paint · yellow", "f4d014", grain=7)
    for start, stop, d, width in [
        (5375, s.N + 345, 1, 3.38),
        (s.N + 62, s.N + 345, -1, 1.57),
    ]:
        track.stripes(r, d, [(start, width), (stop, width)], [yellow])
        pitch = 19 if d == 1 else 13
        for k in range(start, stop - pitch, pitch):
            decal(
                r,
                k,
                k + pitch,
                d,
                0.12,
                width - 0.08,
                "tyre" if (k - start) % (2 * pitch) == 0 else "bridge",
            )

    for a, b, d, inner, size, mat in [
        (345, 574, 1, 0.04, 3.64, RED),
        (410, 601, -1, 0.04, 2.42, RED),
        (601, 680, -1, 0.63, 2.9, RED),
        (682, 1134, 1, 0.09, 4.0, RED),
        (1081, 1202, -1, 0.36, 3.2, RED),
        (1241, 1381, -1, 1.32, 3.6, GREEN),
        (1393, 1645, 1, 0.15, 3.75, RED),
        (1558, 1764, -1, 0.12, 3.74, RED),
        (1637, 1818, 1, 0.16, 6.84, RED),
        (1764, 2048, -1, 0.2, 3.37, RED),
        (1818, 1948, 1, 0.14, 4.81, RED),
        (1948, 2069, 1, 1.3, 2.79, GREEN),
        (2073, 2431, -1, 0.13, 2.56, RED),
        (2095, 2479, 1, 0.14, 4.0, RED),
        (2492, 2730, -1, 0.09, 2.86, RED),
        (2562, 2787, 1, 1.37, 2.98, GREEN),
        (2814, 3657, 1, 0.14, 3.31, RED),
        (2873, 3649, -1, 0.13, 2.13, RED),
        (3649, 3905, -1, 0.16, 4.31, RED),
        (3902, 4146, 1, 0.32, 3.77, RED),
        (4023, 4349, -1, 0.07, 3.69, RED),
        (4146, 4225, 1, 0.05, 3.84, RED),
        (4225, 4361, 1, 1.36, 3.19, GREEN),
        (4362, 4766, 1, 0.08, 3.76, RED),
        (4785, 5015, -1, 0.08, 3.52, RED),
        (4980, 5160, 1, 1.38, 3.89, GREEN),
        (5160, 5220, 1, 0.18, 2.76, RED),
        (5162, 5358, -1, 0.05, 4.3, RED),
        (5281, 5375, 1, 1.29, 4.43, GREEN),
    ]:
        track.stripes(r, d, [(a, inner, size), (b, inner, size)], [None, mat])

    # Bands start and finish at different stations, opening up to fans of
    # blue, white and red in the wide gravel-backed corners.
    for d, bands in [
        (
            1,
            [
                (574, 3, 0, 0),
                (602, 5, 7, 9),
                (620, 6, 10, 14),
                (654, 5, 2, 1),
                (682, 4, 0, 0),
            ],
        ),
        (
            -1,
            [
                (680, 3, 0, 0),
                (751, 4, 3, 4),
                (820, 4, 5, 6),
                (867, 6, 9, 14),
                (928, 4, 6, 8),
                (998, 4, 3, 5),
                (1081, 4, 0, 0),
            ],
        ),
        (
            1,
            [
                (1134, 4, 0, 0),
                (1167, 6, 7, 12),
                (1189, 8, 8, 11),
                (1207, 4, 6, 9),
                (1225, 1.4, 1.6, 8),
                (1242, 1.4, 1.6, 0),
            ],
        ),
        (1, [(1269, 3, 1, 0), (1314, 4, 3, 9), (1350, 4, 3, 6), (1393, 4, 0, 0)]),
        (
            -1,
            [
                (1381, 3, 2, 0),
                (1433, 3.7, 4, 7.4),
                (1477, 5, 5, 11),
                (1526, 4, 5, 7),
                (1558, 3, 0, 0),
            ],
        ),
        (-1, [(3905, 4, 0, 0), (3939, 5, 5, 6), (3984, 3, 3, 4), (4023, 4, 0, 0)]),
        (
            -1,
            [
                (4349, 4, 0, 0),
                (4420, 4, 5, 10),
                (4500, 6, 10, 11),
                (4617, 5, 9, 14),
                (4697, 6, 12, 14),
                (4763, 6, 10, 11),
                (4785, 4, 0, 0),
            ],
        ),
        (1, [(4864, 0, 0, 0), (4943, 4, 3, 4), (4972, 7, 9, 13), (4980, 3, 0, 0)]),
        (1, [(5220, 4, 0, 0), (5244, 5, 9, 15), (5257, 7, 11, 17), (5281, 2, 0, 0)]),
    ]:
        track.stripes(r, d, bands, [RED, SNOW, NAVY])
    for k, d, x, radius in [
        (614, 1, 22, 4.8),
        (850, -1, 18, 3.4),
        (870, -1, 22, 4.1),
        (891, -1, 18, 3.8),
        (1179, 1, 20.7, 4.4),
        (1467, -1, 15.1, 3.8),
        (4469, -1, 19, 4.1),
        (4537, -1, 21, 4.3),
        (4604, -1, 21, 4.3),
        (4671, -1, 23, 4.8),
        (4738, -1, 23, 4.2),
        (5252, 1, 25, 5.4),
    ]:
        star(r, k, d, x, radius)
    track.stripes(r, 1, [(2479, 2, 0), (2505, 4, 25), (2517, 3, 27), (2562, 2, 0)], [RED, GREEN])
    decal(r, 2502, 2523, 1, 5.5, 16, "energy")
    for k in range(2580, 2756, 22):
        decal(r, k, k + 22, 1, 1.46, 4.26, "energy")
    lone_star(r)
    for k in range(2912, 3028, 4):
        r.marking(k, k + 2, lambda i: -r.limit(i, -1) - 1.54, level=0.033)
    s.flush("Stars, stripes and escape roads")
    apexes(r)
