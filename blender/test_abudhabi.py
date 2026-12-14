"""Reproducible checks of the Yas Marina height split, harbour, roofs and lap timings."""

import csv
import gzip
import json
import unittest
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial.distance import cdist

from studies import abudhabi_shell as hotel
from studies.abudhabi_island import PARK, canopy, rides
from studies.abudhabi_survey import moorings, pit_road
from studies.berthing import berth_outline


class YasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.studies = root / "studies"
        cls.model = json.loads((root.parent / "godot/art/abudhabi/abudhabi.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        with gzip.open(cls.studies / "maps/AbuDhabi.json.gz", "rt") as stream:
            cls.data = json.load(stream)
        shell, *holes = cls.data["waters"][-1]
        cls.basin = shp.Polygon(shell, holes)

    def test_crossing_and_service_road(self):
        self.assertEqual(self.line.shape, (5233, 3))
        self.assertEqual(self.pit.shape, (1173, 3))
        with self.assertRaisesRegex(ValueError, "pit attachments"):
            pit_road(self.line, self.pit, self.data)
        self.assertEqual(self.model["service_bounds"], [294, 578])
        self.assertEqual(self.model["garage_side"], 1)
        np.testing.assert_allclose(self.model["service_offsets"], [2.65, 4.8])
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[4884, 819]] - [0, 0, 0.011], atol=0.001)
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        delta = np.diff(self.pit, axis=0)
        self.assertLess(np.max(abs(delta[:, 2])), 0.095)
        axes = delta / np.linalg.norm(delta, axis=1)[:, None]
        self.assertGreater((axes[1:] * axes[:-1]).sum(axis=1).min(), 0.99)
        # Separating these levels by vertical source samples is impossible.
        lower, upper = self.pit[755], self.line[384]
        self.assertLess(np.linalg.norm(upper[:2] - lower[:2]), 0.29)
        self.assertGreater(upper[2] - lower[2], 5.8)
        self.assertAlmostEqual(axes[755, :2] @ ((self.line[387] - self.line[381])[:2] / 6), 0.57, delta=0.05)
        self.assertTrue(self.basin.disjoint(shp.LineString(self.pit[:, :2])))
        self.assertGreater(self.basin.distance(shp.LineString(self.line[:, :2])), 14)

    def test_all_yachts_clear_the_shore_and_the_docks(self):
        docks = shp.union_all([shp.Polygon(p) for p in self.data["piers"]])
        hulls = [
            berth_outline([x, y], [dx, dy], length)
            for x, y, dx, dy, length in moorings(self.data, self.basin)
        ]
        self.assertGreaterEqual(len(hulls), 100)
        tree = shp.STRtree(hulls)
        for i, hull in enumerate(hulls):
            self.assertTrue(self.basin.contains(hull) and docks.disjoint(hull))
            self.assertEqual(tree.query(hull, predicate="intersects").tolist(), [i])

    def test_hotel_panels_form_two_open_collars(self):
        faces = list(hotel.panels())
        self.assertEqual(Counter(map(len, faces)), {3: 144, 4: 2664})
        end = (len(hotel.SADDLE) - 1) * hotel.BAY
        for i in range(end + 1):
            np.testing.assert_allclose(hotel.point(False, i, 0), hotel.point(True, end - i, 0), atol=1e-7)
        for east in [False, True]:
            grid = np.array(
                [[hotel.point(east, i, j) for i in range(hotel.AROUND)] for j in range(hotel.UP + 1)]
            )
            # A zero-area pane or a flipped cell introduces a black wedge.
            direction = np.cross(grid[:-1] - grid[1:], (grid - np.roll(grid, 1, axis=1))[:-1])
            self.assertGreater((direction * np.roll(direction, 1, axis=1)).sum(axis=2).min(), 0.0)
            self.assertGreater(shp.Polygon(grid[-1, :, :2]).area, 1400.0)
            for a, b, c, *_ in faces:
                p, q, r = (grid[j, i] for i, j in (a, b, c))
                self.assertGreater(np.linalg.norm(np.cross(q - p, r - p)), 0.85)

    def test_park_wings_and_clear_funnel(self):
        model = canopy(self.data)
        rim = shp.Polygon(next(p for i, _, p in self.data["buildings"] if i == PARK))
        opening = shp.Polygon(self.data["funnel"])
        triangles = shp.polygons(np.array(model["panels"])[:, :, :2])
        self.assertAlmostEqual(shp.area(triangles).sum(), rim.area - opening.area, delta=1.5)
        self.assertFalse(shp.intersects(opening.buffer(-0.01), triangles).any())
        self.assertEqual(len(model["rim"]), len(set(map(tuple, model["rim"]))))
        for name, track in rides(self.data).items():
            line = np.array(track)
            self.assertGreater(len(line), 300)
            self.assertLess(np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1).max(), 3.002)
            self.assertGreater(line[:, 2].max(), 62 if name == "Flying Aces" else 51)

    def test_light_coverage_including_the_portals(self):
        sources = np.array(self.model["lighting_pools"])
        self.assertTrue(np.isfinite(sources).all() and np.all(sources[:, 6:] > 0))
        for lane in (self.line, self.pit):
            gaps = cdist(lane[:, [0, 2, 1]], sources[:, :3]) - sources[:, 7]
            self.assertLess(np.max(gaps.min(axis=1)), 0.0)
        tunnel = sources[sources[:, 7] < 10]
        dark = cdist(self.pit[659:798, [0, 2, 1]], tunnel[:, :3]) - tunnel[:, 7]
        self.assertLess(np.max(dark.min(axis=1)), 0.0)

    def test_filmed_checkpoints(self):
        with (self.studies / "output/AbuDhabi/reference.csv").open() as file:
            refs = list(csv.DictReader(file))
        self.assertEqual(len(refs), 207)
        turns = [int(r["station"]) for r in refs if r["turn"]]
        self.assertEqual(turns, [k for k, _ in self.model["landmarks"]])
        self.assertEqual(len(turns), 16)
        times = np.array([float(r["lap_seconds"]) for r in refs])
        self.assertTrue((np.diff(times) >= 0).all())
        self.assertLessEqual(times[-1], 82.595)
        np.testing.assert_allclose(times + 3.78, [float(r["video_seconds"]) for r in refs], atol=0.002)
