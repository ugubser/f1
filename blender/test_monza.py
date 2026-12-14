"""Check the Monza survey against the path that Godot actually loads."""

import gzip
import json
from pathlib import Path
import unittest

import numpy as np
import shapely as shp

from studies.monza_ring import NORTH, SOUTH, SLABS, profile
from studies.monza_survey import old_oval, margins
from studies.margins import normals

BLENDER = Path(__file__).resolve().parent


class MonzaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with gzip.open(BLENDER / "studies/maps/Monza.json.gz") as f:
            cls.map = json.load(f)
        native = json.loads((BLENDER.parent / "godot/art/monza/monza.json").read_text())
        cls.line = np.asarray(native["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.asarray(native["pit"])[:, [0, 2, 1]]

    def test_ring_crosses_underpass_on_a_bank(self):
        path, j, k = old_oval(self.map["oval"], self.line)
        self.assertEqual((j, k), (485, 3538))
        self.assertEqual(profile(j), 1)
        self.assertLess(np.linalg.norm(path[j] - self.line[k, :2]), 0.3)
        self.assertGreater(self.line[k - 200, 2] - self.line[k, 2], 2)
        self.assertGreater(self.line[k + 200, 2] - self.line[k, 2], 2)
        with self.assertRaisesRegex(ValueError, "high-speed ring"):
            old_oval(self.map["oval"][1:], self.line)

    def test_bowl_has_five_slopes_and_a_level_coping(self):
        x, h = np.asarray(SLABS).T
        np.testing.assert_allclose(np.diff(h) / np.diff(x), [0.12, 0.29, 0.46, 0.63, 0.80, 0], atol=0.006)
        self.assertEqual((x[-2], h[-2]), (12, 6.2))
        for a, b, c, d in [NORTH, SOUTH]:
            curve = np.array([profile(i) for i in range(a, d + 1)])
            self.assertEqual((curve[0], curve[-1]), (0, 0))
            np.testing.assert_equal(curve[b - a : c - a + 1], 1.0)
            self.assertLess(np.max(np.abs(np.diff(curve))), 0.021)
        self.assertEqual(profile(843), 0)

    def test_pit_fork_has_no_perpendicular_jump(self):
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5480, 661]], atol=0.012)
        delta = np.diff(self.pit, axis=0)
        pitch = np.linalg.norm(delta, axis=1)
        self.assertGreater(pitch.min(), 0.95)
        self.assertLess(pitch.max(), 1.1)
        tangent = delta / pitch[:, None]
        cosines = np.sum(tangent[1:] * tangent[:-1], axis=1)
        self.assertGreater(cosines.min(), np.cos(np.deg2rad(1)))
        self.assertGreater(np.linalg.norm(self.pit[281, :2] - self.line[0, :2]), 15)

    def test_escape_chute_does_not_fold_at_turn_two(self):
        idx = np.arange(839, 1083)
        left = -normals(self.line)[idx]
        section = margins(self.line, self.map)[-1]
        wall = self.line[idx, :2] + left * np.asarray(section["wall"])[idx, None]
        wall += np.array([section["course"].get(i, (0.0, 0.0)) for i in idx])
        verge = self.line[idx, :2] + left * 7.2
        self.assertTrue(shp.Polygon(np.vstack([wall, verge[::-1]])).is_valid)
        delta = (wall - verge)[:-1]
        for path in (wall, verge):
            dx, dy = np.diff(path, axis=0).T
            self.assertTrue(np.all(dx * delta[:, 1] - dy * delta[:, 0] < 0))
