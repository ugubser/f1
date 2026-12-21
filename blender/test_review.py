"""Run python -m unittest discover -s blender alongside the visual inspection."""

import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from shapely import box

import numpy as np

from review import analyze, coverage_checks, combine, review
from studies.cover import GroundCover
from studies.relief import Crossing, Ponds, terraces
from studies.reference import inspection_points, reference_times, second_survey, service_road


class AlignmentTests(unittest.TestCase):
    def setUp(self):
        angle = np.arange(100) * (2 * np.pi / 100)
        self.line = np.column_stack([np.cos(angle) * 16, np.sin(angle) * 16, np.cos(angle) * 0.3])
        self.indices = np.arange(-4, 105, 2)
        self.samples = np.column_stack([self.indices * 0.1, self.line[self.indices % 100, :2]])

    def test_start_line(self):
        times = reference_times(self.line, self.samples, 10)
        np.testing.assert_allclose(times, np.arange(100) * 0.1)
        self.assertEqual(inspection_points(100, [0]), [0, 12, 24, 40, 76, 80, 88])

    def test_missing_section(self):
        with self.assertRaises(ValueError):
            reference_times(self.line, np.delete(self.samples, range(15, 25), axis=0), 10)
        with self.assertRaises(ValueError):
            reference_times(self.line, self.samples[::-1], 10)

    def test_bad_timing_and_empty_trace(self):
        bad = self.samples.copy()
        bad[18, 0] = bad[17, 0] - 0.02
        for samples in (bad, [], [[0, 0, 0]], [[0, 0, 0], [1, np.nan, 0]]):
            with self.subTest(samples=len(samples)), self.assertRaises(ValueError):
                reference_times(self.line, samples, 10)
        for pit in ([], [[0, 0]], [[1, 1], [1, 1]]):
            with self.assertRaises(ValueError):
                service_road(pit, self.line)

    def test_pit_keeps_recorded_endpoints_and_rejects_datum_shift(self):
        source = self.line[[3, 6, 6, 9, 12]].copy()
        source[:, 2] += 17
        pit = np.asarray(service_road(source, self.line))
        np.testing.assert_allclose(pit[[0, -1], :2], source[[0, -1], :2], atol=0.0001)
        self.assertLess(abs(pit[:, 2]).max(), 0.32)

    def test_sloping_pit_preserves_both_attachments(self):
        line = np.array([[i, 0, i * 0.05] for i in range(51)])
        pit = np.asarray(service_road(line[::10], line, pin_ends=True))
        np.testing.assert_allclose(pit[[0, -1], 2], line[[0, -1], 2] + 0.008)
        self.assertTrue((np.diff(pit[:, 2]) > 0).all())


class ReliefTests(unittest.TestCase):
    def test_cutting_below_bridge_and_reject_implausible_clearance(self):
        line = np.array([[i - 110, 0.0, 2.0] for i in range(210)] + [[0.0, 0.0, 8.0]])
        ground = np.array([8.0, 8.0, 8.0])
        crossing = Crossing(line, 110, 210, 10)
        crossing.cutting(np.array([[0.0, 0.0], [3.0, 13.0], [92.0, 0.0]]), ground)
        np.testing.assert_allclose(ground, [1.66, 3.55, 8.0])
        line[-1, 2] -= 1.0
        with self.assertRaises(ValueError):
            Crossing(line, 110, 210, 10)

    def test_separate_basin_levels_preserve_road(self):
        coast = box(0, 0, 12, 12).union(box(22, 0, 34, 12))
        ponds = Ponds(coast, lambda p: np.where(p[:, 0] > 15, 18.0, 4.0))
        self.assertEqual(sorted(ponds.levels), [3.04, 17.04])
        ground = np.full(4, 21.0)
        ponds.banks(
            np.array([[1.0, 1.0], [23.0, 1.0], [23.0, 1.0], [80.0, 80.0]]),
            ground,
            np.array([20.0, 20.0, 9.0, 30.0]),
        )
        np.testing.assert_allclose(ground, [2.48, 16.48, 21.0, 21.0])

    def test_banks_taper_outside_only(self):
        line = np.array([[i, 0.0] for i in range(140)])
        i = np.array([20, 70, 70, 70])
        points = line[i] + np.array([[0, 35], [0, 35], [0, -35], [0, 10]])
        h = terraces(points, line, np.abs(points[:, 1]), i, [(10, 130, 1, 15, 5, 20)])
        np.testing.assert_allclose(h, [50 / 47, 5.0, 0.0, 0.0])


class SurveyTests(unittest.TestCase):
    def setUp(self):
        theta = np.arange(600) * (2 * np.pi / 600)
        self.route = np.column_stack((np.cos(theta), np.sin(theta))) * 95

    def test_wrap_and_different_start(self):
        points = np.roll(self.route * (92 / 95), 32, axis=0)
        survey = second_survey(self.route, {"session": 17, "path": points}, [0, 450, 590])
        self.assertEqual(survey["turns"], [32, 482, 22])
        self.assertEqual(survey["session"], 17)
        self.assertEqual(len(survey["path"]), 600)
        np.testing.assert_allclose(survey["lateral"], 3, atol=0.04)

    def test_reject_other_route_or_direction(self):
        for path in (
            self.route[:9],
            self.route[::-1],
            self.route + 60,
            self.route * np.nan,
            np.vstack((self.route, self.route)),
        ):
            with self.assertRaises(ValueError):
                second_survey(self.route, {"session": 17, "path": path}, [0])


class FrameTests(unittest.TestCase):
    def test_obstructions(self):
        image = np.arange(0, 255, 4, dtype=float).reshape(8, 8, 1).repeat(3, axis=2)
        self.assertFalse(analyze(image))
        self.assertTrue(analyze(image * 0.0))
        self.assertEqual(analyze(image, image), "frozen view")
        self.assertEqual(analyze(image, 255 - image), "abrupt cut")


class TerrainTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(pitches=[], roads=[], trees=[], rows=[], buildings=[])
        self.track = np.array([[-50, 0], [-50, 14], [-60, 0]])
        self.lake = box(30, 1, 35, 8)
        self.corners = np.array([[0, 0], [0, 20], [40, 0], [40, 20]], dtype=float)

    def test_empty_extract(self):
        cover = GroundCover(self.data, self.track, self.lake)
        vertices, faces = cover.mesh(self.corners)
        self.assertEqual((len(vertices), len(faces)), (4, 2))
        self.assertEqual(cover.planting(self.data, []).shape, (0, 2))

    def test_streets_and_plantings(self):
        self.data.update(
            roads=[[6, [[0, 5], [40, 5]]]],
            trees=[[3, 5], [3, 9], [10, 12], [20, 18]],
            pitches=[["tennis", [[8, 11], [12, 11], [12, 14], [8, 14]]]],
            buildings=[[1, 10, [[17, 16], [22, 16], [22, 19], [17, 19]]]],
        )
        cover = GroundCover(self.data, self.track, self.lake)
        points, faces = cover.mesh(self.corners)
        types = cover.apply(points, faces, np.zeros(len(faces)))
        names = ["grass", "grass", "grass", *cover.regions]
        self.assertIn(names.index("court"), types)
        self.assertIn(names.index("street"), types)
        self.assertFalse(cover.regions["street"].contains(self.lake.centroid))
        np.testing.assert_array_equal(cover.planting(self.data, []), [[3, 9]])


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.report = dict(
            venue=51,
            lap=4,
            pit=2,
            shots=2,
            corners=1,
            lenses=2,
            quality=3,
            stride=1,
            service_bounds=[0, 1],
            service_offsets=[0, 2.65, 4.8],
            lap_offsets=[-4.6, 0, 4.6],
            wheel_checks=64,
            defects=[],
            art_hash="revision",
            frames=dict(
                onboard=[0, 1, 2, 3],
                chase=[0, 1, 2, 3],
                pod=[0, 1, 2, 3],
                pit=[4, 5],
                director=[1, 5],
                corner=[3],
                preset=[0, 1],
            ),
        )

    def test_missing_frame_or_camera_is_an_error(self):
        coverage_checks(self.report, True)
        for name in self.report["frames"]:
            change = deepcopy(self.report)
            change["frames"][name].pop()
            with self.subTest(name=name), self.assertRaises(ValueError):
                coverage_checks(change, True)
        for update in [dict(frames={}), dict(wheel_checks=24), dict(stride=2), dict(service_bounds=[0, 4])]:
            with self.assertRaises(ValueError):
                coverage_checks({**self.report, **update}, True)

    def test_reassemble_matching_passes_only(self):
        parts = [{**self.report, "frames": {mode: frames}} for mode, frames in self.report["frames"].items()]
        self.assertEqual(combine(parts), self.report)
        for bad in [[], parts[:-1], parts + parts[:1], [*parts[:-1], {**parts[-1], "art_hash": "stale"}]]:
            with self.assertRaises(ValueError):
                combine(bad)

    def test_reject_passes_across_rebuild(self):
        classic = dict(self.report, year=2024, architecture="classic")
        parts = [dict(classic, frames={mode: frames}) for mode, frames in classic["frames"].items()]
        parts[-1].update(year=2025, architecture="modern")
        with self.assertRaisesRegex(ValueError, "different settings"):
            combine(parts)

    def test_reject_baseline_for_another_circuit_before_loading_frames(self):
        with TemporaryDirectory() as folder:
            here = Path(folder)
            base = here / "prior"
            base.mkdir()
            (here / "inspection.json").write_text(json.dumps(self.report))
            (base / "inspection.json").write_text(json.dumps({**self.report, "venue": 77}))
            with self.assertRaisesRegex(ValueError, "different venue"):
                review(here, base, full=True)


if __name__ == "__main__":
    unittest.main()
