"""Registration, crossfall and shoreline checks from the shipped Corniche survey."""

import csv
import gzip
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree

from studies.berthing import berth_outline, place_fleet
from studies.jeddah_survey import banking, infill, lagoon, margins, pit_road
from studies.margins import normals, passing
from studies.maps.footprints import crop


class CornicheTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.studies = root / "studies"
        cls.model = json.loads((root.parent / "godot/art/jeddah/jeddah.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]] - [0, 0, 1.42]
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        with gzip.open(cls.studies / "maps/Jeddah.json.gz") as src:
            cls.data = json.load(src)
        cls.wall = margins(cls.line, cls.pit)
        rings = cls.data["sea"]
        cls.sea = shp.Polygon(rings[0], rings[1:])

    def test_pit_alignment(self):
        self.assertEqual(self.line.shape, (6112, 3))
        self.assertEqual(self.pit.shape, (914, 3))
        with self.assertRaisesRegex(ValueError, "pit alignment"):
            pit_road(self.line, self.pit, self.data)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5800, 610]] - [0, 0, 0.011], atol=0.0003)
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        delta = np.diff(self.pit, axis=0)
        self.assertLess(np.abs(delta[:, 2]).max(), 0.016)
        distance = np.linalg.norm(delta, axis=1)
        self.assertTrue(np.all((distance > 0.94) & (distance < 1.03)))
        k = cKDTree(self.line[:, :2]).query(self.pit[:, :2])[1]
        self.assertTrue(np.all(np.diff((k - 5800) % 6112) >= 0))

    def test_pit_divider_and_boxes(self):
        self.assertEqual(self.model["garage_side"], -1)
        self.assertEqual(self.model["service_bounds"], [321, 561])
        self.assertAlmostEqual(self.model["box_distance"], 5.35, places=4)
        left = self.line[:, :2] - normals(self.line) * self.wall[:, 0, None]
        closed = left[np.r_[5998:6112, 0:490]]
        self.assertGreater(cKDTree(self.pit[:, :2]).query(closed)[0].min(), 2.88)
        # The apron narrows towards the exit. Check the full set of work areas.
        for j in (337, 362, 386, 406, 431, 452, 475, 497, 519, 541):
            c = self.pit[j, :2] - normals(self.pit)[j] * self.model["box_distance"]
            self.assertGreater(shp.LineString(closed).distance(shp.Point(c)), 8.0)

    def test_hairpin_and_passing_width(self):
        bank = np.array(self.model["banking"]).reshape(-1, 2)
        self.assertAlmostEqual(np.degrees(np.arctan(bank[2384, 0])), 12.0, places=3)
        np.testing.assert_allclose(bank[:6112], banking(6112), atol=0.000002)
        self.assertFalse(bank[6112:].any())
        self.assertLess(np.max(np.abs(np.diff(bank[:, 0]))), 0.004)
        limits = np.array(self.model["passing_limits"]).reshape(-1, 2)
        np.testing.assert_allclose(limits, passing(self.wall, ramp=0.065), atol=0.0011)
        for offset in range(-4, 5):
            self.assertGreater((np.roll(self.wall, offset, axis=0) - limits).min(), 1.338)
        self.assertLess(np.abs(np.roll(limits, 1, axis=0) - limits).max(), 0.087)
        for side in (-1, 1):
            points = self.line[:, :2] + side * normals(self.line) * self.wall[:, int(side > 0), None]
            self.assertTrue(shp.LinearRing(points).is_simple)

    def test_separate_lagoon_and_berths(self):
        lake = shp.Polygon(lagoon()[0])
        self.assertTrue(lake.is_valid and self.sea.disjoint(lake))
        self.assertGreater(lake.distance(shp.LineString(self.line[:, :2])), 21.0)
        self.assertGreater(lake.distance(shp.LineString(self.pit[:, :2])), 36.0)
        docks = shp.union_all([shp.Polygon(p) for p in self.data["piers"]])
        fleet = place_fleet(self.data["piers"], self.sea, limit=67, seed=39)
        self.assertEqual(len(fleet), 58)
        hulls = []
        for x, y, u, w, length in fleet:
            hull = berth_outline([x, y], [u, w], length)
            self.assertTrue(self.sea.contains(hull) and docks.disjoint(hull))
            self.assertTrue(all(hull.disjoint(other) for other in hulls))
            hulls.append(hull)

    def test_satellite_footprints(self):
        with gzip.open(self.studies / "maps/Jeddah-footprints.json.gz") as f:
            projected = json.load(f)
        self.assertEqual(len(projected), 5034)
        district = SimpleNamespace(
            line=self.line, pit=self.pit, shore=self.sea, basin=shp.Polygon(lagoon()[0])
        )
        buildings = list(infill(projected, self.data, district))
        self.assertEqual(len(buildings), 4274)
        self.assertEqual(len({i for i, h, _ in buildings if i < 0 and 3 < h < 20}), len(buildings))
        polygons = [shp.Polygon(p) for _, _, p in buildings]
        tree = shp.STRtree(polygons)
        # Each footprint only intersects itself, never the next tile's duplicate.
        self.assertEqual(tree.query(polygons, predicate="intersects").shape[1], len(buildings))
        self.assertEqual(
            len(tree.query(shp.LineString(self.pit[:, :2]).buffer(63), predicate="intersects")), 0
        )
        self.assertEqual(len(tree.query(self.sea, predicate="intersects")), 0)

    def test_crop_uses_the_source_row_and_south_positive(self):
        def feature(points):
            return json.dumps({"geometry": {"type": "Polygon", "coordinates": [points]}})

        rows = [
            feature([[0, 0], [0, 0.00001], [0.00001, 0], [0, 0]]),
            feature([[0, 0], [0, 0.0001], [0.0002, 0.0001], [0.0002, 0], [0, 0]]),
        ]
        self.assertEqual(
            list(crop(rows, (0, 0), (-25, -25, 25, 25))),
            [[-2, [(0.0, 0.0), (0.0, -11.1), (22.3, -11.1), (22.3, 0.0)]]],
        )

    def test_reference_clock(self):
        with (self.studies / "output/Jeddah/reference.csv").open() as file:
            shots = list(csv.DictReader(file))
        self.assertEqual(len(shots), 286)
        turns = [int(r["station"]) for r in shots if r["turn"]]
        self.assertEqual(turns, [k for k, _ in self.model["landmarks"]])
        times = np.array([float(r["lap_seconds"]) for r in shots])
        self.assertTrue(np.all(np.diff(times) >= 0))
        self.assertLessEqual(times[-1], 87.472)
        np.testing.assert_allclose(times + 5.2, [float(r["video_seconds"]) for r in shots], atol=0.002)
