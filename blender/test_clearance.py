"""Continuous clearance checks use lap stations, including the timing line."""

import unittest

from clearance import constrained


class DividerTests(unittest.TestCase):
    def test_right_wall_across_start(self):
        divider = [8, 1, 2.5, 2, 1.5, 1]
        run = [constrained(divider, 10, i, 3.4) for i in [7, 8, 9, 0, 1, 2]]
        self.assertEqual(run, [3.4, 2.5, 2, 1.5, 1, 3.4])
        self.assertEqual(constrained(divider, 10, 0, -3.4), -3.4)
        self.assertEqual(constrained(divider, 10, 0, 0.5), 0.5)

    def test_left_wall_does_not_clamp_pit_or_other_side(self):
        divider = [0, -1, 2, 1]
        self.assertEqual(constrained(divider, 10, 0, -3.4), -2)
        self.assertEqual(constrained(divider, 10, 0, 3.4), 3.4)
        self.assertEqual(constrained(divider, 10, 10, -3.4), -3.4)
        self.assertEqual(constrained(None, 10, 1, -3.4), -3.4)
