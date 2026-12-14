"""Reopen the generated Sakhir survey and check alignment with its source map."""

import csv
import gzip
import json
import unittest
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.spatial import cKDTree

from studies import bahrain_script
from studies.bahrain_survey import margins, pit_road
from studies.margins import normals


class SakhirTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.studies = root / "studies"
        cls.model = json.loads((root.parent / "godot/art/bahrain/bahrain.json").read_text())
        cls.line = np.array(cls.model["path"])[:, [0, 2, 1]] - [0, 0, 1.42]
        cls.pit = np.array(cls.model["pit"])[:, [0, 2, 1]]
        with gzip.open(cls.studies / "maps/Bahrain.json.gz", "rt") as stream:
            cls.data = json.load(stream)
        cls.edges = margins(cls.line, cls.data)

    def test_pit_progress_through_control(self):
        self.assertEqual(self.line.shape, (5339, 3))
        self.assertEqual(self.pit.shape, (840, 3))
        with self.assertRaisesRegex(ValueError, "pit alignment"):
            pit_road(self.line, self.pit, self.data)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5020, 515]] - [0, 0, 0.011], atol=0.001)
        self.assertTrue(shp.LineString(self.pit[:, :2]).is_simple)
        delta = np.diff(self.pit, axis=0)
        self.assertLess(np.max(abs(delta[:, 2])), 0.03)
        axes = delta / np.linalg.norm(delta, axis=1)[:, None]
        self.assertGreater((axes[1:] * axes[:-1]).sum(axis=1).min(), 0.998)
        # The first part of the raw entrance doubled back before the limiter.
        _, nearest = cKDTree(self.line[:, :2]).query(self.pit[:, :2])
        unwrapped = (nearest + 319) % len(self.line)
        self.assertGreaterEqual(np.min(np.diff(unwrapped)), 0)
        self.assertLessEqual(np.max(np.diff(unwrapped)), 2)

    def test_pit_wall_and_ten_work_areas(self):
        self.assertEqual(self.model["garage_side"], 1)
        self.assertEqual(self.model["service_bounds"], [338, 649])
        self.assertAlmostEqual(self.model["box_distance"], 5.66)
        np.testing.assert_allclose(self.model["service_offsets"], [2.65, 4.8])
        divider = self.model["divider"]
        self.assertEqual(divider[:2], [5276, 1])
        wall = np.array(self.edges[1]["wall"])
        np.testing.assert_allclose(divider[2:], np.r_[wall[5276:], wall[:369]] - 1.35, atol=0.001)
        for k in [38, 68, 99, 128, 161, 190, 219, 249, 279, 309]:
            gap = self.pit[321 + k, :2] - self.line[k, :2]
            offset = gap @ normals(self.line)[k]
            self.assertTrue(14.91 < offset < 16.1)
            self.assertGreater(offset - wall[k], 5.1)

    def test_perimeter_does_not_fold_into_seating(self):
        ring = [187123419, 187123414, 271535967, 271535984, 271535959, 271535961, 271535964, 271535981]
        stands = [shp.Polygon(self.data["landmarks"][str(i)]) for i in ring]
        for side in (-1, 1):
            edge = self.edges[side]
            wall = np.array(edge["wall"])
            points = self.line[:, :2] + side * wall[:, None] * normals(self.line)
            for station, move in edge.get("course", {}).items():
                points[int(station)] += move
            boundary = shp.LinearRing(points)
            self.assertTrue(boundary.is_simple)
            self.assertGreater(min(boundary.distance(stand) for stand in stands), 4.5)

            # At the T8 hairpin the inner barrier runs almost across the
            # racing line. Check signed triangle areas for both diagonals,
            # independent of the angle between the barrier and the car.
            curb = self.line[:, :2] + side * 8 * normals(self.line)
            corners = (curb, np.roll(curb, -1, axis=0), np.roll(points, -1, axis=0), points)
            for i, base in enumerate(corners):
                a, b = corners[(i + 1) % 4] - base, corners[(i + 2) % 4] - base
                area = side * (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) * 0.5
                self.assertGreater(area.min(), 0.5)

    def test_tower_nozzles_and_wheel(self):
        tower = shp.Polygon(self.data["landmarks"]["187123438"])
        x, _, y = self.model["sakhir_tower"]
        self.assertLess(shp.Point(x, y).distance(tower.centroid), 0.5)
        self.assertGreater(len(self.model["lighting_pools"]), 380)
        pools = [shp.Polygon(shell, holes) for shell, *holes in self.data["waters"]]
        for x, y in [(596, -395), (615, -391)]:
            self.assertTrue(any(p.contains(shp.Point(x, y).buffer(3)) for p in pools))
        self.assertAlmostEqual(self.model["pond_level"], 12.46, places=2)
        center, axis = np.array(self.model["wheel"])[:, [0, 2, 1]]
        main = shp.Polygon(self.data["landmarks"]["187123419"])
        self.assertGreater(main.distance(shp.Point(center[:2])), 21)
        self.assertAlmostEqual(np.linalg.norm(axis), 1, places=5)
        self.assertAlmostEqual(axis[2], 0)

    def test_painted_calligraphy_stays_inside_the_apron(self):
        runs = list(bahrain_script.lettering())
        self.assertEqual(len(runs), 12)
        self.assertEqual(sum(len(run) == 3 for run in runs), 4)
        points = np.vstack([*runs, *bahrain_script.accents()])
        self.assertTrue(np.isfinite(points).all())
        self.assertTrue((points > 0).all() and (points < [100, 32]).all())
        # The cross-track scale shrinks near T8. There must be room for
        # the entire design between the kerb and the fence.
        x, y = points.reshape(-1, 2).T
        k = np.rint(2116 - x * 1.86).astype(int)
        space = np.array(self.edges[1]["wall"])[k] - 7.5
        width = np.minimum(30, space - 4.8)
        distance = 2.25 + (1.0 - y / 32) * width
        self.assertTrue((distance > 2.25).all() and (distance < space - 2.5).all())

    def test_film_times(self):
        with (self.studies / "output/Bahrain/reference.csv").open() as f:
            frames = list(csv.DictReader(f))
        self.assertEqual(len(frames), 209)
        self.assertEqual(
            [int(r["station"]) for r in frames if r["turn"]], [k for k, _ in self.model["landmarks"]]
        )
        seconds = np.array([float(r["lap_seconds"]) for r in frames])
        self.assertTrue((np.diff(seconds) >= 0).all())
        self.assertLessEqual(seconds[-1], 89.179)
        np.testing.assert_allclose(seconds + 5.2, [float(r["video_seconds"]) for r in frames], atol=0.002)
