"""Kerbs and the striped turquoise runoffs around the three Yas Marina loops."""

import autodrome as track
import studio as s
from trackside import Z, fence_uv

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
WIDTH = {
    0: 14,
    232: 13.9,
    316: 12.9,
    364: 13.6,
    472: 13.1,
    615: 12.58,
    759: 13.16,
    846: 12.53,
    922: 13.91,
    1021: 13,
    1199: 13.45,
    1338: 14.6,
    1408: 15.9,
    1466: 14.73,
    1570: 13.4,
    1837: 12.9,
    2110: 12.6,
    2451: 12.9,
    2570: 15.28,
    2603: 14.86,
    2634: 14.3,
    2666: 12.93,
    2730: 14.17,
    2853: 12.64,
    3000: 12.56,
    3297: 12.68,
    3462: 13.3,
    3553: 14.6,
    3628: 16.66,
    3661: 17.86,
    3739: 17.24,
    3827: 16.05,
    3930: 13.49,
    4021: 12.94,
    4166: 12.73,
    4312: 12.48,
    4406: 12.81,
    4538: 12.83,
    4690: 12.54,
    4848: 12.79,
    5000: 13,
    5034: 14.3,
    5120: 14.38,
}
WHITE = s.mat("Enamel · white stripe", "efefeb", grain=7)
RED = s.mat("Enamel · signal red", "d21c34", grain=7)
YAS = s.mat("Enamel · Yas turquoise", "00abae", grain=6)
DARK = s.mat("Enamel · deep teal", "056c78", grain=6)
LAGOON = s.mat("Enamel · lagoon", "1ac5bc", grain=6)
LEMON = s.mat("Enamel · lemon", "ebe616", grain=6)
INK = s.mat("Enamel · carbon", "34383e", grain=7)
TURF = s.mat("Enamel · astroturf", "327546", grain=5)

KERBS = [
    (273, 349, 1),
    (352, 395, -1),
    (426, 493, 1),
    (591, 651, -1),
    (770, 885, 1),
    (981, 1062, -1),
    (1220, 1346, 1),
    (1389, 1441, -1),
    (1479, 1567, 1),
    (1859, 2076, 1),
    (2444, 2587, 1),
    (2594, 2626, -1),
    (2656, 2685, 1),
    (2702, 2772, -1),
    (2823, 2892, -1),
    (3462, 3619, 1),
    (3628, 3684, -1),
    (3726, 3790, -1),
    (3802, 3885, 1),
    (4133, 4169, -1),
    (4175, 4201, 1),
    (4240, 4301, -1),
    (4304, 4337, 1),
    (4351, 4389, -1),
    (4406, 4446, -1),
    (4465, 4540, 1),
    (4532, 4569, -1),
    (4745, 4805, -1),
    (4811, 4894, 1),
    (4920, 5028, -1),
    (5033, 5073, 1),
    (5092, 5165, -1),
]


def band(r, a, b, side, start, end, color, level=0.003):
    """Fit a ribbon to the wall on both ends of each metre, including tapers."""
    previous = None
    for k in range(a, b + 1):
        edge = r.limit(k, side)
        full = r.barrier(k, side) - edge - 0.09
        pair = [
            r.at(k, side * (edge + min(full, delta(k) if callable(delta) else delta)), level)
            for delta in (start, end)
        ]
        if previous and (pair[0] - pair[1]).length + (previous[0] - previous[1]).length > 0.02:
            s.poly(previous[::side] + pair[::-side], color)
        previous = pair


def arcs(r):
    # The entrances to the two long straights and the post-2021
    # southern turn have much wider, curved alternating bands.
    for a, b, side, count, w in [
        (326, 487, 1, 4, 4.33),
        (882, 1135, -1, 4, 4.25),
        (953, 1128, 1, 2, 3.0),
        (1317, 1499, 1, 5, 4.66),
        (2579, 2746, 1, 4, 4.17),
        (2633, 2679, -1, 2, 2),
        (2782, 3000, 1, 3, 2.7),
        (3577, 3816, 1, 5, 4.2),
        (3768, 3985, -1, 3, 2.8),
        (3971, 4315, -1, 4, 3.16),
        (4365, 4421, -1, 3, 3),
        (4793, 5073, -1, 4, 3.46),
    ]:
        for j in range(count):
            low = 2.66 + j * (w + 2.18)
            band(r, a, b, side, low, low + w, YAS if j % 2 else LAGOON)
    s.flush("Aquamarine escape lanes")


def paint(r):
    # The water-coloured band runs close to the line in the hotel
    # section and out to the wall at the two pit buildings.
    track.curbs(r, [(a, b, d, 1.43) for a, b, d in KERBS], [], 80, count=22, pole=1, colors=(WHITE, RED))
    for a, b, d, w in [
        (5164, s.N + 248, -1, 2.2),
        (20, 283, 1, 1.32),
        (410, 585, 1, 2.2),
        (645, 762, 1, 1.99),
        (862, 1185, -1, 1.95),
        (931, 1233, 1, 2.03),
        (1328, 1505, 1, 2.47),
        (1494, 1806, 1, 2.65),
        (1850, 2240, -1, 0.5),
        (2160, 2493, 1, 2.67),
        (2305, 2594, -1, 1.28),
        (2605, 2731, 1, 2.46),
        (2659, 2697, -1, 2.2),
        (2757, 3078, -1, 1.68),
        (2757, 2988, 1, 2.24),
        (2948, 3466, 1, 1.43),
        (3179, 3596, -1, 1.2),
        (3577, 3907, 1, 2.34),
        (3650, 3833, -1, 2.1),
        (3811, 4172, -1, 2.24),
        (3863, 4073, 1, 1.44),
        (4223, 4305, -1, 2.45),
        (4327, 4429, -1, 1.98),
        (4335, 4558, 1, 1.55),
        (4531, 4643, -1, 1.77),
        (4567, 4751, 1, 1.75),
        (4761, 4920, -1, 1.62),
        (5085, 5165, -1, 2.26),
    ]:
        band(r, a, b, d, 0, w, YAS)
    for a, b, d in [(478, 577, 1), (770, 873, 1), (1540, 2253, -1), (3626, 3790, -1)]:
        band(r, a, b, d, 2.38, 5.41, TURF)
    for a, b, d in [(463, 554, 1), (1220, 1333, 1), (2449, 2590, 1), (2748, 2783, -1)]:
        band(r, a, b, d, 1.48, 2.12, DARK, 0.009)
    band(r, 2486, 2590, 1, 1.48, 2.85, LEMON, 0.013)
    # Painted islands protect the final-turn access lane and the end
    # of the exit blend after the long uphill left.
    band(r, 645, 781, -1, 0, lambda k: max(0, (771 - k) / 31), YAS)
    band(r, 4979, 5087, 1, 1.53, 2.01, WHITE, 0.007)
    for k in range(5002, 5058, 4):
        band(r, k, k + 2, 1, 2.01, 3.77, RED if k % 8 == 2 else WHITE, 0.008)
    s.flush("Kerb ends and lane separation")
    arcs(r)


def sponsor(k, side):
    for stop, left, right in [
        (329, "etihad", "etihad"),
        (417, None, "etihad"),
        (648, "time", "time"),
        (910, "etihad", "time"),
        (1332, "sea", "sea"),
        (1557, "tyre", "tyre"),
        (2299, None, None),
        (2440, "tyre", None),
        (2640, "tyre", "tyre"),
        (2793, "aldar", "aldarDark"),
        (2974, "sea", "sea"),
        (3287, "computer", "computer"),
        (3509, None, None),
        (3580, "tyre", None),
        (3772, "tyre", "tyre"),
        (4075, None, "depot"),
        (4139, None, None),
        (4300, "xrg", None),
        (4439, None, "xrg"),
        (4564, "etihad", "etihad"),
        (4581, "exchange", "exchange"),
        (4694, "exchange", None),
        (4804, "exchange", "exchange"),
        (4921, "globe", "globe"),
        (5118, None, None),
        (s.N, "etihad", "etihad"),
    ]:
        if k < stop:
            if left == "aldar":
                return "aldarDark" if k % 8 < 4 else "aldar"
            return left if side < 0 else right


def divider(r):
    start, stop = 5131, s.N + 307
    for i in range(start, stop):
        for z in (1.01, 2.02):
            s.poly(
                [
                    r.roadside(j, 1, 0.08, h)
                    for j, h in [(i, z), (i, z + 1.01), (i + 1, z + 1.01), (i + 1, z)]
                ],
                r.cloth,
            )
    fence_uv(s.flush("Mesh fence · pit wall"))
    for i in range(start, stop, 3):
        a, b = [r.roadside(j, 1, 0.077, 1.0) for j in (i, min(i + 3, stop))]
        s.box(a + Z, 0.095, 0.12, 2.13, s.steel, s.heading(i))
        for z in (1.08, 2.05):
            s.rod(a + Z * z, b + Z * z, 0.034, s.steel, 5)
    s.flush("Pit rail")


def bridge_fence(r):
    """Bolt the posts to the upper deck. Ground-level piles would enter the tunnel."""
    for a, b, d in ((382, 411, -1), (330, 366, 1)):
        for i in range(a, b):
            for lo, hi, sweep in [(1.04, 3.6, 0), (3.6, 4.28, -0.57)]:
                s.poly(
                    [
                        r.roadside(j, d, 0.12 + offset, h)
                        for j, h, offset in [(i, lo, 0), (i, hi, sweep), (i + 1, hi, sweep), (i + 1, lo, 0)]
                    ],
                    r.cloth,
                )
        fence_uv(s.flush("Mesh fence · T1 bridge"))
        for j in range(a, b, 4):
            p = r.roadside(j, d, 0.13, 1.01)
            s.box(p, 0.32, 0.28, 0.14, s.iron, s.heading(j))
            q = p + Z * 2.62
            s.rod(p, q, 0.073, s.steel, 6)
            s.rod(q, r.roadside(j, d, -0.42, 4.32), 0.061, s.steel, 5)
        s.flush("T1 · deck mounts")
