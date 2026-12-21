"""Check the edition and image selection used by the offline catalogue."""

import json
import shutil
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

    def test_gallery_requires_the_three_complete_laps_for_the_selected_survey(self):
        survey = gallery.survey("shanghai")
        variant = survey["variants"]["11245"]
        frames = {
            "corner": len(variant["landmarks"]),
            "director": 72,
            "preset": len(survey["cameras"]),
        }
        frames.update(dict.fromkeys(("chase", "onboard", "pod"), len(variant["path"])))
        # The later survey deliberately has no separate pit trace.
        frames["pit"] = 0
        report = {"venue": 11245, "frames": frames}
        self.assertTrue(gallery.complete_views(report, survey))
        self.assertFalse(gallery.complete_views({**report, "venue": 9673}, survey))
        for mode in ("pod", "onboard", "chase", "director", "corner", "preset", "pit"):
            with self.subTest(mode=mode):
                partial = frames.copy()
                partial.pop(mode)
                self.assertFalse(
                    gallery.complete_views({**report, "frames": partial}, survey)
                )
                partial[mode] = 0 if mode == "director" else abs(frames[mode] - 1)
                self.assertFalse(
                    gallery.complete_views({**report, "frames": partial}, survey)
                )

    def test_stadium_captions_match_the_selected_era(self):
        for slug, classic, modern in (
            ("mexico", "Foro Sol", "Estadio GNP Seguros"),
            ("hungaroring", "Super Gold", "Hungaroring grandstand"),
        ):
            survey = gallery.survey(slug)
            self.assertEqual(gallery.landmark_title(slug, survey, "classic"), classic)
            self.assertEqual(gallery.landmark_title(slug, survey, "modern"), modern)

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

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg needed for WebP export")
    def test_camera_pair_preserves_gallery_size_and_rejects_old_framing(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(gallery, "REVIEWS", Path(folder)),
        ):
            source = Path(folder)
            (source / "sessions").mkdir()
            shots = [[0, "chase", 16], [1000, "onboard", 16]]
            (source / "record.json").write_text(
                json.dumps({"session": 1, "stills": True, "shots": shots})
            )
            for i, size in enumerate((gallery.CAPTURE_SIZE, gallery.PHOTO_SIZE)):
                Image.new("RGB", size).save(source / f"race-{i:05d}.jpg")
            gallery.encode(source, 1, shots)
            for i in range(2):
                gallery.check_photo(f"1-{i}.webp", (1440, 810))
            with self.assertRaisesRegex(ValueError, "Retake session"):
                gallery.encode(source, 1, list(reversed(shots)))
            Image.new("RGB", (1440, 900)).save(source / "race-00000.jpg")
            with self.assertRaisesRegex(ValueError, "Wrong viewport"):
                gallery.encode(source, 1, shots)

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
