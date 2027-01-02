"""Shanghai International Circuit, April 2024, with a second measured 2026 line."""

# ruff: noqa: E402
from pathlib import Path
import sys
import json

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import studio as s
from autodrome import Autodrome, landscape, survey_variant
from events import Venue
import jiading

if s.key != "Shanghai":
    raise ValueError("Expected the Shanghai study")

# Control points refer to the measured 2024 lap. Negative = left of the car.
# fmt: off
WIDTH = {0:17.3,305:17.5,415:16.3,510:15,740:13.5,940:14,1360:14.8,1660:14.8,2270:14,2720:13.9,3320:15,3650:14,4470:14.6,4640:17,4820:15,5110:16,5230:17.4}
WALL = {
    -1:{0:16.6,135:13.4,254:11.7,332:11.7,400:16.6,466:22.4,490:32,526:54,606:58,668:52,722:37,765:16,823:13,883:15,928:23,1005:21,
        1078:18,1166:21,1263:24,1355:20,1428:25,1478:50,1526:65,1554:49,1593:29,1660:17.1,1810:17.1,
        1924:14.8,2004:13.7,2088:23,2154:35,2220:44,2305:55,2380:27,2438:14,2496:15,2580:17,2630:15,
        2692:16,2840:16,2943:13,3030:14,3084:17,3127:36,3170:42,3222:46,3320:60,3384:58,3431:37,3475:24,
        3565:17,3661:14,3948:13,4190:12,4396:13,4520:13,4616:12.5,4654:12.8,4672:14,4685:23,4697:67,4715:62,4728:40,4747:26,4783:17,
        4848:14.8,4994:15.5,5049:15,5095:20,5188:21,5300:18.6},
    1:{0:9,170:13,302:18,375:20,420:19,515:17,650:17,720:15,755:16,809:19,855:18,891:16,971:36,1024:38,1108:29,1165:18,
       1265:14,1337:18,1417:16,1515:13.3,1544:15.1,1620:19,1780:16,1866:17,1944:29,1991:38,2050:34,2117:25,
       2198:15.1,2274:16,2355:13.5,2424:25,2470:37,2540:36,2599:43,2652:32,2756:23,2880:17,2954:23,
       3001:32,3042:52,3078:28,3133:14,3201:18,3293:18,3380:23,3501:23,3690:17,3920:16,4185:18,4368:19,
       4532:17,4601:18,4669:12.4,4699:9.8,4720:14.2,4783:16,4945:16,5032:18,5074:28,5140:56,5217:36,5290:10,5332:8}
}
KERBS=[
 (315,455,-1,1.65),(451,642,1,1.28),(652,742,1,1.34),(786,867,-1,1.36),(887,973,1,1.58),(955,1010,-1,1.23),
 (1081,1296,1,1.26),(1342,1499,-1,1.54),(1498,1556,1,1.36),(1558,1658,-1,1.57),
 (1765,1885,1,1.43),(1919,2056,-1,1.35),(2087,2171,1,1.33),(2180,2337,1,1.42),
 (2345,2425,-1,1.47),(2426,2480,-1,1.42),(2476,2546,1,1.45),(2544,2605,-1,1.38),(2618,2822,1,1.46),
 (2918,3034,1,1.55),(3028,3087,-1,1.46),(3093,3165,1,1.43),(3205,3422,1,1.45),(3392,3569,-1,1.62),
 (4513,4681,-1,1.49),(4678,4724,1,1.22),(4738,4837,-1,1.46),(4966,5024,1,1.46),(5043,5094,-1,1.52),(5103,5207,1,1.44)
]
GRAVEL = {-1:[(479,587),(1002,1120),(1380,1464),(1622,1673),(2223,2306),(3147,3438),(4721,4785)],
           1:[(946,1164),(1918,2051),(2380,2448),(2910,3001)]}
RUNOFF = {-1:[(475,673),(1554,1630),(2086,2267),(2321,2426),(3099,3214),(3413,3698),(4613,4738)],
           1:[(458,485),(809,952),(1324,1471),(1928,2116),(2412,2692),(2902,3096),(3199,3374),(4709,4755)]}
SIGNS = [(312,1,'distance'),(362,1,'hundred'),(413,1,'fifty'),(1373,-1,'distance'),(1424,-1,'hundred'),(1474,-1,'fifty'),
         (2898,1,'distance'),(2948,1,'hundred'),(2998,1,'fifty'),(4505,-1,'distance'),(4555,-1,'hundred'),(4605,-1,'fifty'),
         (4944,1,'hundred'),(4993,1,'fifty')]
NAMES = ["Screw entrance", "Crest", "Switchback", "Descent", "North kink", "Hairpin", "Long left",
         "Infield", "Chicane", "Short straight", "Braking zone", "Climb", "Banked exit", "Hairpin", "Return", "Pit entry"]
# fmt: on


def branding(i, d):
    if 465 < i < 643 and d > 0:
        return "computer"
    if 2981 < i < 3140 and d > 0:
        return "event"
    if i < 506 or i > 5085:
        return "computer"
    if 762 <= i < 926 and d == 1 or 2325 <= i < 2580 and d == 1:
        return "event"
    for stop, tile in [
        (1534, "time"),
        (1818, "air"),
        (2214, "energy"),
        (2616, "sea"),
        (3422, "tyre"),
        (3650, "depot"),
        (3900, None),
        (4184, "depot"),
        (4300, None),
        (4698, "depot"),
        (5066, "zero"),
    ]:
        if i < stop:
            return tile
    return "event"


def opening(i, d):
    return d > 0 and (5011 <= i < 5164 or 342 <= i < 471 or 4680 <= i < 4754)


def roadbed(r):
    s.group("02   /   Two surveys · circuit and pit lane")
    pit = [s.pt(*p) for p in s.data["pit"]]
    s.scene["pit_line"] = [v for p in pit for v in (p.x, p.z, -p.y)]
    lane = r.asphalt(pit, 3.52)
    # Save the installed deck before clipping the verge against the pit
    # separator. Drive checks the asphalt and the final wall independently.
    r.deck_edges = [
        [r.at(i, side * r.limit(i, side)) for side in (-1, 1)] for i in range(s.N)
    ]

    # The temporary separator follows the actual pit road rather than the
    # shifting driving line. The wider rear apron is also used for service.
    for i in range(-98, 343):
        k = i % s.N
        dx = (r.at(i) - r.at(0)).dot(s.V((-0.2257, 0.9742, 0)))
        r.wall[1][k] = max(6.22, 5.86 - dx)
        r.edge[1][k] = min(r.wall[1][k] - 0.35, r.edge[1][k])

    # The outside wall runs parallel to A, even where the recorded line
    # drifts towards the left-hand kerb at the end of the straight.
    for i in range(-99, 406):
        k = i % s.N
        offset = (r.at(i) - jiading.ORIGIN).dot(jiading.V)
        weight = max(0.0, min(1.0, (i + 99) / 32, (406 - i) / 72))
        width = max(r.limit(i, -1) + 1.46, 18.73 + offset)
        r.wall[-1][k] += weight * (width - r.wall[-1][k])

    def verge(i, d):
        if opening(i, d):
            return []
        if d == 1 and (i > 5120 or i < 364):
            return [(0, 1, r.pavement)]
        sand = any(a <= i < b for a, b in GRAVEL[d])
        paint = any(a <= i < b for a, b in RUNOFF[d])
        if paint:
            if 4510 < i < 4788:
                return [
                    (0, 0.21, r.apron),
                    (0.21, 0.29, r.blue),
                    (0.29, 0.7, r.pavement),
                    (0.7, 0.91, r.sand),
                    (0.91, 1, r.grass),
                ]
            return [
                (0, 0.19, r.apron),
                (0.19, 0.53, r.pavement),
                (0.53, 0.91, r.sand if sand else r.grass),
                (0.91, 1, r.grass),
            ]
        if sand:
            return [(0, 0.2, r.grass), (0.2, 0.91, r.sand), (0.91, 1, r.grass)]
        return [(0, 1, r.grass)]

    r.verge(verge)
    r.kerbs(KERBS, (s.white, s.red))
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.09, 0.158)
    r.marking(0, s.N, lambda i: r.limit(i, 1) - 0.09, 0.158)
    r.marking(5220, 5786, lambda i: r.limit(i, 1) - 1.41, 0.143)
    for i, j, d, k, m in [
        (421, 588, 1, 1.37, r.apron),
        (774, 898, -1, 1.27, r.apron),
        (1610, 1675, -1, 2.0, r.apron),
        (2361, 2422, -1, 2.13, r.olive),
        (2608, 2788, 1, 2.5, r.pavement),
        (3383, 3677, -1, 4.2, r.apron),
        (4737, 4850, -1, 3.25, r.apron),
        (5101, 5216, 1, 1.48, r.maroon),
    ]:
        r.stripes(i, j, d, k, m, 1.44)
    r.marking(4928, 5048, lambda i: r.limit(i, 1) - 2.47, 0.17, period=6, paint=3, level=0.026)
    r.marking(4918, 4945, lambda i: r.limit(i, 1) - 2.56 * (i - 4918) / 27, 0.14, level=0.026)
    s.flush("White lines and painted escape roads")
    r.grid(145, 20)
    for i in range(346, 737):
        # Wide garage apron, tapered to the lane at each end.
        def strip(j):
            w = 3.43 + 13.0 * min(1, (j - 346) / 34, (737 - j) / 25)
            return [lane(j, 3.45, -0.006), lane(j, w, -0.016)]

        s.poly(strip(i) + strip(i + 1)[::-1], r.pavement)
    s.flush("Service apron")["contact_material"] = r.pavement.name
    for i in range(18, len(pit) - 2):
        for u in (2.52, -1.79):
            s.poly(
                [lane(i, u, 0.021), lane(i, u + 0.14, 0.021), lane(i + 1, u + 0.14, 0.021), lane(i + 1, u, 0.021)],
                s.white,
            )
    s.flush("Pit separators")
    r.link(5011, 5105, 1, lambda i: lane(min(103, max(0, i - 5034)), -2.65, -0.025))
    r.link(5105, 5164, 1, lambda i: lane(71 + int((i - 5105) * 1.84), -2.9, -0.025))
    r.link(342, 451, 1, lambda i: lane(min(len(pit) - 1, i + 404), -2.03, -0.021))
    s.flush("Service entries")["contact_material"] = r.pavement.name
    r.walls(
        opening,
        branding,
        lambda i, d: not (d > 0 and (i < 356 or i > 5031) or 780 < i < 900 or 584 < i < 756 and d > 0),
    )
    r.signs(SIGNS)
    for k in range(15, 342, 12):
        a = r.roadside(k, -1, -0.23, 1.6)
        s.box(a, 0.5, 0.055, 0.81, s.black, s.heading(k))
    s.flush("Grid signal beacons")


def finish():
    markers = list(zip(s.data["turns"], [f"T{j + 1:02}  {x}" for j, x in enumerate(NAMES)], strict=True))
    survey_variant(s.data["variant"], [x[1] for x in markers])
    views = [
        ("Across the grid", s.at(5195, -3, 5.64), s.at(36, -2, 16.7), 31),
        ("First complex", s.pt(-386, 158, 173), s.pt(-87, -76, 1), 35),
        ("Team pavilions", s.pt(373, -330, 90), s.pt(211, -115, 11), 32),
        ("Anting", s.pt(266, -794, 63), s.pt(105, -904, 1), 29),
        ("Lotus terraces", s.at(4348, -3.8, 5.4), s.at(4552, 2, 13.8), 33),
        ("Shanghai International Circuit", s.pt(205, 681, 1120), s.pt(368, -300, 0), 33),
    ]
    s.finish(views, markers, s.native_dir, sun_position=s.pt(-440, 356, 510), notes="SHANGHAI.md")


survey = json.loads((s.out / "survey.json").read_text())
s.scene["venue"] = "shanghai"
s.scene["offset"] = survey["offset"]
s.scene["fit"] = survey["fit"]
s.scene["samples"] = s.N
s.scene["passing_width"] = 4.6
s.scene["service_offsets"] = [2.65, 4.8]
s.scene["service_bounds"] = [391, 710]
floor = landscape()
road = Autodrome(WIDTH, WALL, floor, "shanghai")
roadbed(road)
venue = Venue(road)
jiading.stand_a(venue)
staff = jiading.paddock(venue)
jiading.terraces(venue)
jiading.fan_curve(venue)
jiading.anting(venue)
jiading.skyline(venue)
jiading.signals(venue, staff)
jiading.trees(venue)
road.graphics.flush()
finish()
