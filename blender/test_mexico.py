"""Check both stadium approaches, the narrow Tridente clearance and the service road."""

import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from studies.margins import normals
from studies.mexico_survey import margins, pit_road


class MexicoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        with gzip.open(root / "studies/maps/Mexico.json.gz", "rt") as stream:
            cls.data = json.load(stream)
        cls.model = json.loads(
            (root.parent / "godot/art/mexico/mexico.json").read_text()
        )
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        right = normals(cls.line)
        cls.fences = {}
        for side, margin in margins(cls.line, cls.data).items():
            edge = cls.line[:, :2] + side * right * np.array(margin["wall"])[:, None]
            for k, shift in margin["course"].items():
                edge[k] += shift
            cls.fences[side] = edge

    def test_stadium_and_escape_roads_do_not_fold(self):
        line = shp.LinearRing(self.line[:, :2])
        left, right = (shp.LinearRing(self.fences[d]) for d in (-1, 1))
        self.assertTrue(left.is_simple and right.is_simple)
        self.assertGreater(left.distance(line), 9.35)
        self.assertGreater(right.distance(line), 9.1)
        self.assertGreater(left.distance(right), 19.5)
        roof = shp.Polygon(dict(self.data["shells"])[828705077])
        self.assertGreater(roof.distance(right), 4.65)
        self.assertAlmostEqual(roof.distance(line), 15.34, delta=0.1)

    def test_continuous_fast_lane_through_stationary_stop(self):
        self.assertEqual(len(self.line), 4245)
        self.assertEqual(len(self.pit), 794)
        np.testing.assert_allclose(
            self.pit[[0, -1]], self.line[[3928, 480]], atol=0.014
        )
        step = np.diff(self.pit, axis=0)
        self.assertLess(np.max(abs(np.linalg.norm(step, axis=1) - 1)), 0.011)
        self.assertGreater((step[:-1] * step[1:]).sum(axis=1).min(), 0.989)
        self.assertGreater(step[390:470, 0].min(), 0.98)
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        with self.assertRaisesRegex(ValueError, "pit forks"):
            pit_road(self.line, self.pit)

    def test_divider_and_right_hand_boxes(self):
        first, side, *limit = self.model["divider"]
        self.assertEqual((first, side), (4115, 1))
        k = (np.arange(len(limit)) + int(first)) % len(self.line)
        self.assertEqual(k[-1], 316)
        self.assertEqual(self.model["garage_side"], 1)
        self.assertEqual(self.model["service_bounds"], [262, 530])
        edge = self.fences[side][k]
        dist = np.linalg.norm(edge - self.line[k, :2], axis=1)
        np.testing.assert_allclose(dist, np.array(limit) + 1.34, atol=0.016)
        self.assertGreater(
            shp.LineString(self.pit[:, :2]).distance(shp.LineString(edge)), 3.87
        )
