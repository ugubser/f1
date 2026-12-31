"""CPU-only checks on the installed decks and deliberate bad release inputs."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from drive_check import check_course, check_event, check_study
from drive_data import ART, read, registry
from drive_survey import (
    GeometryIssue,
    Survey,
    deck_edges,
    wall_ranges,
)
from prepare_drive import batch, benchmark, draft, draft_course, output_folder, report


class Preparation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.studies, cls.active = registry()
        cls.miami = Survey("Miami", cls.studies["Miami"])
        cls.melbourne = Survey("Melbourne", cls.studies["Melbourne"])

    def test_reviewed_check(self):
        for entry in self.active:
            with self.subTest(entry=entry):
                name = entry["study"]
                q = Survey(name, self.studies[name])
                course = read(q.folder / "course.json")
                check_course(q, course)
                check_event(
                    q,
                    course,
                    read(q.folder / "grand_prix.json"),
                    read(q.folder / "opponents.json"),
                )

    def test_survey_variants(self):
        alternate = Survey("Shanghai2026", self.studies["Shanghai2026"])
        self.assertIsNone(alternate.pit)
        self.assertIsNone(alternate.grid)
        self.assertEqual(alternate.shape["strips"], 0)
        self.assertTrue(report(alternate, False)["issues"])
        with TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "dedicated"):
                draft(alternate, Path(tmp), False, False)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_grid_and_pit(self):
        q = self.miami
        self.assertAlmostEqual(q.pit["stripe_m"], 304.179)
        self.assertEqual([q.pit[x] for x in ("pit_in", "pit_out")], [5035, 464])
        self.assertEqual(q.grid[0], 12)
        q = Survey("Monaco", self.studies["Monaco"])
        self.assertEqual(q.pit["pit_side"], 1)
        self.assertEqual(q.pit["service_offset"], -3.65)

    def test_initial_draft(self):
        q = self.melbourne
        self.assertTrue(min(q.pit["join_error_m"]) > 2)
        self.assertTrue(report(q, False)["issues"])
        c = draft_course(q, {})
        self.assertEqual(len(c["turns"]), 14)
        self.assertEqual([t[1] for t in c["turns"][:3]], [1, -1, 1])
        self.assertEqual(c["pit"]["service_offset"], 5.55)
        self.assertIsNone(c["pit"]["pit_kmh"])
        self.assertIsNone(c["pace_ms"])
        self.assertEqual(c["sectors"], [None, None])
        self.assertEqual(len(c["sections"]), 7)
        with self.assertRaisesRegex(ValueError, "draft"):
            check_course(q, c)
        with TemporaryDirectory() as tmp:
            folder = output_folder(Path(tmp) / "new")
            draft(q, folder, False, False)
            self.assertEqual(json.loads((folder / "course.json").read_text()), c)
            with self.assertRaisesRegex(ValueError, "empty"):
                output_folder(folder)
        with self.assertRaisesRegex(ValueError, "assets"):
            output_folder(ART / "test-draft")

    def test_draft_assets_cannot_be_installed_individually(self):
        q = self.miami
        assets = ("course", "drive", "grand_prix", "opponents")
        source = {name: read(q.folder / f"{name}.json") for name in assets}
        event = {
            "report": {"issues": []},
            "grand_prix": source["grand_prix"],
            "opponents": source["opponents"],
        }
        geometry = {"night": False, "shifted_walls": 0}
        with (
            TemporaryDirectory() as tmp,
            patch(
                "prepare_drive.blender_limits", return_value=(source["drive"], geometry)
            ),
            patch("prepare_drive.read_event", return_value=event),
        ):
            folder = Path(tmp)
            draft(q, folder, True, True)
            candidates = {name: read(folder / f"{name}.json") for name in assets}
            for name in assets:
                with self.subTest(name=name):
                    candidate = candidates[name]
                    self.assertNotIn("draft", source[name])
                    self.assertIs(candidate.get("draft"), True)
                    # All other assets are reviewed. Only this file is a draft.
                    for other in assets:
                        data = candidate if other == name else source[other]
                        (folder / f"{other}.json").write_text(json.dumps(data))
                    with (
                        patch.object(q, "folder", folder),
                        self.assertRaisesRegex(ValueError, "draft"),
                    ):
                        check_study(q, False)

    def test_banked_deck(self):
        v = Survey("LasVegas", self.studies["LasVegas"])
        self.assertEqual(v.shape["strips"], 8)
        self.assertEqual(v.shape["banking"], 2 * (v.shape["stations"] + v.shape["pit"]))
        self.assertGreater(v.widths.min(), 2.7)
        self.assertLess(v.pit["pit_side"], 0)
        faces = np.array(read(v.folder / "road.json"))
        faces[0, 2, 0] += 1
        with self.assertRaisesRegex(ValueError, "seam"):
            deck_edges(faces, len(v.line))

    def test_offline_batch(self):
        # The installed, draftable and survey-only cases share an inventory.
        names = ["Miami", "Melbourne", "Shanghai2026"]
        with TemporaryDirectory() as tmp:
            folder = output_folder(Path(tmp) / "all")
            batch({n: self.studies[n] for n in names}, {"Miami"}, folder, False, False)
            rows = read(folder / "inventory.json")
            self.assertEqual([row["study"] for row in rows], names)
            self.assertFalse((folder / "Miami").exists())
            self.assertTrue(rows[0]["active"])
            self.assertEqual(rows[0]["reviewed"]["sectors"], [1775, 3642])
            self.assertEqual(rows[0]["reviewed"]["reference"]["lap"], 56)
            self.assertNotIn("event", rows[0])
            self.assertEqual(rows[1]["files"], ["course.json", "report.json"])
            self.assertTrue(read(folder / "Melbourne/course.json")["draft"])
            self.assertEqual(rows[2]["files"], ["report.json"])
            self.assertIn("No pit", rows[2]["issues"][0])
            page = (folder / "index.html").read_text()
            maps, _ = json.JSONDecoder().raw_decode(
                page.split("const surveys = ", 1)[1]
            )
            for result, drawing in zip(rows, maps, strict=True):
                self.assertEqual(result["study"], drawing["study"])
                self.assertEqual(result["survey"]["stations"], len(drawing["line"]))
                self.assertEqual(result["survey"]["pit"], len(drawing["lane"]))
                self.assertEqual(result["turns"], len(drawing["corners"]))

    def test_benchmark_is_observational(self):
        q = self.miami
        data = report(q, True)
        limits = read(q.folder / "drive.json")
        limits["walls_mm"][140][0] += 1
        raw = {"session": q.session, "sectors": [1775, 3641], "reference": {"lap": 30}}
        with (
            patch("prepare_drive.blender_limits", return_value=(limits, {})),
            patch("prepare_drive.read_event", return_value={"report": raw}) as event,
        ):
            benchmark(q, data, True, True)
            event.assert_called_once_with(q, measure_only=True)
        result = data["reviewed"]
        self.assertEqual(result["sector_delta"], [0, -1])
        self.assertEqual(result["reference"]["lap"], 56)
        self.assertEqual(data["event"]["reference"]["lap"], 30)
        self.assertTrue(result["same_kerbs"])
        self.assertEqual(result["wall_delta_mm"], 1)
        self.assertEqual(data["issues"], [])

    def test_benchmark_preserves_missing_samples_and_exceptions(self):
        q = Survey("Baku", self.studies["Baku"])
        data = report(q, True)
        raw = {"session": q.session, "sectors": [None, None], "reference": None}
        limits = read(q.folder / "drive.json")
        limits["walls_mm"][240][1] += 180
        limits["kerbs"].pop()
        with (
            patch("prepare_drive.blender_limits", return_value=(limits, {})),
            patch("prepare_drive.read_event", return_value={"report": raw}),
        ):
            benchmark(q, data, True, True)
        result = data["reviewed"]
        self.assertEqual(result["pit_starts"], [31, 44])
        self.assertEqual(result["sector_delta"], [None, None])
        self.assertFalse(result["same_kerbs"])
        self.assertEqual(result["wall_delta_mm"], 180)
        for text in ("barriers", "timed laps", "comparison lap"):
            self.assertIn(text, " ".join(data["issues"]))
        q = Survey("Monaco", self.studies["Monaco"])
        data = report(q, True)
        with (
            patch("prepare_drive.blender_limits") as walls,
            patch("prepare_drive.read_event") as event,
        ):
            benchmark(q, data, True, True)
            walls.assert_not_called()
            event.assert_not_called()
        self.assertIn("restart", " ".join(data["issues"]))

    def test_inspection_locations(self):
        intervals = wall_ranges([[12, 1], [13, -1], [13, 1], [17, 1], [18, 1]])
        self.assertEqual(intervals, [[13, 13, -1], [12, 13, 1], [17, 18, 1]])
        q = self.miami
        edges = q.edges.copy()
        edges[420, 1, 0] += 0.4
        with self.assertRaisesRegex(GeometryIssue, "420.*right") as failure:
            q.compare({"study": q.name, "edges": edges})
        self.assertEqual(failure.exception.stations, [420])

    def test_wall_and_kerb(self):
        q = self.miami
        source = read(q.folder / "drive.json")
        self.assertGreater(q.check_limits(source), 0.4)
        first, second = source["kerbs"][:2]
        first[-1] = second[-1] = 800
        with self.assertRaisesRegex(ValueError, f"Kerb.*{first[0]}, {second[0]}"):
            q.check_limits(source)
        source["walls_mm"][100][0] = 0
        with self.assertRaisesRegex(ValueError, "Wall"):
            q.check_limits(source)

    def test_invalid_course(self):
        for label, change in [
            ("session", lambda c: c.update(session=9590)),
            ("sector", lambda c: c["gates"].remove(c["sectors"][0])),
            ("unordered", lambda c: c["checkpoints"].reverse()),
            ("turn", lambda c: c["turns"].pop()),
            ("survey", lambda c: c["pit"].update(pit_out=186)),
            ("section", lambda c: c["sections"][0].update(finish=2)),
            ("limiter", lambda c: c["pit"].update(limit_start=600)),
            ("pit.pit_kmh", lambda c: c["pit"].update(pit_kmh=None)),
            ("gantry_height", lambda c: c.update(gantry_height=float("inf"))),
            ("turns", lambda c: c["turns"][3].__setitem__(3, None)),
        ]:
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, label):
                c = read(self.miami.folder / "course.json")
                change(c)
                check_course(self.miami, c)

    def test_incompatible_timing_and_grid(self):
        q = self.miami
        c = read(q.folder / "course.json")
        for label, change in [
            ("distance", lambda gp, o: gp["targets"]["4"].update(laps=58)),
            ("reference", lambda gp, o: gp["reference"].update(durationMs=1)),
            ("slot", lambda gp, o: o["grid"].pop()),
            ("bay", lambda gp, o: o["grid"][0]["strategy"][0].update(bay=500)),
        ]:
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, label):
                gp = read(q.folder / "grand_prix.json")
                opponents = read(q.folder / "opponents.json")
                change(gp, opponents)
                check_event(q, c, gp, opponents)


if __name__ == "__main__":
    unittest.main()
