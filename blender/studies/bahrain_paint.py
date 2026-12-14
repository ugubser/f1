"""The Sakhir kerb, apron and advertising schedule from the 2024 onboard lap."""

from math import cos, floor, pi

import bahrain_script as script
import studio as s
from autodrome import barrier_paint
from trackside import Z, footing, interpolate

WALL = {int(side): dict(enumerate(row["wall"])) for side, row in s.data["margins"].items()}
GRAVEL = {int(side): row["gravel"] for side, row in s.data["margins"].items()}

CHALK = s.mat("Enamel · white", "eeece7", grain=6)
RED = s.mat("Enamel · Bahrain", "cb192d", grain=5)
CREAM = s.mat("Enamel · limestone", "f3daa1", grain=5)
GOLD = s.mat("Enamel · apricot", "ff9e31", grain=5)
LEMON = s.mat("Enamel · yellow", "fbd52b", grain=5)
TURF = s.mat("Enamel · artificial grass", "58853b", grain=6)
PINE = s.mat("Enamel · green", "006443", grain=6)
INK = s.mat("Enamel · Atlantic", "163556", grain=5)
BLUE = s.mat("Enamel · lapis", "263f95", grain=5)
WAVE = s.mat("Enamel · turquoise", "239dca", grain=5)
MINT = s.mat("Enamel · pale jade", "63c4a0", grain=5)

# fmt: off
# Include the wide approach to the first hairpin. At full lock the fan
# of the inner verge needs to stay inside the ten-metre fold hinge.
WIDTH={0:15.0,214:15.2,467:15.1,595:16.5,641:18.6,655:17.3,692:15.62,
       752:14.48,868:14.23,1032:14.1,1332:14.2,1419:14.66,1479:15.22,
       1611:14.8,1732:14.1,1875:14,1964:14.03,2082:14.57,2182:15.65,
       2226:14.1,2380:14.33,2534:14.45,2621:14.91,2654:14.35,2785:14.2,
       3107:14.4,3352:14.8,3410:15.73,3544:14.53,3781:14.01,3974:14.4,
       4030:14.89,4110:14.2,4300:14.1,4603:14.26,4791:14.55,4825:15.67,
       4900:14.56,5003:14.67,5180:15}
KERBS=[
 (568,668,-1,1.32),(675,706,1,1.4),(753,806,-1,1.43),(826,943,1,1.54),
 (962,1061,-1,1.28),(1412,1467,-1,1.4),(1468,1505,1,1.41),
 (1538,1619,-1,1.46),(1724,1773,-1,1.26),(1804,1872,1,1.33),(1902,1979,-1,1.39),
 (1995,2052,1,1.36),(2082,2160,-1,1.38),(2171,2203,1,1.47),
 (2221,2327,-1,1.53),(2416,2527,1,1.3),(2535,2587,-1,1.34),
 (2601,2647,1,1.37),(2633,2665,-1,1.42),(2665,2792,1,1.49),
 (3235,3349,1,1.42),(3334,3426,-1,1.38),(3418,3522,1,1.4),
 (3552,3585,-1,1.32),(3658,3869,1,1.44),(3895,3997,-1,1.4),
 (4013,4057,1,1.37),(4064,4255,-1,1.52),(4762,4810,-1,1.34),
 (4815,4852,1,1.32),(4860,5061,-1,1.5),
]
# Pale paint ends before most of the wider asphalt escape roads.
STRIPE={
 -1:{0:4.3,300:5.92,582:8.1,661:8.6,681:1.9,710:1.3,753:12,810:9,900:4,
     973:4.3,1051:7.9,1456:8.5,1477:1.7,1502:.4,1546:1.28,1576:10,1652:8,
     1760:13,1870:41,2087:23,2154:13,2199:1,2244:8.4,2324:14,2508:12,
     2605:9,2668:2.5,2736:10.2,2923:6.7,3168:7.6,3322:5.6,3381:13,3458:7.4,
     3630:4.8,3723:3,3831:2.5,3941:8.6,4004:7.7,4040:14.3,4108:13,4164:17,
     4266:10.6,4418:6.88,4652:8.8,4782:7.1,4817:2,4868:13,5054:6.1,5113:4.6},
 1:{0:2.5,365:2.6,510:7,594:8,663:6.3,707:5.9,818:4.2,883:9.6,991:7.3,
    1203:5.7,1441:7.2,1495:12.3,1600:6.6,1717:8.3,1820:17,1893:15.2,1951:8,
    2074:22,2148:9,2201:6,2520:5.1,2580:10,2667:12.3,2794:10,3201:8.6,
    3326:10,3390:1.6,3444:9,3530:10,3641:7,3746:13.7,3853:11,3943:4.1,
    4021:10,4119:3.8,4501:3,4566:3,4701:4.5,4825:10,4950:6.1,5016:4,5276:2.5},
}
# fmt: on


def border(r, i, d, x, z=0.002):
    k = floor(i)

    def point(j):
        lo = r.limit(j, d)
        return r.at(j, d * min(r.barrier(j, d) - 0.09, lo + x), z)

    return point(k) if i == k else point(k).lerp(point(k + 1), i - k)


def fill(points, col):
    """Collapse the shared tip of a tapered stroke into one vertex."""
    face = [p for p, q in zip(points, points[1:] + points[:1]) if (p - q).length > 0.0001]
    if len(face) >= 3:
        s.poly(face, col)


def stripe(r, a, b, d, lo, hi, col, z=0.004):
    prev = None
    for k in range(a, b + 1):
        pair = [border(r, k, d, f(k) if callable(f) else f, z) for f in (lo, hi)]
        if prev and (pair[0] - pair[1]).length + (prev[0] - prev[1]).length > 0.04:
            fill(prev[::d] + pair[::-d], col)
        prev = pair


def script_field(r):
    # Read from the service road looking back across T7. The calligraphy
    # narrows as the hard shoulder tapers into the approach to the hairpin.
    def drape(x, y, h):
        k = 2116 - x * 1.86
        depth = min(30, r.barrier(round(k), 1) - r.limit(round(k), 1) - 4.8)
        return border(r, k, 1, 2.25 + (1.0 - y / 32) * depth, h)

    for shapes, col in ((script.lettering(), RED), (script.accents(), GOLD)):
        for j, path in enumerate(shapes):
            old = None
            for pair in path:
                new = [drape(x, y, 0.019 + j * 0.002) for x, y in pair]
                if old:
                    face = old + new[::-1]
                    if (new[1] - old[0]).cross(new[0] - old[1]).z < 0:
                        face.reverse()
                    fill(face, col)
                old = new
    s.flush("البحرين · vermilion brushwork above Turn 7")


def facets(r):
    # Two-tone triangular cells, clipped to the irregular edge of the wide
    # service loop. Each diagonal is shared exactly by its two neighbours.
    for i in range(1754, 2158):
        for j in range(5):

            def row(k):
                u = (i - 1754) // 28
                x = (k - 1754 - 28 * u) / 28
                flip = (u + j) % 2
                w = min(r.barrier(k, -1) - r.limit(k, -1) - 0.4, 90) / 5
                return [border(r, k, -1, (j + t) * w, 0.006) for t in (0, 1 - x if flip else x, 1)]

            a, b = row(i), row(i + 1)
            pair = ((WAVE, INK), (BLUE, MINT), (INK, WAVE), (MINT, BLUE))[
                2 * (j % 2) + ((i - 1754) // 28) % 2
            ]
            for h, col in enumerate(pair):
                fill([a[h], b[h], b[h + 1], a[h + 1]], col)
    s.flush("Gulf waters · tessellated blue runoff")
    script_field(r)


def swirls(r, a, b, d, width, col, period=62):
    """Fit the swoops to the paintable width including the narrow drag straight."""

    def pair(k):
        x = cos(2 * pi * (k - a) / period)
        lip = 1.54 if any(start <= k <= stop and side == d for start, stop, side, _ in KERBS) else 0.16
        room = max(0.01, r.barrier(k, d) - r.limit(k, d) - lip - 0.21)
        span = min(room, width)
        lo = lip + span * (0.273 + 0.27 * x)
        return [border(r, k, d, u, 0.012) for u in (lo, lo + span * (0.137 + 0.236 * (1 - x)))]

    prev = pair(a)
    for k in range(a + 1, b + 1):
        now = pair(k)
        fill(prev[::d] + now[::-d], col)
        prev = now


def painted_bands(r):
    # Blue and pale yellow shutters sweep diagonally out to the right
    # barrier, on the downhill link and into the T11 braking zone.
    for start, end in [(2680, 2736), (3068, 3348)]:
        for k in range(start, end):
            u = (k - start) // 28

            def segment(t):
                x = (t - start - u * 28) / 28
                lo = 1.47 if t >= 3235 or t < 2737 else 0.12
                hi = min(r.barrier(t, 1) - r.limit(t, 1) - 0.22, 9.12)
                return [border(r, t, 1, y, 0.014) for y in [lo, lo + (hi - lo) * x, hi]]

            left, right = segment(k), segment(k + 1)
            fill([left[0], left[1], right[1], right[0]], BLUE if u % 2 else LEMON)
            fill([left[1], left[2], right[2], right[1]], LEMON if u % 2 else BLUE)
    s.flush("Blue and yellow diagonals along the drag strip")

    # The green patch inside T10 has repeated yellow timekeeper motifs.
    for k in [2583, 2601, 2619, 2637]:

        def at(x, y):
            return border(r, k + x, 1, y, 0.024)

        for h in [-3, -1.5, 0, 1.5, 3]:
            tip = at(h, 3.36 + 0.11 * h * h)
            s.poly([at(h * 0.64 - 0.42, 8.6), at(h * 0.64 + 0.42, 8.6), tip], LEMON)
            s.rod(tip, tip + Z * 0.009, 0.32, LEMON, 9)
        for a, b in [(7.64, 8.03), (8.21, 8.67)]:
            s.poly([at(-2.3, a), at(2.3, a), at(2.3, b), at(-2.3, b)], LEMON)
    s.flush("T10 · timekeeper apron")


def safety_blocks(r):
    barrier_paint(r, [(376, 560, -1), (4312, 4656, 1), (5072, 5198, -1)], (RED, CHALK), 12)
    barrier_paint(r, [(3064, 3334, -1)], (BLUE, LEMON), 10)
    # High Lenovo panels behind the downhill chicane. Taper the returns
    # into the barrier and divide the run by actual length along the fence.
    start = 1813
    for k in range(start + 1, 1963):
        a = r.roadside(start, 1, -0.25, 1.17)
        b = r.roadside(k, 1, -0.25, 1.17)
        if (a - b).length < 10.41:
            continue
        u = s.unit(a - b)
        p = (a + b) * 0.5 + Z * 1.69
        length = (a - b).xy.length
        s.box(p, length - 0.09, 0.28, 3.34, s.black, u)
        r.graphics.panel(p - s.left(u) * 0.157, u, length - 0.11, 3.33, "computer")
        for side in (-1, 1):
            foot = p + u * (length * 0.43 * side) + s.left(u) * 0.23 - Z * 1.94
            s.rod(foot, foot + Z * 3.49, 0.077, s.steel, 6)
        start = k
    s.flush("T6 · elevated boards")


def paint(r):
    r.kerbs(KERBS, (CHALK, RED), height=0.055)
    for d in (-1, 1):
        width = interpolate(STRIPE[d], s.N)
        if d == 1:
            for j in range(1865, 2159):
                blend = min(1.0, (j - 1865) / 38, (2159 - j) / 31)
                width[j] += blend * (min(36, r.barrier(j, d) - r.limit(j, d) - 0.35) - width[j])
        r.marking(0, s.N, lambda i: d * (r.limit(i, d) - 0.09), 0.158)
        for k in range(s.N):
            if d > 0 and (369 <= k < 515 or 5020 <= k < 5276):
                continue
            # The blue tiles replace the cream coat. Superimposing two
            # slightly different fan triangulations breaks up on the descent.
            if d < 0 and 1754 <= k < 2158:
                continue
            colour = CREAM
            if d < 0 and (k < 667 or 734 <= k < 855 or k >= 5059):
                colour = TURF
            if d > 0:
                if k < 369 or k >= 5276:
                    colour = RED
                elif 515 <= k < 787:
                    colour = TURF
            stripe(r, k, k + 1, d, 0, lambda i: width[i % s.N], colour, 0.001)
    s.flush("Sakhir · pale aprons and start lawns")
    stripe(r, 369, 503, 1, 10, 18, TURF, 0.021)
    stripe(r, 398, 478, 1, 9.7, 10, MINT, 0.023)
    stripe(r, 5276, s.N + 367, 1, 0.45, 0.86, CHALK, 0.013)
    stripe(r, 890, 952, 1, 1.45, 4.31, TURF)
    stripe(r, 2567, 2655, 1, 0.2, 10.3, PINE)
    for a, b, d, w, col, period in [
        (837, 917, 1, 8, RED, 94),
        (1421, 1571, 1, 9, GOLD, 66),
        (1803, 1889, 1, 15, GOLD, 55),
        (2736, 3068, 1, 8, BLUE, 66),
        (2776, 3080, -1, 6, WAVE, 48),
        (3227, 3442, -1, 8, BLUE, 58),
        (3617, 3852, 1, 10, GOLD, 68),
        (3894, 4013, -1, 11, LEMON, 72),
        (4030, 4294, -1, 9, BLUE, 83),
        (4175, 4781, -1, 7, RED, 65),
        (4807, 4864, 1, 7, LEMON, 58),
        (4852, 5041, -1, 12, RED, 68),
    ]:
        swirls(r, a, b, d, w, col, period)
    s.flush("Coloured arcs · return to the pits")
    stripe(r, 3686, 3834, 1, 1.5, 8.12, LEMON, 0.009)
    painted_bands(r)
    facets(r)
    r.grid(206, 20)
    for k in range(382, 427, 7):
        for a, b in [(1.6, 5.4), (5.4, 9.2)]:

            def q(x, y):
                return border(r, x + abs(y - 5.4) * 0.74, 1, y, 0.019)

            s.poly([q(k, a), q(k, b), q(k + 2.85, b), q(k + 2.85, a)], CHALK)
    r.marking(371, 512, lambda k: 8.11 + (512 - k) * 0.037, 0.23, CHALK, level=0.026)
    r.marking(5037, 5160, lambda k: 5.85 + min(4.64, (k - 5037) * 0.043), 0.235, CHALK, level=0.028)
    s.flush("Pit forks · comb and limit lines")


def sponsor(k, side):
    for end, a, b in [
        (376, "gulf", "gulf"),
        (560, None, "event"),
        (664, "tyre", "event"),
        (850, "event", "event"),
        (1120, "tyre", "black"),
        (1252, "tyre", "tyre"),
        (1332, None, None),
        (1488, "tyre", "tyre"),
        (1776, "energy", "energy"),
        (1916, None, "computer"),
        (2152, None, "computer"),
        (2248, "time", "sea"),
        (2564, "sea", "sea"),
        (3064, "time", "time"),
        (3334, None, "time"),
        (3476, None, "event"),
        (3664, "exchange", "exchange"),
        (3824, None, None),
        (4056, "event", None),
        (4312, "depot", "depot"),
        (4656, "depot", None),
        (4868, "depot", "depot"),
        (5072, "gulf", "event"),
        (5198, None, "event"),
        (5276, "event", "event"),
        (s.N, "gulf", "gulf"),
    ]:
        if k < end:
            return a if side < 0 else b


def markers(r):
    feet = []
    for a, b, step, side, tile, offset in [
        (323, 499, 40, -1, "gulf", 2.3),
        (513, 589, 36, 1, "gulf", 4.6),
        (866, 997, 40, 1, "black", 6.24),
        (1926, 2133, 43, 1, "computer", 8.9),
        (1993, 2137, 51, -1, "computer", 10.89),
        (3161, 3290, 45, -1, "time", 3.5),
        (4366, 4548, 43, -1, "depot", 4.93),
    ]:
        for i in range(a, b, step):
            p = border(r, i, side, offset, 0.393)
            u = r.right[i]
            f = s.heading(i)
            s.box(p, 2.44, 0.13, 0.78, s.black, u)
            r.graphics.panel(p - f * 0.083, u, 2.39, 0.74, tile)
            for d in (-0.72, 0.72):
                q = p + u * d
                base = q.copy()
                base.z = r.floor(base) - 0.12
                feet.append(base)
                s.rod(base, q, 0.039, s.slate, 5)
    footing(s.flush("Trackside · small standing panels"), "advertising feet", feet)
    for i, d in [(688, 1), (785, -1), (1479, 1), (1950, -1), (2187, 1), (2644, -1), (4046, 1), (4835, 1)]:
        p = border(r, i, d, 1.64, 0.016)
        s.rod(p, p + Z * 0.87, 0.102, RED, 8, 0.064)
        for z in (0.17, 0.41, 0.69):
            s.rod(p + Z * z, p + Z * (z + 0.114), 0.107, CHALK, 8, 0.102)
    s.flush("Apex bollards")
