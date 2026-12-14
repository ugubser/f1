"""2026 Bahrain Grand Prix in Malaysia · Sepang International Circuit."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import sepang_park
import sepang_pits
import sepang_stands
import studio as s
from clearance import runoff_index
from events import Venue
from mathutils.kdtree import KDTree
from trackside import interpolate
from workshop import signal_bridge

if s.key != "Sepang":
    raise ValueError("Expected Sepang International Circuit")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
CORNERS = [
    "T01   Pangkor Laut",
    "T02   Pangkor Laut",
    "T03   North hill",
    "T04   Langkawi",
    "T05   Genting",
    "T06   Genting",
    "T07   KLIA",
    "T08   KLIA",
    "T09   Berjaya Tioman",
    "T10   South paddock",
    "T11   Kenyir Lake",
    "T12   South hill",
    "T13   South hill",
    "T14   Sunway Lagoon",
    "T15   Penang",
]
# fmt: off
WIDTH = {
    0:16.38, 260:17.1, 426:18.5, 538:20.7, 620:19.2, 652:16.8, 742:16, 869:16.1,
    1109:16.3, 1340:16.4, 1515:17.7, 1618:16.7, 1795:16.7, 1982:15.8, 2147:16.1,
    2394:17.5, 2508:16.4, 2714:16.3, 2997:17.3, 3088:18.3, 3228:16.4, 3339:16,
    3460:16.8, 3570:16.7, 3893:16.7, 4100:17.84, 4213:17.1, 4431:16.91,
    4699:16.43, 4922:16.9, 5052:18.8, 5113:18.5, 5241:17.4, 5375:16.62,
}
KERBS = [
    (431,582,-1,1.43),(591,678,1,1.18),(700,766,-1,1.29),(794,972,1,1.15),
    (987,1128,1,1.14),(1149,1282,-1,1.37),(1353,1497,-1,1.46),(1511,1577,1,1.25),
    (1580,1690,-1,1.42),(1748,1833,1,1.25),(1854,1982,-1,1.52),(2071,2194,1,1.34),
    (2186,2254,-1,1.52),(2346,2463,-1,1.48),(2477,2545,1,1.23),(2579,2646,1,1.31),
    (2655,2830,-1,1.38),(2965,3079,1,1.21),(3085,3142,-1,1.39),(3180,3295,1,1.26),
    (3336,3407,-1,1.41),(3423,3494,1,1.42),(3581,3671,-1,1.38),(3690,3752,1,1.25),
    (3752,3848,-1,1.52),(3945,4036,1,1.16),(4103,4185,1,1.42),(4207,4332,-1,1.39),
    (4890,5018,1,1.25),(5051,5135,-1,1.56),(5186,5334,1,1.12),
]
PAVED = {
    -1: {0:3.94, 360:3.95, 390:1.65, 540:2, 617:7.1, 683:3.2, 766:1.83, 1171:2.4,
         1273:6.1, 1446:2.24, 1564:5.66, 1665:9, 1800:3, 2124:7.3, 2410:3.2,
         2568:2.5, 2692:6, 2858:3, 3006:3, 3116:2.3, 3264:3.5, 3453:2, 3640:9.8,
         3798:2, 4000:5, 4153:9.4, 4265:9, 4401:1.39, 4589:1.58, 4925:2.1,
         5012:2.3, 5099:2.35, 5178:3.2, 5346:4.5},
    1: {0:8, 415:8, 550:5, 613:2.1, 750:4.2, 909:2, 1212:1.3, 1376:2.97,
        1531:2.3, 1726:3.66, 1906:9.3, 2028:4.5, 2130:2.25, 2211:2, 2440:1.2,
        2503:2.6, 2697:2.4, 2889:1.1, 2987:3.1, 3100:3.2, 3327:1.6, 3481:2.35,
        3660:5, 3773:7, 3996:2.7, 4160:3.18, 4350:2.1, 4518:2.4, 4816:1.55,
        4981:1.64, 5133:8, 5336:12},
}
BOARDS = [
    (483,"gulf","gulf"), (742,"sales","zero"), (980,"sales","consulting"),
    (1219,"depot",None), (1469,"depot","depot"), (1610,"depot","fashion"),
    (1833,"fashion","fashion"),(2065,"sea","sea"),(2216,"computer","sea"),
    (2524,"computer",None),(2794,"tyre",None),(3020,None,"tyre"),(3274,"sales","sales"),
    (3530,"zero","zero"),(3887,"zero","consulting"),(4216,"zero","zero"),
    (4857,"energy","energy"),(5035,"energy","tyre"),(5286,"watch","watch"),
    (s.N,"gulf","gulf")
]
# fmt: on


def boards(k, side):
    for end, a, b in BOARDS:
        if k < end:
            return a if side < 0 else b


def pits(r):
    # The outside lane branches before the high inside kerb. The wall begins
    # between the two routes once the narrow end of the wedge is wide enough.
    divider = interpolate(
        {
            5082: 10.1,
            5094: 10.71,
            5125: 15.2,
            5191: 21.7,
            5264: 18.4,
            5312: 13.4,
            5387: 9.86,
            5441: 8.52,
            0: 8.71,
            124: 9.03,
            241: 9.62,
            342: 10.14,
            404: 10.24,
        },
        s.N,
    )
    spans = [*range(5082, s.N), *range(405)]
    for k in spans:
        r.wall[1][k] = divider[k]
        r.edge[1][k] = min(r.edge[1][k], divider[k] - 0.3)
    s.scene["divider"] = [5082.0, 1.0, *[divider[k] - 1.34 for k in spans]]
    lane = track.service_lane(r, 462, 881, 3.37, depth=11.3, taper=33, grade=(101, 980), markings=(96, 1062))
    track.branches(r, lane, [(4996, 5082, 0, 100), (404, 549, 979, 1125)], "Pit lane · merge fans")
    # Project to the pit edge, preserving station order on the longer,
    # outside arc. Pin both ends to the merge fans.
    index = KDTree(880)
    for j in range(100, 980):
        index.insert(lane(j, -3.17), j)
    index.balance()
    j = 100
    previous = None
    for k in spans:
        a = r.roadside(k, 1, 0.21, -0.071)
        if previous:
            j = 979 if k == 404 else max(j, index.find(a)[1])
        current = [a, lane(j, -3.17, -0.082)]
        if previous:
            s.poly(previous + current[::-1], r.pavement)
        previous = current
    s.flush("Concrete under the pit wall")
    for j in range(505, 850):
        for a, b, m in [
            (-3.25, -2.16, r.apron),
            (-2.16, -2.02, s.white),
            (2.74, 2.9, s.white),
            (2.9, 4.24, s.red if j % 4 < 2 else s.white),
        ]:
            s.poly([lane(j, a, 0.018), lane(j, b, 0.018), lane(j + 1, b, 0.018), lane(j + 1, a, 0.018)], m)
    s.flush("Pit lane · hatching")
    return lane


def surface(r):
    s.group("02   /   Litar Antarabangsa Sepang")
    lane = pits(r)
    track.shoulders(r, PAVED, GRAVEL, lambda i, d: d > 0 and (4996 <= i < 5082 or 404 <= i < 549))
    r.green.diffuse_color = s.rgb("06ad93")
    r.kerbs(KERBS, (r.green, s.white))
    cyan = s.mat("Runoff paint", "299bd6", grain=4)
    yellow = s.mat("Runoff paint", "efd427", grain=4)
    for a, b, d, w, second, outer in [
        (1042, 1312, -1, 1.81, 2.91, r.apron),
        (1328, 1492, -1, 0.21, 0.46, cyan),
        (1526, 1696, -1, 1.58, 4.62, r.up),
        (1827, 1993, 1, 1.28, 4.23, r.up),
        (2158, 2306, -1, 1.7, 1.54, r.green),
        (2445, 2687, -1, 1.21, 1.7, yellow),
        (2687, 2802, -1, 1.45, 2.8, yellow),
        (2985, 3091, 1, 1.46, 1.34, r.green),
        (3184, 3391, -1, 1.55, 4.7, r.up),
        (3471, 3650, -1, 1.45, 3.47, r.up),
        (3733, 3810, 1, 1.31, 1.93, cyan),
        (3937, 4062, -1, 1.63, 2.1, r.green),
        (4096, 4322, -1, 1.6, 8.3, r.up),
        (4322, 4389, -1, 0.5, 1.22, r.up),
        (4850, 4993, 1, 1.51, 1.71, cyan),
        (5235, 5399, 1, 1.27, 1.11, r.green),
    ]:
        track.stripes(r, d, [(a, 0, 0), (a + 13, w, second), (b - 15, w, second), (b, 0, 0)], [None, outer])
    s.flush("Painted runoffs")
    r.marking(0, s.N, lambda k: -r.limit(k, -1) + 0.081, 0.153)
    for a, b in [(0, 408), (550, 4996), (5082, s.N)]:
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.083, 0.153)
    for a, b in [(408, 550), (4996, 5082)]:
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.083, 0.153, period=4, paint=2)
    s.flush("Edge and merge lines")
    # The Gulf Air strip wraps around the outside of T1, facing the
    # high camera beyond the gravel. Match the artwork across the curve.
    for k in range(582, 647):
        a, b = k + 1, k

        def arc(i, d):
            return r.at(i, -r.limit(i, -1) - d, 0.042)

        r.graphics.quad(
            [arc(a, 10.55), arc(b, 10.55), arc(b, 2.49), arc(a, 2.49)], "gulf", (647 - a) / 65, (647 - b) / 65
        )
    r.grid(5454, 22, finish=0, pole=1)
    r.walls(
        lambda k, d: d > 0 and (404 <= k < 428 or 5056 <= k < 5082),
        boards,
        lambda k, d: d < 0 or 427 <= k < 5034,
    )
    track.distance_boards(
        r,
        [
            (607, -1, [150, 100, 50]),
            (1504, -1, [150, 100, 50]),
            (2468, -1, [150, 100, 50]),
            (3054, 1, [100, 50]),
            (3409, -1, [100, 50]),
            (4116, -1, [100, 50]),
            (5024, 1, [150, 100, 50]),
        ],
    )
    return lane


def finish():
    s.finish(
        [
            ("Kuala Lumpur", s.pt(376, -40, 27), s.pt(90, -7, 19.3), 30),
            ("Pangkor Laut", s.pt(-192, 44, 66), s.pt(-314, -15, 15), 37),
            ("Genting", s.pt(199, -69, 80), s.pt(419, -229, 12), 33),
            ("KLIA", s.pt(641, 91, 51), s.pt(790, 1, 21), 37),
            ("Bunga Raya", s.pt(719, 48, 50), s.pt(548, -4, 25), 49),
            ("Sepang", s.pt(-212, 1196, 1260), s.pt(230, -28, 12), 41),
        ],
        list(zip(s.data["turns"], CORNERS, strict=True)),
        s.native_dir,
        sun_position=s.pt(-253, 200, 551),
        clouds=True,
        notes="SEPANG.md",
    )


track.start_survey("sepang", service=(520, 835))
s.scene["garage_side"] = 1.0
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "sepang")
road.grass.diffuse_color = s.rgb("6e8d3d")
road.sand.diffuse_color = s.rgb("d2b88a")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
sepang_stands.build(venue)
staff = sepang_pits.build(venue)
sepang_stands.outer(venue)
sepang_stands.hills(venue)
sepang_pits.south(venue)
signal_bridge(venue, 5456)
track.gantry(venue, 1246, "depot", 1)
track.gantry(venue, 1653, "fashion", 1)
track.gantry(venue, 2931, "tyre")
track.gantry(venue, 4339, "energy")
track.gantry(venue, 4731, "energy")
track.gantry(venue, 5374, "gulf", -1, 0.32)
track.gantry(venue, 5374, "gulf", 1, -1.15)
track.gantry(venue, 5456, "gulf", 1, 12.68, height=9.18)
sepang_park.services(venue, staff)
sepang_park.forest(venue)
road.graphics.flush()
finish()
