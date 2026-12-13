"""Silverstone, British Grand Prix 2024. Stations on Carlos Sainz's 52nd lap."""

# ruff: noqa: E402
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import studio as s
import northants
from events import Venue
from trackside import footing, interpolate

if s.key != "Silverstone":
    raise ValueError("Expected the Silverstone survey")

# fmt: off
WIDTH={0:15.72,264:15.6,421:14.7,591:14.63,752:15.1,835:14,971:13.75,1008:13.6,
       1202:14.04,1342:14.62,1820:14.6,1933:14.1,2083:14.25,2179:14.83,2454:14.15,
       2836:14.27,3023:14,3230:14.02,3530:13.95,3779:13.96,4075:14.1,4311:14.45,
       4895:14.55,5031:14.25,5267:13.8,5403:13.86,5498:14.13,5672:14.76,5758:15.66}
WALL={int(side):dict(enumerate(m["wall"])) for side,m in s.data["margins"].items()}
GRAVEL={int(side):m["gravel"] for side,m in s.data["margins"].items()}
KERBS=[(276,365,-1,1.38),(396,444,1,1.27),(537,672,-1,1.47),
       (772,836,-1,1.35),(847,892,1,1.28),(920,993,1,1.32),(996,1053,-1,1.28),
       (1097,1195,1,1.35),(1208,1266,-1,1.26),(1300,1427,1,1.51),
       (1780,1888,1,1.44),(1906,1978,-1,1.28),(2036,2193,1,1.29),
       (2265,2382,-1,1.42),(2475,2594,1,1.26),(2602,2992,-1,1.26),
       (3030,3094,1,1.28),(3144,3294,-1,1.36),(3425,3512,1,1.36),
       (3547,3622,-1,1.29),(3644,3722,1,1.32),(3780,3872,-1,1.24),
       (3926,4005,1,1.25),(4045,4166,-1,1.3),(4200,4322,1,1.46),
       (4865,4914,-1,1.34),(4950,5040,1,1.33),(5118,5233,-1,1.41),
       (5386,5447,1,1.3),(5452,5475,-1,1.27),(5502,5555,1,1.31),
       (5560,5665,-1,1.38),(5707,5754,1,1.28),(5757,5830,-1,1.39),(0,100,-1,1.39)]
NAMES=["Abbey","Farm Curve","Village","The Loop","Aintree","Brooklands","Luffield","Woodcote",
       "Copse","Maggotts","Maggotts exit","Becketts","Becketts exit","Chapel","Stowe","Vale",
       "Club entry","Club"]
# fmt: on


class Airfield(track.Autodrome):
    def at(self, i, r=0, h=0):
        p = super().at(i, r, h)
        k = i % self.n
        # The outside fence continues south past the national circuit.
        # Radial samples through the chicane would double back over the
        # gravel. Ease from the road normal to monotonic fence stations.
        a, b = 3740, 3875
        if r < -14 and a < k < b:
            v = super().at(a, -self.barrier(a, -1))
            w = super().at(b, -self.barrier(b, -1))
            d = self.barrier(k, -1)
            p.y += (v.y + (w.y - v.y) * (k - a) / (b - a) - super().at(k, -d).y) * min(
                1, (-r - 14) / (d - 14)
            )
        return p


def fork(i, side):
    return side > 0 and (518 <= i < 551 or 5270 <= i < 5312)


def boards(i, d):
    for end, left, right in [
        (316, "air", "air"),
        (564, "air", None),
        (744, None, "exchange"),
        (912, "exchange", None),
        (1180, None, "tyre"),
        (1344, None, "tyre"),
        (1508, "tyre", "tyre"),
        (1592, "tyre", "tyre"),
        (2016, "energy", "energy"),
        (2068, None, "computer"),
        (2236, "computer", None),
        (2368, "computer", "computer"),
        (2508, "city", "drive"),
        (2800, "zero", "zero"),
        (2992, None, "zero"),
        (3236, "strip", "strip"),
        (3372, None, "depot"),
        (3596, "depot", "depot"),
        (3904, "depot", None),
        (4120, "depot", "depot"),
        (4328, "depot", "event"),
        (4456, "depot", "event"),
        (4560, "event", None),
        (5028, "time", "time"),
        (5136, "time", "sales"),
        (5272, None, "sales"),
        (5424, "event", "event"),
        (5552, "air", None),
        (5830, "air", "air"),
    ]:
        if i < end:
            return left if d < 0 else right


def verge(r):
    # Metres paved beyond the white line. Faster layouts leave the GP
    # course at Farm, Maggotts, Chapel and Vale. The old lane at Becketts
    # is separated from the GP kerb by a tapering grass island.
    # fmt: off
    paved={
        -1:{0:3.9,58:4.4,87:0,275:0,345:1.4,413:34,454:33,527:10,566:1.7,679:0,
            788:0,821:9.7,859:25.4,918:4,950:0,1080:0,1114:1.6,1190:0,
            1251:0,1310:4.6,1343:0,1821:0,1905:1.9,1978:2.12,
            2032:5.25,2084:8.75,2132:3.6,2210:0,2251:2.7,2335:3.5,2401:2.3,
            2535:1.4,2589:5.4,2782:4.3,2841:0,2950:0,3024:14.1,3078:24.1,3194:15.9,
            3279:5.4,3331:0,3578:0,3622:1.8,3665:9.2,3697:15.7,3721:10.4,
            3750:2.5,3810:1.3,3862:1.2,3908:6.7,3950:20.3,4012:23.1,4059:13.1,4133:5.8,
            4213:0,4792:0,4898:2.3,4981:14.85,5043:19.7,5116:12.24,
            5203:7.62,5294:1.79,5357:0,5411:6.09,5466:4.9,
            5522:19.2,5568:12.82,5646:4.6,5693:0,5755:4.1},
        1:{0:3,238:2.9,351:3.07,416:9.92,455:3.72,491:0,608:0,658:12.81,741:5.74,
           786:0,806:0,835:1.2,888:2.75,918:0,971:2.1,1004:13.86,1050:9.4,1118:0,1188:0,
           1255:7.3,1361:8.27,1418:3,1447:0,1729:0,1853:2.38,1915:16.12,1999:8.35,2043:1.4,
           2175:0,2293:0,2379:14.33,2478:7,2721:4.83,2871:0,2950:0,3025:1.79,
           3094:0,3613:0,3659:2.1,3696:10.92,3726:2.59,3751:0,3918:0,3986:5.7,
           4059:16.44,4147:5.6,4211:3.2,4310:3.7,4376:0,4869:0,4962:1.31,5017:2.9,
           5061:0,5312:0,5356:0,5410:8.6,5454:4.9,5506:2.16,5553:0,5672:0,5719:1.91,5763:3.5}}
    # fmt: on
    link = interpolate(
        {0: 0, 3700: 0, 3739: 8.8, 3789: 24.7, 3841: 26.1, 3881: 18, 3904: 0}, s.N
    )
    island = interpolate(
        {0: 0, 3700: 0, 3746: 2.22, 3793: 4.81, 3844: 3.18, 3886: 0.71, 3904: 0}, s.N
    )
    for side in (-1, 1):
        width = interpolate(paved[side], s.N)

        def section(j):
            i = j % s.N
            edge = r.limit(i, side)
            outside = r.barrier(i, side) + 0.26
            near, far = GRAVEL[side][i]
            if far - near < 0.04:
                near = far = outside
            start = min(outside, max(near, edge))
            end = min(outside, max(far, start))
            asphalt = min(edge + width[i], start)
            split = asphalt + island[i] if side == -1 else asphalt
            old = split + link[i] if side == -1 else split
            offsets = (
                edge,
                asphalt,
                min(split, start),
                min(old, start),
                start,
                end,
                outside,
            )
            return [
                r.at(j, side * d, -0.008 - 0.074 * (d - edge) / (outside - edge))
                for d in offsets
            ]

        for i in range(s.N):
            if side > 0 and (518 <= i < 605 or 5186 <= i < 5312):
                continue
            a, b = section(i), section(i + 1)
            for j, mat in enumerate(
                (r.pavement, r.grass, r.pavement, r.grass, r.sand, r.grass)
            ):
                if a[j] == a[j + 1] and b[j] == b[j + 1]:
                    continue
                s.poly([a[j], a[j + 1], b[j + 1], b[j]][::side], mat)
    s.flush("Verge and traps")["contact_material"] = r.pavement.name


def branches(r, lane):
    """Paved channel at Vale and Farm. Keep the exit lower until the merge."""
    for a, b, c, d in [(5186, 5312, 0, 128), (518, 605, 982, 1073)]:

        def section(i):
            j = round(c + (i - a) * (d - c) / (b - a))
            # In the overlap keep the inner strip entirely beneath the
            # race surface. At the wall nose the pit is already on the
            # far side of the barrier, so stop the outer apron there.
            delta = (lane(j, 0) - s.line[i]).dot(r.right[i])
            edge = min(r.limit(i, 1) - 0.48, delta - 3.04)
            return [
                r.at(i, edge, -0.032),
                lane(j, -2.87, -0.06),
                lane(j, 3.13, -0.043),
                r.roadside(i, 1, 0.08, -0.103)
                if delta + 3.28 < r.barrier(i, 1)
                else lane(j, 3.25, -0.071),
            ]

        for i in range(a, b):
            x, y = section(i), section(i + 1)
            s.poly([x[0], x[1], y[1], y[0]], r.pavement)
            s.poly(
                [x[2], x[3], y[3], y[2]], r.grass if 5202 <= i < 5312 else r.pavement
            )
    obj = s.flush("International pit forks")
    obj["contact_material"] = r.pavement.name
    obj["pit_fork"] = True

    for i in range(397, 856):
        for a, b, h, m in [
            (-6.7, -3.46, -0.079, r.pavement),
            (-4.6, -2.02, 0.013, r.maroon),
            (-4.77, -4.61, 0.018, s.white),
            (3.31, 4.74, 0.011, r.maroon),
            (4.74, 4.92, 0.023, s.white),
        ]:
            s.poly(
                [lane(i, a, h), lane(i, b, h), lane(i + 1, b, h), lane(i + 1, a, h)], m
            )
    for i in (363, 854):
        s.poly(
            [
                lane(i, -3.1, 0.038),
                lane(i, 4.9, 0.038),
                lane(i + 1, 4.9, 0.038),
                lane(i + 1, -3.1, 0.038),
            ],
            s.white,
        )
    s.flush("Garage markings")


def retaining_wall(r):
    """Hamilton Straight runs above the pits on a concrete retaining wall."""
    feet = []
    previous = None
    for j in range(519):
        top = r.roadside(j, 1, 0.398, -0.676)
        base = top.copy()
        base.z = r.floor(base) - 0.117
        feet.append(base)
        if j:
            s.poly([feet[j - 1], base, top, previous], s.concrete)
        previous = top
    footing(s.flush("Abbey · pit retaining wall"), "retaining wall toe", feet)
    # Slab below the timing desks and a separate low return visible from the pits.
    for i in range(-21, 246):

        def cross(j):
            return [
                r.roadside(j, 1, 0.39, -0.041),
                r.roadside(j, 1, 3.46, -0.041),
                r.roadside(j, 1, 3.46, -0.34),
                r.roadside(j, 1, 0.39, -0.34),
            ]

        a, b = cross(i), cross(i + 1)
        for k in range(3):
            s.poly([a[k], a[k + 1], b[k + 1], b[k]], s.concrete)
        if i % 4 == 0:
            s.rod(
                r.roadside(i, 1, 0.41, -1.12),
                r.roadside(i, 1, 3.3, -0.17),
                0.13,
                s.steel,
                5,
            )
    s.flush("Pit wall · timing platform")


def paint(r):
    orange = s.mat("Apex · vermilion", "fa3d0c", grain=4.6)
    crimson = s.mat("Runoff paint", "91163e", grain=4)
    # Along Wellington the strip of painted turf follows the outer wall,
    # leaving a wedge of unpainted grass beside the braking kerb.
    emerald = s.mat("Wellington · painted grass", "00bb66", grain=4)
    for i in range(1653, 1890):

        def turf(j):
            w = max(0, min(3.45, r.barrier(j, 1) - r.limit(j, 1) - 3.8))
            return [r.roadside(j, 1, -gap, 0.021) for gap in (w + 0.43, 0.43)]

        s.poly(turf(i) + turf(i + 1)[::-1], emerald if (i - 1653) % 34 < 19 else r.blue)
    for a, b, d, gap, w, m in [
        (0, 86, -1, 1.41, 2.42, r.green),
        (354, 480, -1, 1.41, 8.6, crimson),
        (391, 456, 1, 1.34, 3.52, crimson),
        (544, 588, -1, 1.47, 1.67, r.green),
        (822, 898, -1, 1.42, 1.61, r.blue),
        (1300, 1427, 1, 1.52, 1.65, r.green),
        (2039, 2147, 1, 1.29, 0.65, orange),
        (2057, 2121, -1, 1.51, 2.46, r.blue),
        (2264, 2387, -1, 1.45, 2.1, r.green),
        (2602, 2914, -1, 1.27, 1.97, r.green),
        (2602, 2891, -1, 3.24, 3.9, r.blue),
        (3144, 3308, -1, 1.41, 2.7, r.green),
        (3543, 3623, -1, 1.3, 1.18, crimson),
        (4041, 4178, -1, 1.38, 0.99, r.green),
        (4201, 4322, 1, 1.46, 1.77, r.green),
        (5117, 5226, -1, 1.42, 1.67, r.green),
        (5561, 5665, -1, 1.42, 2.1, r.green),
        (5757, s.N, -1, 1.4, 2.42, r.green),
    ]:
        r.stripes(a, b, d, w, m, gap)
    for start, end, side in [
        (0, 66, -1),
        (5773, s.N, -1),
        (2602, 2804, -1),
        (5117, 5227, -1),
    ]:
        r.stripes(start, end, side, 0.14, r.blue, 0, 0.069)
    for a, b, d in [
        (402, 431, 1),
        (855, 874, 1),
        (1000, 1024, -1),
        (1220, 1246, -1),
        (1927, 1951, -1),
        (3041, 3072, 1),
        (3558, 3602, -1),
        (3653, 3702, 1),
        (3941, 3989, 1),
        (4956, 5021, 1),
        (5456, 5474, -1),
        (5511, 5546, 1),
        (5711, 5741, 1),
    ]:
        for k in range(a, b):

            def raised(j):
                h = 0.14 * min(1, (j - a) / 3, (b - j) / 3)
                return [
                    r.at(j, d * (r.limit(j, d) + gap), z)
                    for gap, z in [(1.07, 0.039), (1.5, h + 0.034), (1.79, 0.012)]
                ]

            x, y = raised(k), raised(k + 1)
            for n in range(2):
                s.poly([x[n], x[n + 1], y[n + 1], y[n]][::d], orange)
    # The pit entry hatched gore and emergency access marks across Abbey.
    for start, end, d, gap, w in [
        (403, 437, 1, 2.36, 3.27),
        (3640, 3667, 1, 2.05, 3.44),
        (5218, 5251, 1, 1.92, 1.88),
    ]:
        for i in range(start, end, 4):

            def tick(j, k):
                return r.at(j, d * (r.limit(j, d) + gap + w * k), 0.043)

            s.poly(
                [tick(i, 0), tick(i + 1, 0), tick(i + 3, 1), tick(i + 2, 1)][::d],
                s.white,
            )
    s.flush("Apex ridges and escape markings")


def pavement(r):
    s.group("02   /   Grand Prix circuit and pit bypass")
    lane = track.service_lane(
        r, 369, 874, width=3.5, depth=12.6, grade=(66, 1028), markings=(18, 1059)
    )
    verge(r)
    branches(r, lane)
    r.kerbs(KERBS, (s.white, s.black))
    r.marking(0, s.N, lambda j: -r.limit(j, -1) + 0.09, 0.16)
    for a, b in [(0, 539), (577, 5200), (5235, s.N)]:
        r.marking(a, b, lambda j: r.limit(j, 1) - 0.09, 0.16)
    r.marking(5182, 5235, lambda j: r.limit(j, 1) - 0.09, 0.14, period=6, paint=3)
    r.marking(537, 586, lambda j: r.limit(j, 1) - 0.09, 0.14, period=6, paint=3)
    r.grid(85, 20)
    paint(r)
    r.walls(
        fork,
        boards,
        lambda i, d: (
            (
                d < 0
                and (
                    i < 960
                    or 1816 < i < 3620
                    or 3660 < i < 4188
                    or 4708 < i < 5100
                    or i > 5302
                )
            )
            or (
                d > 0
                and (
                    540 < i < 2416
                    or 3191 < i < 3950
                    or 4250 < i < 4700
                    or 5437 < i < 5652
                )
            )
        ),
    )
    retaining_wall(r)
    track.distance_boards(
        r,
        [
            (398, -1, [150, 100, 50]),
            (829, -1, [150, 100, 50]),
            (988, 1, [50]),
            (1917, 1, [150, 100, 50]),
            (3025, -1, [150, 100, 50]),
            (3634, 1, [100, 50]),
            (4943, -1, [150, 100, 50]),
            (5446, 1, [150, 100, 50]),
        ],
    )
    r.signs([(1228, 1, "zone"), (4126, -1, "zone")])
    track.facing_rail(
        r,
        [
            (389, 509, 1),
            (913, 1169, 1),
            (1294, 1518, 1),
            (1647, 1872, 1),
            (2963, 3144, 1),
            (3318, 3560, 1),
            (4213, 4387, -1),
            (4481, 4777, -1),
        ],
        s.steel,
    )


def finish():
    names = list(
        zip(
            s.data["turns"],
            [f"T{k + 1:02}  {name}" for k, name in enumerate(NAMES)],
            strict=True,
        )
    )
    views = [
        ("Hamilton Straight", s.at(5781, 1.8, 6.4), s.at(88, 6.4, 9.9), 29),
        ("The Wing", s.pt(-670, 1362, 92), s.pt(-453, 1131, 14), 38),
        ("Village and the Loop", s.pt(-24, 571, 121), s.pt(162, 764, 7), 39),
        ("National Straight", s.pt(-98, -121, 82), s.pt(93, 21, 16), 34),
        ("Maggotts and Becketts", s.pt(521, 1000, 121), s.pt(372, 710, 11), 40),
        ("Silverstone", s.pt(1117, 841, 2013), s.pt(-88, 819, 7), 38),
    ]
    s.finish(
        views,
        names,
        s.native_dir,
        sun_position=s.pt(-324, 288, 572),
        notes="SILVERSTONE.md",
        clouds=True,
    )


track.start_survey("silverstone", service=(510, 769))
floor = track.landscape(WALL)
road = Airfield(WIDTH, WALL, floor, "silverstone")
road.grass.diffuse_color = s.rgb("67823a")
road.sand.diffuse_color = s.rgb("c48d61")
pavement(road)
venue = Venue(road)
northants.build(venue)
road.graphics.flush()
finish()
