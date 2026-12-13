"""Offline checks for terrain sampling, independent of map servers and Blender."""

import unittest
from unittest.mock import patch

import numpy as np

from studies.maps import ridges
from studies.relief import blend_benches


class RidgeTests(unittest.TestCase):
    def test_terrarium_unsigned_channels(self):
        pixels = np.array([[[127, 255, 64], [128, 0, 0], [132, 2, 128]]], dtype=np.uint8)
        np.testing.assert_allclose(ridges.terrarium(pixels), [[-0.75, 0.0, 1026.5]])

    def test_mercator_pixel_centers(self):
        np.testing.assert_allclose(ridges.mercator(0.0, 0.0, 10), (131071.5, 131071.5))
        east, north = ridges.mercator(90.0, 45.0, 0)
        self.assertEqual(east, 191.5)
        self.assertAlmostEqual(north, 91.58960945, places=5)

    def test_sectors_start_east_and_turn_north(self):
        def elevations(lon, lat):
            return (lon + 2 * lat) * 111320

        with patch.object(ridges, "sample", side_effect=elevations):
            field = ridges.survey((0.0, 0.0), (45, 24))
        first = field["rings"][0]
        self.assertEqual(first[0], 1850)
        self.assertEqual(first[1::256], [1847, 3697, -1853, -3703])
        last = field["rings"][-1]
        # The outermost sector keeps the peak inside its band, including
        # when the slope is reversed. Direction wraps at the east edge.
        self.assertEqual(last[1], 50047)
        self.assertGreater(last[513], -last[0] - 3)
        self.assertTrue(all(len(ring) == 1025 for ring in field["rings"]))

    def test_embankment_preserves_road_and_outer_relief(self):
        points = np.array([[0, 0], [19, 0], [48, 0], [49, 0], [155, 0]], dtype=float)

        def profile(xy):
            return np.where(xy[:, 0] < 48.5, -2.0, 12.0)

        heights = profile(points)
        blend_benches(points, points[:, 0], heights, profile)
        self.assertEqual(heights[0], -2.0)
        self.assertEqual(heights[-1], 12.0)
        self.assertTrue(2 < heights[2] < heights[3] < 8)
        self.assertLess(heights[3] - heights[2], 1.0)
