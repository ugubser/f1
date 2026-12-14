"""Circuit Zandvoort · the banked 2024 Dutch Grand Prix through the dunes."""

import sys
from bisect import bisect_left
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import pitgebouw
import dunes
import studio as s
from events import Venue
from trackside import interpolate

if s.key != "Zandvoort":
    raise ValueError("Expected the Dutch Grand Prix")

WALL = {int(side): dict(enumerate(m["wall"])) for side, m in s.data["margins"].items()}
GRAVEL = {int(side): m["gravel"] for side, m in s.data["margins"].items()}
CORNERS = [
    "T01   Tarzan",
    "T02   Gerlach",
    "T03   Hugenholtz",
    "T04   Climb",
    "T05   Dune dip",
    "T06   Slotemaker",
    "T07   Scheivlak",
    "T08   Masters",
    "T09   Bocht 9",
    "T10   Bocht 10",
    "T11   Hans Ernst",
    "T12   Arena",
    "T13   Kumho",
    "T14   Arie Luyendyk",
]

# Local widths and sealed verge widths around the reference path, in metres.
# fmt: off
WIDTH = {
    0: 13.9, 167: 14.1, 226: 13.65, 276: 15.68, 333: 14.73, 383: 13.17,
    431: 13.61, 576: 12.38, 641: 12.6, 725: 14.2, 764: 14.71, 805: 14.52,
    857: 12.85, 1087: 12.35, 1167: 12.52, 1259: 12.27, 1337: 12.65,
    1444: 12.27, 1557: 12.4, 1631: 12.83, 1775: 12.53, 1901: 12.48,
    1958: 13.47, 2048: 12.86, 2193: 13.35, 2303: 12.5, 2414: 13.46,
    2522: 12.63, 2614: 12.26, 2901: 12.34, 2984: 13.21, 3034: 14.43,
    3094: 13.57, 3158: 12.56, 3294: 12.45, 3405: 13.24, 3465: 12.73,
    3545: 12.57, 3683: 12.64, 3766: 12.26, 3878: 13.67, 3966: 14.16,
    4052: 14.38, 4186: 14.03,
}
KERBS = [
    (246, 277, -1, 1.04), (366, 449, -1, 1.64),
    (536, 590, -1, 1.21), (611, 663, 1, 1.27), (626, 712, -1, 1.18),
    (724, 806, -1, 1.16), (823, 885, 1, 1.54),
    (1239, 1284, 1, 1.06), (1309, 1370, 1, 1.22), (1452, 1528, -1, 1.22),
    (1610, 1699, 1, 1.13), (1736, 1832, -1, 1.86), (1841, 1890, -1, 1.17),
    (1932, 1992, 1, 1.2), (2011, 2147, -1, 1.72), (2152, 2221, 1, 1.18),
    (2233, 2327, -1, 1.3), (2391, 2458, -1, 1.44), (2480, 2578, 1, 1.57),
    (2931, 2998, -1, 1.15), (3000, 3035, 1, 1.3), (3055, 3129, -1, 1.22),
    (3122, 3203, 1, 1.69), (3333, 3376, -1, 1.2), (3381, 3442, 1, 1.14),
    (3454, 3530, -1, 1.61), (3646, 3751, 1, 1.1),
]
PAVED = {
    -1:{0:0, 210:0, 235:1.23, 271:5.9, 304:15.31, 338:10.21, 371:3.7, 422:1.1,
        455:0, 615:0, 652:3.4, 715:2.34, 761:1.05, 808:2.37, 916:3.26,
        956:8.04, 1018:4.6, 1060:0, 1219:0, 1245:6.49, 1270:7.7, 1326:0,
        1476:0, 1545:1.74, 1738:1.2, 1818:4.19, 1866:0, 1926:0,
        1963:6.12, 2001:9.68, 2034:5.44, 2115:4.71, 2163:6.26,
        2207:9.46, 2260:1.86, 2326:0, 2367:9.7, 2410:10.4, 2468:7.84,
        2492:1.7, 2564:0, 2942:0, 2983:3.96, 3018:12.81, 3051:8.7,
        3091:4.1, 3136:0, 3348:0, 3386:4.02, 3444:2.17, 3521:1.35,
        3556:2.14, 3683:3.63, 3816:3.1, 3898:0},
    1:{0:6, 224:10, 398:4, 452:0, 710:0, 728:3.6, 813:3.85, 836:1.24, 898:0,
       1204:0, 1267:7.63, 1331:0, 1934:0, 1980:1.23, 2012:0, 2353:0,
       2441:1.95, 2539:2.96, 2597:0, 2635:0, 2662:3.65, 2693:4.71,
       2728:0, 2985:0, 3033:7.93, 3093:6.12, 3162:2.33, 3210:0,
       3347:0, 3386:7.13, 3459:8.32, 3522:2.38, 3559:0, 3901:0, 4006:6.78}
}
# fmt: on


def boards(k, d):
    for end, left, right in [
        (120, "zero", "zero"),
        (228, None, "zero"),
        (422, "zero", "drive"),
        (472, "event", None),
        (656, "sales", "sales"),
        (912, "energy", "energy"),
        (1006, None, "event"),
        (1240, "computer", "computer"),
        (1404, "event", "computer"),
        (1520, "event", None),
        (1612, "tyre", "bridge"),
        (1892, "tyre", "tyre"),
        (2060, "exchange", "tyre"),
        (2172, "depot", "event"),
        (2336, "depot", "depot"),
        (2420, "event", "depot"),
        (2616, "sea", "sea"),
        (2696, None, None),
        (2880, "air", None),
        (3040, None, "air"),
        (3116, "event", "event"),
        (3460, "time", "time"),
        (3560, "time", "time"),
        (3736, "event", "zero"),
        (3852, "zero", None),
        (4213, "zero", "zero"),
    ]:
        if k < end:
            return left if d < 0 else right


def divider(r):
    # The measured lines converge to less than seven metres apart near
    # the pit exit. Guard the optional passing line all the way across 0.
    wall = interpolate(
        {
            3911: 13.1,
            3954: 13.45,
            3987: 8.28,
            4008: 6.84,
            4054: 8.84,
            4114: 8.42,
            4166: 7.42,
            4201: 6.41,
            12: 5.84,
            52: 4.81,
            90: 4.11,
            112: 3.67,
            119: 3.67,
            128: 3.93,
            161: 6.65,
            198: 9.09,
            218: 10.22,
            251: 16.84,
        },
        s.N,
    )
    indices = [*range(3911, s.N), *range(251)]
    for k in indices:
        r.wall[1][k] = wall[k]
        r.edge[1][k] = min(r.edge[1][k], wall[k] - 0.34)
        r.edge[-1][k] = max(r.edge[-1][k], 13.3 - r.edge[1][k])
    s.scene["divider"] = [3911.0, 1.0, *[wall[k] - 1.32 for k in indices]]


def joins(r, lane):
    track.branches(r, lane, [(3915, 4008, 0, 95), (218, 450, 516, 722)], "Pavement at the two merges")
    pairs = []
    for j in range(94, 519):
        k = s.nearest(lane(j, 0))[0]
        if k < 600:
            k += s.N
        if not pairs or k > pairs[-1][0]:
            pairs.append((k, j))
    anchors = [p[0] for p in pairs]

    def strip(k):
        z = min(max(bisect_left(anchors, k), 1), len(pairs) - 1)
        (a, i), (b, j) = pairs[z - 1 : z + 1]
        pt = lane(i, -2.83, -0.012).lerp(lane(j, -2.83, -0.012), (k - a) / (b - a))
        return [r.roadside(k, 1, 0.18, -0.069), pt]

    for i in range(4008, s.N + 218):
        s.poly(strip(i) + strip(i + 1)[::-1], r.pavement)
    s.flush("Pit wall · foot strip")
    for j in range(229, 454):
        for a, b, z, c in [
            (-2.86, -2.16, 0.016, r.green),
            (-2.16, -2.02, 0.016, s.white),
            (2.78, 4.16, 0.009, r.apron),
            (4.16, 4.32, 0.016, s.white),
        ]:
            s.poly([lane(j, a, z), lane(j, b, z), lane(j + 1, b, z), lane(j + 1, a, z)], c)
        if j % 3 == 1:
            s.poly(
                [lane(j, 2.78, 0.02), lane(j, 4.14, 0.02), lane(j + 1, 4.14, 0.02), lane(j + 1, 2.78, 0.02)],
                s.white,
            )
    # Tarzan’s inner kerb lies beyond the pit exit, on the infield side.
    for j in range(569, 644):
        edge = [lane(j, 2.9, 0.04), lane(j, 3.81, 0.025), lane(j + 1, 3.81, 0.025), lane(j + 1, 2.9, 0.04)]
        s.poly(edge, s.white if j % 6 < 3 else r.gold)
    s.flush("Fast lane and workshop hatching")


def pavement(r):
    s.group("02   /   Dutch Grand Prix")
    divider(r)
    lane = track.service_lane(r, 193, 499, 2.91, depth=10.61, taper=29, grade=(95, 516), markings=(66, 679))
    joins(r, lane)
    track.shoulders(
        r,
        PAVED,
        GRAVEL,
        lambda k, d: d > 0 and (218 <= k < 450 or 3915 <= k < 4008),
        escape=lambda k, d: d < 0 and 2996 <= k < 3106,
    )
    r.kerbs(KERBS, (s.white, s.mat("Dutch orange", "ef6c26")))
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.09, 0.166)
    for a, b in [(0, 316), (441, 3899), (3993, s.N)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.093, 0.16)
    for a, b in [(316, 441), (3899, 3993)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.093, 0.16, period=5, paint=2)
    r.grid(4201, 20, pole=-1)
    r.walls(
        lambda k, d: d > 0 and (218 <= k < 252 or 3915 <= k < 4008), boards, lambda k, d: d < 0 or 252 <= k < 3915
    )
    track.distance_boards(
        r,
        [
            (262, -1, [150, 100, 50]),
            (618, -1, [100, 50]),
            (1972, -1, [150, 100, 50]),
            (2202, -1, [100, 50]),
            (2421, 1, [100, 50]),
            (3021, -1, [150, 100, 50]),
            (3396, -1, [150, 100, 50]),
        ],
    )
    r.signs([(3540, 1, "zone"), (2481, 1, "zone")])
    track.facing_rail(
        r,
        [
            (125, 230, -1),
            (459, 553, -1),
            (421, 602, 1),
            (650, 698, 1),
            (875, 985, 1),
            (1342, 1410, 1),
            (2618, 2755, 1),
            (2887, 2999, -1),
            (3741, 3845, 1),
        ],
        s.steel,
    )


def finish():
    s.finish(
        [
            ("Main straight", s.at(4116, 1.5, 5.1), s.at(10, 1.5, 7.52), 26),
            ("Tarzan", s.pt(312, -455, 126), s.pt(161, -315, 8), 34),
            ("Hugenholtz", s.pt(-44, 92, 76), s.pt(76, 2, 5), 38),
            ("Dunes", s.pt(946, 221, 146), s.pt(661, 31, 8), 30),
            ("Arena", s.pt(204, 273, 106), s.pt(155, 120, 7), 36),
            ("North Sea", s.pt(1600, 650, 860), s.pt(319, 112, 7), 44),
        ],
        list(zip(s.data["turns"], CORNERS, strict=True)),
        s.native_dir,
        sun_position=s.pt(-208, 293, 575),
        notes="ZANDVOORT.md",
        clouds=True,
    )


track.start_survey("zandvoort", service=(247, 437))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "zandvoort")
road.grass.diffuse_color = s.rgb("687d3e")
road.sand.diffuse_color = s.rgb("d2c8b3")
pavement(road)
venue = Venue(road)
staff = pitgebouw.build(venue)
dunes.build(venue, staff)
road.graphics.flush()
finish()
