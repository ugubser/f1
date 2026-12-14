"""Bahrain International Circuit, using the night race of 2 March 2024."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import bahrain_district
import bahrain_paddock
import bahrain_paint as paint
import bahrain_seating
import bahrain_tower
import bahrain_village
import floodlights
import studio as s
from clearance import runoff_index
from events import Venue
from trackside import pit_rail
from workshop import signal_bridge

if s.key != "Bahrain":
    raise ValueError("Expected Bahrain")

CORNERS = (
    "Michael Schumacher",
    "University left",
    "University rise",
    "Outer loop",
    "Brow",
    "Descent",
    "Painted infield",
    "Hairpin",
    "Double left",
    "Sakhir Tower",
    "Beyon",
    "Plateau",
    "Return ridge",
    "Victory",
    "Pit entry",
)


def service(r):
    lane = track.service_lane(
        r, 238, 704, width=3.19, depth=9.8, taper=37, grade=(258, 690), markings=(97, 786)
    )
    track.branches(
        r,
        lane,
        [(5020, 5113, 0, 95), (5113, 5276, 95, 258), (368, 450, 690, 773), (450, 515, 773, 839)],
        "Sakhir · separated entry and merge",
    )
    runs = [*range(5276, s.N), *range(369)]
    s.scene["divider"] = [5276.0, 1.0, *[r.barrier(k, 1) - 1.35 for k in runs]]
    prev = None
    for k in runs:
        j = round(258 + 432 * ((k - 5276) % s.N) / (len(runs) - 1))
        pair = [r.roadside(k, 1, 0.081, -0.07), lane(j, -3.03, -0.078)]
        if prev:
            s.poly(prev + pair[::-1], r.pavement)
        prev = pair
    s.flush("Safety apron outside the fast lane")
    for a, b, col in [(-2.94, -2, paint.RED), (2.74, 3.26, paint.PINE), (3.26, 3.42, paint.CHALK)]:
        for j in range(271, 685):
            s.poly([lane(j, a, 0.013), lane(j, b, 0.013), lane(j + 1, b, 0.013), lane(j + 1, a, 0.013)], col)
    for j in (272, 684):
        for q, col in enumerate((paint.RED, paint.CHALK)):
            s.box(lane(j + q, 0, 0.029), 6.34, 0.31, 0.017, col, s.unit(lane(j, 3) - lane(j, 0)))
    s.flush("Pit speed lines")
    return lane


def surface(r):
    s.group("02   /   Grand Prix circuit")
    r.grass = s.mat("Desert · graded sandstone", "c2ab89", grain=5)
    lane = service(r)
    track.shoulders(
        r,
        {-1: {0: 120}, 1: {0: 120}},
        paint.GRAVEL,
        lambda i, d: d == 1 and (368 <= i < 515 or 5020 <= i < 5276),
    )
    paint.paint(r)
    r.walls(
        lambda i, d: d == 1 and i in (368, 5275),
        paint.sponsor,
        lambda i, d: d == -1 or 368 < i < 5276,
        interval=4,
    )
    pit_rail(r, 5276, s.N + 368)
    track.distance_boards(
        r,
        [
            (686, -1, [150, 100, 50]),
            (1479, -1, [150, 100, 50]),
            (2184, -1, [100, 50]),
            (2641, 1, [100, 50]),
            (3386, 1, [150, 100, 50]),
            (4036, -1, [100, 50]),
            (4825, -1, [150, 100, 50]),
        ],
    )
    paint.markers(r)
    paint.safety_blocks(r)
    return lane


def bridges(v):
    signal_bridge(v, 266, height=7.13)
    v.bridge(264, "gulf", width=2.11, clearance=7.53, repeat=1, reverse="years")
    for k, face, other, repeat in [
        (1123, "tyre", "black", 3),
        (1584, "energy", "energy", 2),
        (2297, "sea", "sea", 3),
        (3017, "time", "time", 3),
        (3604, "exchange", "exchange", 2),
        (4733, "depot", "depot", 3),
        (5057, "gulf", "years", 1),
    ]:
        v.bridge(k, face, width=2.06, clearance=6.1, reverse=other, repeat=repeat)
    track.gantry(v, 4157, "depot", 1, 10.87, repeat=2)


def finish():
    s.finish(
        [
            ("Main straight", s.pt(-20, 137, 19), s.pt(-2, -65, 6), 43),
            ("Sakhir Tower", s.pt(-55, -311, 50), s.pt(83, -418, 20), 41),
            ("University", s.pt(65, -388, 104), s.pt(208, -553, 7), 36),
            ("The esses", s.pt(424, 82, 253), s.pt(383, -100, 5), 37),
            ("Victory", s.pt(179, 727, 121), s.pt(-27, 518, 5), 34),
            ("Sakhir", s.pt(-1230, 448, 1416), s.pt(266, 12, 4), 48),
        ],
        [
            (k, f"T{j:02d}   {label}")
            for j, (k, label) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        notes="BAHRAIN.md",
    )


track.start_survey("bahrain", service=(338, 649))
s.scene["garage_side"] = 1.0
floor = track.landscape(paint.WALL)
road = track.Autodrome(paint.WIDTH, paint.WALL, floor, "bahrain")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
lights = floodlights.Lighting()
bridges(venue)
bahrain_tower.build(venue, lights)
pit = bahrain_paddock.build(venue, lane, lights)
bahrain_seating.build(venue, lights)
bahrain_village.village(venue, lights)
bahrain_district.build(venue, lights, pit.staff)
lights.track(road, step=24)
lights.lane(105, -60)
floodlights.towers(
    venue, [(340, 5339, -1), (387, 4984, 1), (5054, 5275, 1)], spacing=24.32, height=23.8, paired=True
)
lights.save()
road.graphics.flush()
finish()
