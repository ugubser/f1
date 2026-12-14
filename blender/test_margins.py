"""Cross-sections for permanent circuits, using synthetic metre-scale fixtures."""

import unittest

import numpy as np
import shapely as shp

from studies.margins import bent_gravel, cross_sections, fairing, follow_wall, hits


class MarginTests(unittest.TestCase):
    def test_gravel_uses_the_corrected_fence_in_a_tight_chicane(self):
        a, b, c = np.array([[0.0, 0.0], [10.0, 0.0], [10.0, 8.0]])
        near = shp.box(7, -2, 13, 2)
        far = shp.box(9, 4, 12, 9)
        # The last eight physical metres occupy 16 lateral units.
        np.testing.assert_allclose(bent_gravel(a, b, c, 26, [far, near]), [7, 14])
        np.testing.assert_allclose(bent_gravel(a, b, c, 26, [far]), [18, 26])
        self.assertEqual(bent_gravel(a, b, c, 26, [shp.box(13, 0, 19, 8)]), (0, 0))
        with self.assertRaises(ValueError):
            bent_gravel(a, b, b, 26, [])

    def test_inside_wall_follows_a_separate_course_across_folded_normals(self):
        wall = np.array([[-1, 4], [0, 4], [2, 2], [1, 1], [0, 2], [2, 4], [3, 4]], dtype=float)
        self.assertFalse(shp.LineString(wall).is_simple)
        shift = follow_wall(wall, 1, 5, [(0, 3), (2, 3)])
        self.assertEqual(set(shift), {2, 3, 4})
        for k, delta in shift.items():
            wall[k] += delta
        np.testing.assert_allclose(wall[1:6], [[0, 4], [0, 3], [1, 3], [2, 3], [2, 4]])
        self.assertTrue(shp.LineString(wall).is_simple)

    def test_wall_guide_rejects_another_fold(self):
        with self.assertRaisesRegex(ValueError, "wall course"):
            follow_wall([[0, 0], [2, 0]], 0, 1, [(2, 2), (0, 2)])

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

    def test_pit_merge_follows_grade_only_on_the_shared_pavement(self):
        from studies.reference import match_merges

        x = np.arange(60, dtype=float)
        line = np.column_stack([x, np.zeros(60), 0.12 * x])
        positions = np.array([[12.25, 2, 0.1], [14.5, 6, 0.1], [20, 9, 0.1], [26, 1, 0.1]])
        result = match_merges(line, positions, [True, True, True, False], inner=4, outer=8)
        np.testing.assert_array_equal(result[:, :2], positions[:, :2])
        np.testing.assert_allclose(result[:, 2], [12.25 * 0.12 - 0.011, (14.5 * 0.12 - 0.011 + 0.1) / 2, 0.1, 0.1])
        np.testing.assert_array_equal(positions[:, 2], 0.1)

    def test_pit_merge_wraps_behind_the_timing_line(self):
        from studies.reference import match_merges

        theta = np.arange(360) * np.pi / 180
        line = np.column_stack([np.sin(theta), np.cos(theta), np.zeros(360)])
        line[-1, 2] = 0.1
        half_step = line[0] + (line[-4] - line[4]) / 16
        result = match_merges(line, np.array([half_step]), [True], inner=0.02, outer=0.07)
        self.assertAlmostEqual(result[0, 2], 0.05 - 0.011)
        with self.assertRaisesRegex(ValueError, "Collapsed tangent"):
            match_merges(np.zeros((32, 3)), np.array([half_step]), [True], inner=0.02, outer=0.07)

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

    def test_hungaroring_levels_the_pads_and_garages_only_inside_the_paddock(self):
        from studies.mogyorod import paddock, pit_axes

        service = np.column_stack([np.ones(919) * 12, np.arange(919), np.ones(919) * 35])
        origin, axis, inside = pit_axes(service)
        np.testing.assert_allclose(origin, [12, 502])
        np.testing.assert_allclose(axis, [0, 1])
        np.testing.assert_allclose(inside, [-1, 0])
        # The pads and workshop are flat. Preserve the valley and the
        # far approach to pit entry beyond the taper on either side.
        points = [
            origin + x * axis + y * inside for x, y in [(-219, 55), (-192, 55), (30, 21), (80, 130), (-282, 12)]
        ]
        heights = np.array([32.0, 33.0, 32.0, 16.0, 31.0])
        paddock(np.array(points), heights, service)
        np.testing.assert_allclose(heights, [33.04, 33.04, 34, 16, 31])

    def test_hungaroring_rejects_a_changed_pit_reference(self):
        from studies.mogyorod import pit_axes, pit_road

        with self.assertRaisesRegex(ValueError, "garage datum"):
            pit_axes(np.zeros((919, 3)))
        with self.assertRaisesRegex(ValueError, "pit entrance"):
            pit_road(np.zeros((4330, 3)), np.zeros((357, 3)), {"pit": np.zeros((67, 2))})
        with self.assertRaisesRegex(ValueError, "pit entrance"):
            pit_road(np.zeros((4330, 3)), [], {"pit": []})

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
