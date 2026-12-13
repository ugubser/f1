"""The figure eight at Suzuka Circuit, April 2024."""

# ruff: noqa: E402
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import mie
import studio as s
from events import Venue

if s.key != "Suzuka":
    raise ValueError("Expected the Suzuka study")

# Control points in metres along the measured lap. Negative is the driver's left.
# fmt: off
WIDTH = {0:15.1,300:15,545:14.6,805:13.2,1020:13,1510:13.3,1970:13.6,2250:12.7,
         2450:12.6,2700:13,2860:14.2,2925:13.2,3425:13.2,3830:13.6,4230:13.4,4720:13.2,
         5030:14.5,5250:14,5360:13,5450:13.1,5580:14}
WALL = {
    -1:{0:12.7,265:12.8,395:12,568:13,610:16,687:33,750:43,809:41,860:33,920:19,
        1024:16,1090:14,1130:18,1210:33,1270:27,1330:16,1390:13,1480:20,1540:22,1610:16,
        1690:15,1780:12.1,1890:11.8,2020:12.5,2130:14,2228:24,2310:37,2360:43,2420:46,
        2455:27,2480:12,2490:10,2525:10,2600:12,2700:14,2770:19,2840:15.8,2880:12,
        2930:11.7,3030:12,3180:12.8,3400:12.6,3650:14,3730:14,3810:12,3890:14,3970:15,
        4050:14,4160:11.3,4530:11.5,4730:12,4830:10,4898:10,4980:14,5100:15,5260:14,5320:15.3,
        5367:26,5416:20,5460:14.2,5520:16.4,5610:16.1,5695:14},
     1:{0:9.2,260:9.1,325:9,350:9,487:15,580:22,640:15,710:11.7,815:12.8,921:18,1030:24,
        1070:27,1140:21,1220:13,1285:17,1360:23,1420:23,1500:14,1610:14,1720:21,1820:25,1930:18,
        2050:13,2130:13,2230:11.3,2320:16.4,2390:12.8,2444:12,2490:10,2529:10,2650:12,2730:10.9,
        2780:14,2840:19,2870:24.1,2904:22.6,2950:17.8,3030:15.5,3110:14,3300:11.7,3470:14.6,3600:19,
        3700:22,3776:30,3840:38,3900:44,3980:40,4070:21,4160:11.6,4380:12,4570:11.3,4814:10.5,
        4890:10.5,4980:29,5030:42,5120:39,5210:20,5280:15,5340:14,5400:20,5440:25,5503:17,
        5550:12.2,5582:9.3,5602:8.4,5708:8.9},
}
KERBS = [(631,704,1,1.1),(756,868,1,1.36),(904,1025,-1,1.48),(1050,1130,-1,1.42),
         (1186,1262,1,1.38),(1331,1402,-1,1.36),(1485,1567,1,1.38),(1621,1742,-1,1.44),(1901,2043,1,1.46),
         (2198,2259,1,1.38),(2275,2378,-1,1.44),(2406,2463,1,1.42),(2460,2508,-1,1.46),
         (2723,2810,1,1.35),(2842,2936,-1,1.35),(2957,3054,1,1.41),(3091,3156,1,1.42),
         (3480,3606,1,1.46),(3733,3800,-1,1.39),(3814,3880,1,1.4),(3884,3963,-1,1.39),
         (3975,4100,1,1.45),(4908,4998,-1,1.36),(5005,5128,1,1.46),(5310,5375,1,1.46),
         (5401,5450,-1,1.48),(5455,5520,1,1.46),(5590,5650,1,1.37)]
GREEN = [(914,1013,-1,2.3),(1910,2010,1,2.1),(2286,2374,-1,2.06),(2462,2508,-1,2.12),
         (2962,3038,1,1.55),(3735,3818,1,3.1),(3818,3880,1,4.62),(3880,3984,1,3.1),(3985,4092,1,2.64),(4992,5178,1,2.67),
         (5326,5375,1,2.71),(5407,5448,-1,2.62),(5460,5514,1,2.26)]
GRAVEL = {-1:[(620,891),(1139,1296),(1450,1580),(2175,2455),(2750,2809),(5331,5411)],
           1:[(999,1140),(1300,1430),(1687,1896),(2826,2930),(3688,4038),(4982,5188),(5382,5494)]}
NAMES = ["First Curve", "First Curve exit", "S Curves", "S Curves", "S Curves", "Reverse Bank",
         "Dunlop", "Degner 1", "Degner 2", "Hairpin approach", "Hairpin", "200R",
         "Spoon entrance", "Spoon exit", "130R", "Casio Triangle", "Casio Triangle exit", "Final Curve"]
# fmt: on


def opening(i, d):
    return d > 0 and (349 <= i < 518 or 5505 <= i < 5584)


def branding(i, d):
    if i < 339 or i > 5683:
        return "sea"
    if 639 < i < 1845:
        return "energy" if not (d < 0 and 1150 < i < 1665) else None
    if 1944 < i < 2297:
        return "computer"
    if 2314 < i < 2718:
        return "air"
    if 2720 < i < 3140:
        return "zero" if i < 3080 else "drive"
    if 3550 < i < 4070 and d > 0 or 4070 <= i < 4373 and d < 0 or 4725 < i < 4940:
        return "time"
    if 4940 <= i < 5142:
        return None
    if 5142 <= i < 5534:
        return "bridge" if 5260 < i < 5460 and i // 12 % 2 else "tyre"
    return None


def roadbed(r):
    s.group("02   /   Main course and pit lane")
    lane = track.service_lane(r, 164, 600)

    def verge(i, d):
        if opening(i, d):
            return []
        if d == 1 and (i > 5580 or i < 351) or 4825 < i < 4900:
            return [(0, 1, r.pavement)]
        if any(a < i < b for a, b in GRAVEL[d]):
            wide = 3750 < i < 4050 or 4940 < i < 5510 or i < 1000
            return [
                (0, 0.12, r.apron if wide else r.grass),
                (0.12, 0.47, r.pavement if wide else r.sand),
                (0.47, 0.91, r.sand),
                (0.91, 1, r.grass),
            ]
        return [(0, 1, r.grass)]

    r.verge(verge)
    track.curbs(r, KERBS, GREEN, 267)
    r.marking(354, 505, lambda i: r.limit(i, 1) - 1.5, 0.14)
    r.marking(5460, 5570, lambda i: r.limit(i, 1) - 2.65, 0.15, period=6, paint=3)
    r.marking(5568, 5597, lambda i: r.limit(i, 1) - 2.65 * (5597 - i) / 29, 0.15)
    r.stripes(643, 796, -1, 4.4, r.green)
    r.stripes(1185, 1263, 1, 0.64, r.green, 1.38)
    r.stripes(1621, 1740, -1, 1.46, r.green, 1.44)
    r.stripes(2420, 2462, 1, 1.95, r.green, 1.45)
    r.stripes(4870, 4992, 1, 2.67, r.green, 0)
    for a, b, side in [
        (901, 1015, -1),
        (2275, 2377, -1),
        (3813, 3884, 1),
        (3975, 4092, 1),
    ]:
        for i in range(a, b, 3):
            x = side * (r.limit(i, side) + 1.6)
            s.poly(
                [
                    r.at(i, x, 0.027),
                    r.at(i + 1, x + side * 1.21, 0.027),
                    r.at(i + 2, x, 0.027),
                ][::side],
                s.white,
            )
    # Straight edges at Spoon expand into a broad turquoise exit apron.
    for i in range(3820, 3980):
        gap = (4.62 if i < 3880 else 3.1) + 1.45
        reach = min(10.3, (i - 3819) * 0.28, (3980 - i) * 0.32)
        r.stripes(i, i + 1, 1, reach, r.green, gap)
    s.flush("Spoon and the Esses · green combs")
    r.link(5505, 5584, 1, lambda i: lane(max(0, i - 5508), -2.5, -0.021))
    r.link(349, 518, 1, lambda i: lane(min(len(s.data["pit"]) - 1, i + 257), -2.5, -0.021))
    s.flush("Service entries")["contact_material"] = r.pavement.name
    r.walls(
        opening,
        branding,
        lambda i, d: (
            not (
                2482 < i < 2533
                or 4816 <= i <= 4914
                or d > 0
                and (i < 352 or i > 5535)
                or d < 0
                and 665 < i < 1060
                or 2340 < i < 2480
                or 2825 < i < 2900
                or 4110 < i < 4325
            )
        ),
    )
    track.barrier_paint(
        r,
        [
            (1155, 1665, -1),
            (1846, 1943, 1),
            (1846, 1943, -1),
            (3162, 3470, -1),
            (4050, 4102, -1),
            (5535, 5680, -1),
        ],
        [s.red, s.white, r.green, s.white],
    )
    track.distance_boards(
        r,
        [
            (620, -1, [150, 100, 50]),
            (2212, 1, [150, 100, 50]),
            (2845, 1, [100, 50]),
            (3752, 1, [100, 50]),
            (4942, 1, [100, 50]),
            (5305, -1, [150, 100, 50]),
        ],
    )


def finish():
    markers = list(
        zip(
            s.data["turns"],
            [f"T{j + 1:02}  {x}" for j, x in enumerate(NAMES)],
            strict=True,
        )
    )
    views = [
        ("Grandstand V", s.at(5737, -2, 6.1), s.at(198, -4, 9.2), 30),
        ("Circuit Wheel", s.at(5435, -2, 10.3), s.pt(-129, -295, 49), 40),
        ("The Esses", s.pt(-293, 386, 159), s.pt(-28, 236, 9), 32),
        ("Grade separation", s.pt(-1001, 6, 88), s.pt(-884, -71, 29), 36),
        ("Spoon exit", s.pt(-1691, -328, 77), s.at(3910, 0, 2), 34),
        ("Suzuka Circuit", s.pt(-675, 1050, 1580), s.pt(-675, -75, 18), 29),
    ]
    s.finish(
        views,
        markers,
        s.native_dir,
        sun_position=s.pt(-428, 249, 537),
        notes="SUZUKA.md",
    )


track.start_survey("suzuka", service=(215, 560))
floor = track.landscape()
road = track.Autodrome(WIDTH, WALL, floor, "suzuka")
road.grass.diffuse_color = s.rgb("697442")
roadbed(road)
venue = Venue(road)
mie.overpass(venue)
mie.grandstand(venue)
staff = mie.pits(venue)
mie.wheel(venue)
mie.rides(venue)
mie.banks(venue)
mie.signals(venue, staff)
mie.hills(venue)
road.graphics.flush()
finish()
