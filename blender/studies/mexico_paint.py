"""Mexico City · tricolour runoff, painted stadium floor and raised apex blocks."""

from math import pi, sin

import autodrome as track
import studio as s
from stencil import Apron

RED = s.mat("Runoff paint · carmine", "c91f2b", grain=4)
BLUE = s.mat("Runoff paint · stadium", "2356ac", grain=4)
SNOW = s.mat("Runoff paint · white", "eeede9", grain=4)
GREEN = s.mat("Runoff paint · green", "179263", grain=4)
CANVAS = s.mat("Runoff paint · Foro", "067f40", grain=5)
CONE = s.mat("Raised apex kerbs", "f36c1c", grain=6)
WINE = s.mat("Pit lane entry", "893744", grain=5)
WIDTH = {
    0: 15.2,
    254: 15.1,
    399: 14.8,
    556: 13.4,
    841: 13.5,
    1089: 13.6,
    1143: 14.8,
    1194: 14.7,
    1233: 14.1,
    1286: 14.2,
    1422: 13.1,
    1750: 13.3,
    1930: 13.7,
    1981: 15.2,
    2049: 14.5,
    2111: 13.9,
    2185: 14.8,
    2241: 14.2,
    2416: 13.1,
    2520: 13.6,
    2663: 13.2,
    2864: 13.25,
    2991: 13.7,
    3150: 13.1,
    3469: 13.1,
    3556: 14.1,
    3617: 13.2,
    3701: 13.5,
    3735: 13.65,
    3784: 12.85,
    3844: 12.9,
    3877: 13.2,
    3909: 13.9,
    3960: 14.15,
    4045: 14.5,
    4105: 15.1,
}
KERBS = [
    (0, 104, -1, 1.28),
    (935, 1127, -1, 1.36),
    (1140, 1175, 1, 1.4),
    (1206, 1256, -1, 1.24),
    (1271, 1302, 1, 1.44),
    (1308, 1444, -1, 1.26),
    (1883, 1968, 1, 1.32),
    (1969, 2004, -1, 1.3),
    (2035, 2070, 1, 1.39),
    (2072, 2160, -1, 1.41),
    (2171, 2205, 1, 1.36),
    (2224, 2349, -1, 1.3),
    (2425, 2521, 1, 1.33),
    (2520, 2565, -1, 1.26),
    (2607, 2654, 1, 1.36),
    (2673, 2728, -1, 1.26),
    (2768, 2872, -1, 1.29),
    (2882, 2935, 1, 1.36),
    (2970, 3014, -1, 1.32),
    (3018, 3152, 1, 1.21),
    (3493, 3572, -1, 1.25),
    (3544, 3578, 1, 1.29),
    (3597, 3664, -1, 1.49),
    (3704, 3732, 1, 1.29),
    (3727, 3752, -1, 1.45),
    (3780, 3815, 1, 1.42),
    (3830, 3897, -1, 1.41),
    (3898, 3941, 1, 1.5),
    (3940, 4020, -1, 1.09),
    (4020, 4138, 1, 1.28),
]
PAVED = {
    -1: {
        0: 9,
        399: 9,
        487: 2.4,
        543: 0.3,
        860: 0.3,
        962: 4,
        1106: 4,
        1148: 16,
        1195: 23,
        1253: 11,
        1307: 5.6,
        1454: 2,
        1470: 0.21,
        1870: 0.26,
        1967: 1.5,
        2002: 1.4,
        2038: 0.41,
        2084: 4,
        2169: 4.6,
        2186: 8.7,
        2230: 5,
        2330: 1.7,
        2370: 0.4,
        2499: 0.31,
        2529: 2,
        2575: 8,
        2617: 10,
        2652: 8,
        2721: 1.4,
        2772: 3,
        2822: 4.4,
        2870: 8,
        2951: 8,
        3006: 4,
        3077: 0.21,
        3350: 0.24,
        3473: 2,
        3510: 5,
        3555: 31,
        3611: 10,
        3679: 14,
        3779: 51,
        3813: 52,
        3840: 15,
        3902: 13,
        4015: 14,
        4101: 11,
    },
    1: {
        0: 9,
        549: 8,
        590: 0.35,
        1076: 0.24,
        1148: 2.1,
        1182: 1.3,
        1213: 0.6,
        1234: 2,
        1251: 6,
        1274: 1.07,
        1301: 1.7,
        1381: 0.3,
        1852: 0.28,
        1927: 4.1,
        1979: 14,
        2013: 7.8,
        2057: 1.5,
        2098: 0.33,
        2153: 0.6,
        2174: 1.97,
        2216: 0.4,
        2355: 0.33,
        2436: 2,
        2534: 10,
        2588: 15,
        2650: 8,
        2718: 2,
        2750: 2.3,
        2798: 14.6,
        2849: 9,
        2898: 2.1,
        2939: 1.36,
        2997: 19,
        3045: 13,
        3154: 0.47,
        3428: 0.25,
        3522: 1.2,
        3557: 1.86,
        3574: 0.61,
        3628: 18,
        3706: 17.5,
        3780: 49,
        3817: 23,
        3877: 12,
        4073: 19,
    },
}


def apexes(r):
    # The short inner bump sits on the striped kerb, with both ends buried.
    for start, side, size in [
        (1147, 1, 12),
        (1219, -1, 12),
        (1279, 1, 13),
        (1975, -1, 14),
        (2048, 1, 13),
        (2180, 1, 15),
        (3550, 1, 10),
        (3730, -1, 11),
        (3900, 1, 16),
    ]:
        prev = None
        for j in range(size + 1):
            crest = max(0, sin(pi * j / size)) ** 0.6
            edge = r.limit(start + j, side) + 0.8
            row = [
                r.at(start + j, side * (edge + x * crest), 0.047 + z * crest)
                for x, z in [(-0.39, 0), (-0.01, 0.082), (0.44, 0.073), (0.86, -0.038)]
            ]
            if prev:
                for t in range(3):
                    s.poly([prev[t], prev[t + 1], row[t + 1], row[t]][::side], CONE)
            prev = row
    s.flush("Orange inner kerbs")


FIELDS = [
    (1, 3710, 3836, (-126, 87), (-91, 85), 46),
    (-1, 3750, 3838, (-150, 148), (-178, 148), 32),
]


def stadium(r):
    for side, start, stop, word, star, span in FIELDS:
        deck = Apron(r, start, stop, side, CANVAS)
        deck.backdrop(s.pt(star[0] - side * 8.5, 0), s.X * side, BLUE)
        deck.star(s.pt(*star), 9.24, [SNOW, RED], side * pi * 0.5)
        deck.lettering(
            "Estadio · field lettering",
            s.pt(*word),
            s.X * side,
            span,
            span * 0.28,
            "track",
        )
    s.flush("Estadio · red stars")


def sponsors(r):
    """Turn 5, the hairpin and the outside of the Esses, painted at survey grade."""
    for first, side, count, width, offset, depth, art in [
        (2168, -1, 1, 28, 4.1, 6.38, "sales"),
        (2250, 1, 3, 31, 1.2, 3.45, "air"),
        (2712, 1, 1, 43, 4.41, 8.47, "exchange"),
        (2764, 1, 1, 55, 4.41, 8.47, "exchange"),
        (3031, 1, 1, 37, 3.1, 4.39, "tyre"),
    ]:
        for iteration in range(count):
            start = first + iteration * width
            for i in range(width):
                j = start + i if side < 0 else start + width - i
                verts = []
                for k, extra in [(j, 0), (j - side, 0), (j - side, depth), (j, depth)]:
                    d = r.limit(k, side) + offset + extra
                    if d > r.barrier(k, side) - 0.16:
                        raise ValueError(f"Paint crosses the fence at {k}")
                    verts.append(r.at(k, d * side, 0.024))
                r.graphics.quad(verts, art, i / width, (i + 1) / width)
    r.graphics.flush("Las eses · painted credits")


def returns(r):
    """Short configuration joins the Grand Prix lap via striped islands."""
    for edge, side, start, finish, reach in [
        (1164, -1, 1148, 1198, 22.2),
        (1984, 1, 1954, 2015, 11.2),
        (2903, -1, 2868, 2952, 22.3),
        (2995, 1, 2975, 3027, 12.4),
        (3578, -1, 3555, 3593, 26.6),
    ]:

        def point(k, t, side=side, start=start, edge=edge, finish=finish, reach=reach):
            u = (
                (k - start) / (edge - start)
                if k < edge
                else (finish - k) / (finish - edge)
            )
            width = min(reach * u, r.barrier(k, side) - r.limit(k, side) - 2.44)
            return r.at(k, side * (r.limit(k, side) + 1.94 + width * t), 0.036)

        for k in range(start, finish):
            for f in [0, 1]:
                a, b = point(k, f), point(k + 1, f)
                perp = s.left(s.unit(b - a)) * 0.085
                s.poly([a - perp, b - perp, b + perp, a + perp], SNOW)
        for k in range(start + 5, finish - 4, 7):
            a = point(k, 0)
            b = point(k + 3, 1)
            width = s.left(s.unit(b - a)) * 0.143
            s.poly([a - width, b - width, b + width, a + width], SNOW)
    s.flush("Atajos y escapatorias")


def runoff(r):
    for a, b, side, offset, width, colour in [
        (0, 103, -1, 1.28, 3.3, GREEN),
        (103, 452, -1, 0.09, 4.06, GREEN),
        (452, 524, -1, 0.09, 1.35, GREEN),
        (633, 861, 1, 0.09, 0.97, GREEN),
        (927, 1121, -1, 1.36, 1.47, GREEN),
        (1151, 1206, -1, 0.24, 4.1, GREEN),
        (1206, 1265, -1, 1.24, 0.23, BLUE),
        (1206, 1262, -1, 1.47, 1.35, GREEN),
        (1305, 1450, -1, 1.3, 2.39, GREEN),
        (1859, 1951, 1, 1.32, 1.3, GREEN),
        (2054, 2160, -1, 1.41, 2.2, GREEN),
        (2160, 2220, -1, 0.2, 3.63, BLUE),
        (2220, 2329, -1, 1.33, 1.82, GREEN),
        (2444, 2514, 1, 1.34, 1.17, GREEN),
        (2686, 2831, 1, 0.12, 4.29, GREEN),
        (2778, 2886, -1, 1.36, 1.88, GREEN),
        (3012, 3150, 1, 1.23, 1.43, GREEN),
        (3591, 3668, -1, 1.5, 0.22, BLUE),
        (3671, 3710, 1, 0.06, 4.9, BLUE),
        (3732, 3750, -1, 1.45, 4.7, CANVAS),
        (3836, 3852, 1, 0.14, 1.7, GREEN),
        (4056, 4114, 1, 1.42, 2.7, WINE),
    ]:
        track.stripes(r, side, [(a, offset, width), (b, offset, width)], [None, colour])
    track.stripes(
        r,
        1,
        [
            (2514, 1.3, 0.2, 0.1, 0.14, 0.53),
            (2557, 0.1, 2.1, 2.9, 3.04, 5.49),
            (2601, 0.1, 2.75, 3.1, 2.75, 6.23),
            (2648, 1.36, 2.2, 0.8, 1.23, 1.4),
            (2672, 0.4, 0.21, 0.2, 0.05, 0.17),
        ],
        [None, SNOW, RED, SNOW, GREEN],
    )
    track.stripes(
        r,
        -1,
        [
            (2558, 0.16, 0.1, 1),
            (2614, 0.08, 1.24, 6),
            (2655, 1.3, 0.9, 3),
            (2683, 1.25, 0.14, 0.1),
        ],
        [None, GREEN, SNOW],
    )
    r.marking(1207, 1263, lambda i: -r.limit(i, -1) - 1.72, 0.33)
    r.marking(3583, 3669, lambda i: -r.limit(i, -1) - 1.94, 0.12)
    r.marking(2957, 3002, lambda i: -r.limit(i, -1) - 0.94, 0.13)
    # FIA sheet 2. Activations 240, 115 and 80 m after T17, T3 and T11.
    for i in (24, 1401, 3078):
        r.across(i, -r.limit(i, -1), r.limit(i, 1), 0.18)
    s.flush("Kerb extensions · tricolour and wide white bands")
    sponsors(r)
    returns(r)
    apexes(r)
    stadium(r)
