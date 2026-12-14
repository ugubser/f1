"""Castle walls, the divided promenade and both ends of the Baku pit lane."""

import json
from pathlib import Path
import unittest

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree

from studies.baku_survey import BERTHS, Baku, margins, moorings, passing, pit_road
from studies.margins import normals


class BakuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent.parent
        model = json.loads((root / "godot/art/baku/baku.json").read_text())
        cls.line = np.asarray(model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.asarray(model["pit"])[:, [0, 2, 1]]
        cls.width = margins(cls.line, cls.pit)
        cls.limits = np.asarray(model["passing_limits"]).reshape(-1, 2)
        cls.left = cls.line[:, :2] - normals(cls.line) * cls.width[:, :1]

    def test_castle_gate(self):
        self.assertEqual(len(self.line), 5962)
        np.testing.assert_allclose(self.width[[2694, 2705]].sum(axis=1), 7.6, atol=0.001)
        self.assertGreater(self.line[2772, 2] - self.line[2688, 2], 7)
        self.assertLess(self.limits[2700, 0], 2.36)
        self.assertLess(self.limits[2700, 1], 2.56)
        self.assertTrue((self.limits[2700] > 2.2).all())

    def test_optional_lines_keep_room_for_both_ends_of_car(self):
        self.assertEqual(self.limits.shape, (5962, 2))
        np.testing.assert_allclose(self.limits, passing(self.width), atol=0.0011)
        np.testing.assert_allclose(self.limits[0], 4.6)
        for j in range(-4, 5):
            self.assertTrue((np.roll(self.width, j, axis=0) - self.limits > 1.338).all())
        self.assertLess(abs(np.roll(self.limits, 1, axis=0) - self.limits).max(), 0.10)

    def test_median_is_clear_of_return_lane(self):
        index = cKDTree(self.left[4500:5140])
        clearance = index.query(self.left[2070:2495])[0]
        self.assertGreater(clearance.min(), 0.45)
        self.assertLess(np.median(clearance), 1.04)
        self.assertTrue((self.limits[2170:2410, 0] < 3.4).all())

    def test_fast_lane_and_pit_entry_have_no_reversal(self):
        self.assertEqual(len(self.pit), 824)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5625, 497]], atol=0.013)
        pitch = np.diff(self.pit, axis=0)
        step = np.linalg.norm(pitch, axis=1)
        self.assertGreater(step.min(), 0.98)
        self.assertLess(step.max(), 1.02)
        self.assertGreater(np.sum(pitch[:-1] * pitch[1:], axis=1).min(), 0.93)
        index = cKDTree(self.pit[:, :2])
        self.assertGreater(index.query(self.left[np.r_[5702:5962, 0:403]])[0].min(), 3.13)
        with self.assertRaisesRegex(ValueError, "registration"):
            pit_road(self.line, [])

    def test_boats_need_water_and_clearance(self):
        water = shp.box(-1500, 300, 0, 1500)
        self.assertEqual(moorings([], water), BERTHS)
        x, y, _, _ = BERTHS[0]
        pier = shp.box(x - 3, y - 2, x - 2.9, y)
        with self.assertRaisesRegex(ValueError, "berthing"):
            moorings([pier], water)
        with self.assertRaisesRegex(ValueError, "berthing"):
            moorings([], water.difference(pier))

    def test_street_setback_keeps_the_near_face(self):
        site = Baku.__new__(Baku)
        site.corridor = shp.box(-4, -100, 4, 100)
        building = shp.box(3, 0, 10, 20)
        cut = site.setback(building)
        self.assertEqual(cut.bounds, (4.0, 0.0, 10.0, 20.0))
        self.assertEqual(cut.area, 120)
        self.assertTrue(site.setback(shp.box(-3, -1, 2, 3)).is_empty)
        self.assertEqual(site.setback(shp.box(-7, 1, 17, 5)).bounds, (4.0, 1.0, 17.0, 5.0))
