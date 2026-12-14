"""Singapore 2024. Night race around Marina Bay on the nineteen-turn course."""

from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]

import studio as s
import autodrome as track
import marina_bridges as bridges
import marina_lights as lights
import marina_pits as pits
import marina_events as event
import marina_front as front
import marina_civic as civic
import marina_city as city
import marina_park as park
from events import Venue
from clearance import runoff_index
from architecture import Frontages


if s.key != "Singapore":
    raise ValueError("Expected the Singapore survey")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
NAMES = [
    "Sheares",
    "Pit exit",
    "Republic",
    "Republic Boulevard",
    "Raffles",
    "Raffles Boulevard",
    "Nicoll Highway",
    "Stamford",
    "Connaught Drive",
    "Cricket Club",
    "Empress Place",
    "Anderson Bridge",
    "Fullerton",
    "Esplanade Drive",
    "Raffles Avenue",
    "Bayfront",
    "Sheares Bridge",
    "Flyer",
    "Marina Promenade",
]
KERBS = [
    (289, 330, 1, 0.92),
    (316, 365, -1, 1.02),
    (383, 422, 1, 1.02),
    (454, 498, -1, 0.96),
    (515, 577, 1, 0.91),
    (823, 884, -1, 0.91),
    (878, 923, 1, 1.01),
    (941, 1022, -1, 0.92),
    (1680, 1726, -1, 1.01),
    (1745, 1812, 1, 0.86),
    (1904, 1941, 1, 0.84),
    (2091, 2134, -1, 0.89),
    (2488, 2536, 1, 0.99),
    (2514, 2556, -1, 0.98),
    (2676, 2709, 1, 0.79),
    (2757, 2782, -1, 0.78),
    (2928, 2959, -1, 0.82),
    (3453, 3493, -1, 0.91),
    (3489, 3522, 1, 0.91),
    (4197, 4229, 1, 0.93),
    (4262, 4309, -1, 1.01),
    (4537, 4574, -1, 0.93),
    (4613, 4687, -1, 1.02),
    (4705, 4826, 1, 0.95),
]


def sponsor(k, side):
    # Repetition is four metres. The stretches of unpainted concrete
    # between panels are as useful as the lettering for finding a corner.
    for until, a, b in [
        (368, "city", "city"),
        (472, "city", "event"),
        (740, "sea", "sea"),
        (888, "sea", None),
        (996, "energy", "energy"),
        (1296, None, "energy"),
        (1428, "energy", "energy"),
        (1908, "depot", "depot"),
        (2000, "event", "event"),
        (2088, None, "zero"),
        (2564, "air", "air"),
        (2712, "energy", "energy"),
        (2760, "event", "computer"),
        (2944, "computer", "computer"),
        (3236, None, "tyre"),
        (3504, "tyre", "tyre"),
        (3652, "event", "event"),
        (4196, "time", "time"),
        (4316, None, "time"),
        (4556, None, "sales"),
        (4672, None, "city"),
        (4900, "city", "city"),
    ]:
        if k < until:
            return a if side < 0 else b


def apron(r, side, keys):
    # Keep an unbroken racing edge under the approach and exit kerbs.
    from trackside import interpolate

    values = interpolate(keys, s.N)
    for i, value in enumerate(values):
        if value:
            r.edge[side][i] = min(r.edge[side][i], value)


def paint(r):
    blue = s.mat("Marina Bay · ultramarine", "182f74", grain=6)
    yellow = s.mat("Marina Bay · gold", "fbe024", grain=6)
    ivory = s.mat("City markings · weathered", "d7d1bb", grain=4)
    for i, j, offsets in [
        (572, 824, [-1.7, 1.72]),
        (956, 1304, [-1.61, 1.51]),
        (1359, 1652, [-1.53, 1.74]),
        (1756, 1896, [-1.89, 1.37]),
        (1945, 2087, [-1.57, 1.52]),
        (2159, 2518, [-2.0, 1.42]),
        (2570, 2662, [0.12]),
        (2992, 3461, [-1.68, 1.63]),
        (3571, 3710, [-1.86, 1.32]),
        (3786, 4163, [-1.74, 1.52]),
    ]:
        for x in offsets:
            r.marking(i, j, x, 0.118, ivory, period=8, paint=3, level=0.012)
    for k in (686, 1104, 1230, 2024, 2199, 2314, 2407, 3090, 3363, 3632, 3896, 4137):
        for shift in (-3.23, 0.02, 3.32):
            r.marking(k, k + 4, shift, 0.17, ivory, level=0.013)
            c = r.at(k + 4, shift, 0.014)
            tip = r.at(k + 6, shift, 0.013)
            s.poly([c - r.right[k] * 0.56, c + r.right[k] * 0.56, tip], ivory)
    for k in [583, 848, 1395, 2100, 2400, 3237, 3542, 3732, 4078]:
        r.across(k, -4.63, 4.4, 0.21, ivory)
    for side in (-1, 1):
        r.marking(0, s.N, lambda j: side * (r.limit(j, side) - 0.08), 0.155)
    # Blue apron with the gold verge on the pit straight, four nested
    # ribbons at T1, the inside return at T3 and the final two bends.
    track.stripes(
        r,
        1,
        [(0, 0, 1.76, 5), (264, 0, 1.65, 4), (305, 1, 0.9, 3), (329, 1, 0.5, 10)],
        [None, yellow, blue],
    )
    track.stripes(
        r,
        1,
        [
            (329, 1, 1.2, 1.0, 0.93, 1.0, 11.0),
            (344, 0.6, 2.0, 1.52, 4.58, 1.22, 12.0),
            (366, 0.38, 1.35, 1.17, 2.41, 1.15, 9),
            (394, 1, 0.51, 0.38, 0.9, 0.8, 6),
            (426, 1, 0.24, 0.46, 2.4, 2.0, 6),
            (455, 0.4, 0, 0, 2.58, 0.73, 5),
            (489, 0, 0, 0, 0.66, 0.33, 5),
        ],
        [None, blue, s.white, blue, yellow, blue],
    )
    track.stripes(
        r,
        -1,
        [
            (398, 0, 0, 0),
            (432, 0.37, 1.3, 16),
            (453, 1, 0.51, 15),
            (489, 1, 0.16, 4),
            (509, 1, 0, 0),
        ],
        [None, s.white, blue],
    )
    track.stripes(
        r,
        -1,
        [
            (4265, 1.04, 1, 0.3),
            (4289, 1, 1.05, 0.55),
            (4334, 0.33, 0.6, 0.25),
            (4522, 0.2, 0.54, 0.25),
        ],
        [None, yellow, blue],
    )
    track.stripes(
        r,
        1,
        [
            (4533, 0, 0, 0, 0, 0, 0),
            (4591, 0, 0.95, 1.45, 1.08, 0.97, 9),
            (4681, 0.4, 1.67, 1.42, 1.23, 2.16, 8),
            (4770, 1, 0.88, 1.27, 1.53, 1.58, 8),
            (4837, 0.27, 1.74, 0.2, 0.4, 0.32, 4),
            (4864, 0, 1.76, 0, 0, 0, 5),
        ],
        [None, yellow, blue, s.white, blue, blue],
    )
    track.stripes(
        r,
        1,
        [(4289, 0, 0), (4310, 0.66, 0.22), (4518, 0.77, 0.29), (4546, 0, 0)],
        [yellow, blue],
    )
    # The white airline lettering follows the bend on the painted blue
    # part of the apron. Keep the texture continuous across road sections.
    for a, b, outer, inner in [
        (338, 352, 14.26, 11.88),
        (433, 453, -13.55, -8.72),
        (4658, 4675, 14.52, 11.78),
        (4684, 4701, 15.13, 11.78),
    ]:
        for k in range(a, b):
            corners = [
                r.at(k, outer, 0.036),
                r.at(k + 1, outer, 0.036),
                r.at(k + 1, inner, 0.036),
                r.at(k, inner, 0.036),
            ]
            t = k - a
            if inner < 0:
                corners = [corners[i] for i in (1, 0, 3, 2)]
                t = b - k - 1
            r.graphics.quad(corners, "city", t / (b - a), (t + 1) / (b - a))
    s.flush("White arrows, street lanes and the airline ribbons")
    r.grid(60, 20, pole=1)


def surface(r):
    s.group("02   /   Marina Bay · track surface")
    s.scene["passing_limits"] = s.data["passing_limits"]
    s.scene["garage_side"] = -1.0
    for side in (-1, 1):
        for k in range(s.N):
            r.wall[side][k] = WALL[side][k]
            r.edge[side][k] = r.barrier(k, side) - 0.41
        for a, b, d, w in KERBS:
            if side != d:
                continue
            for j in range(a - 11, b + 12):
                extra = max(a - j, 0, j - b)
                r.edge[d][j] = min(
                    r.edge[d][j], r.barrier(j, d) - 1.26 + 0.85 * extra / 12
                )
    apron(
        r,
        1,
        {
            0: 6.66,
            235: 6.93,
            303: 5.52,
            340: 7.61,
            378: 6.92,
            404: 4.72,
            447: 6.58,
            508: 6.23,
            551: 15,
            4233: 16,
            4289: 6.58,
            4310: 5.02,
            4504: 5.10,
            4566: 7.44,
            4621: 6.87,
            4734: 6.54,
            4812: 6.66,
        },
    )
    apron(
        r,
        -1,
        {
            0: 15,
            391: 7.4,
            414: 6.1,
            449: 5.33,
            475: 4.67,
            498: 7.24,
            540: 20,
            4233: 14,
            4278: 4.81,
            4312: 5.64,
            4490: 5.47,
            4531: 5.73,
            4588: 7.5,
            4626: 12,
        },
    )
    lane = track.service_lane(
        r,
        169,
        552,
        2.9,
        side=-1,
        depth=9.28,
        taper=23,
        grade=(83, 674),
        markings=(69, 693),
    )
    track.branches(
        r,
        lane,
        [(4522, 4585, 0, 61), (388, 446, 700, 762)],
        "Marina Boulevard · pit forks",
        side=-1,
    )
    track.shoulders(
        r,
        {-1: {0: 32}, 1: {0: 32}},
        {d: [(0, 0)] * s.N for d in (-1, 1)},
        lambda k, d: d < 0 and (4522 <= k < 4585 or 388 <= k < 446),
    )
    r.kerbs(KERBS, (s.red, s.white))
    paint(r)
    r.walls(
        lambda k, d: d < 0 and (4530 <= k < 4585 or 388 <= k < 446),
        sponsor,
        lambda k, d: (
            not (
                2783 <= k < 2861
                or 2977 <= k < 3236
                or (d < 0 and (k >= 4721 or k < 188))
            )
        ),
        interval=4,
    )
    return lane


class Bay(Venue):
    def __init__(self, road):
        from mathutils.kdtree import KDTree

        super().__init__(road)
        self.pit = KDTree(len(s.data["pit"]))
        for i, (x, y, _) in enumerate(s.data["pit"]):
            self.pit.insert((x, -y, 0), i)
        self.pit.balance()
        self.frontages = Frontages()
        self.planted = False

    def occupied(self, p, pad=1):
        if self.pit.find((p.x, p.y, 0))[2] < 4.7 + pad:
            return True
        return (self.planted and self.frontages.blocked(p, pad)) or super().occupied(
            p, pad
        )


def finish():
    s.finish(
        [
            ("Anderson Bridge", s.at(2779, 0.26, 2.43), s.at(2820, 0.19, 5.62), 23),
            ("Singapore Flyer", s.pt(89, 475, 108), s.pt(-106, 255, 78), 31),
            ("Marina Bay Sands", s.pt(-908, 389, 79), s.pt(-399, 936, 93), 43),
            ("Fullerton", s.pt(-1273, 362, 72), s.pt(-1216, 544, 11), 30),
            ("Sheares Viaduct", s.at(4138, 0, 1.96), s.at(4214, 0, 6.9), 23),
            ("Marina Bay", s.pt(752, 1878, 1422), s.pt(-681, 104, 14), 36),
        ],
        [
            (k, "T%02d   %s" % (i, name))
            for i, (k, name) in enumerate(zip(s.data["turns"], NAMES, strict=True), 1)
        ],
        s.native_dir,
        notes="SINGAPORE.md",
    )


track.start_survey("singapore", service=(210, 517))
floor = track.landscape(WALL)
road = track.Autodrome({0: 12}, WALL, floor, "singapore")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Bay(road)
bridges.anderson(venue)
bridges.esplanade(venue)
bridges.paths(venue)
event.seating(venue)
event.padang(venue)
bridges.sheares(venue)
bridges.helix(venue)
lights.floodlights(venue)
lights.panels(venue)
staff = pits.garage(venue, lane)
pits.exits(venue, lane)
front.flyer(venue)
front.skypark(venue)
front.mall(venue)
front.museum(venue)
front.esplanade(venue)
front.gardens(venue)
civic.gallery(venue)
civic.empress(venue)
civic.hotel(venue)
civic.clubs(venue)
civic.memorials(venue)
civic.merlion(venue)
city.skyline(venue)
venue.planted = True
park.works(venue)
park.quay(venue)
park.avenues(venue)
park.activity(venue, staff)
park.gardens(venue)
road.graphics.flush()
finish()
