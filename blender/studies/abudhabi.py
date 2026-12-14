"""The Yas Marina Circuit as raced in December 2024."""

from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
from trackside import pit_rail
import floodlights
import abudhabi_paint as paint
import abudhabi_tunnel
import abudhabi_hotel
import abudhabi_marina
import abudhabi_paddock
import abudhabi_seating
import abudhabi_park
import abudhabi_district
import abudhabi_bridges
import studio as s
from clearance import runoff_index
from events import Venue
from workshop import signal_bridge

if s.key != "AbuDhabi":
    raise ValueError("Expected Abu Dhabi")

CORNERS = (
    "Shams Tower",
    "Pit return",
    "Hill crest",
    "KartZone",
    "North hairpin",
    "West stand",
    "West chicane",
    "Marina straight",
    "South sweep",
    "Yas Marina",
    "Harbour",
    "Hotel approach",
    "Gridshell",
    "Hotel exit",
    "West terrace",
    "Pit entry",
)


def surface(r, lights):
    s.group("02   /   Grand Prix circuit")
    lane = abudhabi_tunnel.build(r, lights)
    track.shoulders(
        r,
        {
            -1: {0: 155, 1490: 155, 1558: 1.8, 1777: 1.86, 1890: 155},
            1: {0: 155, 456: 155, 510: 2.3, 575: 2.8, 610: 4.81, 858: 2.48, 928: 155},
        },
        paint.GRAVEL,
        lambda k, d: (d == 1 and 4884 <= k < 5131) or (d == -1 and 686 <= k < 819),
    )
    paint.paint(r)
    r.walls(
        lambda k, d: (d == 1 and k == 5130) or (d == -1 and 686 <= k < 730),
        paint.sponsor,
        lambda k, d: (d == -1 and not 615 < k < 760 and not 382 <= k < 411) or (d == 1 and 366 <= k < 5131),
        interval=4,
    )
    pit_rail(r, 5131, s.N + 307)
    paint.bridge_fence(r)
    track.facing_rail(
        r,
        [
            (352, 411, -1),
            (1550, 1770, 1),
            (1770, 2244, -1),
            (1994, 2440, 1),
            (3274, 3480, 1),
            (3287, 3510, -1),
            (3865, 3943, -1),
            (4277, 4349, 1),
            (4581, 4694, 1),
            (4901, 5010, 1),
        ],
        s.steel,
    )
    track.distance_boards(
        r,
        [
            (355, 1, [100, 50]),
            (1351, 1, [150, 100, 50]),
            (2581, 1, [150, 100, 50]),
            (3610, 1, [150, 100, 50]),
            (4295, -1, [100, 50]),
            (5029, -1, [100, 50]),
        ],
    )
    return lane


def bridges(v):
    signal_bridge(v, 103, height=7.29)
    track.gantry(v, 103, "etihad", -1, 10.3, height=8.61, repeat=2)
    track.gantry(v, 5174, "etihad", -1, 10.21, repeat=2)
    track.gantry(v, 527, "time", 1, 9.91, repeat=3)
    track.gantry(v, 1147, "sea", 1, 11.61, repeat=3)
    track.gantry(v, 1619, "tyre", 1, 10.45, repeat=3)
    track.gantry(v, 2513, "black", 1, 10.71, repeat=2)
    track.gantry(v, 3035, "sea", -1, 12.45, repeat=3)
    track.gantry(v, 3272, "computer", -1, 11.64, repeat=2)
    track.gantry(v, 3954, "depot", 1, 11.69, repeat=2)


def finish():
    s.finish(
        [
            ("Start and pit building", s.pt(-194, 6, 32), s.pt(29, -1, 8), 34),
            ("Shams Tower", s.pt(236, -196, 68), s.pt(319, -42, 26), 29),
            ("The North bowl", s.pt(108, -776, 141), s.pt(-7, -960, 9), 34),
            ("Two straights", s.pt(-526, 315, 168), s.pt(-308, 160, 5), 32),
            ("Hotel and harbour", s.pt(268, 467, 116), s.pt(77, 305, 19), 31),
            ("Yas Island", s.pt(1122, 410, 1175), s.pt(227, 65, 0), 30),
        ],
        [
            (k, f"T{j:02d}   {name}")
            for j, (k, name) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        notes="ABUDHABI.md",
    )


track.start_survey("abudhabi", service=(294, 578))
s.scene["garage_side"] = 1.0
floor = track.landscape(paint.WALL)
road = track.Autodrome(paint.WIDTH, paint.WALL, floor, "abudhabi")
lights = floodlights.Lighting()
lane = surface(road, lights)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
bridges(venue)
abudhabi_bridges.access(venue, lights)
staff = abudhabi_paddock.build(venue, lane, lights)
abudhabi_seating.build(venue, lights)
abudhabi_hotel.build(venue, lights)
abudhabi_marina.build(venue, lights)
abudhabi_park.park(venue, lights)
lights.track(road)
lights.lane(140, 657)
lights.lane(806, 1040)
floodlights.towers(venue, [(0, 341, -1), (751, s.N, -1), (408, 5041, 1)], spacing=29.3, height=24.75)
abudhabi_district.build(venue, lights, staff)
lights.save()
road.graphics.flush()
finish()
