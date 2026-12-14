"""2024 USGP · Circuit of The Americas, Travis County, Texas."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import studio as s
import texas_paint as paint
import texas_park
import texas_pits
import texas_stage
import texas_stands
from clearance import runoff_index
from events import Venue
from mathutils.kdtree import KDTree
from workshop import signal_bridge

if s.key != "Austin":
    raise ValueError("Expected Circuit of The Americas")

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}
CORNERS = [
    "Big Red",
    "The descent",
    "The Esses",
    "The Esses",
    "The Esses",
    "The Esses",
    "The hillside",
    "The climb",
    "The crest",
    "The drop",
    "The hairpin",
    "Back straight",
    "The stadium",
    "The stadium",
    "Grand Plaza",
    "Tower",
    "Tower",
    "Tower",
    "The sweep",
    "Pit entry",
]
BOARDS = [
    (414, "tyre", "tyre"),
    (606, "bridge", "tyre"),
    (662, "tyre", "tyre"),
    (817, "sea", "computer"),
    (1073, "sea", "sea"),
    (1221, "sea", "computer"),
    (1317, "zero", "computer"),
    (1643, "zero", "zero"),
    (1792, "zero", "air"),
    (2150, "air", "air"),
    (2791, "energy", "energy"),
    (3150, None, "exchange"),
    (3444, "exchange", "exchange"),
    (3684, "tyre", "tyre"),
    (3712, "tyre", "oil"),
    (3786, "tyre", "tyre"),
    (3911, "depot", "depot"),
    (4097, "time", "time"),
    (4400, "time", "time"),
    (4600, "time", None),
    (4951, "sales", "sales"),
    (5161, None, "sales"),
    (s.N, "tyre", "tyre"),
]


def boards(k, side):
    for end, a, b in BOARDS:
        if k < end:
            return a if side < 0 else b


def pits(r):
    # Follow the inside of the last corner, then leave the straight at the
    # foot of Big Red. Both wall and estimated lateral motion use this profile.
    divider = WALL[-1]
    spans = [*range(5159, s.N), *range(387)]
    for k in spans:
        r.wall[-1][k] = divider[k]
        r.edge[-1][k] = min(r.edge[-1][k], divider[k] - 0.37)
    s.scene["divider"] = [5159.0, -1.0, *[divider[k] - 1.34 for k in spans]]
    lane = track.service_lane(
        r,
        298,
        689,
        width=3.18,
        side=-1,
        depth=12.55,
        taper=26,
        grade=(144, 747),
        markings=(137, 766),
    )
    track.branches(
        r,
        lane,
        [(5015, 5159, 0, 144), (386, 486, 747, 847)],
        "Pit lane · merge fans",
        side=-1,
    )
    index = KDTree(604)
    for j in range(144, 748):
        index.insert(lane(j, 3.06), j)
    index.balance()
    j, previous = 144, None
    for k in spans:
        a = r.roadside(k, -1, 0.22, -0.061)
        if previous:
            j = 747 if k == 386 else max(j, index.find(a)[1])
        current = [a, lane(j, 3.06, -0.067)]
        if previous:
            s.poly(current + previous[::-1], r.pavement)
        previous = current
    s.flush("Concrete below timing stands")
    for j in range(333, 656):
        for a, b, m in [
            (-5.22, -2.59, paint.GREEN),
            (-5.34, -5.22, s.white),
            (2.11, 3.18, paint.RED),
        ]:
            s.poly(
                [
                    lane(j, a, 0.02),
                    lane(j, b, 0.02),
                    lane(j + 1, b, 0.02),
                    lane(j + 1, a, 0.02),
                ],
                m,
            )
        if j % 18 == 0:
            for i in range(12):
                s0 = j + i
                r.graphics.quad(
                    [
                        lane(s0 + 1, -5.11, 0.038),
                        lane(s0, -5.11, 0.038),
                        lane(s0, -2.7, 0.038),
                        lane(s0 + 1, -2.7, 0.038),
                    ],
                    "energy",
                    1 - (i + 1) / 12,
                    1 - i / 12,
                )
    s.flush("Paddock · marked service strip")
    return lane


def surface(r):
    s.group("02   /   Circuit of The Americas")
    lane = pits(r)
    track.shoulders(
        r,
        paint.PAVED,
        GRAVEL,
        lambda k, d: d < 0 and (5015 <= k < 5159 or 386 <= k < 486),
    )
    r.kerbs(paint.KERBS, (paint.RED, paint.SNOW))
    paint.runoff(r)
    r.marking(0, s.N, lambda k: r.limit(k, 1) - 0.08, 0.155)
    for a, b in [(0, 386), (486, 5015), (5159, s.N)]:
        r.marking(a, b, lambda k: -r.limit(k, -1) + 0.08, 0.155)
    for a, b in [(386, 486), (5015, 5159)]:
        r.marking(a, b, lambda k: -r.limit(k, -1) + 0.08, 0.155, period=4, paint=2)
    s.flush("Merge markers")
    r.grid(263, 20, pole=1)
    r.walls(
        lambda k, d: d < 0 and (386 <= k < 406 or 5134 <= k < 5159),
        boards,
        lambda k, d: d > 0 or 406 <= k < 5134 or k < 304 or k > 5360,
        interval=4,
    )
    track.distance_boards(r, [(k, 1, [150, 100, 50]) for k in (610, 2502, 3695, 4944, 5243)])
    return lane


def finish():
    s.finish(
        [
            ("The grid", s.pt(-207, -164, 10.9), s.pt(-32, -35, 10), 37),
            ("Big Red", s.pt(340, 231, 95), s.pt(215, 142, 24), 35),
            ("The Esses", s.pt(406, -146, 104), s.pt(532, -344, 12), 32),
            ("Grand Plaza", s.pt(1, -504, 131), s.pt(148, -303, 34), 38),
            ("The red veil", s.pt(340, -210, 67), s.pt(160, -285, 45), 35),
            ("Travis County", s.pt(859, 951, 1352), s.pt(537, -327, 12), 30),
        ],
        [
            (k, f"T{j:02d}   {name}")
            for j, (k, name) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        sun_position=s.pt(-188, 424, 519),
        clouds=True,
        notes="AUSTIN.md",
    )


track.start_survey("austin", service=(380, 647))
s.scene["garage_side"] = -1.0
floor = track.landscape(WALL)
road = track.Autodrome(paint.WIDTH, WALL, floor, "austin")
road.grass.diffuse_color = s.rgb("a99b5e")
road.sand.diffuse_color = s.rgb("c1ad95")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
staff = texas_pits.build(venue, lane)
texas_stage.build(venue)
texas_stands.build(venue)
signal_bridge(venue, 271)
track.gantry(venue, 271, "tyre", 1, 10.38, height=8.76, repeat=2)
track.gantry(venue, 706, "sea", -1, 10.46, repeat=4)
track.gantry(venue, 1498, "zero", 1, 6.2)
track.gantry(venue, 2314, "energy", -1, 10.6)
track.gantry(venue, 3290, "exchange", 1, 9.8, reverse="depot")
track.gantry(venue, 5102, "sales", 1, 12.87)
track.gantry(venue, 5371, "bridge", 1, 12.4)
texas_park.build(venue, staff)
road.graphics.flush()
finish()
