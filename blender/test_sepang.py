"""Reopen the native survey and check Sepang's two close straights and pit fork."""

import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree
from studies.margins import normals
from studies.sepang_survey import banking, margins, pit_road


class SepangTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        with gzip.open(root / "studies/maps/Sepang.json.gz", "rt") as file:
            cls.district = json.load(file)
        cls.model = json.loads((root.parent / "godot/art/sepang/sepang.json").read_text())
        line = np.array(cls.model["path"])[:, [0, 2, 1]]
        line[:, 2] -= 1.42
        cls.line = line
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        right = normals(line)
        cls.walls = {}
        for d, profile in margins(line, cls.district).items():
            edge = line[:, :2] + d * right * np.asarray(profile["wall"])[:, None]
            for k, shift in profile["course"].items():
                edge[k] += shift
            cls.walls[d] = edge
        first, side, *limits = cls.model["divider"]
        cls.stations = (np.arange(len(limits)) + int(first)) % len(line)
        k = cls.stations
        cls.walls[side][k] = line[k, :2] + side * right[k] * (np.array(limits) + 1.34)[:, None]

    def test_fence_returns_are_simple(self):
        circuit = shp.LinearRing(self.line[:, :2])
        left, right = [shp.LinearRing(self.walls[d]) for d in [-1, 1]]
        self.assertTrue(left.is_simple and right.is_simple)
        self.assertGreater(left.distance(circuit), 11.4)
        self.assertGreater(right.distance(circuit), 8.4)
        self.assertGreater(left.distance(right), 21.0)

    def test_mapped_stands_outside_the_runoff(self):
        railing = shp.LinearRing(self.walls[-1])
        stands = {idx: shp.Polygon(coords) for idx, _, _, _, coords in self.district["structures"]}
        self.assertGreater(stands[107364100].distance(railing), 6)
        self.assertGreater(stands[107364038].distance(railing), 4.9)

    def test_two_sides_of_the_hillstand_within_the_loop(self):
        fence = self.walls[1]
        gap = cKDTree(fence[2990:3157]).query(fence[4652:4783])[0]
        self.assertGreater(gap.min(), 8.8)
        self.assertLess(gap.min(), 10.0)

    def test_pit_road_follows_the_approach(self):
        self.assertEqual(len(self.pit), 1126)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[4996, 549]], atol=0.013)
        step = np.diff(self.pit, axis=0)
        self.assertTrue((abs(np.linalg.norm(step, axis=1) - 1) < 0.04).all())
        self.assertGreater(np.sum(step[:-1] * step[1:], axis=1).min(), 0.92)
        self.assertEqual(self.stations[[0, -1]].tolist(), [5082, 404])
        divider = self.walls[1][self.stations]
        self.assertGreater(cKDTree(self.pit[:, :2]).query(divider)[0].min(), 3.58)
        with self.assertRaisesRegex(ValueError, "registration"):
            pit_road(self.line, self.pit, self.district)

    def test_reverse_camber_of_final_hairpin(self):
        bank = np.array(self.model["banking"]).reshape(-1, 2)
        self.assertEqual(bank.shape, (6623, 2))
        np.testing.assert_allclose(bank[:5497], banking(5497), atol=1e-6)
        self.assertAlmostEqual(-9.2 * bank[5105, 0], 0.368, places=4)
        self.assertLess(abs(np.diff(bank[:5497, 0])).max(), 0.002)
        self.assertEqual(np.count_nonzero(bank[:5064]), 0)
        self.assertEqual(np.count_nonzero(bank[5199:5497]), 0)
        with self.assertRaisesRegex(ValueError, "registration"):
            banking(5500)
