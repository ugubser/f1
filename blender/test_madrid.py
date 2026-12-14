"""Madrid · check the packed track, pit entry, 24% bank and two motorway crossings."""

import gzip
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.spatial import cKDTree

from studies.madrid_survey import Madrid, banking, motorway, service_arc, walls
from studies.margins import normals

ROOT = Path(__file__).resolve().parent


class MadridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with gzip.open(ROOT / "studies/maps/Madrid.json.gz") as f:
            data = json.load(f)
            cls.ways, cls.roads = data["motorway"], data["roads"]
        model = json.loads((ROOT.parent / "godot/art/madrid/madrid.json").read_text())
        cls.line = np.asarray(model["path"])[:, [0, 2, 1]]
        cls.line[:, 2] -= 1.42
        cls.pit = np.asarray(model["pit"])[:, [0, 2, 1]]
        cls.bank = np.asarray(model["banking"]).reshape(-1, 2)

    def test_banking_eases_into_the_right_hander(self):
        with self.assertRaisesRegex(ValueError, "registration"):
            banking(len(self.line) - 1)
        grade = banking(len(self.line))
        np.testing.assert_allclose(self.bank[: len(self.line)], grade, atol=0.00001)
        np.testing.assert_equal(self.bank[len(self.line) :], 0)
        np.testing.assert_equal(grade[2500:2781, 0], -0.24)
        self.assertLess(np.abs(np.diff(grade[:, 0])).max(), 0.0032)
        self.assertEqual(np.count_nonzero(grade[:, 0]), 549)
        self.assertTrue((grade[:, 0] <= 0).all())

    def test_pit_stays_north_of_the_flag_plaza(self):
        self.assertEqual(len(self.pit), 927)
        np.testing.assert_allclose(self.pit[[0, -1]], self.line[[5107, 762]], atol=0.012)
        pitch = np.diff(self.pit, axis=0)
        step = np.linalg.norm(pitch, axis=1)
        self.assertGreater(step.min(), 0.98)
        self.assertLess(step.max(), 1.025)
        self.assertGreater(np.sum(pitch[:-1] * pitch[1:], axis=1).min(), 0.95)
        gaps = cKDTree(self.line[:, :2]).query(self.pit[690:712, :2])[0]
        self.assertGreater(gaps.min(), 55)
        self.assertLess(np.ptp(self.pit[690:712, 2]), 0.06)

    def test_divider_responds_to_the_narrowing_lane(self):
        profile = np.array(walls(self.line, self.pit)["1"]["wall"])
        side = self.line[:, :2] + normals(self.line) * profile[:, None]
        room = cKDTree(self.pit[:, :2]).query(side)[0]
        self.assertGreater(room[np.r_[5180:5342, 0:390]].min(), 1.84)
        self.assertGreater(room[0], 3.63)
        self.assertLess(profile[361], 5.6)

    def test_western_access_ramp_returns_to_ground(self):
        def ground(xy):
            return np.full(len(xy), 3.2)

        path = np.asarray(motorway(self.ways, ground)[3][1])
        self.assertGreater(path[0, 0], 230)
        self.assertLess(path[-1, 0], -614)
        np.testing.assert_allclose(path[[0, -1], 2], [3.28, 3.28], atol=0.07)
        self.assertGreater(path[:, 2].max(), 16)
        self.assertLess(np.abs(np.diff(path[:, 2])).max(), 0.54)

    def test_roundabout_meets_the_slip_road_and_clears_the_race(self):
        decks = motorway(self.ways, lambda xy: np.zeros(len(xy)))
        arc = np.asarray(service_arc(self.roads, decks))
        self.assertGreater(cKDTree(self.line[:, :2]).query(arc[:, :2])[0].min(), 13.9)
        self.assertLess(cKDTree(arc).query(decks[3][1][-1])[0], 0.75)
        self.assertLess(cKDTree(arc).query(decks[3][1][-2])[0], 3.2)
        with self.assertRaisesRegex(ValueError, "roundabout"):
            service_arc([], decks)

    def test_both_motorway_crossings_are_above_the_circuit(self):
        # The elevation callback only affects the ends of the flyovers.
        decks = motorway(self.ways, lambda xy: np.zeros(len(xy)))
        self.assertEqual([count for count, _ in decks], [3, 3, 2, 2, 2])
        path = cKDTree(self.line[:, :2])
        crossings = []
        for _, points in decks:
            road = np.array(points)
            gap, station = path.query(road[:, :2])
            near = gap < 1.95
            crossings.extend(station[near])
            self.assertGreater((road[near, 2] - self.line[station[near], 2]).min(), 7.5)
        self.assertTrue(all(1552 <= k < 1624 or 3971 <= k < 4086 for k in crossings))
        self.assertLess(min(crossings), 1570)
        self.assertGreater(max(crossings), 4050)
        self.assertEqual(Madrid.datum, 671)
