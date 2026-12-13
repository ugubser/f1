"""Circuit Gilles-Villeneuve from the June 2024 Canadian Grand Prix."""

import sys
from pathlib import Path

# Blender launches the study directly.
# ruff: noqa: E402
root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import quebec
import studio as s
from events import Venue
from trackside import Z, interpolate

if s.key != "Montreal":
    raise ValueError("Expected the Montréal survey")

# The straight between the two chicanes is just a few metres from the
# western bank. Wall offsets and the grass strip follow each independently.
# fmt: off
WIDTH = {0:13.3, 160:13.4, 191:14.3, 261:15.1, 310:15.4, 375:13, 540:12.3,
         766:12.8, 943:12.4, 1054:12.6, 1174:13.5, 1260:13.3, 1400:12.5,
         1810:12.5, 1940:13.8, 2014:13.4, 2132:12.3, 2370:12.5, 2534:13,
         2621:15.8, 2680:14.8, 2767:13.1, 2970:12.4, 3310:12.9, 3670:12.7,
         3790:13.6, 3815:13, 3846:12.3, 3940:12.7, 4130:13.5, 4270:13.6}
WALL = {
    -1: {0:7.4, 43:9, 97:13, 163:19, 203:18, 230:15, 280:13.2, 306:12.5, 371:9.6,
         409:8.3, 638:8, 661:10.8, 677:15.5, 694:14, 720:9.6, 783:8.5, 898:8.7,
         973:8.1, 1122:8.7, 1167:13.6, 1203:11.4, 1238:10.4, 1291:13, 1356:9,
         1410:8, 1803:8.3, 1897:8.2, 1939:11.3, 1957:18, 1982:15.2, 2015:10.9,
         2076:8.2, 2350:8.6, 2532:9.1, 2581:14.5, 2618:24, 2644:22.5, 2689:10.4,
         2760:10.7, 2801:10.4, 3003:8.2, 3260:8, 3498:8.4, 3773:8.7, 3799:8.55, 3808:8.7,
         3827:22, 3854:16, 3880:10.8, 3960:8, 4160:7.7, 4268:6.9},
    1: {0:9.1, 150:9.5, 194:13.1, 217:14, 246:13.5, 283:13.5, 313:11, 369:9,
        462:8.5, 538:8.2, 630:8.4, 686:9.7, 709:9.1, 742:11, 789:9.4,
        845:8.3, 986:8, 1105:8.3, 1178:18.1, 1206:29, 1230:25, 1256:15.3,
        1328:11.1, 1392:8.6, 1840:8.2, 1939:9.5, 1970:10, 2007:14,
        2038:11.1, 2090:8.5, 2430:8.3, 2510:9.2, 2588:9.4, 2620:10.4,
        2670:9.5, 2777:10.8, 2888:9.8, 2950:8.8, 3368:8.4, 3754:9.1, 3815:11.2,
        3841:11.2, 3870:9.4, 3946:9.5, 4110:10.2, 4269:10.7}
}
NAMES = ["Senna approach", "Senna corner", "River entry", "River exit", "Island sweep",
         "Lake chicane", "Lake exit", "Pont des Îles", "Casino approach", "L’Épingle",
         "Hairpin exit", "Casino straight", "Final chicane", "Wall of Champions"]
RED = [(649,697,1,1.38), (701,749,-1,1.36), (745,813,1,1.55),
       (833,872,-1,1.25), (916,975,1,1.22), (1159,1211,-1,1.38),
       (1242,1296,1,1.36), (1328,1414,-1,1.37), (1918,1967,1,1.39),
       (1983,2043,-1,1.36), (2042,2110,1,1.42), (2587,2673,1,1.36),
       (2693,2752,-1,1.31), (3792,3832,1,1.42), (3827,3867,-1,1.41), (3862,3946,1,1.4)]
# fmt: on


def opening(i, d):
    return d < 0 and (250 <= i < 282 or 3808 <= i < 3858)


def branding(i, d):
    if i < 304 or i >= 3952:
        return "compute"
    if i < 360:
        return "event" if d < 0 else "compute"
    if i < 512:
        return "air" if d > 0 or i < 397 else "event"
    if i < 698:
        return "consulting" if d > 0 or i > 616 else "event"
    if i < 1040:
        if d < 0:
            return "event" if i < 748 else "exchange"
        return "computer" if 716 <= i < 831 or i >= 992 else "exchange" if i < 924 else "event"
    if i < 1208:
        return "tyre" if d < 0 and i >= 1144 else "travel"
    if i < 1644:
        return "tyre"
    if i < 2016:
        return "zero"
    if i < 2372:
        return "cloud" if d > 0 or i >= 2184 else "event"
    if i < 2492 and d > 0:
        return "event"
    if i < 3000:
        return "time"
    if i < 3272:
        return "time" if (d > 0) == (i < 3164) else "energy"
    if i < 3440:
        return None if d < 0 else "energy"
    if i < 3816:
        return None if d > 0 and i < 3652 else "energy"
    return "city" if d > 0 and i < 3916 else "event"


def median(r):
    # Main and pit lines are only 6.5 m apart at the front rows. Keep
    # 1.3 m for a car in the fast lane. Transfer the remaining room for
    # optional 3D estimates to the viewer, allowing for tyre overhang.
    taper = interpolate(
        {
            0: 7.42,
            78: 10.7,
            179: 18.8,
            3960: 8.3,
            4030: 7.7,
            4100: 7.1,
            4150: 6.42,
            4190: 5.63,
            4221: 4.94,
            4247: 4.91,
            4265: 5.44,
            4280: 5.91,
            4308: 7.25,
        },
        s.N,
    )
    for k in [*range(3960, s.N), *range(179)]:
        r.wall[-1][k] = taper[k]
        r.edge[-1][k] = min(r.edge[-1][k], taper[k] - 0.228)
    s.scene["divider"] = [4100.0, -1.0, *[w - 1.16 for w in taper[4100:4311]]]


def apron(r, lane):
    # Two long, shallow funnels. The exit runs in the gap between the
    # main surface and the grandstand on the outside of Senna corner.
    r.link(3808, 3858, -1, lambda i: lane(i - 3808, 2.5, -0.024))
    r.link(250, 282, -1, lambda i: lane(min(761, 713 + (i - 250) * 2), 2.48, -0.034))
    for k in range(148, 541):

        def point(j):
            return [lane(j, 2.17, -0.034), r.roadside(3813 + j, -1, 0.21, -0.063)]

        s.poly(point(k) + point(k + 1)[::-1], r.pavement)
    slab = s.flush("Paved forks and pit wall plinth")
    slab["pit_fork"] = True
    slab["contact_material"] = r.pavement.name

    # The barrier beside the entry continues as the main track diverges.
    def rim(j):
        if j < 22:
            return r.roadside(3808, -1).lerp(lane(22, -3.24), j / 22)
        return lane(j, -3.24)

    for i in range(36):
        a, b = rim(i), rim(i + 1)
        w = s.left(s.unit(b - a))
        s.panel(a - Z * 0.6, b - Z * 0.6, 1.68, s.concrete)
        r.graphics.quad(
            [a - w * 0.032, b - w * 0.032, b - w * 0.032 + Z * 1.034, a - w * 0.032 + Z * 1.034],
            "energy",
            (i % 4) / 4,
            (i % 4 + 1) / 4,
        )
        if i % 4 == 0:
            s.rod(a + Z * 0.4, a + Z * 3.92, 0.068, s.steel, 5)
        for h in (1.53, 2.55, 3.83):
            s.rod(a + Z * h, b + Z * h, 0.042, s.steel, 4)
    s.flush("Pit slip road · concrete and fence")
    for a, b, side in [(36, 142, -1), (74, 148, 1), (488, 724, -1), (533, 712, 1)]:
        for i in range(a, b):
            p, q = (lane(j, side * 3.24, -0.7) for j in (i, i + 1))
            s.panel(p, q, 1.67, s.concrete)
            s.panel(p + Z * 1.65, q + Z * 1.65, 0.09, s.white)
            if i % 7 == 0 and side < 0:
                s.rod(p + Z * 1.43, p + Z * 3.2, 0.051, s.steel, 5)
    s.flush("Service lane · approaches")


def roadbed(r):
    s.group("02   /   Island course")
    median(r)
    lane = track.service_lane(r, 132, 498, width=2.58, side=-1, depth=10.75, taper=18)
    apron(r, lane)
    violet = s.mat("Runoff paint", "232858", grain=4)
    orange = s.mat("Runoff paint", "f4852e", grain=4)
    lime = s.mat("Kerb · Villeneuve", "f9e647", grain=5)
    emerald = s.mat("Kerb · Villeneuve", "049550", grain=5)

    def verge(i, d):
        if opening(i, d):
            return []
        if d < 0 and (i < 50 or i >= 3856) or 644 < i < 678 or 3813 < i < 3861:
            return [(0, 1, r.pavement)]
        if d > 0 and (235 < i < 352 or 1113 < i < 1180) or d < 0 and 1938 < i < 2014:
            return [(0, 0.12, r.pavement), (0.12, 1, violet)]
        if d < 0 and (256 < i < 310 or 1168 < i < 1266 or 2565 < i < 2668) or d > 0 and 2027 < i < 2111:
            return [(0, 0.07, r.pavement), (0.07, 1, r.sand if 2550 < i < 2680 else r.pavement)]
        return [(0, 0.05, r.pavement), (0.05, 1, r.grass)]

    r.verge(verge)
    r.kerbs([(174, 222, -1, 1.46), (257, 328, 1, 1.45), (353, 421, -1, 1.37)], (lime, emerald))
    track.curbs(r, RED, [(3867, 3941, 1, 1.3)], 4254, count=22)
    for a, b, d, w in [(1928, 1960, 1, 1.36), (3799, 3824, 1, 1.86), (3834, 3865, -1, 1.26)]:
        r.stripes(a, b, d, w, orange, 1.35, 0.044)
    r.stripes(743, 806, 1, 0.87, s.red, 1.52)
    r.stripes(3860, 3941, 1, 0.95, r.green, 1.46)
    r.stripes(1127, 1174, 1, 1.67, violet, 0.04)
    # The paved apron over the exit kerb at T14 is blue, with a hooked
    # orange nose. Follow the car's actual heading through the S-bend.
    for i in range(3826, 3864):

        def band(j, x):
            outer = min(7.0, max(1.45, 7.0 - abs(j - 3845) * 0.36))
            return r.at(j, -r.limit(j, -1) - 1.37 - x * outer, 0.021)

        for a, b, color in [(0, 0.24, orange), (0.24, 1, violet)]:
            s.poly([band(i, a), band(i + 1, a), band(i + 1, b), band(i, b)], color)
    for j in range(3760, 3810, 6):
        r.marking(j, j + 3, -0.3, 0.12)
    r.across(3806, -7.2, r.limit(3806, 1), 0.186)
    r.marking(3761, 3811, lambda i: -r.limit(i, -1) + 2.9, 0.16)
    r.marking(3811, 3831, lambda i: -r.limit(i, -1) + 2.9 * (3831 - i) / 20, 0.16)
    r.marking(269, 322, lambda i: -r.limit(i, -1) + 2.9 * (322 - i) / 53, 0.146)
    s.flush("Orange apex bands and pit dividers")
    r.walls(opening, branding, lambda i, d: not (d < 0 and (i >= 3925 or i < 157)))
    track.distance_boards(
        r,
        [
            (199, 1, [150, 100, 50]),
            (670, -1, [50, 100]),
            (1174, 1, [100, 50]),
            (1943, -1, [150, 100, 50]),
            (2621, -1, [150, 100, 50]),
            (3812, -1, [150, 100, 50]),
        ],
    )
    r.signs([(1393, 1, "zone"), (2770, -1, "zone"), (3962, 1, "zone")])


def finish():
    views = [
        ("Paddock", s.pt(4, 146, 13.9), s.pt(25, 55, 8.1), 32),
        ("Senna corner", s.pt(161, 364, 89), s.pt(61, 493, 5), 29),
        ("Pont des Îles", s.at(1770, -1.6, 3.26), s.at(1860, 1, 6), 32),
        ("L’Épingle", s.pt(-276, -1188, 109), s.pt(-373, -1381, 12), 32),
        ("Wall of Champions", s.at(3814, 1.7, 3.97), s.at(3888, 1, 4.56), 23),
        ("Île Notre-Dame", s.pt(1120, -1620, 1380), s.pt(-157, -555, 2), 36),
    ]
    markers = [
        (i, f"T{n:02}  {label}") for n, (i, label) in enumerate(zip(s.data["turns"], NAMES, strict=True), 1)
    ]
    s.finish(views, markers, s.native_dir, sun_position=s.pt(-285, 348, 486), notes="MONTREAL.md")


track.start_survey("montreal", service=(170, 462), reach=(-2.65, -4.8))
road = track.Autodrome(WIDTH, WALL, track.landscape(), "montreal")
roadbed(road)
venue = Venue(road)
quebec.build(venue)
road.graphics.flush()
finish()
