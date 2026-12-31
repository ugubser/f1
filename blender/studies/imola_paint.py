"""May 2024 at Imola. Painted edges, double kerbs and shorter sealed escapes."""

from math import pi, sin

import autodrome as track
import studio as s

RED = s.mat("Kerbs · rosso", "d32432", grain=6)
MILK = s.mat("Kerbs · bianco", "efede1", grain=5)
GREEN = s.mat("Kerbs · verde", "11734b", grain=5)
MINT = s.mat("Runoff paint · erba", "369975", grain=5)
DARK = s.mat("Runoff paint · Acque Minerali", "172851", grain=5)
GOLD = s.mat("Kerbs · Gresini", "edb91f", grain=6)
GREY = s.mat("Kerbs · drain", "676057", grain=5)
TAR = s.mat("Verge · repair", "444346", grain=4)

# Painted kerbs, left (-1) and right (+1) from the cockpit. The last
# number is the second strip on the kerbs extended for the 2024 event.
# fmt: off
KERBS = [
    (410,548,-1,0.95,0), (718,826,1,0.92,0),
    (844,875,-1,1.62,1.45), (894,935,1,1.48,1.39),
    (1023,1076,-1,1.59,1.41), (1078,1163,1,1.31,1.23),
    (1326,1456,1,1.03,0), (1471,1510,-1,1.51,1.28),
    (1550,1590,1,1.38,1.32), (1587,1682,-1,1.41,1.22),
    (1790,1912,-1,1.24,0), (1887,1998,1,1.32,1.37),
    (2075,2193,-1,1.0,0), (2428,2462,1,0.76,0),
    (2465,2517,-1,1.46,1.35), (2512,2597,1,1.55,1.58),
    (2753,2835,-1,0.91,0), (2866,2898,1,1.34,1.31),
    (2894,2980,-1,1.33,1.45), (2982,3010,1,1.41,1.13),
    (3006,3092,-1,1.45,1.54), (3100,3179,1,0.88,0),
    (3437,3473,-1,1.04,0), (3528,3621,1,1.47,1.53),
    (3918,4019,-1,0.94,0), (4108,4239,1,1.1,0),
    (4255,4296,-1,1.35,1.1), (4278,4370,1,1.39,1.3),
    (4380,4416,-1,1.46,1.07), (4424,4552,1,1.37,1.28),
    (4557,4659,-1,1.1,0), (4685,4785,-1,1.34,1.21),
]

PAVED = {
    -1: {0:1.1, 40:1.25, 55:3.5, 139:6.5, 178:3.9, 189:0, 399:0, 435:2.2, 520:1.5,
         561:0, 838:0, 847:3.3, 877:2.3, 896:0, 1023:0, 1037:2.8, 1075:3.1, 1087:0,
         1468:0, 1474:3, 1509:2.9, 1524:0, 1587:2.9, 1680:2.6, 1701:0, 1790:1,
         1821:5.6, 1835:1.2, 1930:0, 2464:0, 2478:3.3, 2512:3.3, 2530:0,
         2870:0, 2892:5.7, 2961:11, 3001:7.5, 3049:4.7, 3097:4.7, 3110:0,
         3431:0, 3472:3.3, 3517:4.7, 3557:2.7, 3593:0, 4130:0, 4167:3.1,
         4193:7.3, 4238:22.3, 4261:24.9, 4277:1.68, 4309:0, 4378:1, 4405:3,
         4420:0, 4681:0, 4712:3, 4789:2.7, 4818:0},
    1: {0:9, 402:7, 559:0, 733:0, 822:1.12, 849:2.68, 883:3.4, 902:3.2, 936:3.1,
        965:0, 1074:0, 1089:3, 1149:2.6, 1170:0, 1345:0, 1450:1.2, 1500:0,
        1543:0, 1550:3.3, 1593:3.12, 1614:0, 1881:0.3, 1915:3.6, 1980:2.6,
        1998:0, 2456:0, 2508:3.45, 2545:4.72, 2582:3.42, 2600:0, 2851:0,
        2880:3.2, 2900:2.9, 2911:0, 2979:1.36, 3000:3.26, 3010:3.1, 3030:0,
        3460:0, 3486:3.28, 3519:2.9, 3563:4.31, 3623:3.3, 3663:5.95, 3682:0,
        4108:0, 4215:1.52, 4250:1.55, 4307:3.55, 4342:3.28, 4371:1.1,
        4424:1.1, 4453:3.2, 4520:2.95, 4554:0, 4669:1.6, 4728:3.2, 4833:8.1},
}
# fmt: on


def gravel(side, i, start, end, edge, far):
    # Piratella, Acque Minerali and Alta lost much of their painted
    # escape road after the orthophoto. Leave the narrow coloured strip.
    if side > 0 and 2500 <= i <= 2606:
        return edge + 3.38, far - 0.71
    if side < 0 and 2970 <= i <= 3101:
        return edge + 4.22, far - 0.72
    if side > 0 and 3543 <= i <= 3648:
        gap = max(3.2, (i - 3614) * 0.41)
        return edge + gap, far - 0.62
    if side < 0 and 4191 <= i <= 4297:
        return 0, 0
    if side > 0 and 4488 < i < 4580:
        return 0, 0
    return start, end


def kerbs(r):
    """Three raised longitudinal stripes with a second green and white lip."""
    r.kerb_ranges.extend((a, b, side, width + outer) for a, b, side, width, outer in KERBS)
    lengths = []
    for a, b, side, width, outer in KERBS:

        def row(k, a=a, b=b, side=side, width=width, outer=outer):
            t = min(1.0, (k - a + 1) * 0.21, (b - k + 1) * 0.21)
            start = r.limit(k, side)
            available = r.barrier(k, side) - start - 0.26
            scale = min(t, available / (width + outer))
            return [
                r.at(k, side * (start + dx * scale), z * t)
                for dx, z in (
                    (-0.023, 0.019),
                    (width * 0.35, 0.037),
                    (width * 0.68, 0.054),
                    (width, 0.058),
                    (width + outer, 0.029),
                    (width + outer, -0.086),
                )
            ]

        for j in range(5):
            if j == 3 and not outer:
                continue
            for k in range(a, b):
                alternate = MILK if (k - a) % 3 == 0 else GREEN
                x, y = row(k), row(k + 1)
                lo = 3 if j == 4 and not outer else j
                s.poly(
                    [x[lo], x[j + 1]][::side] + [y[lo], y[j + 1]][::-side],
                    (RED, MILK, GREEN, alternate, GREY)[j],
                )
            lengths.append(b - a)
    s.flush("Kerb blocks")["strip_lengths"] = lengths


def runoff(r):
    # The motorcycle chicane is closed at this event. Its diagonal still
    # crosses the gravel behind the grid and points toward the launch grid.
    track.stripes(
        r,
        -1,
        [(52, 0, 0), (61, 3, 8), (73, 4, 9), (151, 2, 4), (178, 0, 0)],
        [MINT, r.pavement],
    )
    for side, spans, colors in (
        (
            1,
            [
                (835, 0, 0),
                (852, 0, 2.6),
                (885, 0, 3.7),
                (912, 0, 3.4),
                (940, 0, 2.5),
                (963, 0, 0),
            ],
            [None, MINT],
        ),
        (1, [(2476, 0, 0), (2511, 0, 3.3), (2568, 0, 3.3), (2603, 0, 0)], [None, MINT]),
        (
            -1,
            [
                (2874, 0, 0, 0),
                (2896, 2.91, 2.3, 0.3),
                (2944, 2.87, 6.9, 0.32),
                (2981, 1.18, 4.12, 0.26),
                (3014, 3, 1.12, 0.08),
                (3091, 3, 0.72, 0.14),
                (3110, 0, 0, 0),
            ],
            [MINT, DARK, MILK],
        ),
        (
            1,
            [
                (3470, 0),
                (3482, 3.2),
                (3511, 3.43),
                (3540, 3.2),
                (3625, 3.2),
                (3653, 5.4),
                (3668, 0),
            ],
            [MINT],
        ),
        (-1, [(3499, 0), (3514, 3.6), (3542, 3.6), (3553, 0)], [MINT]),
        (1, [(4405, 0), (4444, 3.1), (4510, 3), (4550, 0)], [MINT]),
        (1, [(4680, 0), (4750, 1.0), (4844, 1.7), (s.N, 1.69)], [MINT]),
        (1, [(0, 1.69), (181, 1.64), (224, 1.3), (345, 1.57), (387, 0)], [MINT]),
    ):
        track.stripes(r, side, spans, colors)
    s.flush("Variante Bassa and painted escapes")

    # The two chicane apexes have rounded yellow humps in the tricolour
    # field. Crown the insert, with dark ribs and keep-clear flexible posts.
    for a, b, side in ((3474, 3498, 1), (3511, 3539, -1)):

        def section(j, a=a, b=b, side=side):
            width = 2.82 * sin(pi * (j - a) / (b - a)) ** 0.65
            return [
                r.at(j, side * (r.limit(j, side) + width * x), 0.025 + height * width)
                for x, height in (
                    (0, 0),
                    (0.27, 0.018),
                    (0.41, 0.027),
                    (0.59, 0.052),
                    (0.84, 0.044),
                    (1, 0.007),
                )
            ]

        for k in range(a, b):
            x, y = section(k), section(k + 1)
            for j, color in enumerate(
                (MILK, RED, GOLD, GREY if k % 4 == 1 else GOLD, GOLD)
            ):
                s.poly([x[j], x[j + 1], y[j + 1], y[j]][::side], color)
        peg = r.at((a + b) // 2, side * (r.limit((a + b) // 2, side) + 3.15))
        for j in range(6):
            s.rod(
                peg + s.Z * (0.16 * j),
                peg + s.Z * (0.16 * (j + 1)),
                0.096,
                GREEN if j in (0, 1, 2, 5) else MILK,
                8,
            )
    s.flush("Gresini · yellow inserts")
    # Black sealant, expansion cracks and repaired joints on the climb.
    for start, end in (
        (1259, 1411),
        (1948, 2221),
        (2371, 2436),
        (2610, 2745),
        (3243, 3406),
        (3716, 3998),
    ):
        drift = s.uniform(-1.1, 1.1)
        for k in range(start, end):
            offset = drift + s.uniform(-0.115, 0.115)
            r0 = s.uniform(0.011, 0.029)
            s.poly(
                [
                    r.at(k, drift - r0, 0.008),
                    r.at(k, drift + r0, 0.008),
                    r.at(k + 1, offset + r0, 0.008),
                    r.at(k + 1, offset - r0, 0.008),
                ],
                TAR,
            )
            drift = min(1.82, max(-1.82, offset))
    s.flush("Repairs · longitudinal joints")


def boards(i, side):
    if i < 416 or i >= 4704:
        return "sea"
    if i < 702:
        return "sea" if side > 0 else None
    if i < 860:
        return "air" if side > 0 else None
    if i < 1060:
        return "sea" if side < 0 else "race"
    if 1176 <= i < 1196 and side < 0:
        return "senna"
    if i < (1496 if side < 0 else 1540):
        return "energy"
    if i < 2240:
        return "depot"
    if i < 2896:
        return "zero" if side < 0 or i < 2640 else "drive"
    if i < 3164:
        return "exchange"
    if i < 3572:
        return "tyre" if (i // 24) % 3 else "black"
    if i < 3664 and side > 0:
        return "banner" if i // 16 % 2 else "tower"
    if i < 3776:
        return "event"
    if i < 4332:
        return "time" if side > 0 else None
    if i < 4420:
        return "event" if side > 0 else None
    return "air" if side > 0 else "race"


def hoardings(r):
    # Second courses hung on the wire, with gaps for the TV and marshal
    # platforms. The tall green stretch frames the descent into Rivazza.
    for a, b, side, tile in (
        (700, 804, 1, "air"),
        (1132, 1244, 1, "energy"),
        (1268, 1420, 1, "energy"),
        (2752, 2848, 1, "drive"),
        (3744, 3792, -1, "event"),
        (3784, 3880, 1, "time"),
        (3904, 3976, 1, "time"),
        (3992, 4080, 1, "time"),
        (4160, 4184, 1, "time"),
        (4192, 4272, 1, "time"),
        (4288, 4328, 1, "time"),
        (4432, 4520, 1, "air"),
        (4632, 4648, 1, "air"),
    ):
        for k in range(a, b):
            i, j = (k, k + 1) if side < 0 else (k + 1, k)
            t = ((k - a) % 8 if side < 0 else 7 - (k - a) % 8) / 8
            r.graphics.quad(
                [
                    r.roadside(m, side, -0.042, z)
                    for m, z in ((i, 1.034), (j, 1.034), (j, 2.824), (i, 2.824))
                ],
                tile,
                t,
                t + 0.125,
            )


def finish(r):
    runoff(r)
    kerbs(r)
    r.marking(0, s.N, lambda k: -r.limit(k, -1) + 0.09, 0.16)
    for a, b in ((0, 387), (694, 4540), (4669, s.N)):
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.09, 0.16)
    for a, b in ((387, 694), (4540, 4669)):
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.09, 0.16, period=5, paint=3)
    s.flush("Edge lines")
    r.grid(168, 20)
    hoardings(r)
    r.walls(
        lambda k, d: d > 0 and (387 <= k < 399 or 4654 <= k < 4669),
        boards,
        lambda k, d: d < 0 or 399 <= k < 4654,
        interval=4,
    )
    track.distance_boards(
        r,
        [
            (843, -1, [150, 100, 50]),
            (1480, -1, [100, 50]),
            (1850, 1, [100, 50]),
            (2494, 1, [100, 50]),
            (2889, 1, [100, 50]),
            (3481, 1, [150, 100, 50]),
            (4260, 1, [150, 100, 50]),
        ],
    )
    track.facing_rail(
        r,
        [
            (465, 839, -1),
            (2450, 2730, -1),
            (3190, 3314, 1),
            (3830, 4122, -1),
            (4342, 4452, -1),
        ],
        s.steel,
    )
