"""Prove that replacing a session grid cannot erase other road markings."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import grid_paint
import numpy as np
import produce


class GridPaintTests(unittest.TestCase):
    def paint(self, count, stride):
        # Three unrelated faces precede the grid, and two follow it.
        edges = np.zeros((3 + count * stride + 2, 2))
        edges[3:-2:stride] = (0.96, 2.4) if stride == 3 else (0.135, 2.64)
        if stride == 16:
            edges[4:-2:stride] = (0.135, 2.64)
        return edges

    def test_different_masters(self):
        for count, stride in ((20, 16), (22, 16), (20, 6), (22, 6), (20, 3)):
            edges = self.paint(count, stride)
            self.assertEqual(
                grid_paint.box_faces(edges, stride == 3), (3, len(edges) - 2)
            )

    def test_partial_or_altered_pattern_must_fail(self):
        edges = self.paint(20, 16)
        for broken in (self.paint(19, 6), edges[:-4], np.delete(edges, 7, axis=0)):
            with self.assertRaises(ValueError):
                grid_paint.box_faces(broken)
        edges[20] = 0
        with self.assertRaises(ValueError):
            grid_paint.box_faces(edges)

    def test_start_stripe_never_includes_timing_line(self):
        top = [0.25, 14.5]
        quad = np.array([top, top, [0.01, 0.29]])
        self.assertEqual(grid_paint.starting_stripe(quad, 0, False), (1, 14.5))
        solid = np.array(2 * ([top, top] + 4 * [[0.01, 0.25]]))
        self.assertEqual(grid_paint.starting_stripe(solid, 0, True), (6, 14.5))
        with self.assertRaises(ValueError):
            grid_paint.starting_stripe(quad[:1], 0, False)
        quad[1, 1] = 0.9
        with self.assertRaises(ValueError):
            grid_paint.starting_stripe(quad, 0, False)
        solid[6, 0] = 0.5
        with self.assertRaises(ValueError):
            grid_paint.starting_stripe(solid, 0, True)

    def test_only_run_of_painted_triangles_is_removed(self):
        layout = {"sizes": [], "surfaces": {}}
        vertices = np.arange(12, dtype=">f8").reshape(-1, 3)
        indices = np.tile(np.array([0, 1, 2], dtype=">i8"), 7)
        grid_paint.collect(layout, vertices, indices, np.zeros(7, bool))
        self.assertFalse(layout["surfaces"])
        marks = np.array([True, False, True, True, False, False, True])
        grid_paint.collect(layout, vertices, indices, marks)
        key = hashlib.sha256(
            vertices.astype("<f4").tobytes() + indices.astype("<i4").tobytes()
        )
        self.assertEqual(layout["surfaces"], {key.hexdigest(): [0, 3, 6, 12, 18, 21]})
        self.assertEqual(layout["sizes"], [4])


class InspectionInputs(unittest.TestCase):
    def test_edition_selection(self):
        for study in produce.STUDY:
            expected = 2026 if study in ("Shanghai2026", "Madrid", "Sepang") else 2024
            self.assertEqual(produce.reference_year(study), expected)

    def test_review_tracks_board_sheet_and_service_calibration(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(produce, "ROOT", Path(directory)),
        ):
            art = produce.ROOT / "godot/art"
            slug = "melbourne"
            site = art / slug
            site.mkdir(parents=True)
            shared = art / "trackside/boards.png"
            shared.parent.mkdir()
            shared.write_bytes(b"atlas")
            for name in (slug, "shots", "road", "pit"):
                (site / (name + ".json")).write_bytes(b"{}")
            a = produce.art_hash("Melbourne")
            (site / "pit.json").write_bytes(b'{"box_distance":5}')
            b = produce.art_hash("Melbourne")
            shared.write_bytes(b"updated")
            c = produce.art_hash("Melbourne")
            (site / "boards.png").write_bytes(b"local")
            d = produce.art_hash("Melbourne")
            self.assertEqual(len({a, b, c, d}), 4)
            shared.write_bytes(b"no longer used")
            self.assertEqual(d, produce.art_hash("Melbourne"))
            (site / "boards.json").write_bytes(b'{"100":[100,0,36,18]}')
            self.assertNotEqual(d, produce.art_hash("Melbourne"))
            shader = art.parent / "visuals/asphalt.gdshaderinc"
            shader.parent.mkdir()
            shader.write_bytes(b"first")
            original = produce.art_hash("Melbourne")
            shader.write_bytes(b"second")
            self.assertNotEqual(original, produce.art_hash("Melbourne"))
            texture = art / "fairmont/piazza.hdr"
            texture.parent.mkdir()
            texture.write_bytes(b"courtyard")
            original = produce.art_hash("Melbourne")
            texture.write_bytes(b"other probe")
            changed = produce.art_hash("Melbourne")
            self.assertNotEqual(original, changed)
            texture.with_suffix(".hdr.import").write_bytes(b"mipmaps")
            self.assertNotEqual(changed, produce.art_hash("Melbourne"))
