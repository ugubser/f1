"""Spa-Francorchamps · 2024 Belgian Grand Prix, Norris's lap 31."""

# ruff: noqa: E402
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import studio as s
from events import Venue
import francorchamps
import ardennes
from trackside import interpolate

if s.key != "Spa":
    raise ValueError("Expected Spa-Francorchamps")

WALL = {int(side): dict(enumerate(m["wall"])) for side, m in s.data["margins"].items()}
GRAVEL = {int(side): m["gravel"] for side, m in s.data["margins"].items()}
NAMES = [
    "La Source",
    "Eau Rouge",
    "Raidillon",
    "Raidillon crest",
    "Les Combes entry",
    "Les Combes",
    "Malmedy",
    "Bruxelles",
    "Speaker’s Corner",
    "Pouhon",
    "Double Gauche",
    "Fagnes",
    "Fagnes exit",
    "Campus",
    "Courbe Paul Frère",
    "Blanchimont",
    "Blanchimont exit",
    "Bus Stop",
    "Chicane exit",
]

# fmt: off
WIDTH = {0:12.88,192:13.31,283:14.13,339:15.83,377:14.58,464:12.77,579:13.25,777:13.44,
         951:13.17,1015:13.28,1130:13.07,1241:13.21,1398:12.4,1973:12.3,2279:12.42,
         2369:13.04,2446:13.52,2550:12.9,2608:13.36,2794:12.35,2874:12.36,2995:14.04,
         3108:13.2,3274:13.17,3474:12.34,3694:12.93,3800:13.11,4022:13.17,4245:12.48,
         4477:12.81,4585:13.23,4705:12.49,4872:13.2,5113:13.49,5300:12.48,5620:12.24,
         6228:12.72,6473:12.48,6637:14.35,6680:14.5,6732:14.26,6800:13.46,6894:12.58}
KERBS = [
    (322,355,1,1.52),(379,508,-1,1.42),(982,1061,-1,1.69),(1092,1194,1,1.42),
    (1192,1302,-1,1.58),(1306,1427,1,1.44),(2250,2329,-1,1.4),(2342,2410,1,1.46),
    (2417,2514,-1,1.41),(2522,2559,1,1.17),(2583,2637,1,1.4),(2638,2726,-1,1.46),
    (2836,2922,-1,1.39),(2941,3032,1,1.47),(3060,3122,-1,1.34),(3124,3221,1,1.42),
    (3221,3293,-1,1.41),(3296,3375,1,1.39),(3612,3739,1,1.36),(3724,3842,-1,1.34),
    (3845,3939,1,1.39),(3940,4089,-1,1.38),(4075,4200,1,1.42),(4353,4415,-1,1.41),
    (4408,4501,1,1.39),(4514,4613,-1,1.4),(4665,4753,1,1.39),(4811,4856,-1,1.34),
    (4849,4940,1,1.36),(4951,5084,-1,1.41),(5064,5204,1,1.43),(5167,5263,-1,1.41),
    (6089,6189,-1,1.42),(6202,6331,1,1.47),(6411,6462,1,1.28),
    (6589,6659,-1,1.45),(6646,6681,1,1.6),(6697,6738,-1,1.59),(6747,6861,1,1.34),
]
# fmt: on


def fork(k, side):
    return side > 0 and (382 <= k < 430 or 6678 <= k < 6713)


def boards(k, side):
    # Sponsor sequence on the race weekend, including the old downhill straight.
    for end, left, right in [
        (364, "time", "time"),
        (440, "event", "time"),
        (568, "air", "event"),
        (652, "air", "time"),
        (808, "air", "air"),
        (984, "air", "air"),
        (1064, "air", None),
        (1316, "time", None),
        (1492, "drive", None),
        (1572, None, None),
        (1852, None, "sea"),
        (2192, None, None),
        (2276, "tyre", None),
        (2436, "tyre", "tyre"),
        (2520, "computer", "tyre"),
        (2584, "computer", "tyre"),
        (2684, "event", "tyre"),
        (2776, "event", None),
        (2976, "computer", "computer"),
        (3076, "sea", None),
        (3192, None, None),
        (3432, None, "sea"),
        (3756, "sea", "sea"),
        (3832, "sea", "sea"),
        (3936, None, "drive"),
        (4188, "zero", None),
        (4352, "zero", "drive"),
        (4496, "zero", "event"),
        (4548, None, "exchange"),
        (4752, "exchange", "exchange"),
        (4868, "bridge", "exchange"),
        (4928, "ardenne", "exchange"),
        (5164, "ardenne", "ardenne"),
        (5232, "bridge", "ardenne"),
        (5464, "bridge", None),
        (5704, "ardenne", None),
        (5964, None, "ardenne"),
        (6164, None, "energy"),
        (6496, "energy", "energy"),
        (6640, "energy", None),
        (6704, "event", None),
        (6768, "time", None),
        (s.N, "time", "time"),
    ]:
        if k < end:
            return left if side < 0 else right


def apron(r):
    # Independently taper the sealed and grass areas. Keep the edges of
    # the individual gravel polygons found by the cross-section survey.
    # fmt: off
    widths = {
        -1: {0:0,272:0,313:1.8,340:5.4,364:3.3,408:0,540:0,841:0,892:5.5,944:0,
             985:0,1038:2.1,1080:17,1175:24.7,1215:24.8,1305:8.6,1357:2.3,1392:0,
             2259:0,2316:1.58,2350:5.2,2407:28.1,2456:12.2,2498:2.9,2518:0,
             2592:0,2687:1.97,2728:0,2878:0,2926:4.7,2995:10.3,3062:7.3,3139:1,
             3198:5.14,3246:2.7,3325:0,4307:0,4392:2.6,4460:3.21,4552:1.54,
             4612:0,4945:0,4996:2.04,5078:0,5218:1.6,5267:0,6514:0,6570:1.5,
             6643:14.26,6671:24.82,6697:12.4,6716:5.8,6738:3.48,6781:0},
        1:  {0:3.4,267:4.1,315:5.84,340:9.61,382:13.23,446:6.2,984:3.28,1015:2,1053:0,
             1151:0,1193:9.5,1243:13.7,1307:16.6,1369:17.7,1406:10.42,1453:1.72,1496:0,
             2249:0,2331:1.83,2422:2.5,2496:1.41,2573:0,2621:1.31,2662:0,
             2875:0,2932:2.7,2986:3.29,3041:0,3150:1.61,3229:5.59,3301:3.2,3432:1.6,
             3542:0,3673:1.2,3733:3.8,3846:16.24,3978:11.75,4085:5.91,4203:4.5,4256:9.8,
             4322:3.6,4375:0,4517:0,4563:2.1,4656:1.6,4733:2.49,4756:0,4874:1.94,
             4920:0,5696:0,5772:4.16,5945:8.97,6077:5.58,6155:2.7,6267:3.87,
             6388:3.69,6474:0,6626:0,6657:5.67,6692:4.81,6739:6.5,6820:6.1,6887:3.16}
    }
    # fmt: on
    for side in (-1, 1):
        sealed = interpolate(widths[side], s.N)

        def section(k):
            i = k % s.N
            edge = r.limit(i, side)
            far = r.barrier(i, side) + 0.22
            a, b = GRAVEL[side][i]
            if side < 0 and 284 <= i <= 418:
                # The motorcycle and F1 gravel boundaries split near the
                # hairpin. Blend into a continuous bed through the exit.
                a = edge + max(1.61, 3.19 - max(0, i - 334) * 0.129)
                b = a + (far - 0.98 - a) * min(1, (i - 284) / 30, (418 - i) / 27)
            if b - a < 0.08 or side < 0 and 1005 < i < 1404:
                a = b = far
            start = min(far, max(a, edge))
            end = min(far, max(b, start))
            offsets = (edge, min(edge + sealed[i], start), start, end, far)
            return [r.at(k, side * d, -0.009 - 0.068 * (d - edge) / (far - edge)) for d in offsets]

        for k in range(s.N):
            if side > 0 and (382 <= k < 473 or 6678 <= k < 6713):
                continue
            a, b = section(k), section(k + 1)
            for j, m in enumerate((r.pavement, r.grass, r.sand, r.grass)):
                if a[j] == a[j + 1] and b[j] == b[j + 1]:
                    continue
                s.poly([a[j], a[j + 1], b[j + 1], b[j]][::side], m)
    shoulders = s.flush("Grass shoulders, gravel and escape roads")
    shoulders["contact_material"] = r.pavement.name
    shoulders["exposed_surface"] = True


def pit_branches(r, lane):
    for a, b, c, d in [(6678, 6713, 0, 49), (382, 473, 629, 715)]:

        def end(k):
            j = round(c + (k - a) * (d - c) / (b - a))
            delta = (lane(j, 0) - s.line[k]).dot(r.right[k])
            edge = min(delta - 2.9, r.limit(k, 1) - 0.17)
            return [
                r.at(k, edge, -0.031),
                lane(j, -2.78, -0.055),
                lane(j, 2.79, -0.059),
                r.roadside(k, 1, 0.09, -0.093) if delta + 3.1 < r.barrier(k, 1) else lane(j, 3.12, -0.079),
            ]

        for k in range(a, b):
            x, y = end(k), end(k + 1)
            s.poly([x[0], x[1], y[1], y[0]], r.pavement)
            s.poly([x[2], x[3], y[3], y[2]], r.pavement)
    surface = s.flush("Pit road · branch at Bus Stop and return from La Source")
    surface["pit_fork"] = True
    surface["exposed_surface"] = True
    surface["contact_material"] = r.pavement.name
    # The pit wall changes offset along the straight. Bridge to the inner
    # paint line so the working road is continuous as the gap opens.
    for j in range(219, 591):
        k = (j - 327) % s.N
        i = (k + 1) % s.N
        s.poly(
            [
                r.roadside(k, 1, 0.16, -0.074),
                lane(j, -2.94, -0.019),
                lane(j + 1, -2.94, -0.019),
                r.roadside(i, 1, 0.16, -0.074),
            ],
            r.pavement,
        )
        if not 248 <= j < 563:
            continue
        for a, b, h, m in [
            (-2.91, -1.92, 0.009, r.apron),
            (-2.91, -2.73, 0.013, s.white),
            (2.76, 4.9, 0.011, r.apron),
            (4.91, 5.06, 0.014, s.white),
            (5.06, 7.91, 0.008, r.blue),
        ]:
            s.poly([lane(j, a, h), lane(j, b, h), lane(j + 1, b, h), lane(j + 1, a, h)], m)
        if j % 3 == 0:
            s.poly(
                [lane(j, 2.86, 0.022), lane(j, 4.56, 0.022), lane(j + 1, 4.56, 0.022), lane(j + 1, 2.86, 0.022)],
                s.white,
            )
    s.flush("Pit wall · working lane and painted shoulder")

    # Collection area for the safety car and medical team. The hairpin
    # wraps a much tighter radius than the apron behind its divider.
    def island(i):
        sample = 590 + (i - 263) * 39 / 119
        j = int(sample)
        curb = lane(j, -2.77, -0.039).lerp(lane(j + 1, -2.77, -0.039), sample - j)
        return [r.roadside(i, 1, 0.08, -0.13), curb]

    for i in range(263, 382):
        s.poly(island(i) + island(i + 1)[::-1], r.pavement)
    for i in range(568, 637):
        for gap, h, c in [(3.21, 0.014, r.green), (5.1, 0.018, s.white)]:
            w = 1.85 if c == r.green else 0.15
            s.poly([lane(i, gap, h), lane(i, gap + w, h), lane(i + 1, gap + w, h), lane(i + 1, gap, h)], c)
        s.panel(lane(i, 5.26, -0.81), lane(i + 1, 5.26, -0.81), 1.91, s.concrete)
    slab = s.flush("La Source · paved island")
    slab["support_layer"] = "recovery"
    slab["exposed_surface"] = True


def stripes(r, side, runs, colors):
    """Bands on the escape road, defined by the width of each colour at key stations."""
    for (a, *p), (b, *q) in zip(runs, runs[1:]):

        def row(k):
            d = r.limit(k, side)
            points = [d]
            for lo, hi in zip(p, q):
                points.append(min(r.barrier(k, side) - 0.13, points[-1] + lo + (hi - lo) * (k - a) / (b - a)))
            return [r.at(k, side * x, 0.021) for x in points]

        for i in range(a, b):
            x, y = row(i), row(i + 1)
            for j, mat in enumerate(colors):
                if mat and (x[j] != x[j + 1] or y[j] != y[j + 1]):
                    s.poly([x[j], x[j + 1], y[j + 1], y[j]][::side], mat)


def paint(r):
    scarlet = s.mat("Runoff paint · red", "c72b2f", grain=5)
    rose = s.mat("Runoff paint · pink", "fc939a", grain=5)
    black = s.mat("Runoff paint · black", "302f36", grain=6)
    maize = s.mat("Runoff paint · yellow", "f5d12c", grain=6)
    green = s.mat("Runoff paint · green", "00ad6a", grain=6)
    azure = s.mat("Runoff paint · blue", "2370cd", grain=6)

    # The green panels follow the curve above the paved escape area.
    def ad(k, d):
        return r.at(k, -r.limit(k, -1) - d, 0.035)

    for start, end in [(316, 330), (330, 341)]:
        for i in range(start, end):
            r.graphics.quad(
                [ad(i, 1.89), ad(i + 1, 1.89), ad(i + 1, 10.61), ad(i, 10.61)],
                "time",
                (i - start) / (end - start),
                (i + 1 - start) / (end - start),
            )
    stripes(
        r,
        1,
        [
            (319, 1.54, 0.5, 0.39),
            (333, 1.54, 1.21, 1.08),
            (346, 1.54, 1.84, 1.32),
            (354, 1.5, 2.38, 0.15),
            (361, 1.5, 0.11, 0),
        ],
        [None, green, maize],
    )
    # Eau Rouge. On the approach a thin red wedge becomes three red
    # bands separated by grey, then a wide yellow shoulder at the crest.
    stripes(
        r,
        -1,
        [
            (1034, 1.66, 0, 0, 0, 0, 0, 0, 0, 0),
            (1054, 1.64, 0.74, 0.39, 1.95, 0.85, 0.81, 0.14, 1.03, 0.42),
            (1086, 0.14, 2.24, 1.15, 1.73, 1.16, 2.26, 0.79, 2.24, 2.79),
            (1120, 0.12, 1.63, 1.43, 1.38, 1.43, 3.57, 1.02, 2.82, 3.18),
            (1167, 0.11, 1.48, 1.22, 0.76, 1.61, 2.88, 0.96, 2.26, 2.37),
            (1200, 1.2, 0.21, 0.15, 0.71, 1.5, 1.7, 0.43, 1.79, 2.72),
            (1248, 1.65, 0.14, 0, 0, 1.21, 0, 0.42, 0, 1.52),
            (1284, 1.55, 0, 0, 0, 0, 0, 0, 0, 0),
        ],
        [None, black, scarlet, black, scarlet, black, rose, scarlet, maize],
    )
    stripes(
        r,
        1,
        [
            (1176, 1.55, 0, 0, 0, 0, 0),
            (1211, 0.1, 1.66, 4.18, 0, 0, 0.32),
            (1273, 0.1, 2.17, 7.8, 1.82, 1.36, 1.29),
            (1321, 1.57, 1.53, 6.85, 2.6, 1.37, 2.02),
            (1386, 1.43, 1.4, 1.5, 3.6, 0.71, 1.39),
            (1432, 1.2, 0.36, 0, 0.32, 0.16, 0.17),
            (1457, 0.05, 0, 0, 0, 0, 0),
        ],
        [None, green, None, maize, rose, scarlet],
    )
    stripes(
        r,
        -1,
        [
            (6582, 1.4, 0, 0, 0),
            (6635, 1.5, 2.61, 3.22, 1.8),
            (6666, 0.3, 1.12, 8.44, 5.42),
            (6683, 0.2, 0, 8.71, 4.59),
            (6716, 1.6, 0, 2.5, 2.15),
            (6746, 1.3, 0, 0, 0),
        ],
        [None, green, scarlet, maize],
    )
    stripes(r, 1, [(6625, 0, 0), (6659, 1.68, 4.7), (6678, 1.41, 4.13), (6685, 1.5, 0)], [None, azure])
    stripes(
        r,
        1,
        [
            (6745, 1.45, 0, 0),
            (6774, 1.4, 2.65, 1.9),
            (6808, 1.4, 1.18, 2.46),
            (6856, 1.32, 0.97, 0.26),
            (6878, 1.25, 0, 0),
        ],
        [None, green, maize],
    )
    stripes(
        r,
        -1,
        [
            (2925, 0, 0),
            (2960, 0.16, 5.92),
            (3010, 0.17, 6.13),
            (3066, 1.45, 2.87),
            (3114, 1.44, 0.54),
            (3142, 0.1, 0),
        ],
        [None, green],
    )
    stripes(
        r,
        1,
        [
            (5701, 0.14, 0),
            (5772, 0.15, 2.14),
            (5900, 0.16, 2.57),
            (6091, 0.16, 3.7),
            (6191, 0.14, 1.64),
            (6261, 1.56, 1.57),
            (6309, 1.46, 1.97),
            (6408, 0.12, 1.51),
            (6442, 0.12, 0),
        ],
        [None, green],
    )
    for a, b, d, gap, width in [
        (320, 357, 1, 1.54, 1.29),
        (982, 1042, -1, 1.68, 0.99),
        (1252, 1450, -1, 1.53, 0.74),
        (2320, 2368, -1, 1.4, 1.67),
        (2365, 2410, 1, 1.46, 1.14),
        (2592, 2636, 1, 1.4, 1.14),
        (2639, 2717, -1, 1.46, 1.23),
        (2949, 3043, 1, 1.47, 1.16),
        (3291, 3384, 1, 1.38, 0.96),
        (3384, 3510, 1, 0.15, 1.72),
        (3755, 3843, 1, 0.15, 1.44),
        (3853, 3936, 1, 1.41, 1.38),
        (3959, 4082, 1, 0.13, 1.28),
        (4082, 4191, 1, 1.47, 1.57),
        (4584, 4617, -1, 1.41, 1.1),
        (4673, 4754, 1, 1.41, 1.2),
        (4861, 4916, 1, 1.38, 1.96),
        (4951, 5063, -1, 1.46, 1.21),
        (5171, 5254, -1, 1.42, 1.13),
        (6689, 6739, -1, 1.65, 1.06),
    ]:
        r.stripes(a, b, d, width, green, gap)
    s.flush("Race weekend · painted runoff")


def pavement(r):
    s.group("02   /   La Source to the Bus Stop")
    lane = track.service_lane(r, 202, 601, 3.05, depth=11.53, taper=32, grade=(40, 642), markings=(64, 626))
    pit_branches(r, lane)
    apron(r)
    r.kerbs(KERBS, (s.red, r.gold))
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.08, 0.16)
    for a, b in [(0, 403), (462, 6672), (6706, s.N)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.08, 0.16)
    for a, b in [(403, 462), (6672, 6706)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.08, 0.14, period=5, paint=2)
    r.grid(74, 20, pole=1)
    paint(r)
    r.walls(
        fork,
        boards,
        lambda i, side: (
            side < 0
            and not 2980 < i < 3193
            or side > 0
            and (339 < i < 1063 or 1252 < i < 2287 or 2451 < i < 5225 or 5341 < i < 6171 or 6555 < i < 6669)
        ),
    )
    track.barrier_paint(
        r,
        [
            (1034, 1154, -1),
            (1268, 1489, 1),
            (2134, 2240, -1),
            (2761, 2836, 1),
            (3001, 3102, -1),
            (4444, 4551, -1),
            (5062, 5190, -1),
            (5902, 6032, 1),
            (6470, 6511, 1),
        ],
        (s.red, r.gold),
        length=12,
    )
    track.distance_boards(
        r,
        [
            (330, -1, [100, 50]),
            (2357, -1, [150, 100, 50]),
            (2956, -1, [100, 50]),
            (3723, 1, [150, 100, 50]),
            (4421, -1, [100, 50]),
            (4870, -1, [100, 50]),
            (6647, -1, [150, 100, 50]),
            (6647, 1, [100, 50]),
        ],
    )
    r.signs([(1289, -1, "zone"), (6759, -1, "zone")])
    track.facing_rail(
        r,
        [
            (1472, 1567, 1),
            (1676, 2131, -1),
            (1862, 2182, 1),
            (3241, 3553, -1),
            (3970, 4080, 1),
            (5298, 5568, 1),
            (5709, 6104, -1),
        ],
        s.steel,
    )


def finish():
    names = list(zip(s.data["turns"], [f"T{k + 1:02}  {name}" for k, name in enumerate(NAMES)], strict=True))
    views = [
        ("Formula 1 pit straight", s.at(6913, 1.52, 5.89), s.at(82, 2.91, 8.86), 29),
        ("La Source", s.pt(-201, -129, 146), s.pt(-65, -158, 51), 36),
        ("Eau Rouge", s.pt(302, 73, 41), s.pt(464, 247, 39), 43),
        ("Raidillon", s.pt(327, 471, 161), s.pt(469, 298, 40), 34),
        ("Double Gauche", s.pt(493, 982, 199), s.pt(475, 1162, 26), 32),
        ("Ardennes", s.pt(2492, 1056, 2628), s.pt(251, 811, 45), 39),
    ]
    s.finish(views, names, s.native_dir, sun_position=s.pt(335, 288, 516), notes="SPA.md")


track.start_survey("spa", service=(264, 530))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "spa")
road.grass.diffuse_color = s.rgb("608331")
road.sand.diffuse_color = s.rgb("d9b79a")
pavement(road)
venue = Venue(road)
staff = francorchamps.build(venue)
ardennes.build(venue, staff)
road.graphics.flush()
finish()
