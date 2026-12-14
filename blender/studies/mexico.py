"""2024 Mexican Grand Prix · Autódromo Hermanos Rodríguez."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import mexico_arenas
import mexico_paint as paint
import mexico_park
import mexico_pits
import mexico_stadium
import mexico_stands
import studio as s
from clearance import runoff_index
from events import Venue
from mathutils.kdtree import KDTree
from workshop import signal_bridge

if s.key != "Mexico":
    raise ValueError("Expected Autódromo Hermanos Rodríguez")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
CORNERS = [
    "Primera curva",
    "Ese",
    "Salida a la recta",
    "Zona del lago",
    "Zona del lago",
    "Horquilla",
    "Las eses",
    "Las eses",
    "Las eses",
    "Las eses",
    "Las eses",
    "Entrada al estadio",
    "Estadio",
    "Estadio",
    "Salida del estadio",
    "Peraltada",
    "Nigel Mansell",
]
BOARDS = [
    (320, "zero", "zero"),
    (516, "drive", "zero"),
    (568, None, "zero"),
    (824, None, "drive"),
    (896, None, "zero"),
    (1064, None, "tag"),
    (1196, "computer", "tag"),
    (1240, "computer", "time"),
    (1288, "tag", "time"),
    (1816, "time", "time"),
    (1932, "time", "tag"),
    (1980, "time", "sales"),
    (2168, "sales", "sales"),
    (2276, "air", "tag"),
    (2476, "air", "air"),
    (2516, "air", "tag"),
    (2648, "summit", "summit"),
    (2688, "summit", "tag"),
    (2824, "exchange", "summit"),
    (3004, "exchange", "motor"),
    (3076, "tag", "motor"),
    (3112, "exchange", "tyre"),
    (3596, "tyre", "tyre"),
    (3624, "tag", "tag"),
    (3676, "strip", "event"),
    (3832, "event", "event"),
    (3864, "event", "sea"),
    (4008, "sea", "sea"),
    (4052, "tag", "sea"),
    (4116, "zero", "sea"),
    (s.N, "zero", "zero"),
]


def boards(k, side):
    if (side < 0 and 3676 <= k < 4008) or (side > 0 and 3664 <= k < 4052):
        return None  # Year-specific faces in mexico_stadium.
    for end, left, right in BOARDS:
        if k < end:
            return left if side < 0 else right


def pits(r):
    spans = [*range(4115, s.N), *range(317)]
    for k in spans:
        r.wall[1][k] = WALL[1][k]
        r.edge[1][k] = min(r.edge[1][k], WALL[1][k] - 0.36)
    s.scene["divider"] = [4115.0, 1.0, *[WALL[1][k] - 1.34 for k in spans]]
    lane = track.service_lane(
        r,
        208,
        584,
        width=3.17,
        depth=13.21,
        taper=26,
        grade=(182, 627),
        markings=(151, 665),
    )
    track.branches(
        r, lane, [(3928, 4115, 0, 182), (316, 480, 627, 793)], "Pit lane · merge fans"
    )
    # Fill underneath the desks at the advancing closest point on the fast lane.
    path = KDTree(446)
    for j in range(182, 628):
        path.insert(lane(j, -3.06), j)
    path.balance()
    last, j = None, 182
    for k in spans:
        a = r.roadside(k, 1, 0.22, -0.061)
        j = 627 if k == 316 else max(j, path.find(a)[1])
        edge = [a, lane(j, -3.06, -0.067)]
        if last:
            s.poly(last + edge[::-1], r.pavement)
        last = edge
    s.flush("Pit lane · below the signalling wall")
    for j in range(229, 553):
        for a, b, m in [
            (2.74, 5.25, paint.GREEN),
            (5.25, 5.36, s.white),
            (-3.15, -1.96, paint.WINE),
        ]:
            s.poly(
                [
                    lane(j, a, 0.022),
                    lane(j, b, 0.022),
                    lane(j + 1, b, 0.022),
                    lane(j + 1, a, 0.022),
                ],
                m,
            )
        if j % 18 == 0:
            for i in range(12):
                q = j + i
                r.graphics.quad(
                    [
                        lane(q, 5.15, 0.039),
                        lane(q + 1, 5.15, 0.039),
                        lane(q + 1, 2.84, 0.039),
                        lane(q, 2.84, 0.039),
                    ],
                    "zero",
                    i / 12,
                    (i + 1) / 12,
                )
    s.flush("Pit lane · painted green strip")
    return lane


def surface(r):
    s.group("02   /   Autódromo Hermanos Rodríguez")
    lane = pits(r)
    track.shoulders(
        r,
        paint.PAVED,
        GRAVEL,
        lambda k, d: (
            (d > 0 and (316 <= k < 480 or 3928 <= k < 4115))
            or any(
                start <= k < end and side == d for side, start, end, *_ in paint.FIELDS
            )
        ),
        escape=lambda k, d: (
            3599 <= k <= 3980
            or (
                d < 0
                and (
                    1120 <= k <= 1267
                    or 2159 <= k <= 2213
                    or 2857 <= k <= 2957
                    or 3545 <= k <= 3599
                )
            )
            or (d > 0 and (1950 <= k <= 2020 or 2684 <= k <= 2835 or 2974 <= k <= 3069))
        ),
    )
    r.kerbs(paint.KERBS, (paint.RED, paint.SNOW))
    paint.runoff(r)
    r.marking(0, s.N, lambda k: -r.limit(k, -1) + 0.08, 0.15)
    for a, b in [(0, 316), (480, 3928), (4115, s.N)]:
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.08, 0.15)
    for a, b in [(316, 480), (3928, 4115)]:
        r.marking(a, b, lambda k: r.limit(k, 1) - 0.08, 0.15, period=4, paint=2)
    s.flush("Road edges and pit blend lines")
    r.grid(168, 20, pole=-1)
    r.walls(
        lambda k, d: d > 0 and (316 <= k < 332 or 4108 <= k < 4115),
        boards,
        lambda k, d: not 3672 <= k < 3823,
        interval=4,
    )
    r.signs([(24, -1, "zone"), (1401, 1, "zone"), (3078, -1, "zone")])
    track.distance_boards(
        r,
        [
            (k, d, [150, 100, 50])
            for k, d in [(1152, -1), (1981, 1), (2187, -1), (2522, 1), (3555, -1)]
        ],
    )
    return lane


def finish():
    s.finish(
        [
            ("Recta principal", s.pt(-104, -18, 9.4), s.pt(122, 15, 9.2), 38),
            ("Tridente", s.pt(1330, 435, 197), s.pt(1028, 222, 25), 38),
            ("Las eses", s.pt(842, 507, 103), s.pt(701, 590, 8), 32),
            ("Foro Sol", s.pt(-36, 85, 68), s.pt(-162, 128, 17), 31),
            ("Peraltada", s.pt(-175, -65, 39), s.pt(-276, 62, 13), 41),
            ("Ciudad Deportiva", s.pt(-414, 1617, 1220), s.pt(455, 434, 14), 32),
        ],
        [
            (k, f"T{j:02d}   {name}")
            for j, (k, name) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        sun_position=s.pt(-196, 397, 524),
        clouds=True,
        notes="MEXICO.md",
    )


track.start_survey("mexico", service=(262, 530))
s.scene["garage_side"] = 1.0
floor = track.landscape(WALL)
road = track.Autodrome(paint.WIDTH, WALL, floor, "mexico")
road.grass.diffuse_color = s.rgb("93a14b")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
signal_bridge(venue, 177)
track.gantry(venue, 178, "zero", -1, 10.26, height=8.76, repeat=1)
track.gantry(venue, 444, "zero", -1, 12.2, repeat=1)
track.gantry(venue, 843, "zero", 1, 11.65, repeat=1)
track.gantry(venue, 1461, "time", -1, 11.6)
track.gantry(venue, 1763, "time", 1, 11.3)
track.gantry(venue, 3431, "tyre", 1, 10.4)
staff = mexico_pits.build(venue, lane)
mexico_stadium.build(venue)
mexico_stands.build(venue)
mexico_arenas.build(venue)
mexico_park.build(venue, staff)
road.graphics.flush()
finish()
