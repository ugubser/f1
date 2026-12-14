"""Offline tests of the Strip road, canopy clearance and local datum."""

import csv
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree
from studies.margins import normals, passing
from studies.vegas_survey import Strip, margins, pit_road


class VegasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.studies = root / "studies"
        cls.model = json.loads((root.parent / "godot/art/vegas/vegas.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        cls.wall = margins(cls.line, cls.pit)
        cls.district = Strip.__new__(Strip)
        with np.load(cls.studies / "maps/LasVegas-height.npz") as data:
            cls.district.origin = data["origin"]
            cls.district.ground = 0.1 * data["decimetres"] - Strip.datum
        with np.load(cls.studies / "maps/LasVegas-surface.npz") as data:
            cls.district.offset = data["origin"]
            cls.district.step = int(data["step"])
            cls.district.tops = 0.1 * data["decimetres"] - Strip.datum

    def test_service_route_and_clearance(self):
        self.assertEqual(self.pit.shape, (661, 3))
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5879, 416]] - [0, 0, 0.011], atol=0.001)
        step = np.diff(self.pit, axis=0)
        np.testing.assert_allclose(np.linalg.norm(step, axis=1), 1, atol=0.024)
        self.assertGreater((step[:-1] * step[1:]).sum(axis=1).min(), 0.95)
        k = np.r_[5942:6155, 0:307]
        wall = self.line[k, :2] - normals(self.line)[k] * self.wall[k, :1]
        self.assertGreater(cKDTree(self.pit[:, :2]).query(wall)[0].min(), 3.35)
        self.assertEqual(self.model["service_bounds"], [260, 476])
        self.assertEqual(self.model["garage_side"], -1)
        # The first 16 samples are an exceptional correction in this race.
        with self.assertRaisesRegex(ValueError, "pit fork"):
            pit_road(self.line, self.pit[:286])

    def test_street_openings_and_crossfall(self):
        self.assertEqual(self.line.shape, (6155, 3))
        self.assertAlmostEqual(np.ptp(self.line[:, 2]), 16.141, delta=0.01)
        self.assertGreater(self.wall[306, 1], 24)
        self.assertAlmostEqual(self.wall[2083, 1], 4.65)
        np.testing.assert_allclose(self.model["passing_limits"], passing(self.wall).ravel(), atol=0.002)
        bank = np.asarray(self.model["banking"]).reshape(-1, 2)
        self.assertEqual(bank.shape, (6816, 2))
        np.testing.assert_array_equal(bank[6155:], 0)
        np.testing.assert_array_equal(bank[:550], 0)
        self.assertAlmostEqual(bank[1381, 0], 0.036)
        self.assertAlmostEqual(bank[4326, 0], -0.033, delta=0.00015)
        self.assertLessEqual(np.max(np.abs(bank)), 0.036)

    def test_hotel_wings_respect_the_street(self):
        district = self.district
        self.assertEqual(district.step, 2)
        self.assertGreater(np.mean(district.tops > -50), 0.98)
        r = normals(self.line)
        a = self.line[:, :2] - r * self.wall[:, :1]
        b = self.line[:, :2] + r * self.wall[:, 1:]
        district.corridor = shp.union_all(
            [
                shp.Polygon(np.vstack([a, a[:1], b[:1], b[::-1]])).buffer(0).buffer(1.67, quad_segs=3),
                shp.LineString(self.pit[:, :2]).buffer(12.9, quad_segs=3),
            ]
        )
        towers = district.towers()
        self.assertEqual(len(towers), 74)
        self.assertTrue(all(shp.Polygon(outline).distance(district.corridor) >= 1.59 for _, _, outline in towers))
        for x, y, z in [(-1385, -356, 141.72), (-835, -285, 124.42), (-391, -1867, 153.62), (-1155, -28, 167.72)]:
            heights = [top for _, top, ring in towers if shp.Polygon(ring).distance(shp.Point(x, y)) < 30]
            self.assertAlmostEqual(max(heights), z, delta=0.15)
        hub, axis = np.array(self.model["wheel"])
        self.assertAlmostEqual(np.linalg.norm(axis), 1, delta=0.00001)
        self.assertLess(axis[0], -0.999)
        above_ground = hub[1] - district.elevation(hub[None, [0, 2]])[0]
        self.assertTrue(83 < above_ground < 87)
        for x, y in [(-626, -865), (-77, -1262)]:
            self.assertFalse(any(shp.Polygon(ring).contains(shp.Point(x, y)) for _, _, ring in towers))

    def test_leclerc_reference_clock(self):
        with (self.studies / "output/LasVegas/reference.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 238)
        self.assertEqual(
            [int(row["station"]) for row in rows if row["turn"]], [k for k, _ in self.model["landmarks"]]
        )
        self.assertEqual([int(row["turn"]) for row in rows if row["turn"]], list(range(1, 18)))
        times = np.array([float(row["lap_seconds"]) for row in rows])
        self.assertTrue(np.all(np.diff(times) > 0))
        self.assertLess(times[-1], 92.726)
        np.testing.assert_allclose([float(row["video_seconds"]) for row in rows], times + 2.7, atol=0.002)
        for row in rows:
            self.assertEqual(int(row["blender_frame"]), int(row["station"]) + 145)
