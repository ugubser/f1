"""Jeddah Corniche Circuit, 9 March 2024. The Red Sea by night."""

from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]
import autodrome as track
import floodlights
import jeddah_paint as paint
import jeddah_event as event
import jeddah_city as city
import jeddah_water as water
import jeddah_bridges as crossings
import jeddah_spectators as spectators
import jeddah_club as club
import jeddah_paddock as paddock
import studio as s
from architecture import Frontages
from clearance import runoff_index
from events import Venue
from workshop import signal_bridge

if s.key != "Jeddah":
    raise ValueError("Expected the Jeddah circuit")

NAMES = (
    "Grandstand",
    "Pit exit",
    "First bridge",
    "Central A",
    "Central B",
    "North gallery",
    "Underpass",
    "Blue apron",
    "The wheel",
    "Central D",
    "Mosaic",
    "Tower straight",
    "Banked hairpin",
    "Mosque",
    "North curve",
    "Return chicane",
    "Red Sea",
    "Corniche",
    "Central return",
    "Seafront",
    "Footbridge",
    "Hospitality",
    "Mosque plaza",
    "Lagoon",
    "Promenade",
    "Maroon strip",
    "Southern hairpin",
)


class Waterfront(Venue):
    def __init__(self, road):
        from mathutils.kdtree import KDTree

        super().__init__(road)
        self.blocks = Frontages()
        self.pit = KDTree(len(s.data["pit"]))
        for j, (x, y, _) in enumerate(s.data["pit"]):
            self.pit.insert((x, -y, 0), j)
        self.pit.balance()

    def occupied(self, p, pad=1):
        if self.blocks.blocked(p, pad):
            return True
        if self.pit.find((p.x, p.y, 0))[2] < 3.23 + pad:
            return True
        return super().occupied(p, pad)


def bridges(v):
    s.group("03   /   Crossings and starting lights")
    signal_bridge(v, 237, height=7.28)
    track.gantry(v, 244, "city", side=1, tip=6.8, height=7.29, repeat=4)
    for k, sign, repeats in (
        (710, "tyre", 2),
        (1966, "air", 2),
        (2678, "time", 3),
        (3322, "time", 3),
        (3897, "sea", 2),
        (3986, "sea", 1),
        (4646, "computer", 2),
        (4812, "exchange", 1),
        (5268, "energy", 1),
    ):
        v.bridge(k, sign, width=1.65, clearance=5.84, repeat=repeats)
    track.gantry(v, 5924, "city", side=1, tip=18.95, height=6.24, repeat=5)


def finish():
    s.finish(
        [
            ("The pit straight", s.pt(13, 43, 17), s.pt(-72, -168, 7), 39),
            ("First chicane", s.pt(-313, -496, 79), s.pt(-158, -425, 8), 38),
            ("Central", s.pt(-407, -1118, 81), s.pt(-314, -1337, 18), 38),
            ("Yacht Club", s.pt(-583, -1812, 145), s.pt(-378, -2074, 10), 32),
            ("Lagoon", s.pt(-379, 57, 169), s.pt(-72, 246, 4), 35),
            ("The Corniche", s.pt(-2236, -201, 1834), s.pt(-152, -767, 4), 28),
        ],
        [
            (k, f"T{i:02d}   {name}")
            for i, (k, name) in enumerate(zip(s.data["turns"], NAMES, strict=True), 1)
        ],
        s.native_dir,
        notes="JEDDAH.md",
    )


track.start_survey("jeddah", service=(321, 561))
floor = track.landscape(paint.WALL)
road = track.Autodrome({0: 12.5}, paint.WALL, floor, "jeddah")
lane = paint.surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Waterfront(road)
lights = floodlights.Lighting()
bridges(venue)
staff = paddock.build(venue, lane, lights)
club.build(venue, lights)
spectators.build(venue, lights)
crossings.build(venue, lights)
water.build(venue, lights)
city.build(venue, lights)
lights.track(road, step=23, height=13.5, shift=4.3)
lights.lane(139, -65)
floodlights.towers(venue, [(610, 5790, -1), (250, 6112, 1)], spacing=22.5, height=15.8, setback=1.65)
event.build(venue, lights, staff)
lights.save()
road.graphics.flush()
finish()
