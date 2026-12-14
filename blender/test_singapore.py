"""Marina Bay registration, bridge decks, pit forks and the moving wheel."""

import gzip
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.spatial import cKDTree
import shapely as shp

from studies.margins import normals, passing
from studies.singapore_survey import margins, pit_road


class SingaporeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent.parent
        cls.model = json.loads((root / "godot/art/singapore/singapore.json").read_text())
        cls.line = np.asarray(cls.model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.asarray(cls.model["pit"])[:, [0, 2, 1]]
        cls.width = margins(cls.line, cls.pit)
        with gzip.open(root / "blender/studies/maps/Singapore.json.gz") as f:
            city = json.load(f)
        cls.shapes = {key: np.asarray(outline) for key, _, outline in city["buildings"]}
        water = city["waters"][0]
        cls.water = shp.Polygon(water[0], water[1:])

    def test_control_line_and_street_course(self):
        self.assertEqual(len(self.line), 4864)
        corners = self.model["landmarks"]
        self.assertEqual(len(corners), 19)
        self.assertEqual([corners[i][0] for i in (0, 11, 18)], [338, 2773, 4664])
        for relation in (-3899820, -2298319):
            self.assertIn(relation, self.shapes)
            self.assertGreater(shp.Polygon(self.shapes[relation]).area, 150)

    def test_river_spans(self):
        wet = shp.contains_xy(self.water, *self.line[:, :2].T)
        np.testing.assert_array_equal(np.flatnonzero(np.diff(wet)), [2794, 2848, 2992, 3213])
        self.assertTrue(np.all(self.line[wet, 2] > 2.6))
        self.assertGreater(self.line[3043, 2] - self.line[2805, 2], 2.0)
        self.assertLess(self.line[3412, 2], 2)

    def test_pit_forks_and_divider(self):
        self.assertEqual(len(self.pit), 763)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[4522, 446]], atol=0.013)
        pitch = np.diff(self.pit, axis=0)
        step = np.linalg.norm(pitch, axis=1)
        self.assertGreater(step.min(), 0.92)
        self.assertLess(step.max(), 1.05)
        self.assertGreater(np.sum(pitch[:-1] * pitch[1:], axis=1).min(), 0.86)
        left = self.line[:, :2] - normals(self.line) * self.width[:, :1]
        distances, _ = cKDTree(self.pit[:, :2]).query(left[np.r_[4585:4864, 0:388]])
        self.assertGreater(distances.min(), 3.4)
        with self.assertRaisesRegex(ValueError, "entry"):
            pit_road(self.line, [])

    def test_estimated_lines_narrow_at_anderson_bridge(self):
        limits = np.asarray(self.model["passing_limits"]).reshape(-1, 2)
        np.testing.assert_allclose(limits, passing(self.width), atol=0.0011)
        np.testing.assert_allclose(limits[0], 4.6)
        self.assertTrue((limits[2800] < 3.3).all())
        for j in range(-4, 5):
            self.assertTrue((np.roll(self.width, j, axis=0) - limits > 1.338).all())
        self.assertLess(abs(np.roll(limits, 1, axis=0) - limits).max(), 0.14)

    def test_flyer_hub_and_axis_follow_mapped_wheel(self):
        centre, axle = np.asarray(self.model["wheel"])
        footprint = self.shapes[230082125]
        np.testing.assert_allclose(centre[[0, 2]], footprint.mean(axis=0), atol=0.001)
        self.assertAlmostEqual(centre[1], 90)
        self.assertAlmostEqual(np.linalg.norm(axle), 1, places=5)
        self.assertEqual(axle[1], 0)
        longest = max(np.diff(footprint, axis=0), key=np.linalg.norm)
        self.assertAlmostEqual(np.dot(axle[[0, 2]], longest), 0, places=3)
