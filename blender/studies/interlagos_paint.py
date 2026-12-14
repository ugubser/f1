"""Paint and advertising surveyed on the wet 2024 onboard and race views."""

import autodrome as track
import studio as s

GREEN = s.mat("Kerbs · verde", "117245", grain=5)
GOLD = s.mat("Kerbs · amarelo", "f8dc24", grain=5)
MILK = s.mat("Kerbs · branco", "e6e5df", grain=6)
MINT = s.mat("Runoff paint · lake", "28bc88", grain=4)
TEAL = s.mat("Runoff paint · Senna S", "227b63", grain=6)
BLUE = s.mat("Runoff paint · Mergulho", "334891", grain=4)
SCARLET = s.mat("Marks · marshal posts", "dc2026")
WHITE = s.mat("Route · chevrons", "dfdfd7")

WIDTH = {
    0: 14.7,
    199: 14.35,
    271: 14.75,
    345: 15.6,
    378: 15,
    421: 14.2,
    457: 15,
    510: 14.6,
    645: 14.4,
    733: 14.6,
    858: 14.3,
    1004: 14.5,
    1340: 14.1,
    1400: 15.2,
    1450: 14.3,
    1555: 14.35,
    1804: 14.2,
    1950: 14.65,
    2010: 15,
    2150: 14.4,
    2270: 14.5,
    2317: 15.6,
    2410: 14.7,
    2580: 14.36,
    2680: 14.4,
    2720: 15.68,
    2765: 14.2,
    2980: 14.5,
    3180: 14.3,
    3221: 15.55,
    3370: 14.36,
    3621: 14.65,
    3824: 14.95,
    3910: 14.76,
    3996: 14.3,
    4091: 14.7,
}

KERBS = [
    (328, 418, -1, 1.64),
    (441, 490, 1, 1.78),
    (473, 505, -1, 1.26),
    (531, 721, -1, 1.36),
    (743, 927, 1, 1.69),
    (1249, 1332, 1, 1.06),
    (1362, 1448, -1, 1.39),
    (1559, 1611, -1, 1.06),
    (1638, 1848, 1, 1.52),
    (1871, 1958, -1, 1.24),
    (1984, 2041, 1, 1.14),
    (2108, 2177, 1, 1.29),
    (2167, 2261, -1, 1.42),
    (2290, 2348, 1, 1.63),
    (2390, 2489, -1, 1.51),
    (2506, 2649, 1, 1.4),
    (2706, 2765, 1, 1.39),
    (2771, 2868, -1, 1.36),
    (2887, 3009, -1, 1.46),
    (2980, 3119, 1, 1.55),
    (3195, 3254, -1, 1.52),
    (3258, 3413, 1, 1.56),
    (3544, 3627, -1, 1.05),
]

PAVED = {
    -1: {
        0: 7,
        359: 7,
        372: 2,
        379: 1.1,
        412: 0.35,
        421: 14,
        520: 18,
        530: 0.3,
        728: 0.4,
        770: 6,
        921: 16,
        970: 12,
        982: 0.3,
        1340: 0.22,
        1405: 0.25,
        1451: 1.9,
        1524: 0.23,
        1740: 0.4,
        1877: 8.8,
        1934: 21,
        2000: 58,
        2140: 59,
        2244: 43,
        2318: 39,
        2380: 24,
        2398: 0.2,
        2510: 0.3,
        2612: 1,
        2644: 6.8,
        2704: 31,
        2774: 26,
        2845: 9.4,
        2862: 0.5,
        3135: 0.32,
        3201: 0.5,
        3276: 0.3,
        3540: 0.2,
        3620: 2.5,
        3805: 12,
        3867: 15,
        3981: 12,
        4115: 6,
    },
    1: {
        0: 6,
        247: 9,
        307: 32,
        404: 49,
        443: 34,
        457: 1.51,
        472: 1.77,
        505: 29,
        788: 35,
        875: 17,
        952: 13,
        962: 0.24,
        1324: 0.31,
        1344: 4,
        1375: 22,
        1430: 95,
        1515: 49,
        1668: 41,
        1770: 28,
        1821: 19,
        1923: 7,
        1944: 0.25,
        2193: 0.18,
        2287: 0.3,
        2324: 1.72,
        2359: 25,
        2449: 26,
        2506: 0.37,
        2764: 0.26,
        2784: 14,
        2907: 36,
        2982: 61,
        3086: 41,
        3213: 22,
        3250: 51,
        3328: 30,
        3390: 7,
        3419: 0.41,
        3557: 0.52,
        3631: 20,
        3711: 15,
        3880: 25,
        4060: 29,
        4200: 8,
    },
}

# End station and left/right identities. The order changes between the
# two sides of the back straight and around Ferradura.
BOARDS = [
    (84, "event", "computer"),
    (304, "computer", "computer"),
    (480, "phone", "phone"),
    (552, "strip", "phone"),
    (720, "event", "time"),
    (1080, "time", "time"),
    (1364, None, "time"),
    (1512, None, "event"),
    (1812, "sales", "air"),
    (1900, "sales", "air"),
    (2056, "air", None),
    (2280, "exchange", None),
    (2348, "event", None),
    (2496, "bridge", "tyre"),
    (2600, "tyre", "bridge"),
    (2740, "tyre", "bridge"),
    (2820, "compute", "event"),
    (2940, "consulting", "consulting"),
    (3056, "consulting", "consulting"),
    (3168, None, "zero"),
    (3328, "event", "zero"),
    (3504, "time", "zero"),
    (3660, "zero", "event"),
    (3956, "sea", "sea"),
    (4096, "computer", "computer"),
    (s.N, "computer", "computer"),
]


def boards(k, side):
    for end, a, b in BOARDS:
        if k < end:
            return a if side < 0 else b


def decal(r, start, stop, side, inner, depth, tile):
    """Divide a floor legend into one-metre strips following grade and curvature."""
    for k in range(start, stop):
        i, j, u = (k, k + 1, k - start) if side > 0 else (k + 1, k, stop - k - 1)

        def rim(t, d):
            return r.at(t, side * min(r.limit(t, side) + inner + d, r.barrier(t, side) - 0.2), 0.04)

        r.graphics.quad(
            [rim(i, depth), rim(j, depth), rim(j, 0), rim(i, 0)],
            tile,
            u / (stop - start),
            (u + 1) / (stop - start),
        )


def runoff(r):
    """Green ribbons vary in width along the lake, the S and the downhill left."""
    for side, shade, runs in [
        (1, TEAL, [(0, 6), (295, 6), (328, 3.4), (356, 3.6), (388, 9), (432, 6), (453, 0)]),
        (-1, MINT, [(311, 0), (334, 4), (357, 2.8), (372, 0)]),
        (-1, MINT, [(455, 0), (488, 7.2), (511, 6.8), (535, 0)]),
        (1, MINT, [(687, 0), (756, 10.4), (805, 12.5), (879, 9.6), (938, 6.6), (960, 0)]),
        (
            1,
            MINT,
            [
                (1447, 0),
                (1487, 9.6),
                (1520, 12.5),
                (1582, 20.8),
                (1620, 18.2),
                (1686, 14.6),
                (1747, 12),
                (1808, 7.7),
                (1862, 0),
            ],
        ),
        (-1, TEAL, [(1850, 0), (1897, 4.3), (1955, 8.7), (2009, 17.2), (2030, 12.2), (2065, 2.8), (2130, 0)]),
        (-1, MINT, [(2146, 0), (2175, 3), (2238, 4.6), (2263, 0)]),
        (1, TEAL, [(2365, 0), (2400, 3.7), (2434, 5), (2470, 2.5), (2506, 0)]),
        (1, BLUE, [(2937, 0), (2988, 12), (3042, 19), (3093, 16.6), (3131, 5.5), (3148, 0)]),
        (1, MINT, [(3260, 0), (3292, 3.5), (3356, 4), (3408, 0)]),
        (1, TEAL, [(3725, 0), (3852, 1.55), (3915, 4.81), (3981, 7.17), (4087, 3.28), (4236, 6)]),
    ]:
        track.stripes(r, side, runs, [shade])
    for a, b in [(790, 933), (1490, 1822), (2985, 3110)]:
        r.marking(a, b, lambda k: r.limit(k, 1) + 1.92, 0.17, WHITE, level=0.034)
    # Yellow band with the wide black São Paulo lettering behind Turn 1.
    track.stripes(r, 1, [(359, 13, 0), (373, 12, 0.8), (407, 12, 1.4), (437, 10, 0)], [None, GOLD])
    s.flush("Cidade Dutra · runoff bands")
    decal(r, 375, 420, 1, 13.8, 7.9, "paulo")
    decal(r, 3008, 3056, 1, 4.2, 9.5, "zero")
    decal(r, 3064, 3097, 1, 4.2, 8.5, "ribbons")

    # The narrow second stripe sits against the first white block.
    for a, b, side, width in KERBS:
        for k in range(a + 3, b - 2, 4):

            def p(j, x):
                return r.at(j, side * (r.limit(j, side) + width * x), 0.024 + 0.046 * x)

            s.poly([p(k, 0), p(k, 1), p(k + 1, 1), p(k + 1, 0)][::side], MILK)
    s.flush("White inserts · kerb returns")


def hoardings(r):
    """Upper row strapped to the fence above the low tyre wall in the infield."""
    for start, side, count, spacing, tiles in [
        (2280, -1, 6, 8, ("exchange",)),
        (2376, 1, 12, 8, ("tyre", "bridge")),
        (2496, -1, 6, 8, ("tyre",)),
        (2552, -1, 5, 8, ("tyre", "bridge")),
        (2600, -1, 12, 8, ("tyre",)),
        (2704, -1, 4, 8, ("tyre", "bridge")),
    ]:
        for j in range(count):
            tile = tiles[j % len(tiles)]
            for i in range(spacing):
                # Run the lettering from left to right in the driver's
                # view. Pinheirinho faces the other way across the road.
                k = start + j * spacing + (i if side < 0 else spacing - i)
                front = [
                    r.roadside(k - side * dx, side, -0.154, height)
                    for dx, height in [(0, 1.12), (1, 1.12), (1, 3.04), (0, 3.04)]
                ]
                r.graphics.quad(front, tile, i / spacing, (i + 1) / spacing)
                s.poly([p + r.right[k] * (side * 0.061) for p in front[::-1]], s.iron)
                if i == 0:
                    s.rod(front[0], front[3], 0.048, s.steel, 4)
    s.flush("Bico de Pato · upper fence panels")
    track.facing_rail(r, [(1080, 1380, -1), (1500, 1512, -1), (3060, 3168, -1)], s.steel)
