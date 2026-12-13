import unittest
import numpy as np
from foliage import occupied_rectangles


class TreeMaskTests(unittest.TestCase):
    def test_empty_and_full_slices(self):
        tile = np.zeros((32, 32))
        self.assertEqual(list(occupied_rectangles(tile)), [])
        tile[:] = 1
        self.assertEqual(list(occupied_rectangles(tile)), [(0, 0, 1, 1)])

    def test_filter_guard_and_no_overlaps(self):
        tile = np.zeros((32, 32))
        tile[0, 0] = tile[31, 1] = tile[8, 8] = tile[25, 25] = 0.05
        hits = np.zeros_like(tile)
        for bounds in occupied_rectangles(tile, 8):
            left, bottom, right, top = [round(x * 32) for x in bounds]
            hits[bottom:top, left:right] += 1
        self.assertTrue(np.all(hits[7:10, 7:10] == 1))
        self.assertTrue(np.all(hits[tile > 0] == 1))
        self.assertFalse(hits[16, 16])
        self.assertEqual(hits.max(), 1)
        self.assertEqual(hits[0, 31], 0)

    def test_malformed_slices(self):
        for size in [(40, 32), (30, 30), (8, 8)]:
            with self.assertRaises(ValueError):
                list(occupied_rectangles(np.zeros(size)))
