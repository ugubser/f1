"""Baku City Circuit · 2024. Recorded lap through the walled city and along the Caspian."""

from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import studio as s
import icheri
import boulevard
import azadliq
import baku_facades
import baku_streets
import autodrome as track
from events import Venue
from architecture import Frontages
from trackside import Z
from clearance import runoff_index

if s.key != "Baku":
    raise ValueError("Expected the Baku survey")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
NAMES = [
    "Azadlıq",
    "Kövkəb Səfərəliyeva",
    "Bülbül",
    "Xaqani",
    "Muzey Mərkəzi",
    "Sahil",
    "Qoşa Qala approach",
    "İçərişəhər",
    "Qala divarı",
    "Kiçik Qala",
    "Qoşa Qala",
    "Sabir",
    "İstiqlaliyyət",
    "İçərişəhər metro",
    "Filarmoniya",
    "Azneft",
    "Dənizkənarı",
    "Qız Qalası",
    "Muğam",
    "Neftçilər",
]
KERBS = [
    (155, 236, 1, 1.04),
    (254, 289, -1, 0.81),
    (302, 378, 1, 1.08),
    (550, 603, 1, 0.91),
    (597, 625, -1, 0.86),
    (629, 687, 1, 0.9),
    (1458, 1491, -1, 0.96),
    (1501, 1533, 1, 0.84),
    (1687, 1720, 1, 0.94),
    (1980, 2020, 1, 0.92),
    (2024, 2058, -1, 0.92),
    (2076, 2106, 1, 0.88),
    (2100, 2140, -1, 0.79),
    (2463, 2502, 1, 0.86),
    (2503, 2548, -1, 0.94),
    (2640, 2669, 1, 0.83),
    (2671, 2689, -1, 0.77),
    (2697, 2714, -1, 0.66),
    (2727, 2746, 1, 0.65),
    (2770, 2790, 1, 0.72),
    (2823, 2858, -1, 0.87),
    (3196, 3232, 1, 0.91),
    (3235, 3262, -1, 0.93),
    (3371, 3454, 1, 0.78),
    (3460, 3488, -1, 0.85),
    (3677, 3712, -1, 0.8),
    (3720, 3774, 1, 1.01),
    (4040, 4071, -1, 1.18),
    (4082, 4166, 1, 0.96),
    (4219, 4297, 1, 0.88),
    (4464, 4528, -1, 0.83),
    (4624, 4648, 1, 0.72),
]


def sponsor(k, side):
    # Panel changes identified in the 2024 pole lap. The two faces
    # of the long median read independently in opposite directions.
    if side > 0 and (972 <= k < 1436 or 2180 <= k < 2460 or 4548 <= k < 4628):
        return None
    if (side < 0 and (568 <= k < 624 or 1872 <= k < 2032 or 2664 <= k < 2680)) or (
        side > 0 and (1672 <= k < 1716 or 2764 <= k < 2788)
    ):
        return "event"
    if 2476 <= k < 2504:
        return "event" if side < 0 else None
    if side < 0 and 2712 <= k < 2792:
        return None
    if side < 0 and 3792 <= k < 3932:
        return "drive"
    if side < 0 and 3952 <= k < 4044:
        return None
    if 5000 <= k < 5264:
        return "compute" if side > 0 else "oil"
    for end, name in [
        (624, "air"),
        (2052, "tyre"),
        (2504, "time"),
        (2772, "oil"),
        (3392, "sea"),
        (4056, "zero"),
        (4520, "exchange"),
        (4652, None),
        (5000, "time"),
        (5640, None),
        (6000, "air"),
    ]:
        if k < end:
            return name


def paint(r):
    # The white lane lines of the city and zebra crossings are still
    # visible under the F1 markings. The street carries two to four lanes.
    faded = s.mat("Road marking · worn ivory", "cec9bc")
    for a, b, columns in [
        (108, 228, [-2.25, 2.25]),
        (306, 588, [-1.9, 1.9]),
        (658, 1442, [-3.4, 0, 3.4]),
        (1507, 1683, [-2.7, 0.3, 3.3]),
        (1722, 2008, [-2.67, 0.49, 3.63]),
        (2114, 2461, [0.72]),
        (2511, 2661, [0]),
        (2707, 2771, [0.23]),
        (2893, 3193, [-2.0, 1.7]),
        (3276, 3444, [-1.46, 2.16]),
        (3500, 3680, [0.23]),
        (3723, 3998, [-2.5, 0.69]),
        (4093, 4201, [-1.7, 2.08]),
        (4254, 4494, [-1.86, 1.82]),
        (4660, 5003, [0.31]),
        (5038, 5676, [-3.44, 0, 3.44]),
        (5704, 5843, [-1.9, 1.74]),
    ]:
        for x in columns:
            r.marking(a, b, x, 0.108, faded, period=8, paint=3, level=0.011)
    for a, b, x in [
        (413, 593, -0.61),
        (1551, 1687, -3.84),
        (2829, 2873, 3.18),
        (2959, 3043, 4.07),
        (3866, 3974, -1.25),
        (4564, 4637, -0.93),
        (5260, 5485, -4.42),
    ]:
        for sign in [-1, 1]:
            r.marking(a, b, x + sign * 0.148, 0.104, faded, level=0.012)
    for j in [513, 634, 1462, 1495, 1674, 1763, 1888, 2960, 3664, 3877, 3936, 4012]:
        for k in range(13):
            r.marking(j, j + 4, (k - 6) * 0.84, 0.415, faded, level=0.013)
    for side in (-1, 1):
        r.marking(0, s.N, lambda j: side * (r.limit(j, side) - 0.075), 0.14)
    s.flush("White lines · city avenues")
    r.grid(66, 20, pole=1)


def surface(r):
    s.group("02   /   Neftçilər and the old city")
    s.scene["passing_limits"] = s.data["passing_limits"]
    s.scene["garage_side"] = -1.0
    for side in (-1, 1):
        for k in range(s.N):
            r.wall[side][k] = WALL[side][k]
            verge = 1.29 if any(d == side and a <= k <= b for a, b, d, _ in KERBS) else 0.44
            r.edge[side][k] = r.wall[side][k] - verge
    # Ease the paint line into the kerbs without changing the concrete.
    for d in (-1, 1):
        w = r.edge[d]
        for a, b, side, _ in KERBS:
            if d != side:
                continue
            for step in range(1, 14):
                for j in (a - step, b + step):
                    w[j] = min(w[j], r.wall[d][j] - 1.29 + 0.85 * step / 14)
    lane = track.service_lane(
        r,
        168,
        584,
        2.86,
        side=-1,
        depth=9.33,
        taper=26,
        grade=(80, 718),
        markings=(71, 744),
    )
    track.branches(
        r,
        lane,
        [(5625, 5702, 0, 78), (402, 497, 728, 823)],
        "Azadlıq · pit spurs",
        side=-1,
    )
    track.shoulders(
        r,
        {-1: {0: 35}, 1: {0: 35}},
        {d: [(0, 0)] * s.N for d in (-1, 1)},
        lambda k, d: d < 0 and (5625 <= k < 5702 or 402 <= k < 497),
    )
    r.kerbs(KERBS, (s.red, s.white))
    paint(r)
    r.walls(
        lambda k, d: d < 0 and (5650 <= k < 5702 or 402 <= k < 465),
        sponsor,
        lambda k, d: not (d < 0 and (2710 <= k < 2798 or 5800 <= k or k < 230)),
        interval=4,
    )
    track.facing_rail(r, [(2713, 2743, -1)], s.steel)
    return lane


def tribunes(v):
    s.group("06   /   Tribunalar")
    # Ten named locations on the 2024 organiser's map. The main stand
    # has a break and a separate bank of shaded suites towards T1.
    for name, k, side, offset, length, rows, roof, tile in [
        ("Absheron · west", 19, 1, 12.97, 92, 22, "full", "air"),
        ("Absheron · east", 119, 1, 13.11, 99.7, 22, "full", "air"),
        ("Zəfər", 5551, 1, 12.84, 87, 16, "open", "city"),
        ("Bulvar", 5110, 1, 12.41, 96, 18, "open", "compute"),
        ("Xəzər", 2062, -1, 11.53, 34, 13, "open", "time"),
        ("Sahil", 5078, -1, 11.85, 88, 16, "open", "event"),
        ("Muğam", 4688, 1, 11.96, 67, 17, "open", "time"),
        ("Qız Qalası", 4440, -1, 10.92, 58, 13, "open", "exchange"),
        ("Filarmoniya", 3967, -1, 11.86, 74, 17, "open", "zero"),
        ("Bakcell · Azneft", 4090, 1, 16.42, 84, 18, "open", "exchange"),
    ]:
        v.stand(
            name,
            k,
            side,
            offset,
            length,
            rows,
            roof,
            banner=tile,
            deck=2.24 if roof == "full" else 1.45,
        )
    # The narrow viewing pocket between the road and the court.
    c = s.pt(-1447.7, 398.84, 10.2)
    v.stand(
        "İçərişəhər",
        2806,
        1,
        9,
        23,
        7,
        footprint=(c, s.unit(s.pt(0.301, 1))),
        banner="sea",
        deck=1.94,
    )
    for k, d, r, w in [
        (194, 1, 18, 14),
        (1951, 1, 17, 9.2),
        (2814, -1, 10.6, 7.2),
        (4022, -1, 13.3, 8.2),
        (4502, -1, 15, 9),
        (4738, 1, 16, 10),
        (5173, 1, 18, 10),
        (5611, 1, 18, 11),
    ]:
        v.screen(k, d, r, width=w)
    v.bridge(308, "air", spans=(18.98, 11.57))
    v.bridge(3853, "zero")
    v.bridge(5168, "compute", width=2.82)
    v.bridge(5623, "compute", width=2.82)
    v.bridge(2326, "time", width=2.97, spans=(18.3, 8.46))
    # End-on view of the crest before T9 in the pole footage.
    r = v.road
    for j in range(2694, 2709, 4):
        p = r.roadside(j, 1, 0.66, 1.78)
        u = s.heading(j) * -1
        s.box(p, 4.17, 0.24, 1.52, s.white, u)
        for i in [1.41, 2.18]:
            v.graphics.panel(r.roadside(j, 1, 0.48, i), u, 4.18, 0.73, "oil")
    orange = s.mat("Marshal post · impact orange", "ea661c")
    for j in range(2714, 2742, 4):
        p = r.roadside(j, -1, 0.85, 1.02)
        s.box(p, 3.68, 0.42, 0.76, orange, s.heading(j))
        s.rod(p - Z * 1.51, p + Z * 2.18, 0.089, s.white, 6)
    s.flush("Içərişəhər · sight boards and orange protectors")


class BakuVenue(Venue):
    def __init__(self, road):
        super().__init__(road)
        self.frontages = Frontages()
        self.planted = False

    def occupied(self, p, pad=1):
        return (self.planted and self.frontages.blocked(p, pad)) or super().occupied(p, pad)


def gardens(v):
    from park import Park, broadleaf
    from random import Random

    s.group("10   /   Dənizkənarı Milli Park")
    v.planted = True
    r = v.road
    track.equipment(
        v,
        staff,
        [
            (239, 1),
            (375, 1),
            (591, -1),
            (685, -1),
            (1422, -1),
            (1519, 1),
            (1679, -1),
            (1742, 1),
            (2051, 1),
            (2133, 1),
            (2507, 1),
            (2629, 1),
            (2689, 1),
            (2838, 1),
            (3176, -1),
            (3297, 1),
            (3431, -1),
            (3636, 1),
            (3697, 1),
            (3887, -1),
            (4037, -1),
            (4081, -1),
            (4189, 1),
            (4431, 1),
            (4633, 1),
            (4843, 1),
            (5042, 1),
            (5409, 1),
            (5652, 1),
            (5780, 1),
        ],
        [
            (260, 1),
            (606, 1),
            (1470, 1),
            (2107, 1),
            (2492, 1),
            (2813, -1),
            (3238, 1),
            (3683, -1),
            (4044, -1),
            (4492, 1),
            (4661, 1),
            (5206, 1),
            (5795, 1),
        ],
        [
            (324, 1, 24),
            (627, -1, 28),
            (1748, 1, 23),
            (2406, 1, 16),
            (3995, -1, 34),
            (4706, 1, 39),
            (5422, 1, 33),
        ],
    )
    track.street_lamps(
        v,
        [
            (242, 582, 1, 31),
            (551, 968, -1, 33),
            (658, 1448, 1, 31),
            (1482, 1702, -1, 32),
            (1735, 1990, 1, 26),
            (2117, 2448, 1, 39),
            (2538, 2627, 1, 21),
            (2839, 3611, -1, 34),
            (3789, 4001, -1, 25),
            (4089, 4606, 1, 24),
            (4646, 5802, 1, 30),
        ],
        height=10.82,
    )
    park = Park(v, broadleaf)
    # Trees beside the tape in the T8 walk and the left-hand rail
    # visible between the two bastions. Check low branches independently.
    for j, d, extra, h in [
        (2669, 1, 2.7, 17),
        (2691, 1, 3.95, 20.6),
        (2696, 1, 3.81, 18.5),
        (2720, -1, 3.38, 23.3),
        (2725, -1, 3.44, 18.1),
        (2747, -1, 3.41, 14),
    ]:
        park.plant(r.roadside(j, d, extra), h, minimum=3.7, setback=1.2)
    for x, y, height in [
        (-1376, 720, 10.4),
        (-1391, 729, 12),
        (-1371, 741, 14),
        (-1386, 713, 8.4),
        (-1349, 697, 10.1),
        (-1346, 708, 9),
        (-1334, 743, 11),
        (-1365, 684, 9.7),
        (-1399, 744, 10.2),
    ]:
        park.plant(s.pt(x, y), height, minimum=5.2)
    rng = Random(243)
    # Variable spacing and setbacks preserve both sides of the divided
    # boulevard and the turns where a second road comes into view.
    for a, b, d, gap, low, high in [
        (198, 588, 1, 8, 12, 17),
        (438, 573, -1, 9, 15, 19),
        (624, 1450, 1, 8, 15, 23),
        (644, 1445, -1, 9, 15, 25),
        (1494, 1674, -1, 9, 12, 16),
        (1507, 1675, 1, 11, 14, 21),
        (1726, 2005, -1, 10, 12, 18),
        (1709, 2013, 1, 9, 14, 18),
        (2130, 2447, 1, 8, 15, 24),
        (2533, 2645, -1, 11, 13, 16),
        (2520, 2639, 1, 11, 18, 22),
        (2794, 3230, -1, 8, 16, 22),
        (2841, 3213, 1, 11, 13, 21),
        (3250, 3677, -1, 8, 15, 21),
        (3220, 3645, 1, 10, 14, 24),
        (3765, 3926, -1, 8, 17, 22),
        (3784, 4019, 1, 11, 12, 16),
        (4114, 4229, -1, 14, 12, 16),
        (4121, 4580, 1, 8, 13, 21),
        (4210, 4420, -1, 9, 11, 18),
        (4550, 4630, -1, 11, 14, 19),
        (4642, 4959, 1, 8, 15, 25),
        (5135, 5652, -1, 9, 14, 24),
        (5165, 5889, 1, 9, 16, 22),
    ]:
        for i in range(a, b, gap):
            p = r.roadside(i, d, rng.uniform(1.91, 4.22))
            park.plant(p, rng.uniform(low, high), minimum=5.1, setback=1.65)
        if b - a > 110:
            park.avenue(a + 4, b, d, 12.75, gap, 14.9)
            park.undergrowth(a, b, d, 4.14 if a == 2794 else 2.41, 7)
    # Managed gardens, trees along the port and the city's green belt.
    for x, y, w, h, n in [
        (144, -224, 62, 49, 107),
        (-655, -74, 90, 51, 172),
        (-1537, 331, 65, 31, 92),
        (-1558, 401, 58, 17, 55),
        (-1246, 551, 43, 44, 94),
        (-1103, 443, 70, 23, 73),
        (-1709, 953, 75, 101, 229),
        (-1692, 1056, 53, 19, 51),
        (-2315, 1422, 202, 219, 264),
        (-2054, 1044, 64, 224, 211),
        (-1538, 1201, 48, 92, 106),
    ]:
        for _ in range(n):
            p = s.pt(x + rng.uniform(-w, w), y + rng.uniform(-h, h))
            park.plant(p, rng.uniform(8.2, 21), minimum=6.4)
    for j in range(4044, 6081, 12):
        for offset in (36, 53, 75, 115):
            p = r.roadside(j, 1, offset + rng.uniform(-3.4, 3.4))
            park.plant(p, rng.uniform(8.8, 15.7), palm=offset == 75 and (j // 12) % 3 == 0, minimum=6.7)
    for p in s.data["trees"]:
        park.plant(s.pt(*p), rng.uniform(8.6, 17.8), minimum=5.2)
    baku_streets.shore_gardens(v, park)


def finish():
    s.finish(
        [
            ("Absheron", s.pt(-281, 142, 69), s.pt(31, -15, 28), 27),
            ("Qala divarı", s.at(2690, 1.53, 2.42), s.at(2725, -0.34, 5.2), 25),
            ("Qoşa Qala", s.pt(-1448, 381, 37), s.pt(-1439, 438, 15), 37),
            ("Qız Qalası", s.pt(-1278, 812, 46), s.pt(-1360, 726, 12), 43),
            ("Neftçilər", s.pt(-943, 666, 111), s.pt(-833, 431, 13), 32),
            ("Bakı körfəzi", s.pt(1296, 2819, 2121), s.pt(-859, 355, 12), 41),
        ],
        [
            (k, "T%02d   %s" % (j, name))
            for j, (k, name) in enumerate(zip(s.data["turns"], NAMES, strict=True), 1)
        ],
        s.native_dir,
        sun_position=s.pt(-580, 161, 291),
        notes="BAKU.md",
    )


track.start_survey("baku", service=(199, 546))
floor = track.landscape(WALL)
road = track.Autodrome({0: 12}, WALL, floor, "baku")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = BakuVenue(road)
icheri.build(venue)
azadliq.government(venue)
staff = azadliq.garages(venue, lane)
azadliq.paddock(venue, lane)
azadliq.merging_barriers(venue, lane)
tribunes(venue)
boulevard.skyline(venue)
boulevard.filarmoniya(venue)
boulevard.crescent(venue)
boulevard.hilton(venue)
boulevard.azneft(venue)
boulevard.absheron(venue)
boulevard.park_bulvar(venue)
boulevard.promenade(venue)
baku_facades.build(
    venue,
    icheri.REPLACED
    | {
        152809510,
        286018691,
        822375068,
        822375069,
        152190848,
        152190583,
        152192493,
        153128834,
        152192792,
        901738189,
        1067699501,
        253081850,
        253081914,
        253082095,
        340060268,
        687226634,
    },
)
gardens(venue)
baku_streets.gates(venue)
baku_streets.esplanade(venue)
baku_streets.jetty()
road.graphics.flush()
s.bpy.data.orphans_purge(do_recursive=True)
finish()
