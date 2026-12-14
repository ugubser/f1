"""Bank profiles from surveyed cross-sections, including the outside shoulder."""

import unittest

import numpy as np

from clearance import elevation_delta, rise
from studies.dutch_coast import fit_road


class BankTests(unittest.TestCase):
    def test_progressive_bowl_rejects_a_kerb_and_a_spurious_scan(self):
        offsets = np.linspace(-4.5, 4.5, 19)
        height = 7.65 + offsets * (0.23 + offsets * 0.009)
        observed = np.tile(height, (180, 1))
        observed[15] += 3.8
        observed[:, -1] += 0.92
        z, slope, curve = fit_road(observed, offsets, np.ones(len(observed))).T
        np.testing.assert_allclose(z, 7.65, atol=0.002)
        np.testing.assert_allclose(slope, 0.23, atol=0.001)
        np.testing.assert_allclose(curve, 0.009, atol=0.0003)

    def test_final_turn_plane_stays_planar_at_the_loop_seam(self):
        offsets = np.arange(-4, 5)
        observed = np.tile(14.8 - 0.321 * offsets, (180, 1))
        observed[:2, 3] = 80
        z, slope, curve = fit_road(observed, offsets, np.zeros(len(observed))).T
        np.testing.assert_allclose(z, 14.8)
        np.testing.assert_allclose(slope, -0.321)
        np.testing.assert_equal(curve, 0.0)

    def test_forward_and_reverse_bank_and_pit_in_compact_array(self):
        compact = [0.23, 0.009, -0.321, 0.0, 0.03, 0.0]
        self.assertEqual(elevation_delta([], 50, -2), 0.0)
        self.assertAlmostEqual(elevation_delta(compact, 0, -4), -0.776)
        self.assertAlmostEqual(elevation_delta(compact, 0, 4), 1.064)
        self.assertAlmostEqual(elevation_delta(compact, 1, 4), -1.284)
        self.assertAlmostEqual(elevation_delta(compact, 2, -2), -0.06)
        for side in (-1, 1):
            self.assertEqual(elevation_delta(compact, 1, 100 * side), rise([-0.321, 0.0], 8.2 * side))
