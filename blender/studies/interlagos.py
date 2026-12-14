"""Grand Prix of São Paulo · Autódromo José Carlos Pace, November 2024."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import interlagos_infield
import interlagos_paint as paint
import interlagos_park
import interlagos_pits
import interlagos_stands
import studio as s
from clearance import runoff_index
from events import Venue
from mathutils.kdtree import KDTree
from workshop import signal_bridge

if s.key != "Interlagos":
    raise ValueError("Expected São Paulo")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
CORNERS = [
    "S do Senna",
    "S do Senna",
    "Curva do Sol",
    "Descida do Lago",
    "Descida do Lago",
    "Ferradura",
    "Laranjinha",
    "Esse",
    "Pinheirinho",
    "Bico de Pato",
    "Mergulho",
    "Junção",
    "Café",
    "Subida dos Boxes",
    "Arquibancadas",
]


def pits(r):
    """Follow the wall along the exit through the first three turns."""
    spans = [*range(3964, s.N), *range(781)]
    for k in spans:
        r.wall[-1][k] = WALL[-1][k]
        r.edge[-1][k] = min(r.edge[-1][k], WALL[-1][k] - 0.45)
    s.scene["divider"] = [3964.0, -1.0, *[r.wall[-1][k] - 1.35 for k in spans]]
    lane = track.service_lane(
        r,
        352,
        688,
        width=3.18,
        side=-1,
        depth=10.32,
        taper=21,
        grade=(99, 1120),
        markings=(74, 1268),
    )
    track.branches(
        r,
        lane,
        [(3864, 3964, 0, 99), (780, 993, 1120, 1332)],
        "White diagonals · pit approaches",
        side=-1,
    )
    # Narrow concrete on the straight. Beyond Turn 1 the slip road
    # passes a grassy island before rejoining on the back straight.
    index = KDTree(1022)
    for j in range(99, 1121):
        index.insert(lane(j, 3.06), j)
    index.balance()
    j, previous = 99, None
    for k in spans:
        a = r.roadside(k, -1, 0.19, -0.069)
        if previous:
            j = 1120 if k == 780 else max(j, index.find(a)[1])
        current = [a, lane(j, 3.06, -0.063)]
        if previous:
            mat = r.grass if 370 < k < 654 or 4000 <= k < 4150 else r.pavement
            s.poly(current + previous[::-1], mat)
        previous = current
    s.flush("Curva do Sol · pit wall apron")
    for j in range(365, 681):
        for x, y, shade in [
            (-5.39, -2.67, paint.GREEN),
            (-5.53, -5.39, paint.WHITE),
            (2.21, 3.18, paint.TEAL),
        ]:
            s.poly(
                [lane(j, x, 0.024), lane(j, y, 0.024), lane(j + 1, y, 0.024), lane(j + 1, x, 0.024)],
                shade,
            )
    for j in (353, 679):
        for a, paint_color in [(0, paint.WHITE), (0.5, paint.WHITE), (1.1, paint.SCARLET)]:
            i = j + int(a)
            start, end = a % 1, a % 1 + 0.24
            s.poly(
                [
                    lane(i, x, 0.035).lerp(lane(i + 1, x, 0.035), t)
                    for t, x in [(start, -2.8), (start, 2.85), (end, 2.85), (end, -2.8)]
                ],
                paint_color,
            )
    s.flush("Boxes · pit road markings")
    return lane


def surface(r):
    s.group("02   /   Autódromo José Carlos Pace")
    lane = pits(r)
    track.shoulders(
        r,
        paint.PAVED,
        GRAVEL,
        lambda k, d: d < 0 and (780 <= k < 993 or 3864 <= k < 3964),
    )
    r.kerbs(paint.KERBS, (paint.GREEN, paint.GOLD))
    paint.runoff(r)
    r.marking(0, s.N, lambda k: r.limit(k, 1) - 0.08, 0.16)
    for start, end in [(0, 780), (993, 3864), (3964, s.N)]:
        r.marking(start, end, lambda k: -r.limit(k, -1) + 0.08, 0.16)
    for start, end in [(780, 993), (3864, 3964)]:
        r.marking(start, end, lambda k: -r.limit(k, -1) + 0.08, 0.16, period=4, paint=2)
    # The pit-entry taper continues from the hillside through the turn.
    r.marking(3812, 3958, lambda k: -2.8 - (k - 3812) * 0.032, 0.25)
    s.flush("Merge markers")
    r.grid(40, 20, pole=1)
    r.walls(
        lambda k, d: d < 0 and (780 <= k < 993 or 3864 <= k < 3964),
        paint.boards,
        lambda k, d: d > 0 or 834 < k < 3800 or k < 308 or k > 4138,
        interval=4,
    )
    paint.hoardings(r)
    track.distance_boards(
        r,
        [
            (1392, 1, [150, 100, 50]),
            (1975, -1, [100, 50]),
            (2280, -1, [50]),
            (2678, -1, [50]),
            (3194, 1, [100, 50]),
        ],
    )
    return lane


def finish():
    s.finish(
        [
            ("Largada", s.pt(23, 161, 54), s.pt(-25, -81, 39), 40),
            ("S do Senna", s.pt(222, 390, 117), s.pt(171, 252, 31), 33),
            ("Reta Oposta", s.pt(403, -309, 71), s.pt(506, -102, 21), 36),
            ("Descida do Lago", s.pt(542, -675, 131), s.pt(493, -448, 7), 33),
            ("Bico de Pato", s.pt(200, -653, 94), s.pt(40, -516, 30), 36),
            ("Cidade Dutra", s.pt(873, 736, 1310), s.pt(261, -226, 19), 32),
        ],
        [
            (k, f"T{j:02d}   {name}")
            for j, (k, name) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        sun_position=s.pt(233, 322, 505),
        clouds=True,
        notes="INTERLAGOS.md",
    )


track.start_survey("interlagos", service=(374, 663))
s.scene["garage_side"] = -1.0
floor = track.landscape(WALL)
road = track.Autodrome(paint.WIDTH, WALL, floor, "interlagos")
road.grass.diffuse_color = s.rgb("537037")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
signal_bridge(venue, 61)
track.gantry(venue, 61, "computer", 1, 10.1, height=8.76, repeat=2)
track.gantry(venue, 3542, "zero", 1, 10.7)
track.gantry(venue, 3788, "sea", -1, 10.67)
staff = interlagos_pits.build(venue, lane)
interlagos_stands.build(venue)
interlagos_infield.build(venue)
interlagos_park.build(venue, staff)
road.graphics.flush()
finish()
