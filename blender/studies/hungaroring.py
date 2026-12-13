"""Hungaroring · Russell's lap 55 and the pits either side of the 2025 rebuild."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import pest
import studio as s
import supergold
from autodrome import stripes
from events import Venue

if s.key != "Hungaroring":
    raise ValueError("Expected the Hungarian Grand Prix")

WALL = {int(side): dict(enumerate(m["wall"])) for side, m in s.data["margins"].items()}
GRAVEL = {int(side): m["gravel"] for side, m in s.data["margins"].items()}

# The timing service supplies intermediate markers at 1A and 12A.
# Keep all 16 stations in the export without re-numbering the corners.
CORNERS = [
    "T01   Hairpin",
    "T01A   Descent",
    "T02   Valley",
    "T03   The climb",
    "T04   Blind crest",
    "T05   Right hander",
    "T06   Chicane entry",
    "T07   Chicane exit",
    "T08   Esses",
    "T09   Esses exit",
    "T10   Fast left",
    "T11   Hilltop",
    "T12   Downhill right",
    "T12A   Kink",
    "T13   Below the paddock",
    "T14   Final turn",
]

# fmt: off
WIDTH = {0:13.16,227:13.28,311:13.95,396:13.48,522:13.02,557:13.84,
         594:14.16,628:13.14,707:12.52,828:12.42,926:12.77,1014:12.83,
         1095:13.86,1160:13.65,1230:12.53,1283:12.72,1330:12.38,1603:12.35,
         1758:12.69,1841:12.74,1938:13.3,1994:13.37,2073:12.3,2186:12.35,
         2295:13.05,2326:13.67,2368:13.3,2420:12.41,2536:12.45,2680:12.53,
         2936:12.33,3046:12.85,3077:12.89,3156:12.36,3332:12.36,3434:13.27,
         3456:13.83,3525:12.59,3588:12.76,3711:13.78,3756:13.42,3850:12.58,
         3922:12.9,3995:12.65,4084:12.62,4198:13.1}
KERBS=[
 (478,562,-1,1.54),(568,627,1,1.17),(619,693,-1,1.35),
 (929,1053,1,1.38),(1032,1140,-1,1.12),(1132,1222,1,1.42),
 (1246,1313,1,1.33),(1290,1436,-1,1.39),
 (1694,1754,1,1.54),(1743,1789,-1,1.25),(1791,1871,1,1.47),
 (1858,1943,-1,1.45),(1952,2051,1,1.21),(2040,2129,-1,1.43),
 (2202,2317,-1,1.43),(2382,2470,1,1.5),
 (2481,2534,1,1.33),(2516,2572,-1,1.27),(2584,2642,-1,1.2),
 (2641,2699,1,1.28),(2699,2776,-1,1.29),(2802,2854,1,1.24),
 (2841,2909,-1,1.37),(2929,2967,1,1.03),(2996,3044,-1,1.31),
 (3030,3096,1,1.36),(3094,3203,-1,1.5),(3336,3432,-1,1.53),
 (3435,3483,1,1.26),(3491,3577,-1,1.47),(3567,3616,-1,1.25),
 (3624,3680,1,1.04),(3670,3769,-1,1.22),(3812,3902,1,1.38),
 (3919,4012,-1,1.29),(3997,4056,1,1.19),(4092,4203,-1,1.51)]
# Sealed widths in metres beyond the edge line. The two mapped gravel
# polygons take priority over the asphalt and grass cross sections.
PAVED={
 -1:{0:0,425:0,477:1.8,544:4.53,562:26,578:54,597:48,631:27,693:13.9,
     758:4.11,799:0,989:0,1073:1.67,1142:1.72,1178:6.46,1242:28,1284:25.73,
     1314:13.61,1375:3.64,1442:0,1711:0,1782:1.31,1832:0,1860:0,
     1908:3.64,1956:24.44,2014:23,2079:8,2121:2.74,2142:0,2203:0,
     2302:3.67,2353:12.94,2386:5.36,2422:0,2498:0,2539:1.39,2581:0,
     2622:1.64,2661:3.26,2736:3.18,2821:0,2890:1.52,2930:0,2989:0,
     3052:29.39,3085:24.71,3150:10.45,3203:1.28,3240:0,3320:0,
     3413:5.9,3438:37.91,3452:34.83,3475:18.94,3531:4.12,3601:1.82,
     3628:0,3673:0,3728:1.33,3780:0,3859:0,3918:3.64,3965:23.9,4005:27,
     4050:25.94,4096:16.69,4141:9.33,4198:5.34,4232:2.62,4270:0},
 1:{0:3,258:3.12,314:12.38,381:12.2,406:5.7,439:0,547:0,597:1.31,
    658:0,871:0,946:1.79,1033:4.27,1080:19.8,1123:24.73,1160:19.14,
    1218:5.72,1233:0,1264:1.57,1329:0,1670:0,1730:3.44,1797:8.37,
    1820:6.91,1879:3.3,1920:0,1968:1.52,2064:1.62,2128:0,2256:0,
    2307:4.81,2335:7.31,2369:27.64,2392:22.92,2430:9.1,2503:3.23,
    2543:15.3,2571:11.59,2624:4.3,2657:1.58,2726:0,2830:0,2903:11.92,
    2977:5.16,3037:1.25,3086:2.27,3119:0,3405:0,3456:1.62,3505:0,3574:0,
    3652:6.99,3695:21.15,3739:26.4,3780:21.34,3862:3.71,4000:3.1,
    4075:2.77,4137:3.95,4208:3.92}
}
# fmt: on


def wall_break(k, side):
    return side > 0 and (279 <= k < 301 or 3776 <= k < 3862)


def boards(k, d):
    if k < 264 or k >= 4188 or d > 0 and 3996 <= k < 4188:
        # The main straight signage changes with the two building collections.
        return None
    for end, left, right in [
        (428, "tyre", None),
        (604, "tyre", "bridge"),
        (724, "event", None),
        (804, "event", "time"),
        (884, None, "time"),
        (1032, "time", "time"),
        (1112, None, "energy"),
        (1224, None, "zero"),
        (1340, "time", None),
        (1380, "time", "event"),
        (1460, None, "compute"),
        (1652, "compute", "compute"),
        (1664, None, None),
        (1748, None, "air"),
        (1816, "event", "air"),
        (1952, "exchange", "air"),
        (2124, "exchange", None),
        (2308, "zero", None),
        (2420, "zero", "zero"),
        (2516, "zero", "zero"),
        (2616, None, "event"),
        (2736, "exchange", "exchange"),
        (2816, "exchange", None),
        (2944, None, "exchange"),
        (3024, None, "sea"),
        (3172, "energy", "energy"),
        (3380, "energy", "energy"),
        (3424, "depot", "energy"),
        (3468, "energy", None),
        (3556, "energy", "depot"),
        (3676, None, "depot"),
        (3748, None, "event"),
        (3804, "event", "event"),
        (3908, "event", None),
        (3968, "tyre", None),
        (4104, "tyre", "tyre"),
        (4188, None, None),
    ]:
        if k < end:
            return left if d < 0 else right


def joins(r, lane):
    # Service lane follows an independent radius behind the pit separator.
    track.branches(r, lane, [(3776, 3862, 0, 88), (279, 408, 788, 918)], "Service lane · merge tapers")
    from bisect import bisect_left

    # Follow the changing radius around the pit entry. Interpolate between
    # independent stations rather than projecting across the next bend.
    pairs = []
    for j in range(88, 789):
        a = s.nearest(lane(j, 0))[0]
        if a < 1000:
            a += s.N
        if not pairs or a > pairs[-1][0]:
            pairs.append((a, j))
    anchors = [p[0] for p in pairs]

    def cross(k):
        z = min(max(bisect_left(anchors, k), 1), len(pairs) - 1)
        (a, i), (b, j) = pairs[z - 1 : z + 1]
        t = (k - a) / (b - a)
        return [r.roadside(k, 1, 0.16, -0.075), lane(i, -2.78, -0.019).lerp(lane(j, -2.78, -0.019), t)]

    for k in range(3862, s.N + 279):
        s.poly(cross(k) + cross(k + 1)[::-1], r.pavement)
    s.flush("Separator · inside of Turn 14 and the pit wall")
    for j in range(324, 776):
        for a, b, z, c in [
            (-2.96, -2.19, 0.014, r.apron),
            (-2.19, -2.03, 0.014, s.white),
            (2.78, 4.16, 0.008, r.apron),
            (4.16, 4.32, 0.013, s.white),
            (4.33, 8.64, 0.009, r.pavement),
        ]:
            s.poly([lane(j, a, z), lane(j, b, z), lane(j + 1, b, z), lane(j + 1, a, z)], c)
        if j % 3 == 2:
            s.poly(
                [lane(j, 2.77, 0.02), lane(j, 4.12, 0.02), lane(j + 1, 4.12, 0.02), lane(j + 1, 2.77, 0.02)],
                s.white,
            )
    for j in (357, 782):
        for shift, c in [(0, s.white), (1, s.red)]:
            s.poly(
                [
                    lane(j + shift, -2.8, 0.023),
                    lane(j + shift, 2.84, 0.023),
                    lane(j + shift + 1, 2.84, 0.023),
                    lane(j + shift + 1, -2.8, 0.023),
                ],
                c,
            )
    s.flush("Fast lane · work zones and timing loops")


def billboard(r, side, first, last, gap, width, tile):
    for i in range(first, last):
        a, b = (i, i + 1) if side < 0 else (i + 1, i)

        def pt(j, h):
            return r.at(j, side * (r.limit(j, side) + gap + h), 0.041)

        t = (a - first) / (last - first) if side < 0 else (last - a) / (last - first)
        r.graphics.quad([pt(a, 0), pt(b, 0), pt(b, width), pt(a, width)], tile, t, t + 1 / (last - first))


def runoff(r):
    green = s.mat("Runoff paint · emerald", "009957", grain=5)
    wet = s.mat("Runoff paint · dark green", "184741", grain=5)
    blue = s.mat("Runoff paint · royal blue", "0656ba", grain=5)
    plum = s.mat("Runoff paint · merlot", "782142", grain=6)
    black = s.mat("Runoff paint · carbon", "15161a", grain=6)
    yellow = s.mat("Runoff paint · gold", "ffd60a", grain=5)
    cyan = s.mat("Runoff paint · blue", "0097ca", grain=6)
    # The colour changes are particularly conspicuous on the chicane
    # shortcut, beside the T4 exit and through the long T11 exit.
    # fmt: off
    stripes(r,-1,[(510,1.58,0,0),(550,1.58,1.82,4.8),(585,1.2,2.44,44.1),
                  (624,1.6,1.65,26.8),(660,1.58,1.7,14.36),(711,0,0,0)], [None,wet,black])
    billboard(r,-1,579,594,5.2,19,"bridge")
    billboard(r,-1,617,642,4.7,10.2,"event")
    stripes(r,1,[(1015,1.4,0,0),(1066,1.6,1.8,3.39),(1115,1.5,2.06,13.13),
                 (1161,1.57,2.72,7.86),(1223,1.45,0,0)],[None,green,blue])
    stripes(r,-1,[(1231,1.32,0),(1303,1.5,7.28),(1369,1.46,2.4),(1448,1.36,0)],[None,wet])
    stripes(r,1,[(1709,1.5,0,0,0),(1759,1.53,1.14,.23,2),(1812,1.56,1.19,.22,5.38),
                 (1858,1.53,.97,.21,2.96),(1892,1.58,0,0,0)],[None,green,r.up,plum])
    billboard(r,1,1808,1839,3.1,4.63,"air")
    stripes(r,1,[(2301,.1,0),(2326,1.05,4.26),(2347,1.17,9.55),(2373,.1,19.41),
                 (2390,.09,9.02),(2420,1.5,2.81),(2469,1.53,0)],[None,green])
    stripes(r,-1,[(2321,0,0),(2347,1.34,6.7),(2369,1.37,4.86),(2391,.3,0)],[None,blue])
    stripes(r,-1,[(3016,0,0,0),(3061,1.49,2.34,12.71),(3103,1.59,2.8,15.1),
                  (3141,1.6,2.4,8.52),(3200,1.6,.16,.09)],[None,green,cyan])
    billboard(r,-1,3070,3088,4.46,10.12,"energy")
    billboard(r,-1,3093,3113,4.46,10.12,"energy")
    stripes(r,-1,[(3391,1.56,0),(3439,1.52,2.74),(3473,1.56,1.52),
                  (3521,1.58,4.76),(3577,1.18,0)],[None,green])
    stripes(r,-1,[(3493,1.39,0),(3507,1.46,4.35),(3536,1.52,3.45),(3560,1.13,0)],[None,yellow])
    stripes(r,1,[(3634,1.16,0),(3691,1.53,6.94),(3734,1.53,15.2),(3788,1.6,0)],[None,yellow])
    billboard(r,1,3703,3725,3,10.3,"depot")
    stripes(r,-1,[(3916,1.36,0),(3951,1.4,2.8),(4008,0,2.3),(4084,0,1.48),
                  (4112,1.56,3.6),(4197,1.56,2.91),(4244,0,0)],[None,green])
    stripes(r,1,[(3989,.32,0),(4014,1.38,1.12),(4054,1.21,1.1),(4086,.08,0)],[None,green])
    # fmt: on
    s.flush("Turn-by-turn runoff paint")


def pavement(r):
    s.group("02   /   Hungarian Grand Prix course")
    lane = track.service_lane(r, 296, 803, 3.04, depth=12.11, taper=26, grade=(87, 795), markings=(56, 859))
    joins(r, lane)
    track.shoulders(r, PAVED, GRAVEL, lambda k, d: d > 0 and (279 <= k < 408 or 3776 <= k < 3862))
    r.kerbs(KERBS, (s.white, s.red))
    r.kerbs([(2306, 2341, 1, 1.06), (2349, 2386, -1, 1.26)], (r.green, r.gold))
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.089, 0.16)
    for a, b in [(0, 323), (399, 3772), (3848, s.N)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.085, 0.155)
    for a, b in [(323, 399), (3772, 3848)]:
        r.marking(a, b, lambda i: r.limit(i, 1) - 0.086, 0.145, period=5, paint=2)
    r.grid(4315, 20, pole=-1)
    runoff(r)
    r.walls(wall_break, boards, lambda k, d: d < 0 or 286 < k < 3766)
    slate = s.mat("Safety blocks · dark blue", "235085")
    azure = s.mat("Safety blocks · light blue", "438dcd")
    track.barrier_paint(
        r,
        [(584, 610, -1), (1816, 1896, 1), (2773, 2816, 1), (3528, 3582, -1), (4094, 4188, -1)],
        (slate, azure),
        length=5,
    )
    track.distance_boards(
        r,
        [
            (568, -1, [150, 100, 50]),
            (1058, 1, [100, 50]),
            (1732, 1, [100, 50]),
            (2302, -1, [100, 50]),
            (3426, -1, [150, 100, 50]),
            (3904, -1, [50]),
        ],
    )
    r.signs([(726, 1, "zone"), (4221, -1, "zone")])
    track.facing_rail(
        r,
        [
            (654, 714, 1),
            (794, 884, -1),
            (1113, 1221, -1),
            (1254, 1328, 1),
            (1442, 1704, -1),
            (1468, 1648, 1),
            (1945, 2074, 1),
            (2138, 2304, 1),
            (2519, 2606, -1),
            (2736, 2824, 1),
            (2816, 2950, -1),
            (3246, 3353, 1),
            (3599, 3682, -1),
            (3775, 3911, -1),
        ],
        s.steel,
    )


def finish():
    views = [
        ("Super Gold", s.at(4271, 1.7, 5.18), s.at(69, 2.1, 6.63), 27),
        ("First hairpin", s.pt(-369, -156, 149), s.pt(-227, -198, 28), 35),
        ("Valley and overpass", s.pt(-82.37, -180, 48.23), s.pt(31.67, -131.19, 26.39), 31),
        ("Chicane", s.pt(499, -616, 109), s.pt(582, -744, 26), 36),
        ("Last turn", s.pt(384, 423, 145), s.pt(383, 238, 33), 36),
        ("Mogyoród", s.pt(1745, -171, 1655), s.pt(259, -299, 18), 36),
    ]
    s.finish(
        views,
        list(zip(s.data["turns"], CORNERS, strict=True)),
        s.native_dir,
        sun_position=s.pt(239, 317, 552),
        notes="HUNGARORING.md",
    )


track.start_survey("hungaroring", service=(443, 744))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "hungaroring")
road.grass.diffuse_color = s.rgb("646f37")
road.sand.diffuse_color = s.rgb("d5c39e")
pavement(road)
venue = Venue(road)
staff = supergold.build(venue)
pest.build(venue, staff)
road.graphics.flush()
finish()
