"""Circuit de Barcelona-Catalunya, Spanish Grand Prix 2024."""

# ruff: noqa: E402
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import montmelo
import studio as s
from events import Venue
from trackside import Z

if s.key != "Barcelona":
    raise ValueError("Expected the Barcelona survey")

# Metres along Norris's lap 51. Signed offsets are positive to the right.
# The first row and the pit exit are after the timing line.
# fmt: off
WIDTH = {0:14.6, 248:14.6, 472:14.4, 691:13.7, 778:13.1, 860:13.7, 1090:13.1,
         1380:13.6, 1460:13.5, 1670:13.1, 1970:13.2, 2120:13.45, 2260:13.9, 2430:13,
         2620:13.6, 2800:13, 3020:13.4, 3300:13.6, 3450:14.1, 3650:13.4, 3870:14.4,
         4040:13.2, 4270:13.6, 4420:14.8, 4520:14.6}
WALL = {
 -1: {0:11.9,280:11.8,418:12.4,576:12.6,722:13.6,761:20,792:39,810:47,831:34,
      874:24,917:19.8,978:18,1042:20,1140:25,1210:27,1280:25,1340:19.7,1450:12.5,
      1530:12.4,1587:21.3,1635:37,1684:44,1736:32.3,1780:24,1830:17.8,1940:13.3,
      2030:13.8,2090:15.1,2187:13.6,2240:11.7,2308:10.8,2390:13.6,2448:13.2,
      2490:15.5,2540:26.9,2580:27.8,2620:20.1,2690:13.1,2750:13.7,2797:21.7,
      2840:27.3,2880:30,2920:23.3,2998:19,3070:12,3189:12.8,3300:13.7,3376:16.5,
      3410:21.5,3490:21.4,3565:15.5,3600:17,3642:20.5,3700:28.1,3755:29.4,3812:19,
      3870:15.1,3930:19,3987:32.2,4038:38,4067:34.9,4117:25.1,4161:20.5,4192:27,
      4250:38.4,4287:39.5,4330:32.9,4380:26.5,4440:17.9,4527:12.4},
  1: {0:9.3,256:9.5,328:9.5,370:12,405:15.2,512:16.5,585:16,738:12.9,798:14.3,
      851:22.6,912:26,951:20.8,1020:14,1113:11.4,1220:11.9,1344:13.8,1550:12.8,
      1620:12,1687:12.2,1797:14,1930:16,1998:20,2051:31,2090:36.5,2123:33.1,
      2163:25.5,2236:17,2320:14.1,2398:17.8,2441:29.4,2483:35.7,2520:33,2565:22.9,
      2610:16,2675:13.1,2785:12.4,2831:14,2915:12,3108:12.7,3267:11.8,3352:13.4,
      3382:24.1,3410:37.2,3445:35.5,3484:29.2,3548:22,3610:16.2,3713:13.9,3820:14.8,
      3919:15.6,3952:25.4,3997:49.8,4050:57.8,4080:62.2,4092:58,4101:34,4110:17.7,4163:19,4237:19.1,4315:9,4472:9.1},
}
KERBS = [
    (592,761,-1,1.62),(770,839,1,1.36),(840,933,-1,1.53),(928,1012,1,1.43),(1026,1213,1,1.19),
    (1265,1340,-1,1.14),(1455,1624,-1,1.5),(1642,1754,1,1.37),(1892,2040,1,1.51),
    (2040,2117,-1,1.33),(2118,2265,1,1.49),(2401,2486,1,1.46),(2441,2519,-1,1.34),
    (2538,2624,1,1.34),(2627,2793,-1,1.42),(2804,2900,1,1.34),(2922,3061,-1,1.53),
    (3190,3374,1,1.46),(3383,3461,-1,1.38),(3533,3618,-1,1.31),(3651,3767,1,1.27),
    (3802,3962,-1,1.5),(3957,4041,1,1.34),(4076,4247,-1,1.49),(4314,4349,1,1.16),(4366,4561,-1,1.59)]
NAMES = ["Elf", "Renault approach", "Renault", "Repsol", "Seat", "Descent", "Würth", "Würth exit",
         "Campsa", "La Caixa", "Stadium approach", "Banc Sabadell", "Europcar", "New Holland"]
GRAVEL = {
    -1: [(769,851),(1004,1340),(1593,1827),(2541,2667),(2787,2986),(3650,3817),
         (3955,4118),(4219,4483)],
    1: [(1993,2260),(2393,2561),(3355,3518)],
}
# fmt: on


def fork(i, side):
    return side > 0 and (320 <= i < 505 or 4241 <= i < 4314)


def boards(i, side):
    if 413 <= i < 601 and side < 0:
        return None
    for end, tile in [
        (1024, "energy"),
        (1216, "event"),
        (1364, None),
        (1584, "cloud"),
        (1652, "zero"),
        (1800, "zero" if side < 0 else "event"),
        (1936, "sea" if side < 0 else "time"),
        (2016, "time"),
        (2112, "event"),
        (2372, "tyre"),
        (2764, "sea"),
        (2900, "consulting"),
        (3060, "event" if side < 0 else "depot"),
        (3496, "depot"),
        (3656, "exchange"),
        (3796, "computer"),
        (3896, "phone"),
        (4336, "air"),
    ]:
        if i < end:
            return tile
    return "energy"


def paint(r):
    red = s.mat("Runoff paint", "e2142e", grain=5)
    blue = s.mat("Runoff paint", "037acf", grain=3)
    purple = s.mat("Runoff paint", "661834", grain=4)
    ink = s.mat("Runoff paint", "1b234d", grain=5)
    for a, b, side, gap, width, color in [
        (567, 737, -1, 1.56, 3.23, red),
        (737, 793, -1, 1.60, 3.6, r.green),
        (809, 960, -1, 1.55, 7.1, blue),
        (932, 1016, 1, 1.4, 2.5, red),
        (1016, 1346, -1, 0.05, 2.23, red),
        (1230, 1313, -1, 2.32, 4.25, blue),
        (1448, 1590, -1, 1.48, 2.39, red),
        (1590, 1654, -1, 1.48, 5.76, r.green),
        (2041, 2116, -1, 1.35, 3.04, red),
        (2114, 2264, 1, 1.52, 2.4, r.green),
        (2386, 2539, 1, 1.46, 2.09, red),
        (2440, 2517, -1, 1.36, 2.22, red),
        (2445, 2514, -1, 3.58, 3.62, ink),
        (2535, 2622, 1, 1.36, 3.42, r.green),
        (2547, 2601, 1, 2.07, 0.39, r.gold),
        (2621, 2791, -1, 1.48, 2.65, r.green),
        (2802, 2898, 1, 1.29, 2.28, red),
        (2921, 3051, -1, 1.48, 2.38, r.green),
        (3382, 3443, -1, 1.36, 2.26, red),
        (3389, 3464, 1, 8.23, 3.84, r.green),
        (3430, 3568, 1, 0.09, 3.2, red),
        (3561, 3616, -1, 1.32, 2.1, red),
        (3561, 3616, -1, 3.42, 2.8, r.green),
        (3654, 3767, 1, 1.31, 2.4, r.green),
        (3788, 3948, -1, 1.5, 2.88, r.green),
        (3955, 4116, -1, 1.48, 2.84, red),
        (3957, 4042, 1, 1.32, 2.98, red),
        (3961, 4034, 1, 4.3, 9.83, purple),
        (4105, 4180, -1, 1.52, 4.14, r.green),
        (4180, 4360, -1, 1.51, 3.41, red),
        (4360, 4527, -1, 1.58, 3.45, r.green),
    ]:
        r.stripes(a, b, side, width, color, gap, 0.024 if color == r.gold else 0.013)
    for a, b, d in [(2134, 2249, 1), (2923, 3043, -1), (3829, 3944, -1)]:
        for offset, width, m in [(0, 0.35, s.white), (0.38, 0.19, ink)]:
            r.marking(a, b, lambda i: d * (r.limit(i, d) - 0.18 - offset), width, m, level=0.022)
    # Diamond-shaped identifiers painted into the no-cut ribbons.
    for a, b, d in [(592, 750, -1), (963, 1008, 1), (2431, 2480, 1), (4211, 4283, -1)]:
        for i in range(a, b - 4, 4):
            x = d * (r.limit(i, d) + 1.6)
            s.poly([r.at(i, x, 0.019), r.at(i + 2, x + d * 0.94, 0.019), r.at(i + 3, x, 0.019)][::d], s.white)
    for first, side, gap, depth, tile in [
        (849, -1, 2.02, 5.74, "energy"),
        (1598, -1, 1.7, 4.6, "zero"),
        (2461, -1, 3.67, 3.54, "sea"),
        (3983, 1, 4.4, 8.6, "air"),
    ]:
        # Lay out one panel following the turn rather than a planar decal.
        for j in range(20):
            r.graphics.quad(
                [
                    r.at(
                        first + j + x,
                        side * (r.limit(first + j + x, side) + gap + (y if side < 0 else 1 - y) * depth),
                        0.039,
                    )
                    for x, y in [(0, 0), (1, 0), (1, 1), (0, 1)]
                ],
                tile,
                j / 20,
                (j + 1) / 20,
            )
    s.flush("Catalunya · runoffs and escape lanes")


def chicane(r):
    """Outline the retired F1 chicane inside the fast right at Turn 13.

    Projected offsets from the Montmeló raceway ways listed in the map
    notes. The old route cuts across the approach and rejoins sharply.
    It is scenery only, with no connection to the replay route.
    """
    from trackside import interpolate

    alignment = interpolate(
        {
            3959: 10,
            3978: 22,
            3995: 32,
            4001: 35,
            4028: 42,
            4075: 48,
            4083: 49,
            4090: 47,
            4093: 44,
            4095: 39,
            4099: 15,
            4102: 9,
        },
        s.N,
    )

    def strip(i):
        d = alignment[i]
        half = 5.85 + min(1, abs(alignment[i + 1] - alignment[i - 1]) / 3) * 3.37
        return max(d - half, 8.2), min(d + half, r.barrier(i, 1) - 0.23)

    for i in range(3961, 4101):
        for f, g, h, color in [
            (0, 1, 0.004, r.pavement),
            (0.015, 0.032, 0.009, s.white),
            (0.966, 0.983, 0.009, s.white),
        ]:
            pts = []
            for j, t in [(i, f), (i, g), (i + 1, g), (i + 1, f)]:
                a, b = strip(j)
                pts.append(r.at(j, a + t * (b - a), h))
            s.poly(pts, color)
    for i in range(4040, 4088):
        a, b = [strip(j)[0] for j in [i, i + 1]]
        s.poly(
            [r.at(i, a - 1, 0.011), r.at(i, a, 0.011), r.at(i + 1, b, 0.011), r.at(i + 1, b - 1, 0.011)],
            s.red if i // 3 % 2 else s.white,
        )
    s.flush("Unused chicane · Copa Catalunya")


def pit_retaining_wall(r, lane):
    """The access ramp descends behind the wall on drivers’ right."""
    for i in range(85, 282):
        a, b = [lane(k, 10.6, 0.11) for k in (i, i + 1)]
        s.panel(a - s.Z * 0.51, b - s.Z * 0.51, 1.74, s.concrete)
        s.rod(a + s.Z * 1.21, b + s.Z * 1.21, 0.067, s.steel, 5)
        if i % 4 == 0:
            s.rod(a + s.Z * 1.18, a + s.Z * 3.63, 0.076, s.iron, 5)
            s.rod(a + s.Z * 3.61, lane(i + 4, 10.6, 3.72), 0.041, s.steel, 5)
        if i % 6 == 0 and i < 276:
            b = lane(i + 6, 10.6, 0.11)
            u = s.unit(b - a)
            p = (a + b) * 0.5 + s.Z * 0.54 + s.left(u) * 0.06
            r.graphics.panel(p, -u, (b - a).length, 1.09, "air")
    s.flush("Pit entry · retaining wall")
    for j in (189, 602):
        s.poly(
            [lane(j, -1.88, 0.032), lane(j, 5.54, 0.032), lane(j + 1, 5.54, 0.032), lane(j + 1, -1.88, 0.032)],
            s.white,
        )
    s.flush("Pit lane · timing bands")


def pavement(r):
    s.group("02   /   Race route and pit entry")
    lane = track.service_lane(r, 46, 686, depth=13.64, grade=(36, 820), markings=(42, 740))
    # Tarmac on the pit side of the wall, out to the surveyed fast lane.
    # The green strip beneath the timing boxes is paint on this pavement.
    for j in range(70, 692):
        for x, y, h, material in [(-7.61, -3.43, -0.068, r.pavement), (-4.68, -2.1, 0.006, r.green)]:
            s.poly([lane(j, x, h), lane(j, y, h), lane(j + 1, y, h), lane(j + 1, x, h)], material)
    s.flush("Service road · timing side")["contact_material"] = r.pavement.name

    def edges(i, side):
        if fork(i, side):
            return []
        if side == 1 and 3964 <= i < 4097:
            return [(0, 0.27, r.pavement), (0.27, 1, r.grass)]
        if side == 1 and (i >= 3952 or i < 322):
            return [(0, 1, r.pavement)]
        if any(a <= i < b for a, b in GRAVEL[side]):
            return [(0, 0.28, r.pavement), (0.28, 0.89, r.sand), (0.89, 1, r.grass)]
        if 731 < i < 916 or 1960 < i < 2254 or 2374 < i < 2653 or 3336 < i < 4096:
            return [(0, 0.71, r.pavement), (0.71, 1, r.grass)]
        return [(0, 1, r.grass)]

    r.verge(edges)
    # Paint continuous edges outside the two pit junctions. The racing
    # line in the telemetry crosses the centre of the track as it peels
    # off. The entry markings follow the outside of the bend instead.
    r.kerbs(KERBS, (s.white, s.red))
    r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.09, 0.158)
    for start, stop in [(0, 320), (426, 4180), (4314, s.N)]:
        r.marking(start, stop, lambda i: r.limit(i, 1) - 0.09, 0.158)
    s.flush("White lines")
    r.grid(70, 20)
    chicane(r)
    paint(r)
    pit_retaining_wall(r, lane)
    for j in range(4241, 4282):
        s.poly(
            [r.at(j, 6.12, -0.061), r.at(j, 18.04, -0.08), r.at(j + 1, 18.04, -0.08), r.at(j + 1, 6.12, -0.061)],
            r.pavement,
        )
    r.link(4282, 4314, 1, lambda j: lane(j - 4240, -2.12, -0.017))
    r.link(320, 505, 1, lambda j: lane(min(876, j + 371), -2.15, -0.017))
    slab = s.flush("Paved forks")
    slab["pit_fork"] = True
    slab["contact_material"] = r.pavement.name

    def guide(first, last, a, b):
        d0 = (a - r.at(first)).dot(r.right[first])
        d1 = (b - r.at(last)).dot(r.right[last])

        def cross(j):
            d = d0 + (j - first) * (d1 - d0) / (last - first)
            return [r.at(j, d, 0.039), r.at(j, d + 0.15, 0.039)]

        for k in range(first, last):
            s.poly(cross(k) + cross(k + 1)[::-1], s.white)

    for side in (-1.9, 2.59):
        guide(4180, 4282, r.at(4180, 6.62), lane(42, side))
        stop = 426 if side > 0 else 452
        guide(369, stop, lane(740, side), r.at(stop, r.limit(stop, 1) - 0.09 if side > 0 else 2.68))
    r.marking(452, 497, lambda i: 2.68 - (i - 452) * 0.035, 0.15, period=6, paint=3)
    s.flush("Service entrance curves")
    # Most viewing banks are protected by the set-back and double rails.
    r.walls(
        fork,
        boards,
        lambda i, d: (d < 0 and (i < 769 or i > 4340 or 2492 < i < 2722 or 3660 < i < 3941))
        or (d > 0 and (1160 < i < 1649 or 2607 < i < 2757 or 2989 < i < 3219)),
    )
    track.distance_boards(
        r,
        [
            (792, -1, [150, 100, 50]),
            (1628, -1, [150, 100, 50]),
            (2041, 1, [100, 50]),
            (2460, 1, [100, 50]),
            (2820, -1, [50]),
            (3387, 1, [150, 100, 50]),
            (3967, -1, [100, 50]),
        ],
    )
    track.facing_rail(r, [(416, 599, -1), (1218, 1362, -1), (1928, 1984, -1)], s.steel)


def finish():
    markers = list(zip(s.data["turns"], [f"T{j + 1:02}  {name}" for j, name in enumerate(NAMES)], strict=True))
    views = [
        ("Tribuna Principal", s.at(4521, 1, 6.1), s.at(117, 0, 9.7), 29),
        ("Elf", s.pt(-539, 483, 84), s.pt(-434, 604, 2), 39),
        ("Repsol and Seat", s.pt(-348, 531, 144), s.pt(-535, 304, 19), 34),
        ("Rooftop", s.pt(-146, -305, 64), s.pt(-42, -247, 34), 35),
        ("Stadium", s.pt(-46, -448, 86), s.pt(-168, -391, 34), 33),
        ("Montmeló", s.pt(540, 547, 1795), s.pt(-278, 53, 14), 42),
    ]
    s.finish(views, markers, s.native_dir, sun_position=s.pt(-269, 332, 662), notes="BARCELONA.md", clouds=True)


track.start_survey("barcelona", service=(181, 625))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "barcelona")
road.grass.diffuse_color = s.rgb("576534")
pavement(road)
venue = Venue(road)
montmelo.build(venue)
road.graphics.flush()
finish()
