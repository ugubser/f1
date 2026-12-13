"""The stadium campus in Miami Gardens, May 2024."""

# Blender launches this file as a script, so the study imports follow path setup.
# ruff: noqa: E402
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import gardens
import stadium
import studio as s
from events import Venue
from trackside import Z

if s.key != "Miami":
    raise ValueError("Expected the Miami study")

# Transverse controls in the 5,350 samples of the race survey. The path
# follows the car, so the runoffs are specified independently on either side.
# fmt: off
WIDTH = {0:14.1,145:13.5,290:14.2,347:15.1,445:14.2,586:13.3,
         927:13.4,1130:13.8,1260:13.5,1370:14.4,1550:14.2,1710:13.5,2050:13.8,
         2420:13.7,2739:13.4,3000:14.3,3058:15,3150:14.4,3214:13.4,
         3315:13.1,3377:12.4,3460:12.7,3550:13,3997:13.5,4723:14,
         4801:15.2,4900:14.3,5040:13.7,5190:14.4,5258:13.8}
WALL = {
 -1:{0:11.8,138:12,240:11.5,283:12,308:18,337:34,361:31,395:22,421:11.5,449:10.4,
     487:12,542:25,583:18,620:11,767:10.9,905:11,1082:12,1130:10.8,1173:14,1227:29,1271:22,
     1315:13,1372:11.6,1436:10.85,1526:10.6,1600:10.5,1664:12,1730:16,1810:12,2100:10.9,
     2220:11.8,2500:11.4,2891:11.4,3050:11,3097:13,3164:24,3190:18,3240:11,3295:10.5,
     3350:9.2,3381:8.5,3400:10.4,3426:9.4,3488:10,3520:10,3620:11,3980:10.7,4299:11.4,
     4650:11.6,4816:10.5,4869:10.9,4979:12.2,5030:14,5103:12,5164:22,5200:21,5289:12},
 1:{0:9.14,95:8.6,169:8.53,222:9.5,303:12.4,339:10.7,365:10.8,391:10,429:17,
    456:22,498:14,552:11.4,681:11,914:10.9,1026:13,1104:27,1141:22,1182:13.4,1230:11.4,
    1275:15.7,1324:27,1377:40,1440:43,1502:46,1560:43,1617:25,1658:13,1714:11,
    1948:11.9,2160:10.8,2373:13,2510:11.2,2866:11.4,2983:13,3020:22,3056:31,3100:27,
    3145:13,3180:11,3233:12,3309:19,3345:13,3372:12.6,3394:9.4,3420:9.3,3464:9.7,
    3494:12.6,3527:13,3650:11,4018:11.4,4360:11,4650:11.4,4738:12.4,4771:19,
    4812:36,4842:30,4886:22,4950:26,4987:23,5033:12,5075:9.6,5110:11.3,5206:10,
    5228:8.8,5251:8.8,5285:9.3,5344:9.45}
}
KERBS = [(263,314,-1,1.18),(319,383,1,1.35),(382,408,-1,1.2),(426,469,-1,1.34),
         (484,519,1,1.2),(520,571,1,1.38),(568,615,-1,1.31),(1047,1087,1,1.31),(1082,1131,-1,1.42),
         (1147,1204,1,1.38),(1210,1256,1,1.39),(1255,1308,-1,1.33),(1324,1352,1,1.41),
         (1350,1400,-1,1.29),(1425,1492,1,1.24),(1493,1548,-1,1.38),(1580,1631,-1,1.44),
         (1620,1706,1,1.31),(2108,2187,1,1.31),(2310,2447,-1,1.26),(2952,3019,1,1.29),
         (3033,3075,-1,1.39),(3080,3137,1,1.37),(3150,3200,1,1.36),(3191,3243,-1,1.28),
         (3282,3321,-1,1.36),(3322,3353,1,1.3),(3364,3387,-1,1.23),(3388,3412,1,1.18),
         (3414,3451,-1,1.22),(3475,3513,-1,1.39),(3516,3574,1,1.36),(4716,4782,1,1.27),
         (4795,4846,-1,1.38),(4848,4914,1,1.29),(4922,4989,-1,1.38),(4987,5033,1,1.33),
         (5133,5195,1,1.29),(5200,5295,-1,1.36),(5299,5338,-1,1.3)]
NAMES = ["The Fountain","Fountain exit","Stadium East","South Campus","Marina approach","Marina",
         "Yacht Club","Yacht Club exit","Family Grandstand","South Beach approach","Beach Club",
         "North Beach","Turnpike approach","Chicane left","Chicane right","Under the Turnpike",
         "Hairpin","West Campus","Stadium West"]
# fmt: on


def opening(i, d):
    return d > 0 and (391 <= i < 468 or 5034 <= i < 5078)


def branding(i, d):
    if i < 322 or i >= 5136:
        return "exchange"
    if i < 908:
        return "time"
    if i < 1276:
        return "energy" if d > 0 or i > 1104 else "event"
    if i < 1620:
        return "tyre" if d > 0 or i < 1380 else "event"
    if i < 1904:
        return "sea"
    if i < 2176:
        return "event" if d > 0 else "exchange"
    if i < 3092:
        return "drive" if i > 2850 and d < 0 else "zero"
    if i < 3260:
        return "rock"
    if i < 3484:
        return "gainbridge"
    if i < 4596:
        return "depot" if 3952 < i < 4156 and d < 0 else "air"
    if i < 4868:
        return "depot"
    if i < 5108:
        return "auto"
    return "exchange"


def pit_edge(r, lane):
    """Paved pit wall base and the tri-colour pit entry and exit wall."""
    for i in range(212, 610):

        def slab(j):
            # Pair adjacent sections by longitudinal distance, not a
            # nearest-neighbour lookup across the tight first right.
            k = j - 305
            return [r.roadside(k, 1, 0.17, -0.041), lane(j, -3.45, -0.016)]

        s.poly(slab(i) + slab(i + 1)[::-1], r.pavement)
    s.flush("Median pavement")
    for start, end, d in [(54, 180, 1), (600, 677, 1)]:
        m = s.mint
        for i in range(start, end):
            a, b = [lane(k, 4.86 * d, -0.6) for k in [i, i + 1]]
            s.panel(a, b, 1.58, m)
            s.panel(a + Z * 1.54, b + Z * 1.54, 0.08, s.white)
            for h in [0.25, 1.06]:
                s.rod(a + Z * h, b + Z * h, 0.049, s.coral, 5)
            if i % 15 == 0:
                s.box(a + Z * 1.98, 0.16, 0.16, 2.68, s.white)
                s.box(a + Z * 3.34, 0.72, 0.33, 0.29, s.iron)
        s.flush("Pit fascia")
    for i, d in [(185, 1), (492, 1)]:
        u = s.unit(lane(i + 3, 0) - lane(i - 3, 0))
        p = lane(i, d * 5.24)
        foot = p.copy()
        foot.z = r.floor(p) - 0.18
        s.rod(foot, p + Z * 4.75, 0.12, s.steel)
        s.box(p + Z * 3.01, 0.69, 0.48, 2.16, s.iron, -s.left(u))
        for k in range(3):
            a = p - u * 0.28 + Z * (2.41 + k * 0.59)
            s.rod(a, a - 0.13 * u, 0.232, s.black, 14)
            s.rod(a - 0.13 * u, a - 0.144 * u, 0.188, s.green if k == 0 else s.rubber, 14)
    s.flush("Service road signals")


def roadbed(r):
    s.group("02   /   Racing surface and service road")
    lane = track.service_lane(r, 183, 613)
    pit_edge(r, lane)
    water = s.mat("Runoff paint", "05b9c1", grain=6)
    cyan = s.mat("Runoff paint", "2e9eca", grain=6)
    orchid = s.mat("Runoff paint", "8257ad", grain=6)
    pink = s.mat("Runoff paint", "dd4684", grain=6)
    lagoon = s.mat("Runoff paint", "138294", grain=6)

    def verge(i, d):
        if opening(i, d):
            return []
        if d == 1 and (i > 5070 or i <= 392) or 3340 < i < 3530:
            return [(0, 1, r.pavement)]
        if (
            d < 0
            and (287 < i < 425 or 502 < i < 605 or 1182 < i < 1318 or 3120 < i < 3222 or 5130 < i < 5237)
            or d > 0
            and (407 < i < 493 or 1026 < i < 1180 or 1288 < i < 1669 or 2994 < i < 3131 or 4748 < i < 5031)
        ):
            color = cyan if 5100 < i or 4826 < i < 5022 else water
            return [
                (0, 0.045, r.pavement),
                (0.045, 0.926, color),
                (0.926, 0.96, orchid if i < 605 or i > 4800 else lagoon),
                (0.96, 1, r.pavement),
            ]
        if 3500 < i < 4740 or 620 < i < 1028:
            return [(0, 0.2, cyan), (0.2, 1, r.pavement)]
        return [(0, 0.27, water), (0.27, 1, r.pavement)]

    r.verge(verge)
    orange = s.mat("Kerb · pumpkin", "f87836")
    track.curbs(r, KERBS, [], 89, colors=(s.white, orange))
    for a, b, d, color in [
        (277, 415, -1, orchid),
        (425, 482, 1, pink),
        (491, 620, -1, orchid),
        (1041, 1172, 1, water),
        (1180, 1316, -1, pink),
        (1298, 1433, 1, water),
        (1460, 1659, 1, cyan),
        (2990, 3140, 1, orchid),
        (3138, 3227, -1, water),
        (3336, 3380, 1, water),
        (3405, 3479, -1, water),
        (4745, 4872, 1, water),
        (4872, 5032, 1, cyan),
        (5139, 5267, -1, cyan),
    ]:
        r.stripes(a, b, d, 0.42, color, 1.4)
    r.marking(410, 477, lambda i: r.limit(i, 1) - 1.72, 0.17)
    r.marking(4932, 5037, lambda i: r.limit(i, 1) - 2.91, 0.15, period=6, paint=3)
    r.marking(5037, 5078, lambda i: r.limit(i, 1) - 2.91 * (5078 - i) / 41, 0.14)
    s.flush("High-contrast edges and pit dividers")
    r.link(5034, 5078, 1, lambda i: lane(max(0, i - 5035), -2.4, -0.025))
    r.link(391, 468, 1, lambda i: lane(min(len(s.data["pit"]) - 1, i + 266), -2.39, -0.025))
    s.flush("Service entries")["contact_material"] = r.pavement.name
    r.walls(
        opening,
        branding,
        lambda i, d: (
            not (
                d > 0
                and (i < 394 or i > 5073 or 1318 < i < 1650)
                or d < 0
                and (1067 < i < 1291 or 5137 < i < 5283)
            )
        ),
    )
    track.distance_boards(
        r,
        [
            (316, -1, [150, 100, 50]),
            (1330, 1, [100, 50]),
            (3023, 1, [150, 100, 50]),
            (3350, 1, [50]),
            (4780, 1, [150, 100, 50]),
        ],
    )
    r.signs([(1725, 1, "zone"), (3556, 1, "zone"), (5307, -1, "zone")])
    gardens.paint(r, lagoon)


def finish():
    markers = [(k, f"T{j:02}  {name}") for j, (k, name) in enumerate(zip(s.data["turns"], NAMES, strict=True), 1)]
    views = [
        ("Hard Rock Stadium", s.pt(98, -188, 154), s.pt(-118, 93, 20), 29),
        ("Starting straight", s.at(5296, -3, 4.25), s.at(52, 6, 9.6), 29),
        ("MIA Marina", s.pt(-525, 377, 95), s.pt(-657, 226, 6.3), 31),
        ("Beach Club", s.pt(438, 282, 78), s.at(3077, -25, 6), 33),
        ("Turnpike", s.at(3334, 1.3, 4.37), s.at(3395, -2, 5.37), 23),
        ("Miami Gardens", s.pt(4, 1184, 1436), s.pt(4, 119, 1), 30),
    ]
    s.finish(views, markers, s.native_dir, sun_position=s.pt(-284, 154, 568), notes="MIAMI.md")


track.start_survey("miami", service=(216, 436))
floor = track.landscape()
road = track.Autodrome(WIDTH, WALL, floor, "miami")
# The wall is the median here. At its narrowest the pit centre is
# only 9.8 m to the right of the lap. Taper the track-side border
# instead of moving either surveyed centreline.
for i in range(5205, 5278):
    weight = min(1, (i - 5205) / 22, (5278 - i) / 30)
    road.edge[1][i] += (6.28 - road.edge[1][i]) * weight
    road.wall[1][i] += (7.18 - road.wall[1][i]) * weight
roadbed(road)
venue = Venue(road)
for seat, hexcode in zip(venue.crowd.seat, ["04889b", "13818b", "1a97a4", "36adb1"]):
    seat.diffuse_color = s.rgb(hexcode)
stadium.stadium(venue)
staff = stadium.paddock(venue)
gardens.marina(venue)
gardens.interchange(venue)
gardens.beach(venue)
gardens.clubs(venue)
gardens.production(venue, staff)
gardens.grounds(venue)
road.graphics.flush()
finish()
