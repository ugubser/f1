"""Albert Park, March 2024. Use blender -b --factory-startup -P melbourne.py -- Melbourne."""

from pathlib import Path
from math import sin, pi
import sys
import json

# Blender runs entry scripts outside the package directory.
# ruff: noqa: E402
root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import studio as s
import lakeside
from trackside import Road, Graphics, footing, ground_material, Z
from events import Venue
from circuit import floor_at, ground_index
from native import pennants

if s.key != "Melbourne":
    raise ValueError("Expected the Melbourne survey")

# Widths are visual estimates along the 2024 race line. Inside kerbs pinch
# towards each apex, while outside setbacks leave room for the gravel traps.
# fmt: off
VERGES={
    -1: {0:6.1,195:6.1,264:6.1,312:8.7,360:7.7,403:5.95,475:6.1,570:6.3,900:6.18,981:6.1,
         1046:8.2,1095:6.6,1197:5.95,1260:6.1,1350:6.1,1408:7.38,1500:6.1,1610:6,1760:6.1,
         1824:8,1908:5.95,1970:6.1,2100:6.68,2215:6.1,2380:6.2,2575:6.4,2980:6.4,3165:7,
         3244:5.95,3292:7.2,3360:8.8,3430:5.95,3575:6.55,3860:6.52,3980:6.1,4063:8.6,4150:6.1,
         4270:6.1,4325:8.3,4410:6.1,4510:7.6,4570:5.95,4625:7.82,4690:7.5,4740:7.2,4804:6.1,4935:6.1},
    1: {0:7.2,227:7.24,260:7.6,320:5.95,355:6.1,406:8.65,502:6.1,600:5.96,900:6.16,980:7.42,
        1050:5.95,1110:6.25,1195:8.52,1260:6.74,1320:6.52,1401:5.95,1470:7,1600:6.06,1770:7.6,
        1828:5.95,1908:8.4,2010:6.1,2135:6.1,2280:6.6,2475:5.96,2800:6.08,3150:6.1,3245:8.45,
        3330:6.1,3363:5.95,3430:8.05,3580:6.3,3830:6.1,3970:7.9,4071:5.95,4140:6.9,4260:7.1,
        4335:5.95,4400:6.65,4507:6.1,4571:8.65,4630:6.1,4722:6.1,4770:6.8,4885:7.18}
}
WALLS={
    -1:{0:9.2,220:9.52,273:10.2,305:23,326:33,350:31,381:14.9,400:10.2,505:8.7,787:9,948:9.55,
        993:16,1035:29,1056:37,1092:23,1153:10.8,1205:8.45,1310:10.41,1386:17,1410:22,1455:15.4,
        1540:8.1,1705:9.4,1772:12,1819:27.5,1855:23,1915:10.8,2005:15,2118:14,2257:11.2,2400:10.3,
        2630:10.15,2812:12.8,2960:10.35,3124:10.1,3240:11.57,3303:21,3360:33.8,3416:20.66,
        3508:8.9,3884:9.21,3975:10.7,4020:19.2,4060:30.6,4086:25.52,4160:10.25,4261:9.89,
        4320:23.2,4367:15.6,4434:8.9,4545:9.66,4571:8.74,4627:9.82,4720:23.5,4773:16.2,4848:9.17},
    1:{0:8.65,60:8.92,109:13.89,169:13.29,244:12.25,269:12.05,320:10.24,361:13.81,400:21.41,479:9.7,641:8.6,
       934:9,1016:10.4,1059:8.2,1118:9.72,1186:18.2,1252:10.1,1375:9.27,1406:8.56,1511:8.74,
       1754:9.02,1828:8.02,1916:17.18,2000:9.1,2105:8.5,2234:8.5,2456:8.96,2730:9.33,3021:8.96,
       3150:9.4,3220:11.3,3254:18,3300:13.93,3360:10.4,3447:11.7,3528:9.06,3920:9.16,
       4032:9.27,4070:8.1,4180:9.47,4285:8.71,4338:8.5,4400:11.26,4492:9.28,4563:24.03,
       4601:24.17,4664:11.08,4732:8.73,4810:8.72}
}
KERBS=[
    (294,352,1,1.2),(370,438,-1,1.38),(415,483,1,1),(1017,1074,1,1.32),(1067,1120,-1,1.2),
    (1168,1220,-1,1.31),(1213,1270,1,.86),(1370,1434,1,1.22),(1422,1487,-1,1.27),
    (1801,1857,1,1.26),(1874,1955,-1,1.43),(2061,2166,1,.88),
    (3209,3272,-1,1.37),(3282,3317,1,.92),(3320,3402,1,1.32),(3388,3500,-1,1.2),
    (4037,4090,1,1.25),(4070,4137,-1,1.42),(4293,4362,1,1.38),(4358,4423,-1,1.1),
    (4541,4601,-1,1.14),(4610,4658,1,.92),(4715,4778,1,.94),(4763,4848,-1,1.06),
]
GRAVEL={-1:[(285,376),(997,1113),(1386,1453),(1787,1879),(3260,3459),(4016,4129),(4288,4398),(4689,4781)],
        1:[(372,454),(1170,1225),(1883,1960),(3214,3264),(4525,4614)]}
PAINT={-1:[(383,445),(1089,1189),(1440,1499),(1853,1951),(3385,3507),(4095,4164),(4372,4420),(4764,4850)],
       1:[(296,366),(423,481),(1192,1266),(1376,1447),(3319,3396),(4576,4644)]}
BRIDGES=[(179,"time"),(815,"tyre"),(1651,"energy"),(2256,"cloud"),(2656,"zero"),(2997,"zero"),
         (3801,"sea"),(4238,"air"),(4432,"exchange")]


# fmt: on


def sponsor(i, d):
    if 3992 <= i < 4052 and d == -1 or 4264 <= i < 4316:
        return "event"
    if i >= 4640 or i < 436:
        if 5016 <= i < 5096 or 5180 <= i < 5236 or 28 <= i < 116:
            return "city"
        return "time"
    for end, name in [
        (1060, "tyre"),
        (1192, "event"),
        (1796, "energy"),
        (2076, "computer"),
        (2420, "cloud"),
        (3212, "zero" if d > 0 else "drive"),
        (3588, "compute"),
        (4036, "sea"),
        (4320, "air"),
        (4560, "exchange"),
    ]:
        if i < end:
            return name
    return "event"


def skip(i, d):
    return d == 1 and (4665 <= i < 4792 or 61 <= i < 184)


def terrain():
    s.group("01   /   Albert Park Lake and parkland")
    turf = ground_material("Turf · summer", "879453", "trackside/sparse_grass_diff_1k.jpg", 0.37, 0.41)
    meadow = ground_material("Turf · meadow", "7f9249", "trackside/sparse_grass_diff_1k.jpg", 0.36, 0.38)
    suburb = s.mat("Turf · hinterland", "707b52")
    surfaces = {
        "oval": s.mat("Turf · sports oval", "7b953a"),
        "court": s.mat("Practice courts", "417c6f"),
        "fairway": s.mat("Turf · fairway", "658443"),
        "green": s.mat("Turf · green", "88a931"),
        "bunker": s.mat("Golf bunker", "e4d7ae"),
        "path": s.mat("Garden path", "b29f85"),
        "street": s.mat("Public road", "575655"),
    }
    earth = s.mesh(
        "Landform",
        [(x, -z, y) for x, z, y in s.data["ground"]],
        s.data["faces"],
        [turf, meadow, suburb, *(surfaces[k] for k in s.data["surfaces"])],
        s.data["field"],
    )
    earth["support_layer"] = "terrain"
    surfaces = ground_index([earth])

    def floor(p):
        return floor_at(surfaces, p.x, p.y)

    # The water extends under the triangulated banks, including the islands.
    s.sea.name = "Marina"
    water = s.mat("Water", "153736", 0.25, 0.12, grain=0.76)
    s.box(s.pt(0, -400, -1.00), 4100, 4150, 0.16, water)
    s.flush("Open water")
    return floor


def circuit(r):
    s.group("02   /   Public roads and temporary street circuit")
    pit = [s.pt(*p) for p in s.data["pit"]]
    s.scene["pit_line"] = [v for p in pit for v in (p.x, p.z, -p.y)]
    lane = r.asphalt(pit, 3.98)

    def verge(i, d):
        if skip(i, d):
            return []
        if d == 1 and (i >= 4792 or i < 61 or 184 <= i < 270):
            return [(0, 1, r.pavement)]
        if any(a <= i < b for a, b in GRAVEL[d]):
            return [(0, 0.21, r.grass), (0.21, 0.946, r.sand), (0.946, 1, r.grass)]
        if any(a <= i < b for a, b in PAINT[d]):
            return [(0, 0.51, r.apron), (0.51, 1, r.grass)]
        return [(0, 1, r.grass)]

    r.verge(verge)
    r.kerbs(KERBS)
    for d in (-1, 1):
        if d == -1:
            r.marking(0, s.N, lambda i: -r.limit(i, -1) + 0.082)
        else:
            r.marking(186, 4658, lambda i: r.limit(i, 1) - 0.076)
            r.marking(4792, s.N + 61, lambda i: r.limit(i, 1) - 0.077)
    r.marking(4874, 5521, -2.81, 0.137)
    for j in range(20):
        i = 5186 - j * 8
        offset = 2.6 if j % 2 else -2.6
        r.across(i, offset - 1.38, offset + 1.38, 0.132)
        for d in (-1, 1):
            r.marking(i - 2, i, offset + d * 1.31, 0.102)
        r.across(i - 1, offset - 0.165, offset + 0.165, 0.1, r.gold)
    r.across(0, -5.48, 7.28, 0.34)
    r.across(5194, -5.45, 7.18, 0.23)
    for j in range(46):
        offset = -5.43 + j * 0.275
        r.across(1 + (j % 2), offset, offset + 0.279, 0.279, s.black)
        r.across(1 + (1 - j % 2), offset, offset + 0.279, 0.279, r.up)
    for a, b, c in [
        (500, 1008, 0.16),
        (1196, 1255, 1.0),
        (1548, 1687, -0.37),
        (1980, 2219, 1.15),
        (2200, 2470, 1),
        (2466, 2546, -0.21),
        (3452, 3702, 0.44),
        (4134, 4280, 0.12),
        (4404, 4528, 0.46),
    ]:
        r.marking(a, b, c, 0.105, r.up, 12, 3)
    for a, b, c in [
        (711, 970, -2.65),
        (1480, 1548, 2.76),
        (1965, 2079, -1.78),
        (2245, 3213, 1.57),
        (3780, 4028, -2.65),
        (3544, 3980, 3.35),
        (4133, 4280, 2.95),
    ]:
        r.marking(a, b, c, 0.097, r.up, 8, 3)
    for j in (-0.098, 0.098):
        r.marking(2094, 2240, j, 0.098)
        r.marking(2429, 2540, j, 0.103)
    # Public street paint is still visible during the weekend.
    for start, stop in [(1195, 1385), (1474, 1610), (2218, 2408), (2888, 3184), (3492, 3838), (4100, 4268)]:
        d = 1 if start < 1700 else -1
        r.marking(start, stop, lambda i: d * (r.limit(i, d) - 0.42), 0.098, r.gold, 7, 4)
    # Remnants of the divided carriageway visible on the pole lap.
    r.marking(1225, 1304, 0.52, 0.128, r.gold)
    r.marking(1225, 1304, 0.74, 0.14)
    r.marking(1225, 1304, lambda i: 2.82 - 0.025 * (i - 1225), 0.15)
    for i in range(1236, 1296, 6):
        r.marking(i, i + 1, lambda j: 0.82 + (j - i) * (1.74 - 0.023 * (i - 1225)), 0.24)
    r.marking(1480, 1546, -4.47, 0.13, r.gold)
    r.marking(1547, 1720, 4.62, 0.13, r.gold)
    r.marking(2029, 2340, 4.41, 0.13, r.gold)
    r.marking(2394, 2568, -2.84, 0.124)
    r.marking(2568, 3218, -3.67, 0.135)
    r.marking(2650, 2984, -5.7, 0.118, r.gold)
    r.marking(3445, 3588, -3.21, 0.128, r.gold)
    r.marking(3489, 3731, -2.95, 0.115)
    r.marking(3607, 3733, 3.63, 0.134, r.gold)
    r.marking(3812, 4020, -5.44, 0.113, r.gold)
    r.marking(4111, 4240, -4.75, 0.122, r.gold)
    for i in range(220, 298, 13):
        r.across(i, -4.54, 4.41, 0.083)
    r.marking(1058, 1119, -5.35, 0.154, r.gold)
    # Red paint on the inside of the heavy braking zones ends before
    # the catch fence. The pit-entry separator sits beside its own lane.
    for a, b, d in [(1021, 1069, 1), (1807, 1845, 1), (4049, 4084, 1), (4555, 4586, -1)]:
        r.marking(a, b, lambda i: d * (r.limit(i, d) + 1.63), 0.55, s.red, level=0.054)
    r.marking(4679, 4780, lambda i: r.limit(i, 1) + 1.71, 1.53, s.black, level=0.015)
    for i in (947, 1011):
        r.across(i, -4.6, 4.6, 0.21)
        for j in range(-5, 6):
            r.marking(i + 1, i + 4, j * 0.79, 0.27)
    for i in (1047, 1199, 1830, 4070, 4570):
        d = -1 if i in (1199, 4570) else 1
        for k in range(i - 6, i + 8):
            p = r.at(k, d * (r.limit(k, d) + 1.33), 0.082)
            q = r.at(k + 1, d * (r.limit(k + 1, d) + 1.33), 0.082)
            s.rod(p, q, 0.115, s.red, 6)
    s.flush("Street paint and apex bollards")
    # Join the measured pit road through the fence openings. Keep the
    # apron and garage lane below the two tire-contact ribbons.
    for i in range(len(pit) - 1):
        for d, w in [(-1, -5.8), (1, 11.4)]:

            def section(j):
                factor = min(1, j / 100, (len(pit) - 1 - j) / 80)
                return [lane(j, d * 3.98, -0.006), lane(j, d * 3.98 * (1 - factor) + w * factor, -0.045)]

            s.poly(section(i)[::d] + section(i + 1)[::-d], r.pavement)
        for a in (-2.75, 2.7):
            s.poly(
                [
                    lane(i, a, 0.023),
                    lane(i, a + 0.135, 0.023),
                    lane(i + 1, a + 0.135, 0.023),
                    lane(i + 1, a, 0.023),
                ],
                r.gold if i <= 96 or i > 574 else r.up,
            )
    s.flush("Pit apron and separator")["contact_material"] = r.pavement.name
    for i, j in ((61, 184), (4665, 4792)):
        for k in range(i, j):

            def fill(a):
                edge = r.limit(a, 1)
                return [r.at(a, edge, -0.003), r.at(a, edge + 8, -0.09)]

            s.poly(fill(k) + fill(k + 1)[::-1], r.pavement)
    r.marking(4626, 4778, 3.48, 0.185, r.gold, 8, 4, 0.036)
    r.marking(61, 268, lambda i: 4.46 + 1.53 * (i - 61) / 207, 0.147, r.up, 1, 1, 0.036)
    s.flush("Pit entry and exit")["contact_material"] = r.pavement.name
    s.group("03   /   Advertising and temporary fencing")
    r.walls(skip, sponsor, lambda i, d: True)
    for j in (320, 1043, 1824, 3246, 4062, 4570):
        d = -1 if j not in (3246, 4570) else 1
        for delta, label in ((150, "distance"), (100, "hundred"), (50, "fifty")):
            k = j - delta
            if skip(k, d):
                continue
            p = r.roadside(k, d, -0.16, 2.34)
            u = r.right[k] * 0.8 - s.heading(k) * (0.6 * d)
            s.box(p, 1.35, 0.13, 0.91, s.iron, u)
            r.graphics.panel(p - s.left(u) * 0.09, u, 1.34, 0.9, label)
    s.flush("Brake markers")


def weekend(v):
    s.group("04   /   Spectator enclosures and hospitality")
    # Direction follows the local road tangent. Stand origins are the front
    # of the lowest tier. Separate bays leave access to each pedestrian gate.
    v.stand("Fangio", 5126, -1, 13.85, 247, 29, "partial", rise=0.39, banner="city")
    v.stand("Senna", 4880, -1, 16.3, 157, 23, "open", banner="time")
    v.stand("Prost", 4748, -1, 31.6, 114, 26, "partial", banner="city", yaw=0.044)
    v.hospitality("Paddock Club exit", 86, 1, 24, 116, levels=2, depth=12, roof=False, sign="time")
    v.hospitality("Main straight lounge", 94, -1, 15.8, 122, levels=1, depth=11, roof=True, sign="time")
    v.stand("Jones", 249, 1, 24.0, 103, 21, "partial", banner="time", yaw=0.03)
    v.stand("Brabham", 346, -1, 39.8, 135, 21, "scallop", banner="time", yaw=0.12)
    v.stand("Brabham return", 288, -1, 23.6, 58, 14, "open", banner="time", yaw=0.1)
    v.stand("Turn two rise", 423, 1, 26.2, 96, 17, "open", banner="tyre", yaw=-0.15)
    v.hospitality("Turn two suites", 493, 1, 18.5, 46, levels=1, roof=True, sign="event")
    v.stand("Piquet", 932, -1, 17.8, 77, 14, "partial", banner="tyre")
    v.stand("Brock", 1032, -1, 39, 98, 16, "open", banner="event")
    v.stand("Hill", 1115, 1, 18.6, 73, 15, "open", banner="event")
    v.hospitality("Lakeside terrace", 1197, -1, 27.5, 54, levels=2, depth=7, sign="event", yaw=0.02)
    v.hospitality("Lakeside lounge", 1217, 1, 25.3, 56, levels=2, roof=False, sign="energy", yaw=0.19)
    v.stand("Albert Road", 1446, -1, 27.3, 100, 14, "open", banner="energy")
    v.lawn(1630, -1, 16, 90, 3)
    v.stand("Northern bend", 1821, -1, 39, 86, 14, "open", banner="computer")
    v.stand("Lakeside reserve", 1965, -1, 21, 84, 13, "open", banner="computer")
    v.embankment(2029, 2137, -1, 5)
    v.embankment(2147, 2235, -1, 6)
    v.hospitality("Lakeside marquees", 2307, -1, 18, 58, levels=1, sign="cloud")
    v.embankment(2367, 2475, -1, 6)
    v.embankment(2504, 2608, -1, 6)
    v.embankment(2699, 2813, -1, 6)
    v.embankment(2837, 2925, -1, 6)
    v.embankment(3051, 3161, -1, 6)
    v.hospitality("Lakeside Club", 3203, -1, 17.8, 66, levels=2, sign="zero", yaw=0.11)
    v.stand("Waite", 3305, -1, 37.6, 91, 21, "open", banner="compute", yaw=0.06)
    v.stand("Clark", 3413, -1, 32.2, 102, 18, "partial", banner="compute", yaw=-0.02)
    v.hospitality("Golf course terrace", 3504, -1, 18, 54, levels=1, sign="sea")
    v.embankment(3545, 3625, -1, 4)
    v.embankment(3805, 3909, -1, 4)
    v.stand("Stewart", 4024, -1, 35, 88, 15, "open", banner="air")
    v.hospitality("Queens Road Club", 4107, -1, 35, 69, levels=2, sign="air", yaw=-0.22)
    v.stand("Ricciardo", 4318, -1, 30, 102, 19, "open", banner="air")
    v.hospitality("Race Cube", 4505, 1, 21, 73, levels=2, sign="exchange", yaw=0.09)
    v.stand("Schumacher", 4572, 1, 37.8, 83, 21, "scallop", banner="event")
    v.stand("Webber", 4643, -1, 22, 72, 16, "partial", banner="time")
    for args in [
        (307, 1, 21),
        (413, 1, 19),
        (1037, -1, 35),
        (1199, -1, 14),
        (1413, -1, 25),
        (1828, -1, 31),
        (2281, -1, 16),
        (2573, -1, 15),
        (3353, -1, 37),
        (4060, -1, 34),
        (4321, -1, 26),
        (4560, 1, 30),
        (4713, -1, 29),
    ]:
        v.screen(*args, width=8.6)
    v.graphics.flush("Stadium fascia and screens")


def start_lights(v):
    s.group("05   /   Starting gantry, timing and race control")
    r = v.road
    # Cantilevered start lights and race control flags seen at the grid.
    origin = r.at(5194, -10.32)
    u = r.right[5194]
    f = s.left(u)
    for d in (-1, 1):
        a = origin + f * d * 0.77
        s.rod(a - Z * 0.75, a + Z * 8.68, 0.144, s.steel, 7)
        s.rod(a + Z * 7.55, a + u * 18 + Z * 7.55, 0.124, s.steel, 7)
        s.rod(a + Z * 8.6, a + u * 18 + Z * 8.6, 0.124, s.steel, 7)
        for j in range(18):
            p = a + u * j + Z * 7.55
            s.rod(p + Z * (j % 2), p + u + Z * ((j + 1) % 2), 0.058, s.steel, 4)
    redglass = s.mat("Start lenses", "50171a", 0.17)
    for j in range(5):
        p = r.at(5194, (j - 2) * 0.851, 6.46)
        s.box(p, 0.745, 0.54, 1.98, s.black, u)
        for k in range(4):
            a = p + Z * (k * 0.44 - 0.66) - f * 0.269
            s.rod(a, a - f * 0.104, 0.199, s.iron, 12)
            s.rod(a - f * 0.1, a - f * 0.125, 0.153, redglass if k < 2 else s.glass, 12)
    for d in (-1, 1):
        a = r.at(4979, d * 10.6)
        s.box(a + Z * 3.56, 0.49, 0.52, 8.62, s.iron, r.right[4979])
    s.box(r.at(4979, 0, 7.2), 21.7, 0.88, 1.12, s.iron, r.right[4979])
    v.graphics.panel(r.at(4979, 0, 7.2) - s.heading(4979) * 0.456, r.right[4979], 21.6, 1.11, "city", 4)
    s.flush("Gantry and lamps")


def plantings(v):
    from park import Park

    s.group("10   /   Lemon-scented gums and Canary Island date palms")
    park = Park(v)
    # Regular palms are distinctive along the eastern shore. Solid stands of
    # eucalyptus break up the sun on Aughtie Drive and through the final sector.
    for a, b, d, step, h in [
        (1190, 1390, -1, 24, 11),
        (1898, 2271, 1, 22, 13),
        (2346, 2896, 1, 16, 12.5),
        (2908, 3232, 1, 16, 13.6),
        (3348, 3592, 1, 34, 12.7),
        (3627, 4062, 1, 24, 12),
        (4186, 4362, 1, 26, 10),
    ]:
        park.avenue(a, b, d, 4.2, step, h, True)
    for a, b, d, gap, h in [
        (194, 287, -1, 9, 16),
        (443, 986, -1, 9, 17),
        (541, 986, 1, 12, 15),
        (1081, 1215, -1, 10, 15),
        (1236, 1377, -1, 10, 17),
        (1480, 1772, -1, 9, 17),
        (1512, 1787, 1, 8, 19),
        (1854, 2047, -1, 11, 17),
        (2031, 2370, -1, 12, 16),
        (2276, 2415, 1, 18, 13),
        (2417, 3183, -1, 44, 12),
        (3440, 3688, -1, 11, 16),
        (3737, 3980, -1, 11, 14),
        (4126, 4297, 1, 9, 15),
        (4377, 4568, -1, 10, 16),
        (4347, 4468, 1, 11, 15),
        (4623, 4708, -1, 14, 16),
        (4828, 4960, -1, 12, 15),
    ]:
        park.avenue(a, b, d, 6.8, gap, h)
    for a, b, d in [
        (477, 980, 1),
        (507, 889, -1),
        (1229, 1392, -1),
        (1432, 1860, 1),
        (1474, 1821, -1),
        (2370, 3240, -1),
        (4073, 4525, -1),
        (4421, 4619, 1),
        (4751, 5222, -1),
    ]:
        park.avenue(a, b, d, 23, 12, 18)
        park.undergrowth(a, b, d, 3.1, 4)
    for x, y, _ in s.data["trees"]:
        p = s.pt(x, y)
        station, dist = s.nearest(p)
        side = (p - s.line[station]).dot(v.road.right[station])
        # Avoid smothering the open shore and the view from Waite to
        # Queens Road with a second, undifferentiated row of gum trees.
        if 1890 < station < 3310 and side > 0 and dist < 58:
            continue
        if 2070 < station < 3460 and side < 0 and dist < 52:
            continue
        if 300 < station < 480 and dist < 85:
            continue
        park.plant(p, s.uniform(11.0, 21.8), minimum=7.5)
    for x, y, r, n in [(44, -802, 22, 17), (-448, -700, 14, 8), (-368, -626, 10, 4)]:
        for i in range(n):
            park.plant(s.pt(x, y) + s.az(s.uniform(0, 6.28)) * s.uniform(1, r), s.uniform(8, 16))
    s.bpy.data.orphans_purge(do_recursive=True)


def paddock(v):
    from park import library, reuse
    from events import palette
    from trackside import instance

    s.group("06   /   Team garages, pit wall and service compound")
    r = v.road
    crew = library(
        [
            "engineer-in-hard-hat",
            "oil-rig-worker",
            "tourist-with-camera",
            "woman-in-casual-clothes",
            "middle-aged-man",
        ]
    )
    guests = list(crew)[2:]
    trim = palette("Garage strips", "305ad4 22c8b7 e6162b ff8000 007c60 3292c8 097be3 5777ea 34ea40 d9ddda")
    tread = s.mat("Slicks", "23242b", 0.93)
    cream = s.mat("Perforated aluminium", "e7e5dc", 0.38, 0.32)
    glass = s.mat("Glazing · club", "496075", 0.16, 0.54)
    screen = s.mat("Monitor", "114d68", 0.22, glow=0.26)
    iron = s.iron
    flags = []

    def rack():
        for x in (-0.76, 0.76):
            for y in (-0.35, 0.35):
                p = s.V((x, y, 0))
                s.rod(p, p + Z * 1.48, 0.034, s.steel, 5)
        for z in (0.38, 1.12):
            for j in range(4):
                p = s.V(((j - 1.5) * 0.38, 0, z))
                s.rod(p - s.X * 0.173, p + s.X * 0.173, 0.346, tread, 14)
                s.rod(p - s.X * 0.178, p + s.X * 0.178, 0.21, iron, 12)
                s.rod(p - s.X * 0.18, p + s.X * 0.18, 0.1, s.black, 8)

    tyres = s.prototype(rack)
    tyres.name = "Static_wheel_carts"
    # Twenty doorways follow the six mapped pavilions along the straight.
    for n in range(10):
        i = 5213 - 24 * n
        u = -s.heading(i, 10)
        w = s.left(u)
        p = r.at(i, 24.63)
        v.exclude(p + w * 13, u, 24.5, 27)

        def q(x, y, z):
            return p + u * x + w * y + Z * z

        s.box(q(0, 16.7, 1.7), 24.12, 16, 5.54, s.plaster, u)
        s.box(q(0, 8.52, 1.84), 24.08, 0.42, 4.09, iron, u)
        s.box(q(0, 4.47, -0.45), 24.1, 10.15, 0.87, s.concrete, u)
        s.box(q(0, 11.32, 4.39), 24.12, 26.6, 0.68, s.white, u)
        floor = s.flush(f"Garage {n + 1:02} · paddock floor")
        floor["support_layer"] = "garage"
        for delta in (-6, 6):
            for dx in (-5.86, 5.86):
                s.box(q(delta + dx, 3.88, 1.93), 0.32, 8.28, 4.52, cream, u)
                s.box(q(delta + dx, -0.29, 2.1), 0.334, 0.37, 4.21, trim[n], u)
            s.box(q(delta, 0, 3.73), 11.7, 0.69, 0.59, iron, u)
            s.box(q(delta, 1.22, 3.47), 9.01, 0.44, 0.084, s.pearl, u)
            for y in (1.9, 4.6, 6.9):
                s.box(q(delta, y, 3.87), 10.67, 0.27, 0.13, s.white, u)
            # Dark linings, team-colour pelmets and recessed service cabinets.
            for d in (-1, 1):
                x = delta + d * 5.6
                s.box(q(x, 3.99, 1.88), 0.13, 7.94, 3.71, iron, u)
                s.box(q(x, 3.94, 2.35), 0.15, 7.87, 0.47, trim[n], u)
                s.box(q(x, 3.54, 2.63), 0.154, 6.59, 0.052, cream, u)
                for y in (2.14, 4.2):
                    s.box(q(x - 0.51 * d, y, 0.62), 0.98, 1.63, 1.18, trim[n], u)
                    s.box(q(x - 0.51 * d, y, 1.23), 1.14, 1.66, 0.077, iron, u)
                    for level in range(4):
                        s.box(q(x - 0.51 * d, y - 0.832, 0.371 + 0.206 * level), 0.81, 0.031, 0.036, cream, u)
                s.rod(q(x, 0.35, 0.07), q(x, 0.35, 0.78), 0.118, s.red, 8)
            for x in (-4.52, -1.52, 1.52, 4.52):
                s.box(q(delta + x, 8.06, 1.48), 2.78, 0.5, 2.96, trim[n], u)
                s.box(q(delta + x, 7.78, 2.12), 2.55, 0.1, 0.83, screen, u)
        # One stopping box shared by the team's two garages. Hoses are
        # looped back toward the bay to leave the fast lane clear.
        for d in (-1, 1):
            boom = q(d * 2.26, -5.44, 3.37)
            s.rod(q(d * 4.1, 0.75, 3.4), boom, 0.092, s.steel, 8)
            s.rod(q(d * 4.1, 0.75, 3.88), boom, 0.054, iron, 6)
            s.box(boom, 0.22, 0.43, 0.184, s.gold, u)
            for j in range(12):

                def hose(step):
                    t = step / 12
                    return boom + u * (d * 0.87 * t) + w * (5.63 * t * t) - Z * (2.37 * sin(t * pi * 0.65))

                s.rod(hose(j), hose(j + 1), 0.032, s.black, 5)
            s.box(q(d * 2.36, -4.3, 0.034), 0.132, 2.5, 0.02, r.up, u)
            s.box(q(0, -4.3 + d * 1.18, 0.034), 4.74, 0.112, 0.02, r.up, u)
            s.box(q(d * 2.18, -4.35, 0.045), 0.316, 1.81, 0.023, trim[n], u)
        s.box(q(0, -1.79, 4.74), 24, 0.48, 1.51, cream, u)
        s.box(q(0, -1.6, 3.62), 24, 0.48, 0.71, s.black, u)
        v.graphics.panel(q(0, -2.04, 4.73), u, 23.92, 1.44, "depot", 3)
        v.graphics.panel(q(0, -1.86, 3.65), u, 21, 0.67, "team" + str(n), 2)
        for level in (0, 1):
            h = 4.77 + 3.51 * level
            s.box(q(0, 13.07, h + 1.6), 24.02, 22.92, 3.52, glass, u)
            s.box(q(0, 11.42, h + 3.39), 24.04, 26.8, 0.36, s.white, u)
            s.box(q(0, -1.85, h + 0.47), 24, 0.116, 0.97, glass, u)
            s.box(q(0, -1.85, h + 1), 24, 0.12, 0.082, cream, u)
            for k in range(9):
                x = -11.94 + k * 2.985
                s.box(q(x, 1.49, h + 1.6), 0.083, 0.24, 3.49, s.white, u)
                if k % 2 == 0:
                    s.box(q(x, -1.83, h + 1.71), 0.19, 0.22, 3.47, cream, u)
        for y in (0, 6, 11, 19):
            s.box(q(0, y, 11.96), 24, 0.35, 0.48, cream, u)
        s.box(q(0, 6.1, 12.33), 24.2, 17.8, 0.38, s.white, u)
        for y in (2.1, 8, 15, 22):
            s.box(q(0, y, 12.59), 24.18, 0.25, 0.34, cream, u)
        for x in (-9, -3, 3, 9):
            flags.append(q(x, -2.22, 17.65))
        s.flush(f"Garage {n + 1:02} · pit club glazing")
        for k in range(14):
            x = s.uniform(-11.2, 11.2)
            point = q(x, s.uniform(-1.14, 1.02), 4.726)
            reuse(s.choice([crew[g] for g in guests]), point, u, s.uniform(0.87, 1.01), "garage")
        for x in (-8.23, 7.8, 0.35):
            worker = crew["engineer-in-hard-hat" if n % 2 else "oil-rig-worker"]
            reuse(worker, q(x, 1.34, -0.019), u, s.uniform(0.87, 0.98), "garage")
        for x in (-9.97, -3.1, 4.28, 10.36):
            ob = instance(tyres, q(x, 0.58, -0.013), u)
            footing(ob, "wheel carts", layer="garage")
        # Low concrete piers carry the television and engineering desks.
        center = r.at(i, 9.23)
        s.box(center + w * 0.76 + Z * 0.56, 14.1, 1.41, 1.12, iron, u)
        s.box(center + w * 0.6 + Z * 2.44, 15, 2.41, 0.21, s.white, u)
        for x in range(-6, 7, 3):
            a = center + u * x
            s.box(a + w * 0.43 + Z * 1.6, 2.4, 0.18, 0.82, screen, u)
            s.box(a + w * 0.8 + Z * 1.23, 0.086, 0.11, 2.41, cream, u)
            s.box(a + w * 1.12 + Z * 0.51, 0.6, 0.45, 0.84, trim[n], u)
            # Recessed monitor surrounds, keyboard and a headset at each desk.
            s.box(a + w * 0.49 + Z * 1.58, 2.47, 0.16, 0.968, iron, u)
            s.box(a + w * 1.18 + Z * 1.11, 2.85, 0.6, 0.092, cream, u)
            s.box(a + w * 1.28 + Z * 1.21, 0.62, 0.2, 0.044, iron, u)
            for j in (-1, 1):
                screen0 = a + w * 0.598 + Z * 1.6 + u * (0.61 * j)
                s.box(screen0, 1.09, 0.066, 0.67, screen, u)
                for k in range(5):
                    s.box(
                        screen0 + w * 0.04 + Z * (0.24 - 0.108 * k),
                        0.52 + 0.067 * k,
                        0.019,
                        0.029,
                        trim[n] if k % 2 else cream,
                        u,
                    )
            s.box(a + w * 1.42 + Z * 0.53, 0.66, 0.13, 0.89, iron, u)
            s.box(a + w * 1.504 + Z * 0.84, 0.63, 0.03, 0.163, trim[n], u)
            if x in (-6, 3) and n % 2:
                continue
            # Seated crew in dark headphones, facing the track and timing strip.
            shoulder = a + w * 1.13 + Z * 1.51
            s.rod(shoulder - Z * 0.5, shoulder, 0.178, trim[n], 7, 0.238)
            s.rod(shoulder + Z * 0.13, shoulder + Z * 0.349, 0.104, s.bark, 8, 0.121)
            s.rod(shoulder + Z * 0.292, shoulder + Z * 0.39, 0.135, iron, 9, 0.098)
            for d in (-1, 1):
                b = shoulder + u * d * 0.19
                elbow = b + w * 0.033 - Z * 0.26
                s.rod(b, elbow, 0.09, trim[n], 6, 0.071)
                s.rod(elbow, elbow - w * 0.26 + Z * 0.034, 0.065, cream, 6, 0.046)
                s.rod(shoulder + Z * 0.237 + u * 0.1 * d, shoulder + Z * 0.237 + u * 0.166 * d, 0.086, s.black, 9)
        s.flush(f"Garage {n + 1:02} · strategists")
    pennants(s, flags, [s.red, s.white, s.navy, s.gold, s.azure, s.sage])
    v.hospitality("Pit entry guest terrace", 4897, 1, 24, 132, levels=2, depth=14, roof=True, sign="grandprix")
    v.hospitality("Race control", 2, 1, 24.8, 29, levels=3, depth=15, roof=False, sign="circuit")
    # Pit speed signs, lane limit bollards and the long paddock fence.
    for a, b in ((4751, 4828), (4965, 5226), (18, 184)):
        for i in range(a, b):

            def out(j):
                if a < 50:
                    return max(14.26, 24.36 - (j - 18) * 0.087)
                if a < 4800:
                    return min(24, 13.46 + (j - a) * 0.235)
                return 24

            if a == 4965:
                s.poly(
                    [
                        r.at(i, 18.4, 0.011),
                        r.at(i, 24.6, 0.011),
                        r.at(i + 1, 24.6, 0.011),
                        r.at(i + 1, 18.4, 0.011),
                    ],
                    r.pavement,
                )
                if i % 24 == 0:
                    r.across(i, 19.3, 24.36, 0.14, r.up)
                continue
            p = r.at(i, out(i), -0.64)
            b0 = r.at(i + 1, out(i + 1), -0.64)
            s.panel(p, b0, 1.74, s.concrete)
            if i % 4 == 0:
                s.rod(p, p + Z * 3.95, 0.068, s.steel)
                s.rod(p + Z * 3.95, r.at(i + 4, out(i + 4), 3.31), 0.035, s.iron, 5)
    s.flush("Pit limit and team boxes")
    # Temporary paddock roads and haulers behind the garages.
    for shift in (57, 87, 123):
        for i in range(4860, 5218, 2):
            p = r.at(i, shift, -0.21)
            q = r.at(i + 2, shift, -0.21)
            s.span(p, q, 8.2, 0.21, s.paving)
        for i in range(4910, 5206, 10):
            p = r.at(i, shift + 10.6)
            u = -s.heading(i, 8)
            w = s.left(u)
            if shift == 123 and i > 5138:
                continue
            p.z = v.floor(p)
            if p.z < -0.25:
                continue
            if (i // 10 + shift) % 3 == 0:
                v.tent(p, 9.36, 12.5, u)
            else:
                v.exclude(p, u, 9, 14.5)
                for k in (-1, 1):
                    a = p + u * k * 1.88
                    col = s.choice([s.white, s.plaster, s.steel, s.navy])
                    s.box(a + Z * 2.28, 2.99, 12.4, 3.3, col, u)
                    s.box(a - w * 6.88 + Z * 1.92, 2.85, 2.82, 2.87, cream, u)
                    s.box(a - w * 8.34 + Z * 2.57, 2.59, 0.17, 0.99, s.glass, u)
                    for d in (-6.58, -3.44, 4.28, 5.3):
                        s.rod(a + w * d - u * 1.51 + Z * 0.49, a + w * d + u * 1.51 + Z * 0.49, 0.477, tread, 7)
    s.flush("Service compound · transporters")
    v.graphics.flush("Pitlane fascia")
    support_compound(v, crew)


def support_compound(v, crew):
    from equipment import Equipment

    eq = Equipment(v, crew)
    r = v.road
    # Service lanes and temporary parking along the lake side of the paddock.
    for shift, start, stop in [
        (50, 4878, 5227),
        (79, 4875, 5220),
        (111, 4882, 5192),
        (147, 4896, 5157),
        (169, 4923, 5105),
    ]:
        for k in range(start, stop - 6, 6):
            p = r.at(k, shift)
            q = r.at(k + 6, shift)
            p.z, q.z = v.floor(p), v.floor(q)
            if min(p.z, q.z) < -0.28:
                continue
            side = s.left(s.unit(q - p))
            for d in (-1, 1):
                s.poly(
                    [p + side * x + Z * 0.045 for x in (0, d * 5.92)]
                    + [q + side * x + Z * 0.045 for x in (d * 5.92, 0)],
                    s.paving,
                )
        s.flush("Paddock access")
        for k in range(start + 5, stop - 4, 4):
            p = r.at(k, shift - 2.78)
            if v.floor(p) < -0.3:
                continue
            if (k // 4) % 13 in (0, 3):
                eq.place(eq.genset, p, -s.heading(k), 3.3, 1.69)
            elif (k // 4) % 11 != 7:
                eq.place(s.choice(eq.vans), p, r.right[k], 5.62, 2.21)
    # Team compounds on the infield, media and service tents on the public side.
    for a, b, d, shift in [
        (4870, 5190, -1, 56),
        (291, 366, -1, 72),
        (1630, 1692, -1, 43),
        (2260, 2450, -1, 43),
        (3401, 3470, -1, 70),
        (4163, 4250, -1, 44),
        (4530, 4700, 1, 73),
        (5010, 5150, 1, 182),
        (142, 251, 1, 108),
        (170, 283, 1, 134),
        (75, 254, -1, 55),
    ]:
        for i in range(a, b, 16):
            p = r.at(i, shift * d)
            u = s.heading(i, 15)
            p.z = v.floor(p)
            if p.z < -0.23 or v.occupied(p, 8):
                continue
            if i % 3:
                v.tent(p, 11.93, 16.0, u)
            else:
                s.box(p + Z * 1.66, 12.2, 17.2, 4.64, s.plaster, u)
                s.box(p + Z * 4.08, 12.8, 18.46, 0.35, s.white, u)
                s.box(p + Z * 2.46, 12.35, 17.35, 1.72, s.glasses[2], u)
                v.exclude(p, u, 12.85, 18.5)
    s.flush("Fan zone and media marquees")
    for i, d in [
        (289, -1),
        (955, -1),
        (1054, -1),
        (1406, -1),
        (1915, 1),
        (3176, -1),
        (3358, -1),
        (4082, -1),
        (4587, 1),
        (4767, -1),
    ]:
        for delta in (0, -19, 19, -43, 43):
            k = i + delta
            if eq.place(eq.hoist, r.roadside(k, d, 13.7), s.heading(k), 10, 3.32):
                break
    for i in range(41, s.N - 18, 97):
        for side in (-1, 1):
            if side == 1 and (i < 184 or i > 4655):
                continue
            if side == 1 and 1880 < i < 3460:
                continue
            eq.post(i, side, (i // 97 + side) % 4 == 0)
    for i in range(334, 4700, 78):
        for j in range(3):
            k = i + j * 9
            d = 1 if (i // 78) % 2 == 0 else -1
            if d == 1 and 1880 < k < 3460:
                continue
            eq.place(s.choice(eq.vans), r.roadside(k, d, 9.5), s.heading(k), 5.71, 2.36)


def finish():
    markers = [
        (i, f"T{j + 1:02}  {name}")
        for j, (i, name) in enumerate(
            zip(
                s.data["turns"],
                (
                    "Jones",
                    "Brabham",
                    "Sports centre",
                    "Lakeside Stadium",
                    "Albert Road",
                    "Northern bend",
                    "Lake apex",
                    "Lakeside Drive",
                    "Waite",
                    "Golf course",
                    "Queens Road",
                    "Southern bend",
                    "Prost",
                    "Pit entry",
                ),
            )
        )
    ]
    views = [
        ("Fangio straight", s.at(5000, -5.62, 7.85), s.at(5113, 1, 4.98), 27),
        ("Jones and Brabham", s.at(250, -31, 32), s.at(352, 2, 7.85), 29),
        ("Lakeside Stadium", s.at(1236, -6, 4.95), s.at(1331, 12, 5.7), 26),
        ("Palm avenue", s.at(2949, -2, 3.52), s.at(3035, 1, 4.96), 30),
        ("Waite chicane", s.at(3140, 40, 35), s.at(3335, -4, 3), 31),
        ("Albert Park Lake", s.pt(-478, 206, 1410), s.pt(204, -333, 0), 26),
    ]
    s.finish(views, markers, s.native_dir, sun_position=s.pt(-600, -340, 452), notes="MELBOURNE.md")


survey = json.loads((s.out / "survey.json").read_text())
s.scene["venue"] = "melbourne"
s.scene["offset"] = survey["offset"]
s.scene["fit"] = survey["fit"]
s.scene["samples"] = len(survey["line"])
# Mirror the presentation hints in domain/estimated-lines.mjs for road checks.
s.scene["passing_width"] = 4.6
s.scene["service_offsets"] = [2.65, 4.8]
s.scene["service_bounds"] = [280, 540]
floor = terrain()
road = Road(VERGES, WALLS, Graphics(), floor)
circuit(road)
venue = Venue(road)
for i, label in BRIDGES:
    venue.bridge(i, label)
weekend(venue)
start_lights(venue)

paddock(venue)
lakeside.build(venue)
plantings(venue)
road.graphics.flush()
finish()
