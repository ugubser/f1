"""Madrid · the exhibition halls, motorway and banked Valdebebas circuit."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import studio as s
from clearance import runoff_index
from events import Venue
import architecture
import park
from equipment import Visitors
import motorway
import ifema
import valdebebas

if s.key != "Madrid":
    raise ValueError("Expected the Madrid survey")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
TURN_NAMES = [
    "T01   La Bandera",
    "T02   Explanada",
    "T03   Hortaleza",
    "T04   Ribera del Sena",
    "T05   Chicane",
    "T05A   Chicane",
    "T06   Subida de las Cárcavas",
    "T07   Las Cárcavas",
    "T08   El Búnker",
    "T09   Bajada",
    "T10   La Chicane",
    "T11   La Chicane",
    "T12   La Monumental",
    "T13   Valdebebas",
    "T14   Enlazadas",
    "T15   Enlazadas",
    "T16   Enlazadas",
    "T17   Túnel",
    "T18   Norte",
    "T19   Pabellones",
    "T20   Pabellón 14",
    "T20A   Acceso este",
    "T21   Pabellón 12",
    "T22   El Parque",
]

# fmt: off
WIDTH = {
    0:14.41, 123:14.66, 221:13.7, 380:12.94, 407:12.66, 448:13.19, 517:14.18,
    593:12.92, 900:13.43, 1380:12.55, 1467:12.33, 1550:12.71, 1643:13.3,
    1790:12.42, 1854:12.84, 1951:12.59, 2130:12.81, 2240:12.55, 2340:13.41,
    2451:14.4, 2671:14.53, 2937:13.75, 3163:12.59, 3264:12.48, 3438:13.71,
    3606:13.16, 3771:12.44, 3929:12.91, 4140:12.69, 4263:12.77, 4359:12.62,
    4500:12.33, 4680:12.24, 4782:12.77, 4860:12.24, 5034:12.83, 5163:13.26, 5240:13.6,
}
KERBS = [
    (386,416,-1,1.12), (446,470,1,1.04), (472,561,-1,1.53), (555,636,1,1.17),
    (658,749,-1,.95), (1458,1494,-1,1.03), (1497,1526,1,1.07), (1539,1567,-1,.72),
    (1788,1828,-1,.82), (1834,1878,1,1.12), (1892,1930,-1,.84), (1933,1989,1,1.13),
    (2156,2210,1,1.16), (2268,2322,-1,1.08), (2407,2475,1,.86),
    (2757,2889,1,.92), (3198,3264,-1,1.05), (3288,3351,1,.95), (3380,3455,1,1.17),
    (3509,3608,-1,1.21), (3860,3899,-1,.89), (3901,3934,1,1.23),
    (4133,4191,-1,.9), (4318,4399,1,.92), (4674,4708,-1,.92), (4726,4755,1,.82),
    (4824,4869,1,.89), (5123,5168,1,.92),
]
# Advertising changes in the 2026 pole lap, rounded to full four-metre panels.
BOARDS = [
    (464,"watch"), (532,"circuit"), (644,"consulting"), (1104,"fashion"), (1140,"phone"),
    (1256,"computer"), (1384,"circuit"), (1624,"exchange"), (1888,"express"),
    (2052,"gp"), (2368,"air"), (2392,"circuit"), (2752,"sea"), (2788,"event"),
    (3272,"santander"), (3680,"tyre"), (3912,"sales"), (4120,"zero"),
    (4352,"compute"), (4688,"depot"), (5136,"energy"), (5342,"watch")
]
# fmt: on


def boards(k, side):
    if 1140 <= k < 1256 and side > 0:
        return "phone"
    if 2052 <= k < 2212 and side < 0:
        return "event"
    return next(sign for end, sign in BOARDS if k < end)


def paved(r):
    # The pit divider narrows along the second garage block. These
    # limits constrain lane estimates only on the side facing the pit.
    for side in (-1, 1):
        for k in range(s.N):
            r.wall[side][k] = WALL[side][k]
            r.edge[side][k] = min(r.edge[side][k], WALL[side][k] - 0.39)
    grid = [*range(5170, s.N), *range(414)]
    s.scene["divider"] = [5170.0, 1.0, *[r.wall[1][k] - 1.31 for k in grid]]
    lane = track.service_lane(r, 105, 634, 2.81, depth=8.5, taper=24, grade=(54, 808), markings=(47, 817))
    track.branches(r, lane, [(5107, 5170, 0, 53), (639, 762, 805, 926)], "Pit entry and exit")
    # The right barrier returns around the flag plaza. The pit bypass
    # continues independently, screened from the main road.
    track.shoulders(
        r,
        {-1: {0: 40}, 1: {0: 40}},
        {d: [(0, 0)] * s.N for d in (-1, 1)},
        lambda i, d: d > 0 and (5107 <= i < 5170 or 639 <= i < 762),
    )
    for j in range(53, 618):

        def ends(q):
            k = round(5170 + (q - 53) * 9 / 7) if q < 60 else 5179 + q - 60
            return [r.roadside(k, 1, 0.18, -0.072), lane(q, -2.61, -0.094)]

        s.poly(ends(j) + ends(j + 1)[::-1], r.pavement)
    s.flush("Pit wall · base")
    # Two blocks with a central opening at the main exhibition avenue.
    for j in range(119, 615):
        for a, b, material in (
            (2.36, 4.08, r.green if j % 14 < 7 else r.blue),
            (2.24, 2.36, s.white),
            (4.08, 4.19, s.white),
        ):
            s.poly(
                [lane(j, a, 0.022), lane(j, b, 0.022), lane(j + 1, b, 0.022), lane(j + 1, a, 0.022)], material
            )
        if j % 7 == 0:
            r.graphics.quad(
                [
                    lane(j, 2.39, 0.031),
                    lane(j + 7, 2.39, 0.031),
                    lane(j + 7, 4.04, 0.031),
                    lane(j, 4.04, 0.031),
                ],
                "energy",
            )
    s.flush("Pit apron · green lane")
    return lane


def surface(r):
    s.group("02   /   Ribera del Sena")
    lane = paved(r)
    gold = s.mat("Kerb · gualda", "ffd40c")
    scarlet = s.mat("Kerb · carmesí", "d00d25")
    navy = s.mat("Runoff paint", "12285e")
    blue = s.mat("Runoff paint", "19469c")
    ruby = s.mat("Runoff paint", "861d4a")
    r.kerbs(KERBS, (scarlet, gold))
    for a, b, d, w, color in [
        (395, 418, -1, 2.3, gold),
        (430, 494, -1, 14, gold),
        (1478, 1505, 1, 13, blue),
        (1823, 1886, 1, 2.8, scarlet),
        (1870, 1972, 1, 9, scarlet),
        (2138, 2278, -1, 3.2, ruby),
        (2258, 2395, 1, 9, ruby),
        (2435, 2772, 1, 3.8, navy),
        (3169, 3277, 1, 9.2, gold),
        (3340, 3526, -1, 12.1, gold),
        (3853, 3989, -1, 8, scarlet),
        (4101, 4189, -1, 3.1, scarlet),
        (4183, 4275, 1, 7, scarlet),
        (4330, 4401, 1, 4.7, scarlet),
        (4604, 4746, 1, 5.7, gold),
        (5114, 5177, -1, 8.7, gold),
    ]:
        track.stripes(r, d, [(a, 0), (a + 11, w), (b - 7, w), (b, 0)], [color])
    track.stripes(r, 1, [(2745, 0, 0), (2778, 0.87, 2.1), (2884, 0.94, 2.4), (2920, 0, 0)], [gold, scarlet])
    s.flush("Painted islands and runoffs")
    r.marking(0, s.N, lambda k: -r.limit(k, -1) + 0.081, 0.146)
    for a, b in ((0, 644), (758, 5041), (5170, s.N)):
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.078, 0.144)
    for a, b in ((644, 758), (5041, 5170)):
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.078, 0.141, period=4, paint=2)
    s.flush("Boundary lines and merges")
    r.grid(160, 22)
    r.walls(
        lambda k, d: d > 0 and (639 <= k < 659 or 5140 <= k < 5170),
        boards,
        lambda k, d: not (1552 <= k < 1624 or 3971 <= k < 4086) and (d < 0 or 409 <= k < 5170),
        interval=4,
    )
    return lane


def grounds(v, staff):
    """Street trees, occupied buildings and marshal posts share the same exclusions."""
    s.group("10   /   Hortaleza y Valdebebas")
    kit = track.equipment(
        v,
        staff,
        [
            (78, -1),
            (336, -1),
            (404, -1),
            (475, 1),
            (574, -1),
            (829, -1),
            (1090, 1),
            (1343, -1),
            (1496, 1),
            (1649, -1),
            (1807, 1),
            (1865, -1),
            (1921, 1),
            (2053, -1),
            (2195, -1),
            (2303, -1),
            (2400, 1),
            (2958, -1),
            (3063, 1),
            (3157, -1),
            (3249, 1),
            (3492, -1),
            (3625, 1),
            (3878, 1),
            (3951, -1),
            (4110, -1),
            (4251, -1),
            (4507, 1),
            (4712, -1),
            (4838, -1),
            (4995, 1),
            (5155, -1),
        ],
        [
            (400, -1),
            (617, -1),
            (876, -1),
            (1340, 1),
            (1470, 1),
            (1728, -1),
            (2035, 1),
            (2230, -1),
            (2864, -1),
            (3091, -1),
            (3276, 1),
            (3534, -1),
            (3787, 1),
            (3925, -1),
            (4170, -1),
            (4327, -1),
            (4587, 1),
            (4761, -1),
            (5015, -1),
            (5168, -1),
        ],
        [
            (206, 1, 13),
            (394, -1, 51),
            (976, -1, 17),
            (1457, 1, 9),
            (1795, -1, 12),
            (1914, 1, 13),
            (2234, 1, 21),
            (2979, 1, 29),
            (3176, 1, 20),
            (3313, -1, 37),
            (3529, 1, 17),
            (3897, 1, 14),
            (4200, -1, 35),
            (4657, -1, 11),
            (4947, -1, 17),
            (5204, -1, 32),
        ],
    )
    for k, d, radius in [
        (596, -1, 17),
        (1432, 1, 19),
        (1915, -1, 16),
        (2209, 1, 14),
        (2879, 1, 30),
        (3429, -1, 47),
        (3858, 1, 14),
        (4726, -1, 19),
        (5179, -1, 34),
    ]:
        kit.place(kit.hoist, v.road.at(k, d * radius), s.heading(k), 7.45, 4.1)

    track.street_lamps(
        v,
        [
            (625, 1490, -1, 36),
            (763, 1480, 1, 38),
            (1655, 1943, 1, 34),
            (1779, 2066, -1, 42),
            (4193, 4395, -1, 36),
            (4400, 4656, 1, 35),
            (4688, 5125, -1, 31),
            (4880, 5105, 1, 36),
        ],
        height=11.34,
    )
    cars = Visitors(v)
    for x, y, count, rows in [
        (32, -93, 39, 3),
        (385, -89, 24, 2),
        (-289, 191, 28, 4),
        (463, 237, 24, 8),
        (460, 444, 27, 7),
        (446, 573, 24, 6),
        (112, 58, 17, 1),
    ]:
        cars.field(ifema.at(x, y), ifema.U, count, rows, 0.66)
    architecture.city(v, omit=ifema.REPLACED)
    # Poplars along Ribera del Sena, sparse pines in the earth cut,
    # older parkland at the final corner. The stadium plots stay clear.
    track.forests(
        v,
        [
            (164, 390, -1, 42, 10, 12.3),
            (519, 689, -1, 12, 7, 9.1),
            (651, 1210, -1, 10, 9, 11.82),
            (1048, 1453, 1, 8, 8, 12.7),
            (1301, 1479, -1, 31, 11, 10.54),
            (1661, 1834, -1, 9, 9, 10.4),
            (1735, 1824, 1, 12, 13, 8.2),
            (1889, 2138, -1, 9, 7, 11.71),
            (1924, 2010, 1, 12, 9, 9.15),
            (2200, 2343, -1, 44, 11, 10.33),
            (3460, 3632, -1, 21, 12, 9.21),
            (3422, 3577, 1, 16, 9, 9.14),
            (4140, 4365, -1, 35, 7, 10.22),
            (4385, 4547, -1, 7, 9, 8.9),
            (4577, 4698, -1, 9, 7, 9.11),
            (4735, 4844, -1, 17, 7, 10.3),
            (4865, 5145, -1, 14, 7, 12.32),
            (5111, 5258, -1, 48, 8, 13.78),
        ],
        patches=[
            (395, 101, 142, 81, 340),
            (521, -291, 145, 168, 574),
            (-776, -1177, 37, 225, 230),
            (-326, -1172, 112, 150, 173),
            (-419, 92, 70, 38, 77),
        ],
        extra=[(ifema.at(x, y), h) for x, y, h in [(533, -3, 9.7), (525, -21, 8.8), (536, 3, 8.22)]],
        low=7.14,
        high=12.21,
        tree=park.conifers(broadleaves=(0, 1, 3, 4, 6, 7)),
    )


def finish():
    s.finish(
        [
            ("Recta de meta", s.at(5307, -2.1, 5.4), s.at(137, 2.6, 7.2), 30),
            ("La Bandera", s.pt(-179, 163, 71), s.pt(-273, 46, 9), 34),
            ("Las Cárcavas", s.pt(-784, -1029, 82), s.pt(-621, -863, 13), 38),
            ("La Monumental", s.pt(-345, -1518, 146), s.pt(-595, -1587, 8), 34),
            ("IFEMA", s.pt(580, -156, 205), s.pt(154, -257, 3), 37),
            ("Madring", s.pt(2376, -280, 1874), s.pt(-182, -830, 10), 48),
        ],
        list(zip(s.data["turns"], TURN_NAMES, strict=True)),
        s.native_dir,
        sun_position=s.pt(-335, 303, 477),
        notes="MADRID.md",
    )


track.start_survey("madrid", service=(134, 595))
floor = track.landscape(WALL)
road = track.Autodrome(WIDTH, WALL, floor, "madrid")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
motorway.build(venue)
staff = ifema.build(venue, lane)
valdebebas.bowl(venue)
valdebebas.club(venue)
valdebebas.construction(venue)
valdebebas.tribunes(venue)
valdebebas.roadside(venue)
grounds(venue, staff)
road.graphics.flush()
finish()
