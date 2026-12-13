"""Cross-sections for permanent circuits, using synthetic metre-scale fixtures."""

import unittest

import numpy as np
import shapely as shp

from studies.margins import cross_sections, fairing, hits


class MarginTests(unittest.TestCase):
    def test_two_traps_and_a_service_gap(self):
        origin = np.array([[0, 0], [0, 3], [0, 6]])
        rays = shp.linestrings(np.stack([origin, origin + [40, 0]], axis=1))
        area = shp.union_all([shp.box(4, -1, 8, 2), shp.box(14, -1, 17, 5)])
        got = hits(origin, rays, [area], area=True)
        np.testing.assert_allclose(got, [[4, 8], [14, 17], [np.inf, np.inf]])

    def test_wall_hides_return_leg_on_the_right(self):
        line = np.column_stack([np.arange(50), np.zeros(50)])
        features = {
            "barriers": [[[0, 15], [49, 15]], [[0, 12], [49, 12]]],
            "traps": [
                [[0, 8], [49, 8], [49, 14], [0, 14]],
                [[0, 17], [49, 17], [49, 19], [0, 19]],
            ],
        }
        profile = cross_sections(line, features)
        self.assertEqual(profile[1]["wall"][25], 12)
        self.assertEqual(profile[1]["gravel"][25], [8, 12])
        self.assertEqual(profile[-1]["gravel"][25], [0, 0])
        self.assertEqual(profile[-1]["wall"][25], 0)

    def test_gaps_at_timing_line_and_split(self):
        offsets = np.full(80, 12.0)
        offsets[[79, 0, 1]] = 0
        offsets[20:55] = 0
        offsets[68] = 110
        result = fairing(offsets, 19, sigma=1.5, minimum=9)
        np.testing.assert_allclose(result[[0, 37, 68]], [12, 19, 12])
        np.testing.assert_array_equal(fairing([0] * 8, 4, minimum=9), [9] * 8)

    def test_collapsed_station_fails_early(self):
        with self.assertRaisesRegex(ValueError, "collapsed"):
            cross_sections(np.zeros((55, 2)), {})

    def test_pit_descent_leaves_the_merges_and_plan_untouched(self):
        from studies.margins import pit_descent

        j = np.arange(222, dtype=float)
        h = 26 - j * 0.028
        h[51:74] -= 1.6
        points = np.column_stack([j, j * 0.5, h])
        lane = pit_descent(points)
        np.testing.assert_array_equal(points[:, 2], h)
        np.testing.assert_array_equal(lane[:, :2], points[:, :2])
        np.testing.assert_allclose(lane[:9], points[:9])
        np.testing.assert_allclose(lane[138:], points[138:])
        self.assertLess(np.max(np.abs(np.diff(lane[:, 2]))), 0.11)

    def test_woodland_uses_land_cover_and_avoids_roofs_and_roads(self):
        from studies.cover import GroundCover

        line = np.array([[0.0, 0.0], [0.0, 120.0]])
        forest = shp.box(45, 0, 124, 130)
        farm = shp.box(58, 24, 79, 53)
        meadow = shp.box(90, 5, 113, 47)
        road = shp.LineString([(36, 66), (162, 66)])
        data = dict(
            pitches=[],
            roads=[(6, list(road.coords))],
            buildings=[(1, 8, list(farm.exterior.coords))],
            land=[("forest", list(forest.exterior.coords)), ("meadow", list(meadow.exterior.coords))],
        )
        cover = GroundCover(data, line, shp.Polygon())
        points = cover.woodland(line, seed=19, reach=180)
        self.assertEqual(points, cover.woodland(line, seed=19, reach=180))
        self.assertGreater(len(points), 50)
        for xy in points:
            p = shp.Point(xy)
            self.assertTrue(forest.contains(p))
            self.assertGreater(road.distance(p), 5)
            self.assertGreater(farm.distance(p), 2)
            self.assertGreater(meadow.distance(p), 2)
        data["land"] = []
        self.assertEqual(GroundCover(data, line, shp.Polygon()).woodland(line, seed=19), [])
