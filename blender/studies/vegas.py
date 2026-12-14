"""2024 Las Vegas Grand Prix. Draft a night circuit on the Paradise street grid."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root), str(root.parent)]

import autodrome as track
import studio as s
import vegas_avenues as city
import vegas_bridges as bridges
import vegas_lights as lights
import vegas_paris as paris
import vegas_pits as pits
import vegas_resorts as hotels
import vegas_road as roadwork
import vegas_zones as zones
from architecture import Frontages
from clearance import runoff_index
from events import Venue

if s.key != "LasVegas":
    raise ValueError("Expected the Las Vegas survey")

NAMES = [
    "Grand Prix Plaza",
    "Pit exit",
    "East Harmon",
    "Koval",
    "Westchester",
    "Sphere South",
    "Sphere East",
    "Sphere North",
    "Sands",
    "Koval crossing",
    "Wynn",
    "The Palazzo",
    "Las Vegas Boulevard",
    "Harmon entry",
    "CityCenter",
    "Harmon exit",
    "Pit entry",
]


class Paradise(Venue):
    def __init__(self, road):
        from mathutils.kdtree import KDTree

        super().__init__(road)
        self.pit = KDTree(len(s.data["pit"]))
        for i, (x, y, _) in enumerate(s.data["pit"]):
            self.pit.insert((x, -y, 0), i)
        self.pit.balance()
        self.frontages = Frontages()

    def occupied(self, p, pad=1):
        if self.pit.find((p.x, p.y, 0))[2] < 5.2 + pad:
            return True
        return self.frontages.blocked(p, pad) or super().occupied(p, pad)


def finish():
    s.finish(
        [
            ("Sphere", s.pt(224, -1112, 114), s.pt(-73, -1250, 39), 31),
            ("Paris Las Vegas", s.pt(-1157, -450, 95), s.pt(-961, -256, 73), 26),
            ("Grand Prix Plaza", s.pt(166, 178, 141), s.pt(-59, 9, 13), 32),
            ("High Roller", s.pt(-338, -718, 114), s.pt(-626, -865, 86), 28),
            ("Bellagio", s.pt(-950, -124, 128), s.pt(-1242, -330, 59), 28),
            ("Las Vegas", s.pt(787, 959, 1584), s.pt(-566, -810, 7), 35),
        ],
        [(k, f"T{i:02d}   {name}") for i, (k, name) in enumerate(zip(s.data["turns"], NAMES, strict=True), 1)],
        s.native_dir,
        notes="LASVEGAS.md",
    )


track.start_survey("vegas", service=(260, 476))
floor = track.landscape(roadwork.WALL)
road = track.Autodrome({0: 12}, roadwork.WALL, floor, "vegas")
lane = roadwork.surface(road)
road.runoff = runoff_index(s.scene.objects)
s.scene["inspect_runoff"] = True
venue = Paradise(road)
bridges.flamingo(venue)
bridges.crossings(venue)
bridges.floodlights(venue)
staff = pits.garage(venue, lane)
lights.sphere(venue)
lights.roller(venue)
zones.harmon(venue)
zones.sphere(venue)
zones.strip(venue)
hotels.blocks(venue)
hotels.towers(venue)
hotels.boulevard(venue)
hotels.venetian(venue)
hotels.forum(venue)
paris.balloon(venue)
paris.arch(venue)
paris.tower(venue)
paris.hotel(venue)
paris.fountains()
city.plaza(venue)
city.signals(venue)
city.activity(venue, staff)
city.gardens(venue)
road.graphics.flush()
finish()
