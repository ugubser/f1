"""Lusail International Circuit, from the 2024 Qatar Grand Prix."""

from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import floodlights
import lusail_paint as paint
import lusail_paddock
import lusail_district
import lusail_seating
import studio as s
from clearance import runoff_index
from events import Venue
from workshop import signal_bridge

if s.key != "Lusail":
    raise ValueError("Expected Lusail")

CORNERS = (
    "Lusail Hill",
    "Grandstand",
    "North rise",
    "First right",
    "Second right",
    "Hairpin",
    "Eastern loop",
    "Left kink",
    "Right kink",
    "Infield",
    "Kart circuit",
    "Triple right · entry",
    "Triple right · middle",
    "Triple right · exit",
    "South stand",
    "Final corner",
)


def service(r):
    lane = track.service_lane(
        r, 554, 1064, width=3.12, depth=11.08, taper=36, grade=(492, 1096), markings=(38, 1214)
    )
    track.branches(
        r,
        lane,
        [
            (4684, 4750, 0, 67),
            (4750, 4860, 67, 176),
            (4860, 4950, 176, 249),
            (4950, 5200, 249, 492),
            (413, 598, 1096, 1283),
        ],
        "T16 · separated lane and return",
    )
    # Keep the gap open until the recorded fixes separate from the
    # racing surface. The physical T16 lane is still visible to the right.
    runs = [*range(5200, s.N), *range(414)]
    s.scene["divider"] = [5200.0, 1.0, *[r.barrier(k, 1) - 1.35 for k in runs]]
    prev = None
    for j, k in enumerate(runs, 492):
        pair = [r.roadside(k, 1, 0.084, -0.088), lane(j, -2.95, -0.067)]
        if prev:
            s.poly(prev + pair[::-1], r.pavement)
        prev = pair
    s.flush("Apron behind the pit wall")
    for lo, hi, col in [(-3.06, -2.02, paint.WINE), (2.77, 4.17, paint.GREEN), (4.17, 4.32, s.white)]:
        for i in range(591, 1028):
            s.poly(
                [lane(i, lo, 0.012), lane(i, hi, 0.012), lane(i + 1, hi, 0.012), lane(i + 1, lo, 0.012)], col
            )
    for k in (566, 1045):
        for j, col in [(k, s.white), (k + 1, paint.WINE)]:
            s.box(lane(j, 0, 0.026), 6.05, 0.32, 0.016, col, s.unit(lane(j, 3) - lane(j, 0)))
    s.flush("Pit markings")
    return lane


def surface(r):
    s.group("02   /   International Circuit")
    r.grass = s.mat("Desert · graded sand", "c8b49c", grain=6)
    lane = service(r)
    track.shoulders(
        r,
        {-1: {0: 11.8}, 1: {0: 11.8}},
        paint.GRAVEL,
        lambda k, d: d == 1 and (413 <= k < 598 or 4684 <= k < 5200),
        adjust=paint.trap,
    )
    paint.kerbs(r)
    paint.paint(r)
    r.walls(
        lambda k, d: d == 1 and k in (413, 5199),
        paint.sponsor,
        lambda k, d: d == -1 or 413 < k < 5200,
        interval=4,
    )
    paint.divider(r)
    track.distance_boards(
        r,
        [
            (767, -1, [150, 100, 50]),
            (1056, 1, [100, 50]),
            (1697, -1, [150, 100, 50]),
            (2166, 1, [100, 50]),
            (2571, -1, [100, 50]),
            (3111, 1, [100, 50]),
            (3721, -1, [100, 50]),
            (4432, 1, [100, 50]),
            (4904, -1, [150, 100, 50]),
        ],
    )
    return lane


def bridges(v):
    signal_bridge(v, 246, height=7.23)
    track.gantry(v, 246, "air", -1, 10.2, height=8.68, repeat=2, reverse="airline")
    track.gantry(v, 5224, "air", -1, 10.5, repeat=2, reverse="doha")
    track.gantry(v, 1174, "time", -1, 10.21, repeat=3)
    track.gantry(v, 1562, "time", 1, 11.62, repeat=2)
    track.gantry(v, 2286, "energy", -1, 10)
    track.gantry(v, 3621, "exchange", -1, 11.5)
    track.gantry(v, 4033, "globe", 1, 11.6, repeat=2)
    track.gantry(v, 4652, "tyre", -1, 12.9, repeat=3)


def finish():
    s.finish(
        [
            ("Main straight", s.pt(132, 235, 26), s.pt(43, 72, 8), 38),
            ("Paddock Club", s.pt(-113, -185, 24), s.pt(-5, -80, 10), 36),
            ("Lusail Hill", s.pt(-338, -586, 105), s.pt(-172, -415, 7), 34),
            ("North loop", s.pt(298, -1059, 157), s.pt(392, -810, 6), 36),
            ("Triple right", s.pt(1176, 370, 196), s.pt(951, 58, 6), 30),
            ("Qatar", s.pt(628, 1009, 1780), s.pt(399, -151, 4), 29),
        ],
        [
            (k, f"T{j:02d}   {name}")
            for j, (k, name) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        notes="LUSAIL.md",
    )


track.start_survey("lusail", service=(671, 978))
s.scene["garage_side"] = 1.0
floor = track.landscape(paint.WALL)
road = track.Autodrome(paint.WIDTH, paint.WALL, floor, "lusail")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
lights = floodlights.Lighting()
bridges(venue)
staff = lusail_paddock.build(venue, lane, lights)
lusail_seating.build(venue, lights)
lights.track(road)
lights.lane(223, -88)
floodlights.towers(venue, [(0, s.N, -1), (415, 4667, 1), (4760, 5196, 1)], spacing=21.35)
lusail_district.build(venue, lights, staff)
lights.save()
road.graphics.flush()
finish()
