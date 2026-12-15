"""Check the edition and image selection used by the offline catalogue."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import season_review as gallery
from PIL import Image


class SeasonReviewTests(unittest.TestCase):
    def test_each_physical_edition(self):
        for study, year, survey, era, report in (
            ("Mexico", 2023, 9625, "classic", "review-2023.json"),
            ("Mexico", 2024, 9625, "modern", "review.json"),
            ("Hungaroring", 2024, 9566, "classic", "review.json"),
            ("Hungaroring", 2026, 9566, "modern", "review-2025.json"),
            ("Shanghai", 2025, 9673, "", "review.json"),
            ("Shanghai", 2026, 11245, "", "review-2026.json"),
            ("Monaco", 2023, 9523, "", "review.json"),
        ):
            with self.subTest(study=study, year=year):
                row = {"year": year, "survey": survey, "architecture": era}
                self.assertEqual(gallery.edition(study, row), report)

    def test_wrong_district_or_survey_fails(self):
        with self.assertRaises(ValueError):
            gallery.edition(
                "Hungaroring", {"year": 2024, "survey": 9566, "architecture": "modern"}
            )
        with self.assertRaises(ValueError):
            gallery.edition(
                "Shanghai", {"year": 2026, "survey": 9673, "architecture": ""}
            )

    def test_images_must_decode_and_match_viewport(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(gallery, "REVIEWS", Path(folder)),
        ):
            path = Path(folder) / "sessions/frame.jpg"
            path.parent.mkdir()
            Image.new("RGB", (1280, 720)).save(path)
            gallery.check_photo(path.name, (1280, 720))
            with self.assertRaises(ValueError):
                gallery.check_photo(path.name, (1440, 810))
            path.write_bytes(path.read_bytes()[:1024])
            with self.assertRaises(OSError):
                gallery.check_photo(path.name, (1280, 720))

    def test_outline_uses_world_x_and_z_with_equal_scale(self):
        data = {"path": [(20, 10, -20), (20, 10, 0), (30, 5, 0), (30, 6, -20)]}
        self.assertEqual(
            gallery.outline(data), "M26.5,3.0 26.5,97.0 73.5,97.0 73.5,3.0Z"
        )

    def test_missing_camera_script_does_not_drop_a_race(self):
        with self.assertRaisesRegex(ValueError, "camera scripts"):
            gallery.index([{"id": 9523}], {"9644": []})

    def test_all_circuits_have_a_landmark(self):
        self.assertEqual(set(gallery.STUDIES.values()), set(gallery.LANDMARKS))
        for slug, preset in gallery.LANDMARKS.items():
            cameras = gallery.survey(slug)["cameras"]
            self.assertTrue(0 <= preset < len(cameras), slug)
