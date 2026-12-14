"""Check the exported COTA road against the map and local 3DEP surface."""

import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree
from studies.austin_survey import Austin, banking, margins, pit_road
from studies.margins import normals


class AustinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        with gzip.open(root / "studies/maps/Austin.json.gz", "rt") as f:
            cls.data = json.load(f)
        cls.model = json.loads((root.parent / "godot/art/austin/austin.json").read_text())
        line = np.array(cls.model["path"])[:, [0, 2, 1]]
        line[:, 2] -= 1.42
        cls.line = line
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        right = normals(line)
        cls.rails = {}
        for d, profile in margins(line, cls.data).items():
            edge = line[:, :2] + d * right * np.asarray(profile["wall"])[:, None]
            for k, shift in profile.get("course", {}).items():
                edge[k] += shift
            cls.rails[d] = edge

    def test_fences_do_not_fold_over_hairpin_runoff(self):
        left, right = [shp.LinearRing(self.rails[d]) for d in (-1, 1)]
        self.assertTrue(left.is_simple and right.is_simple)
        line = shp.LinearRing(self.line[:, :2])
        self.assertGreater(left.distance(line), 8.18)
        self.assertGreater(right.distance(line), 9.91)
        self.assertGreater(left.distance(right), 20.9)
        stands = {k: shp.Polygon(c) for k, _, _, _, c in self.data["structures"]}
        for i in (460658889, 460658890, 460658891, 460658892, 460683347):
            self.assertGreater(stands[i].distance(right), 5.9)

    def test_pit_entry_follows_the_curve_in_the_direction_of_travel(self):
        self.assertEqual(len(self.pit), 848)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5015, 486]], atol=0.013)
        step = np.diff(self.pit, axis=0)
        self.assertLess(np.max(abs(np.linalg.norm(step, axis=1) - 1)), 0.025)
        self.assertGreater((step[:-1] * step[1:]).sum(axis=1).min(), 0.96)
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        with self.assertRaisesRegex(ValueError, "pit forks"):
            pit_road(self.line, self.pit, self.data, None)

    def test_fast_lane_and_garages(self):
        first, side, *limit = self.model["divider"]
        self.assertEqual((first, side), (5159, -1))
        k = (np.arange(len(limit)) + int(first)) % len(self.line)
        self.assertEqual(k[-1], 386)
        self.assertEqual(self.model["garage_side"], -1)
        self.assertEqual(self.model["service_bounds"], [380, 647])
        edge = self.rails[side][k]
        measured = np.linalg.norm(edge - self.line[k, :2], axis=1)
        np.testing.assert_allclose(measured, np.array(limit) + 1.34, atol=0.016)
        self.assertGreater(cKDTree(self.pit[:, :2]).query(edge)[0].min(), 3.43)

    def test_big_red_and_off_camber_exit(self):
        self.assertGreater(self.line[621, 2] - self.line[300, 2], 25.7)
        self.assertGreater(self.line[621, 2] - self.line[862, 2], 17.4)
        bank = np.array(self.model["banking"]).reshape(-1, 2)
        self.assertEqual(bank.shape, (6278, 2))
        self.assertAlmostEqual(bank[621, 0], 0.078, delta=0.0002)
        self.assertLess(bank[4740, 0], -0.033)
        self.assertLess(abs(np.diff(bank[:, 0])).max(), 0.0015)
        self.assertEqual(np.count_nonzero(bank[:487]), 0)
        self.assertEqual(np.count_nonzero(bank[5015:]), 0)

    def test_banking_on_the_elevation_mosaic(self):
        # Do not depend on the original multi-gigabyte tile downloads.
        with np.load(Path(__file__).parent / "studies/maps/Austin-height.npz") as grid:
            self.assertEqual(grid["step"], 2)
            self.assertEqual(grid["decimetres"].shape, (2260, 2775))
            ground = grid["decimetres"].astype(float) * 0.1 - Austin.datum
            origin = grid["origin"]

        def height(points):
            from scipy.ndimage import map_coordinates

            return map_coordinates(ground, ((points - origin) / 2).T[::-1], order=1)

        self.assertLess(np.max(abs(height(self.line[:, :2]) - self.line[:, 2])), 0.69)
        bank = np.array(self.model["banking"]).reshape(-1, 2)
        np.testing.assert_allclose(bank[:5430], banking(self.line, height), atol=2e-6)
