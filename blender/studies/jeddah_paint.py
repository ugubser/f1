"""Kerbs, asphalt, barrier signs and event art from the 2024 pole lap."""

import autodrome as track
import studio as s
from trackside import Z, footing, interpolate, pit_rail

WALL = {int(d): dict(enumerate(row["wall"])) for d, row in s.data["margins"].items()}
WHITE = s.mat("Enamel · bone", "f6f8f6", grain=7)
LEAF = s.mat("Enamel · Saudi green", "009864", grain=5)
GOLD = s.mat("Enamel · sunset", "ff9f2b", grain=5)
PINK = s.mat("Enamel · fuchsia", "eb247b", grain=5)
CYAN = s.mat("Enamel · turquoise", "00d7d8", grain=5)
BLUE = s.mat("Enamel · lapis", "357cec", grain=6)
GRAPE = s.mat("Enamel · violet", "5e2e94", grain=6)
INK = s.mat("Enamel · deep indigo", "1b1e35", grain=5)
MINT = s.mat("Enamel · mint", "76e38c", grain=8)
RUBY = s.mat("Enamel · pit entry", "8a2540", grain=5)
BLACK = s.mat("Enamel · charcoal", "202331", grain=5)

# fmt: off
KERBS = [
    (443, 481, -1, 1.16), (487, 533, 1, 1.23), (539, 662, -1, 1.01),
    (942, 998, -1, 1.1), (1000, 1107, 1, 1.12), (1107, 1155, 1, 0.81),
    (1204, 1302, -1, 0.76), (1303, 1364, -1, 0.97), (1402, 1491, 1, 0.93),
    (1494, 1533, -1, 0.92), (1542, 1619, 1, 0.98), (1637, 1718, -1, 0.98),
    (1724, 1813, 1, 0.96), (1827, 1998, -1, 0.96),
    (2218, 2308, 1, 0.86), (2316, 2499, -1, 0.91),
    (2651, 2838, 1, 0.92), (2944, 2999, -1, 0.79), (3007, 3056, 1, 0.92),
    (3092, 3189, -1, 1.01), (3494, 3612, 1, 0.84), (3702, 3856, -1, 0.77),
    (3919, 4022, 1, 0.81), (4189, 4258, -1, 0.79), (4281, 4365, 1, 1.13),
    (4421, 4511, 1, 0.84), (4643, 4879, -1, 0.88), (4895, 5033, 1, 0.87),
    (5067, 5187, -1, 0.83), (5279, 5419, 1, 1.04), (5445, 5529, -1, 0.96),
    (5531, 5615, 1, 0.87),
]
# Distance from the reference car to the painted edge where the escape road
# is wider than a kerb. Below a bridge the concrete itself is the boundary.
APRON = {
    -1: {
        0:15, 369:15, 416:10.7, 436:5.6, 458:2.1, 470:2.5, 486:4.5,
        498:7.1, 519:9.6, 549:6.8, 573:4.5, 609:3.2, 646:2.6, 667:3.9,
        688:11, 873:12, 936:5.7, 963:2.8, 996:3.1, 1021:7.9, 1067:8.9,
        1130:9.4, 1186:5.1, 1227:2.8, 1291:2.6, 1351:2.7, 1396:6.4,
        1443:7.9, 1507:8.9, 1563:9.6, 1604:8.3, 1630:4.6, 1679:2.4,
        1730:6.2, 1783:8.7, 1838:2.8, 1884:2.52, 1968:7.14, 2110:12,
        2270:10.9, 2320:5.8, 2358:2.94, 2416:2.1, 2444:2.7, 2524:8.6,
        2798:12, 3036:10.3, 3070:7.1, 3110:3.1, 3138:2.72, 3203:5.1, 3252:9.5,
        3510:13, 3661:6.8, 3708:3.9, 3767:2.34, 3837:2.83, 3915:12,
        4131:12.6, 4221:2.8, 4253:4.4, 4286:8.3, 4485:15,
        5430:7.7, 5454:3.2, 5488:2.06, 5516:2.52, 5547:4.44, 5611:10.8,
        5735:12.1, 5800:7.9, 5864:7.3, 5918:6.19, 6000:6.19, 6055:7.9,
    },
    1: {
        0:15, 414:10, 440:6.1, 461:9.97, 476:8.5, 490:5.61, 505:3.4, 520:2.4,
        536:3.04, 559:5.75, 606:10.5, 724:15, 913:6.1, 948:7.6, 974:8.79,
        997:6.7, 1024:4.1, 1063:2.73, 1097:3.42, 1146:2.7, 1215:8.59,
        1307:9.66, 1342:9.34, 1377:6.75, 1424:2.6, 1467:3.72, 1512:5.5,
        1574:2.65, 1592:2.6, 1640:8.16, 1680:9.69, 1728:4.38, 1770:2.57,
        1813:6.2, 1857:9.6, 2026:13, 2217:6.2, 2284:2.5, 2332:6.4,
        2387:9.4, 2424:8.7, 2473:5.8, 2525:4.98, 2633:2.93, 2692:3.6,
        2755:2.9, 2828:4.8, 2898:9.2, 3028:2.78, 3102:8.11, 3133:9.76,
        3187:8.7, 3232:10.6, 3646:12.8, 3757:10.7, 3950:10.1,
        4176:7.1, 4212:10.2, 4266:8.82, 4308:3.5, 4342:3.3, 4410:5.6,
        4448:2.26, 4509:3.08, 4559:9.2, 5290:7.93, 5406:2.75,
        5449:6.3, 5492:9.44, 5525:7.83, 5573:3.4, 5624:2.7, 5713:4.5, 5760:11,
    },
}
# fmt: on


def boundaries(r):
    """Fit the hard walls. Close to an apex the wall is just beyond the kerb."""
    for d in (-1, 1):
        line = interpolate(APRON[d], s.N)
        for k in range(s.N):
            r.wall[d][k] = WALL[d][k]
            r.edge[d][k] = min(line[k], WALL[d][k] - 0.36)
    for a, b, d, width in KERBS:
        for j in range(a - 8, b + 9):
            pad = 0.36 + (width - 0.19) * (1 - max(a - j, 0, j - b) / 9)
            r.edge[d][j] = min(r.edge[d][j], r.barrier(j, d) - pad)


def sponsor(k, side):
    for until, left, right in (
        (204, "city", "energy"),
        (488, "city", "city"),
        (512, "city", "event"),
        (1200, "tyre", "tyre"),
        (1376, "event", "event"),
        (1708, "event", "event"),
        (1960, "air", "air"),
        (2268, "air", None),
        (2472, "energy", "energy"),
        (2528, None, "event"),
        (2648, None, "time"),
        (2944, "time", "time"),
        (3032, "time", None),
        (3280, "time", "time"),
        (3400, "time", None),
        (3508, "drive", None),
        (3636, "event", None),
        (3780, "drive", None),
        (4204, "sea", None),
        (4432, "sea", "sea"),
        (4520, "computer", None),
        (4792, "computer", "computer"),
        (5084, "exchange", None),
        (5136, "event", None),
        (5460, "energy", None),
        (5552, "energy", "energy"),
        (5792, "energy", None),
        (6016, "city", "city"),
        (6112, "city", "energy"),
    ):
        if k < until:
            return left if side < 0 else right


def opening(k, d):
    return d < 0 and (5800 <= k < 5998 or 490 <= k < 610)


def service(r):
    lane = track.service_lane(
        r, 262, 625, 2.86, side=-1, depth=9.09, taper=26, grade=(221, 771), markings=(165, 858)
    )
    track.branches(
        r,
        lane,
        [
            (5800, 5909, 0, 110),
            (5909, 5998, 110, 199),
            (490, 505, 780, 800),
            (505, 534, 800, 835),
            (534, 610, 835, 913),
        ],
        "Corniche · entry chicane and the Turn 2 exit",
        side=-1,
    )
    # Divider ends and the two faces behind it. Keep the pavement connected
    # where the pit entrance and the straight diverge and rejoin.
    last = None
    for a, b, begin, end in [
        (5998, 6112, 199, 316),
        (0, 312, 316, 629),
        (312, 460, 629, 757),
        (460, 475, 757, 763),
        (475, 490, 763, 780),
    ]:
        for i in range(a, b):
            j = round(begin + (i - a) * (end - begin) / (b - a))
            pair = [lane(j, 2.53, -0.078), r.roadside(i, -1, 0.06, -0.071)]
            if last:
                s.poly(last + pair[::-1], r.pavement)
            last = pair
    s.flush("Corniche · apron behind the divider")
    for i in range(247, 632):
        for a, b, mat in [(-3.36, -2.73, LEAF), (-3.43, -3.34, WHITE), (1.98, 2.63, RUBY)]:
            s.poly([lane(i, a, 0.012), lane(i, b, 0.012), lane(i + 1, b, 0.012), lane(i + 1, a, 0.012)], mat)
    for j in (297, 579):
        for n, mat in enumerate((WHITE, INK)):
            s.box(lane(j + n, 0, 0.025), 5.41, 0.24, 0.02, mat, s.unit(lane(j, 1) - lane(j, 0)))
    s.flush("Service line · painted limits")
    return lane


def ribbon(k, d):
    """Across the extra runoff, lay out the different event zones."""
    if 441 <= k < 490 and d < 0:
        return (BLACK, GOLD if 452 <= k <= 468 else BLACK, BLACK)
    if 449 <= k < 485 and d > 0:
        return (GRAPE, GRAPE)
    if 942 <= k < 1041 and d > 0:
        return (BLUE, BLUE, BLUE, INK)
    if 1024 <= k < 1124 and d < 0:
        return (GOLD, GOLD, GOLD, INK)
    if 1195 <= k < 1516 and d > 0:
        return (BLUE, BLUE, BLUE, BLUE)
    if 1339 <= k < 1615 and d < 0:
        return (PINK, PINK, PINK) if k < 1561 else (BLUE, PINK, GRAPE)
    if 1615 <= k < 1748 and d < 0:
        return (GOLD, GOLD, GOLD)
    if 1648 <= k < 1836 and d > 0:
        return (PINK, MINT, CYAN, GRAPE)
    if 2284 <= k < 2514 and d > 0:
        return (LEAF, MINT, LEAF) if k < 2380 else (BLUE, BLUE, BLUE)
    if 2638 <= k < 2814 and d > 0:
        return (PINK, GRAPE, CYAN, GOLD)
    if 3017 <= k < 3187 and d < 0:
        return (LEAF, LEAF)
    if 3046 <= k < 3166 and d > 0:
        return (PINK, WHITE)
    if 3704 <= k < 3806 and d < 0:
        return (BLUE, BLUE)
    if 4219 <= k < 4361 and d > 0:
        return (BLACK, BLACK)
    if 5428 <= k < 5554 and d > 0:
        return (LEAF, CYAN, BLUE)
    return ()


def infield(r, start, end, name):
    """Lay out a sign strip by strip on the sloping outside of a left turn."""

    def strip(k):
        edge = r.limit(k, 1)
        span = r.barrier(k, 1) - edge
        return [r.at(k, edge + t * span, 0.023 - 0.062 * t) for t in (0.034, 0.962)]

    for j in range(start, end):
        a, b = strip(j)
        c, d = strip(j + 1)
        r.graphics.quad([c, a, b, d], name, (end - j - 1) / (end - start), (end - j) / (end - start))


def waves(r):
    """Across T2 the painted fingers run *across* the shoulder towards the wall."""
    from math import sin, tau

    def point(k, t):
        i = int(k)

        def cross(j):
            a = r.limit(j, 1)
            b = r.barrier(j, 1) + 0.04
            return r.at(j, a + (b - a) * t, 0.006 - 0.062 * t)

        return cross(i).lerp(cross(i + 1), k - i)

    colors = (MINT, PINK, WHITE, BLUE, GOLD, WHITE, LEAF, BLUE, PINK, WHITE)
    prev = None
    for n in range(17):
        t = n / 16
        wiggle = 0.95 * sin(5 * tau * t + 0.21) + 0.42 * sin(2 * tau * t)
        row = [point(485 + 3.26 * j + wiggle, t) for j in range(30)]
        if prev:
            for j in range(29):
                mat = colors[(2 * j + j // 5) % len(colors)] if j % 3 else MINT
                s.poly([prev[j], row[j], row[j + 1], prev[j + 1]], mat)
        prev = row


def artwork(r):
    """Carry the sweeps of colour across the escape roads without a flat decal."""
    from math import sin, sqrt

    infield(r, 455, 482, "city")
    infield(r, 4238, 4296, "corniche")
    waves(r)

    for side in (-1, 1):
        for i in range(s.N):
            colors = ribbon(i, side)
            if not colors:
                continue

            def cross(j):
                a = r.limit(j, side)
                b = r.barrier(j, side) + 0.04
                fractions = [k / len(colors) for k in range(len(colors) + 1)]
                if len(colors) == 4:
                    fractions[1:-1] = [t + 0.147 * sin(j / 24 + t * 4) for t in fractions[1:-1]]
                return [r.at(j, side * (a + t * (b - a)), 0.006 - 0.062 * t) for t in fractions]

            c, e = cross(i), cross(i + 1)
            for k, material in enumerate(colors):
                s.poly([c[k], c[k + 1], e[k + 1], e[k]][::side], material)

    # Concentric oblongs in front of the wheel. Keep adjoining strips on
    # the same profile so the far end does not vanish into the apron.
    for span, half, mat, z in (
        (76, 0.449, WHITE, 0.014),
        (67, 0.349, GRAPE, 0.018),
        (56, 0.233, BLUE, 0.022),
        (46, 0.17, WHITE, 0.027),
        (39, 0.116, PINK, 0.031),
    ):
        prev = None
        for j in range(1497 - span, 1497 + span + 1):
            b = r.limit(j, -1)
            q = half * sqrt(max(0, 1 - ((j - 1497) / span) ** 2))
            row = [r.at(j, -b - t * (r.barrier(j, -1) - b), z - 0.062 * t) for t in (0.51 - q, 0.51 + q)]
            if prev:
                s.poly(prev[::-1] + row, mat)
            prev = row
    s.flush("Grand Prix · painted escape roads")
    for a, b, d, width in KERBS:
        r.marking(a, b, lambda j: d * (r.limit(j, d) - 0.056), 0.123, WHITE)
        if a in (2651, 3702):
            # White warning stripes on the new wide shoulders.
            for k in range(a + 6, b - 5, 3):
                span = min(2.15, r.barrier(k, d) - r.limit(k, d) - width - 0.21)
                if span > 0.11:
                    x = r.limit(k, d) + width
                    s.poly(
                        [
                            r.at(j, d * (x + u), 0.021)
                            for j, u in ((k, 0), (k + 1, span), (k + 2, span), (k + 1, 0))
                        ][::d],
                        WHITE,
                    )
    r.grid(204, 20, pole=1)
    for i in range(5854, 5998):

        def stripe(j):
            t = min(1.0, (j - 5854) / 87)
            return [r.at(j, -r.limit(j, -1) - w * t, 0.019) for w in (0.0, 4.26)]

        s.poly(stripe(i)[::-1] + stripe(i + 1), RUBY)
    r.marking(5824, 6075, lambda k: -r.limit(k, -1) + 0.114, 0.19, WHITE)
    r.marking(
        5858, 6004, lambda k: -r.limit(k, -1) - min(1.0, (k - 5854) / 87) * 4.16, 0.14, WHITE, level=0.022
    )
    for k in range(5912, 5995, 10):
        x = -r.limit(k, -1) - min(1.0, (k - 5854) / 87) * 2.13
        for d in (-1, 1):
            s.poly(
                [r.at(k + a, x + d * b, 0.032) for a, b in ((0, 0), (3, 1.23), (4, 1.23), (1, 0))][::d],
                WHITE,
            )
    r.marking(505, 620, lambda k: -r.limit(k, -1) + 0.092, 0.18, WHITE, level=0.027)
    s.flush("White lines · grid and return")


def distance_signs(r):
    feet = []
    for station, d in ((452, 1), (955, 1), (2344, 1), (3019, -1), (4203, 1), (5456, 1)):
        for step, name in ((150, "distance"), (100, "hundred"), (50, "fifty")):
            k = station - step
            c = r.roadside(k, d, 0.76)
            base = c.copy()
            base.z = r.floor(base) - 0.161
            feet.append(base)
            h = c + Z * 4.99
            s.rod(base, h, 0.075, s.steel, 6)
            face = h - d * r.right[k] * 1.72
            s.rod(h, face, 0.081, s.steel, 6)
            u = r.right[k]
            s.box(face, 1.36, 0.14, 0.67, s.white, u)
            r.graphics.panel(face - s.left(u) * 0.084, u, 1.32, 0.639, name)
    footing(s.flush("Distance flags · horizontal brackets"), "braking board posts", feet)


def surface(r):
    s.group("02   /   The Corniche")
    s.scene["passing_limits"] = s.data["passing_limits"]
    s.scene["garage_side"] = -1.0
    boundaries(r)
    lane = service(r)
    track.shoulders(r, {-1: {0: 40}, 1: {0: 40}}, {d: [(0, 0)] * s.N for d in (-1, 1)}, opening)
    r.kerbs(KERBS, (LEAF, WHITE), height=0.046)
    artwork(r)
    r.walls(opening, sponsor, lambda k, d: d > 0 or k >= 283 and k < 6040, interval=4)
    pit_rail(r, 6040, s.N, side=-1)
    pit_rail(r, 0, 283, side=-1)
    distance_signs(r)
    return lane
