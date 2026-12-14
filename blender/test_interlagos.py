"""Verify the Interlagos road, elevated service route and survey reduction."""

import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree

from studies.interlagos_survey import Interlagos, camber, pit_road, skyline
from studies.margins import normals


class InterlagosTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.maps = root / "studies/maps"
        cls.model = json.loads((root.parent / "godot/art/interlagos/interlagos.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        cls.bank = np.array(cls.model["banking"]).reshape(-1, 2)

    def test_ground_registration_and_camber(self):
        # Reconstruct the surface from the packed local survey. Check the
        # heights against the exported, banked driving surface in Godot.
        district = Interlagos.__new__(Interlagos)
        with np.load(self.maps / "Interlagos-height.npz") as grid:
            district.origin = grid["origin"]
            district.ground = grid["ground"] * 0.01
            self.assertEqual(grid["datum"], 740)
        district.base = district.origin
        district.outer = np.zeros((2, 2))
        z = self.line[:, 2]
        self.assertEqual(len(z), 4236)
        self.assertEqual((z.argmax(), z.argmin()), (276, 1554))
        self.assertAlmostEqual(np.ptp(z), 42.92, delta=0.03)
        self.assertGreater(z[360] - z[459], 11)
        self.assertAlmostEqual(self.bank[330, 0], 0.15334, delta=0.001)
        np.testing.assert_allclose(camber(self.line, district.elevation), self.bank[: len(z)], atol=0.00012)
        np.testing.assert_allclose(self.bank[780:994], 0)
        np.testing.assert_allclose(self.bank[3864:3965], 0)
        np.testing.assert_allclose(self.bank[len(z) :], 0)

    def test_service_shelf_separate_from_ferradura(self):
        self.assertEqual(len(self.pit), 1333)
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[3864, 993]], atol=0.012)
        step = np.diff(self.pit, axis=0)
        np.testing.assert_allclose(np.linalg.norm(step, axis=1), 1, atol=0.014)
        self.assertGreater((step[:-1] * step[1:]).sum(axis=1).min(), 0.97)
        self.assertLess(np.ptp(self.pit[392:662, 2]), 0.012)
        self.assertGreater(self.pit[173, 2] - self.line[2196, 2], 9)
        self.assertGreater(self.pit[677, 2] - self.pit[1120, 2], 14)
        self.assertEqual(self.model["service_bounds"], [374, 663])
        self.assertEqual(self.model["garage_side"], -1)
        with self.assertRaisesRegex(ValueError, "pit trace"):
            pit_road(self.line, self.pit, None)

    def test_exit_divider_wraps_the_control_line(self):
        first, side, *edge = self.model["divider"]
        self.assertEqual((first, side), (3964, -1))
        k = (np.arange(len(edge)) + int(first)) % len(self.line)
        self.assertEqual(k[-1], 780)
        wall = self.line[k, :2] - normals(self.line)[k] * (np.array(edge) + 1.35)[:, None]
        self.assertTrue(shp.LineString(wall).is_simple)
        self.assertGreater(shp.LineString(wall).distance(shp.LineString(self.pit[:, :2])), 4.52)
        self.assertLess(cKDTree(self.pit[:, :2]).query(wall)[0].min(), 4.58)

    def test_roof_samples_do_not_turn_antenna_hits_into_towers(self):
        district = Interlagos.__new__(Interlagos)
        district.origin = np.zeros(2)
        district.ground = np.zeros((81, 81))
        district.roofs = np.zeros((27, 27))
        district.roofs[1:6, 1:6] = 8.1
        district.roofs[1, 2] = district.roofs[8, 8] = 49
        district.roofs[14:19, 14:19] = 15
        houses = [
            [i, 0, h, 90, [(x, x), (x, x + 18), (x + 18, x + 18), (x + 18, x)]]
            for i, (x, h) in enumerate([(0, 7.2), (21, 7.2), (42, 8.9)])
        ]
        keep = district.roofline(houses, [[1, 1, 8], [19, 9, 9], [9, 41, 10]])
        self.assertEqual(keep, [[9, 41, 10]])
        self.assertEqual([h[2] for h in houses], [8.1, 7.2, 8.9])

    def test_nearby_reservoir_spikes_only(self):
        with gzip.open(self.maps / "Interlagos-relief.json.gz", "rt") as stream:
            raw = np.array(json.load(stream)["rings"])
        profile = np.array(skyline(raw))
        np.testing.assert_array_equal(profile[:, 0], raw[:, 0])
        np.testing.assert_array_equal(profile[raw[:, 0] >= 12500], raw[raw[:, 0] >= 12500])
        for distance, ray in [(7050, 597), (8600, 848)]:
            sample = raw[:, 0] == distance
            self.assertGreater(raw[sample, ray + 1].item(), 1200)
            self.assertLess(profile[sample, ray + 1].item(), 849)
