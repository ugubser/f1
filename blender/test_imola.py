"""Imola's measured verges, two pit joins, crossfall and underpass."""

import csv
import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree
from studies.imola_survey import (
    DIVIDER,
    Santerno,
    measure_deck,
    pavement,
    perimeter,
    pit_road,
)
from studies.maps.romagna import control, stripe
from studies.margins import normals, passing


class ImolaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.studies = root / "studies"
        cls.model = json.loads((root.parent / "godot/art/imola/imola.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]] - [0, 0, 1.42]
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        with gzip.open(cls.studies / "maps/Imola.json.gz") as src:
            cls.data = json.load(src)
        with np.load(cls.studies / "maps/Imola-height.npz") as grid:
            cls.stripes = grid["stripes"] * 0.01
            cls.profile = grid["profile"] * 0.01

    def test_trace_through_shadow_and_split(self):
        # A short dark gap, a competing grid box and a missing line at
        # the control stripe must not produce a jump to the opposite edge.
        pixels = np.full((135, 91), 76.0)
        pixels[:, 70] = 226
        pixels[38:78] *= 0.39
        pixels[56:65, 63] = 245
        pixels[59:63, 70] = 35
        pixels[:3] = 137
        pixels[-4:] = 137
        trace = stripe(pixels, {0: 5.0, 68: 5.0, 123: 5.0})
        np.testing.assert_allclose(trace, 5.0, atol=0.15)
        with self.assertRaisesRegex(ValueError, "timing survey"):
            control(self.line[::-1])

    def test_crossfall_and_underpass(self):
        line = self.line.copy()
        bank = measure_deck(line, self.profile, Santerno.datum)
        self.assertLess(self.profile[653:682, 10].min() - Santerno.datum, -0.5)
        self.assertGreater(line[653:682, 2].min(), 3.89)
        self.assertLess(np.abs(np.diff(line[:, 2])).max(), 0.19)
        self.assertLess(bank[2251, 0], -0.046)
        self.assertGreater(bank[2502, 0], 0.066)
        delivered = np.array(self.model["banking"]).reshape(-1, 2)
        np.testing.assert_allclose(delivered[:4870], bank, atol=0.00001)
        self.assertEqual(delivered.shape, (5889, 2))
        self.assertFalse(delivered[4870:].any())
        with self.assertRaisesRegex(ValueError, "elevation datum"):
            measure_deck(line, self.profile, 0)

    def test_two_sided_passing(self):
        edges = pavement(self.stripes)
        width = edges.sum(axis=1)
        self.assertTrue(np.all((width >= 9.648) & (width <= 15.902)))
        limits = passing(edges, ramp=0.075)
        self.assertTrue(np.all(limits + 1.339 <= edges))
        self.assertGreater(limits[:168].min(), 3.3)
        self.assertLess(limits[910, 1], 1.21)
        self.assertLess(limits[2990, 0], 1.01)
        self.assertLess(np.max(abs(limits - np.roll(limits, 1, axis=0))), 0.084)
        np.testing.assert_allclose(
            limits.ravel(), self.model["passing_limits"], atol=0.00001
        )

    def test_pit_joins(self):
        self.assertEqual(self.line.shape, (4870, 3))
        self.assertEqual(self.pit.shape, (1019, 3))
        with self.assertRaisesRegex(ValueError, "pit survey"):
            pit_road(self.line, self.pit, self.data)
        np.testing.assert_allclose(
            self.pit[[0, -1]], self.line[[4540, 694]] - [0, 0, 0.011], atol=0.0003
        )
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        delta = np.diff(self.pit, axis=0)
        self.assertLess(np.abs(delta[:, 2]).max(), 0.012)
        pitch = np.linalg.norm(delta, axis=1)
        self.assertTrue(np.all((pitch > 0.98) & (pitch < 1.03)))
        k = cKDTree(self.line[:, :2]).query(self.pit[:, :2])[1]
        self.assertTrue(np.all(np.diff((k - 4540) % 4870) >= 0))

    def test_divider_at_timing_desks(self):
        sections = perimeter(self.line, self.pit, pavement(self.stripes), self.data)
        self.assertEqual(self.model["garage_side"], 1)
        self.assertEqual(self.model["service_bounds"], [298, 553])
        self.assertAlmostEqual(self.model["box_distance"], 5.42, places=4)
        wall = np.array(sections[1]["wall"])[DIVIDER]
        self.assertEqual(self.model["divider"][:2], [4669, 1])
        np.testing.assert_allclose(
            wall, np.array(self.model["divider"][2:]) + 1.4, atol=0.005
        )
        strip = self.line[DIVIDER, :2] + normals(self.line)[DIVIDER] * wall[:, None]
        gap = cKDTree(self.pit[:, :2]).query(strip)[0]
        self.assertGreater(gap.min(), 2.95)
        self.assertGreater(gap[179:435].min(), 5.32)

    def test_onboard_reference(self):
        with (self.studies / "output/Imola/reference.csv").open() as src:
            rows = list(csv.DictReader(src))
        self.assertEqual(len(rows), 215)
        self.assertEqual(sum(bool(row["turn"]) for row in rows), 19)
        video = np.array([float(row["video_seconds"]) for row in rows])
        self.assertTrue(np.all(np.diff(video) >= 0))
        np.testing.assert_allclose(
            video, [float(row["lap_seconds"]) + 5.2 for row in rows], atol=0.002
        )
