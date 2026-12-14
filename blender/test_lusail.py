"""Offline tests for the Qatar control line, pit route, runoff and night lighting."""

import csv
import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree

from studies.lusail_survey import close_straight, margins, pit_road
from studies.margins import normals


class LusailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.studies = root / "studies"
        cls.model = json.loads((root.parent / "godot/art/lusail/lusail.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        with gzip.open(cls.studies / "maps/Lusail.json.gz", "rt") as stream:
            cls.map = json.load(stream)

    def test_no_backtracking_at_the_line(self):
        self.assertEqual(self.line.shape, (5390, 3))
        overlap = np.vstack([self.line, self.line[:7]])
        np.testing.assert_equal(close_straight(overlap), self.line)
        with self.assertRaisesRegex(ValueError, "control line"):
            close_straight(self.line)
        overlap[-7, 0] += 1
        with self.assertRaisesRegex(ValueError, "control line"):
            close_straight(overlap)
        delta = np.roll(self.line, -1, axis=0) - self.line
        np.testing.assert_allclose(np.linalg.norm(delta, axis=1), 1, atol=0.012)
        self.assertGreater((np.roll(delta, -1, axis=0) * delta).sum(axis=1).min(), 0.97)

    def test_service_lane_and_divider(self):
        self.assertEqual(self.pit.shape, (1284, 3))
        with self.assertRaisesRegex(ValueError, "pit attachments"):
            pit_road(self.line, self.pit, self.map)
        self.assertEqual(self.model["service_bounds"], [671, 978])
        self.assertEqual(self.model["garage_side"], 1)
        np.testing.assert_allclose(self.model["service_offsets"], [2.65, 4.8])
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[4684, 598]] - [0, 0, 0.011], atol=0.001)
        lane = shp.LineString(self.pit[:, :2])
        self.assertTrue(lane.is_simple)
        delta = np.diff(self.pit, axis=0)
        np.testing.assert_allclose(np.linalg.norm(delta, axis=1), 1, atol=0.032)
        self.assertGreater((delta[:-1] * delta[1:]).sum(axis=1).min(), 0.93)
        first, side, *edge = self.model["divider"]
        self.assertEqual((first, side), (5200, 1))
        k = (np.arange(len(edge)) + int(first)) % len(self.line)
        self.assertEqual(k[-1], 413)
        wall = self.line[k, :2] + normals(self.line)[k] * (np.array(edge) + 1.35)[:, None]
        self.assertGreater(shp.LineString(wall).distance(lane), 5.6)

    def test_sand_stays_between_the_hinge_and_the_perimeter(self):
        def area(a, b):
            return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]

        direction = normals(self.line)
        for side, profile in margins(self.line, self.map).items():
            e = self.line[:, :2] + direction * side * np.array(profile["wall"])[:, None]
            for k, offset in profile["course"].items():
                e[int(k)] += offset
            self.assertTrue(shp.LineString(np.vstack([e, e[0]])).is_simple)
            # Positive area on both triangles, except the two open gaps
            # and the pit wall that is inside the 10 m hinge.
            k = np.r_[414:5199] if side == 1 else np.arange(len(e))
            u = self.line[:, :2] + direction * side * 10
            p, q = np.roll(u, -1, axis=0), np.roll(e, -1, axis=0)
            self.assertTrue(np.all(area(e - u, q - e)[k] * -side > 0.01))
            self.assertTrue(np.all(area(p - u, q - p)[k] * side > 0.01))

    def test_horizon_and_illumination(self):
        towers = [h for i, h, _ in self.map["skyline"] if 1100898653 <= i <= 1100898656]
        self.assertEqual(sorted(towers), [215, 215, 301, 301])
        self.assertNotIn("wheel", self.model)
        pools = np.array(self.model["lighting_pools"])
        self.assertEqual(pools.shape[1], 8)
        self.assertTrue(np.all(np.isfinite(pools)))
        self.assertTrue(np.all(pools[:, 6:] > 0))
        distance, nearest = cKDTree(pools[:, :3]).query(self.line[:, [0, 2, 1]])
        self.assertLess(distance.max(), 21)
        self.assertTrue(np.all(distance < pools[nearest, 7]))

    def test_timed_comparisons_cover_all_bends(self):
        with (self.studies / "output/Lusail/reference.csv").open() as stream:
            shots = list(csv.DictReader(stream))
        self.assertEqual(len(shots), 213)
        turns = [int(r["station"]) for r in shots if r["turn"]]
        self.assertEqual(turns, [k for k, _ in self.model["landmarks"]])
        self.assertEqual(len(turns), 16)
        self.assertTrue(np.all(np.diff([float(r["lap_seconds"]) for r in shots]) >= 0))
        self.assertLessEqual(max(float(r["lap_seconds"]) for r in shots), 80.52)
