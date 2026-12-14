"""Street paint, grid, track boundaries and line of the Las Vegas pit exit."""

import autodrome as track
import studio as s
from trackside import interpolate

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}

KERBS = [
    (195, 263, 1, 0.94),
    (265, 326, -1, 1.04),
    (363, 412, -1, 0.93),
    (520, 573, -1, 0.87),
    (589, 639, 1, 0.96),
    (657, 699, 1, 1.03),
    (708, 788, -1, 1.03),
    (1523, 1575, 1, 0.93),
    (1576, 1667, -1, 0.94),
    (1898, 2018, -1, 0.95),
    (2049, 2112, 1, 1.04),
    (2191, 2230, -1, 0.84),
    (3159, 3212, -1, 0.87),
    (5109, 5161, -1, 1.07),
    (5180, 5223, 1, 1.04),
    (5232, 5320, -1, 0.95),
    (6007, 6094, -1, 1.08),
]

# Seen from the cockpit. Short grey sections between campaigns identify
# the ends of the pedestrian bridges and open views of the marquees.
BOARDS = [
    (308, "zero", None),
    (400, "drive", "zero"),
    (464, "globe", "globe"),
    (552, "globe", "city"),
    (728, "bull", "bull"),
    (828, None, "city"),
    (1064, None, "battery"),
    (1232, "battery", "battery"),
    (1520, None, "depot"),
    (1572, "mobile", "depot"),
    (1880, "mobile", "mobile"),
    (2036, "exchange", None),
    (2096, "neon", "energy"),
    (2224, "energy", "energy"),
    (2292, None, "neon"),
    (2600, None, "volcan"),
    (2672, "volcan", "volcan"),
    (2828, None, "sales"),
    (2976, "sales", "sales"),
    (3188, None, "strip"),
    (3232, "tyre", "neon"),
    (3524, "depot", "depot"),
    (3636, "depot", None),
    (3840, "globe", None),
    (4092, "neon", None),
    (4300, "city", None),
    (4512, "sales", None),
    (4820, "zero", None),
    (5012, "neon", None),
    (5116, "city", "neon"),
    (5316, "sea", "sea"),
    (5648, "air", None),
    (5784, "air", "city"),
    (5976, "time", "time"),
    (6076, "time", "neon"),
    (6128, "zero", "city"),
    (6155, "zero", None),
]


def sponsor(i, side):
    for end, a, b in BOARDS:
        if i < end:
            return a if side < 0 else b


def markings(r):
    worn = s.mat("Public road · ivory", "d3d0c3", grain=4)
    amber = s.mat("Public road · double yellow", "dbaf34", grain=5)
    # The crown wanders across the racing line. Follow the lane dividers,
    # including the offset to the right half of the Boulevard at Flamingo.
    runs = [
        ({766: 2.5, 909: 1.91, 1100: 1.02, 1248: 1.53, 1470: 2.45, 1536: 1.47}, True, (-3.38, 3.38)),
        ({2278: -2.44, 2523: -2.64, 2600: -2.24, 2699: -1.25}, False, (-3.58, 0, 3.58)),
        ({2630: -4.32, 2728: -1.73, 2850: 1.21, 3017: 1.02, 3150: -2.27}, True, (3.41,)),
        (
            {3226: -1.41, 3350: -2.39, 3614: -0.72, 3854: 0.89, 3972: 1.56, 4163: 1.63, 4335: -0.18},
            False,
            (-3.56, 0, 3.56),
        ),
        ({4391: -1.31, 4511: -2.2, 4682: -3.1, 4820: -2.32, 5035: -2.21, 5095: -2.78}, False, (-3.6, 0, 3.6)),
        ({5311: 2.15, 5461: -0.8, 5572: -2.34, 5699: -3.15, 5838: -2.67, 6006: -0.54}, False, (-3.49, 0, 3.49)),
        ({5905: -2.5, 5951: -2.44, 6001: -1.04, 6033: -0.4}, True, ()),
    ]
    for keys, double, dividers in runs:
        center = interpolate(keys, s.N)
        a, b = min(keys), max(keys)
        if double:
            for sign in (-1, 1):
                r.marking(
                    a, b, lambda j, center=center, sign=sign: center[j] + sign * 0.191, 0.127, amber, level=0.014
                )
        for x in dividers:
            r.marking(
                a, b, lambda j, center=center, x=x: center[j] + x, 0.128, worn, period=12, paint=3, level=0.014
            )
    for a, b, x in [
        (1152, 1331, 4.25),
        (2275, 2462, 2.44),
        (2925, 3073, -4.61),
        (4385, 4530, 4.77),
        (4683, 4851, -7.81),
        (5571, 5833, 3.28),
    ]:
        r.marking(a, b, x, 0.15, worn, level=0.016)
    for k in [1078, 1128, 1462, 2590, 2663, 3144, 4330, 4448, 5032, 5345, 5768]:
        for x in (-3.52, 0, 3.52):
            if x > r.limit(k, 1) - 1 or x < 1 - r.limit(k, -1):
                continue
            r.marking(k, k + 4, x, 0.21, worn, level=0.016)
            p = r.at(k + 4, x, 0.019)
            s.poly([p - r.right[k] * 0.67, p + r.right[k] * 0.67, r.at(k + 6, x, 0.019)], worn)
    for k in (1082, 1121, 2582, 3137, 4321, 4389, 5078, 5532):
        r.across(k, -4.32, 4.05, 0.27, worn)
        for x in range(-4, 5):
            r.marking(k + 1, k + 4, x, 0.39, worn, level=0.014)
    for side in (-1, 1):
        r.marking(0, s.N, lambda i, side=side: side * (r.limit(i, side) - 0.092), 0.16)
    s.flush("Turn pockets, zebra crossings and lane markings")
    r.grid(61, 20, pole=1)


def surface(r):
    s.group("02   /   Koval, Sands, Las Vegas Boulevard and Harmon")
    s.scene["passing_limits"] = s.data["passing_limits"]
    s.scene["garage_side"] = -1.0
    for side in (-1, 1):
        for k in range(s.N):
            r.wall[side][k] = WALL[side][k]
            r.edge[side][k] = r.barrier(k, side) - 0.435
    for a, b, d, width in KERBS:
        for j in range(a - 11, b + 12):
            extra = max(a - j, 0, j - b)
            r.edge[d][j] = min(r.edge[d][j], r.barrier(j, d) - 0.43 - width * (1 - extra / 12))
    for d, keys in [
        (-1, {0: 20, 1512: 18, 1546: 5.24, 1584: 6, 1640: 17}),
        (
            1,
            {
                0: 18,
                230: 8,
                288: 6.31,
                335: 5.65,
                394: 5.75,
                445: 7,
                514: 12,
                1960: 14,
                2028: 5.76,
                2057: 6.22,
                2099: 13,
                3130: 15,
                3193: 6.85,
                3230: 9.41,
                3270: 14,
                5072: 13,
                5126: 6.41,
                5151: 6.85,
                5203: 11,
                5968: 11,
                6040: 6.8,
                6137: 9.06,
                6154: 13,
            },
        ),
    ]:
        for i, a in enumerate(interpolate(keys, s.N)):
            r.edge[d][i] = min(a, r.edge[d][i])
    lane = track.service_lane(
        r, 176, 514, 2.9, side=-1, depth=10.48, taper=28, grade=(91, 526), markings=(76, 560)
    )
    track.branches(r, lane, [(5879, 5942, 0, 63), (306, 416, 555, 660)], "Harmon and Turn 2 · pit forks", side=-1)
    track.shoulders(
        r,
        {-1: {0: 30}, 1: {0: 30}},
        {d: [(0, 0)] * s.N for d in (-1, 1)},
        lambda k, d: d < 0 and (5879 <= k < 5942 or 306 <= k < 416),
    )
    r.kerbs(KERBS, (s.red, s.white))
    markings(r)
    for a, b, d, tile in [
        (267, 353, 1, "zero"),
        (1516, 1566, -1, "mobile"),
        (2001, 2051, 1, "energy"),
        (3172, 3210, 1, "strip"),
        (5100, 5154, 1, "sea"),
    ]:
        for k in range(a, b):
            corners = [
                r.at(j, d * w, 0.032)
                for j, w in [
                    (k, r.limit(k, d) + 0.09),
                    (k + 1, r.limit(k + 1, d) + 0.09),
                    (k + 1, min(r.barrier(k + 1, d) - 0.17, r.limit(k + 1, d) + 5.6)),
                    (k, min(r.barrier(k, d) - 0.17, r.limit(k, d) + 5.6)),
                ]
            ]
            if d == 1:
                corners = [corners[i] for i in (1, 0, 3, 2)]
            t = (k - a if d < 0 else b - k - 1) / (b - a)
            r.graphics.quad(corners, tile, t, t + 1 / (b - a))
    # Wide apron on the outside of Turn 1. Follow each cross section,
    # keeping the lettering on the plane of the paved escape road.
    for k in range(282, 327):

        def point(i, t):
            low = r.limit(i, 1) + 5.85
            return r.at(i, low + (r.barrier(i, 1) - low - 0.48) * t, 0.036)

        r.graphics.quad(
            [point(k + 1, 0), point(k, 0), point(k, 1), point(k + 1, 1)], "city", (326 - k) / 45, (327 - k) / 45
        )
    ember = s.mat("Apex · vermilion", "fd3c16", grain=3)
    for k in range(260, 295):

        def stripe(i, t):
            return r.at(i, -(r.barrier(i, -1) - 0.18 - 1.12 * t), 0.029)

        for a, b in [(0, 0.5), (0.5, 1)]:
            m = ember if k % 2 else s.black
            x = int(1 - abs(1 - a * 2))
            y = int(1 - abs(1 - b * 2))

            s.poly([stripe(k + x, a), stripe(k + x + 1, a), stripe(k + y + 1, b), stripe(k + y, b)], m)
    s.flush("Turn 1 · red and black chevrons")
    r.walls(
        lambda i, d: d < 0 and (5884 <= i < 5942 or 306 <= i < 416),
        sponsor,
        lambda i, d: d > 0 or 301 <= i <= 5985,
        interval=4,
    )
    return lane
