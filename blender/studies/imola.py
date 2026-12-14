"""Autodromo Internazionale Enzo e Dino Ferrari, Imola, May 2024."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import imola_groves
import imola_paddock
import imola_paint as paint
import imola_park
import imola_stands
import imola_town
import imola_weekend
import studio as s
from clearance import runoff_index
from events import Venue
from mathutils.kdtree import KDTree
from workshop import signal_bridge

if s.key != "Imola":
    raise ValueError("Expected Imola")

CORNERS = [
    "Variante Bassa",
    "Tamburello",
    "Tamburello",
    "Tamburello",
    "Villeneuve",
    "Villeneuve",
    "Tosa",
    "Salita",
    "Piratella",
    "Piratella",
    "Acque Minerali",
    "Acque Minerali",
    "Acque Minerali",
    "Variante Gresini",
    "Variante Gresini",
    "Discesa",
    "Rivazza",
    "Rivazza",
    "Variante Bassa",
]

WALL = {int(d): dict(enumerate(m["wall"])) for d, m in s.data["margins"].items()}
GRAVEL = {int(d): m["gravel"] for d, m in s.data["margins"].items()}


def forks(k, d):
    return d > 0 and (387 <= k < 694 or 4540 <= k < 4669)


def surface(r):
    s.group("02   /   Gran Premio dell'Emilia-Romagna")
    for d in (-1, 1):
        r.wall[d] = list(WALL[d].values())
        r.edge[d] = s.data["margins"][str(d)]["edge"]
    start, stop = s.data["divider_span"]
    spans = [*range(start, s.N), *range(stop + 1)]
    s.scene["divider"] = [float(start), 1.0, *[r.wall[1][k] - 1.4 for k in spans]]
    s.scene["passing_limits"] = s.data["passing_limits"]
    lane = track.service_lane(
        r,
        248,
        631,
        width=2.86,
        depth=10.3,
        taper=26,
        grade=(129, 709),
        markings=(132, 714),
    )
    track.branches(
        r,
        lane,
        [(4540, 4669, 0, 129), (387, 694, 709, 1018)],
        "Torre and Rivazza · pit approaches",
    )
    # Close the service side of the continuous pit wall against the lane,
    # including the narrowing approach to the timing tower.
    index = KDTree(581)
    for j in range(129, 710):
        index.insert(lane(j, -2.78), j)
    index.balance()
    j, previous = 129, None
    for k in spans:
        inside = r.roadside(k, 1, 0.19, -0.063)
        j = 709 if k == stop else max(j, index.find(inside)[1])
        current = [inside, lane(j, -2.78, -0.041)]
        if previous:
            s.poly(previous + current[::-1], r.pavement)
        previous = current
    s.flush("Pit wall · concrete shoulder")
    track.shoulders(r, paint.PAVED, GRAVEL, forks, adjust=paint.gravel)
    paint.finish(r)
    return lane


def finish():
    s.finish(
        [
            ("Torre", s.pt(-277, -89, 38), s.pt(-146, -23, 6), 35),
            ("Tamburello", s.pt(-795, -46, 83), s.pt(-700, 43, 4), 31),
            ("Tosa", s.pt(-1282, 917, 82), s.pt(-1135, 804, 12), 36),
            ("Acque Minerali", s.pt(-606, 269, 87), s.pt(-454, 362, 17), 34),
            ("Rivazza", s.pt(753, -152, 91), s.pt(589, -31, 5), 32),
            ("Santerno", s.pt(-329, 830, 1570), s.pt(-315, 407, 10), 28),
        ],
        [
            (k, f"T{j:02d}   {name}")
            for j, (k, name) in enumerate(zip(s.data["turns"], CORNERS, strict=True), 1)
        ],
        s.native_dir,
        sun_position=s.pt(-410, 253, 515),
        notes="IMOLA.md",
    )


track.start_survey("imola", service=(298, 553), reach=(2.65, 4.8))
s.scene["garage_side"] = 1.0
s.scene["box_distance"] = 5.42
floor = track.landscape(WALL)
road = track.Autodrome({0: 12.0}, WALL, floor, "imola")
road.grass.diffuse_color = s.rgb("61803a")
road.sand.diffuse_color = s.rgb("e3cfaa")
lane = surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Venue(road)
imola_stands.tifosi(venue)
signal_bridge(venue, 182, center=1.95)
venue.bridge(443, "sea", 3.48, 6.48, repeat=2)
venue.bridge(2278, "depot", 2.27, 6.28, repeat=2)
venue.bridge(3094, "exchange", 3.07, 6.6, repeat=2)
venue.bridge(3432, "tyre", 2.11, 6.52, repeat=2)
venue.bridge(4069, "time", 4.6, 6.82, repeat=3)
track.gantry(venue, 4548, "air", 1, 11.2, 7.32)
staff = imola_paddock.build(venue, lane)
imola_stands.build(venue)
imola_town.build(venue)
imola_park.build(venue)
imola_weekend.build(venue, staff)
imola_groves.build(venue)
road.graphics.flush()
finish()
