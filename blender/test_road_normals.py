"""Road shading across the Miami crest, banked lanes and the open pit strip."""

import json
import unittest
from pathlib import Path

import numpy as np
from road_normals import pavement_normals

ART = Path(__file__).resolve().parents[1] / "godot" / "art"


def road(slug):
    folder = ART / slug
    shape = json.loads((folder / "course.json").read_text())["survey"]
    n, bands = shape["stations"], shape["strips"]
    faces = np.asarray(json.loads((folder / "road.json").read_text()), dtype=np.float32)
    triangles = faces[: 2 * n * bands]
    quads = np.concatenate((triangles[::2], triangles[1::2, 2:3]), axis=1)
    return quads.reshape(-1, 3), [-n] * bands


class TestRoadNormals(unittest.TestCase):
    def test_shared_normals_across_every_join(self):
        for slug in ("miami", "vegas"):
            with self.subTest(slug=slug):
                vertices, strips = road(slug)
                before = vertices.copy()
                normals = pavement_normals(vertices, strips)
                np.testing.assert_array_equal(vertices, before)
                np.testing.assert_allclose(
                    np.linalg.norm(normals, axis=1), 1, atol=2e-7
                )
                self.assertTrue((normals[:, 1] > 0).all())
                deck = normals.reshape(len(strips), -strips[0], 4, 3)
                # Last segment must join the first, even at a UV or cell boundary.
                following = np.roll(deck, -1, axis=1)
                np.testing.assert_array_equal(deck[:, :, 3], following[:, :, 0])
                np.testing.assert_array_equal(deck[:, :, 2], following[:, :, 1])
                np.testing.assert_array_equal(deck[:-1, :, 1], deck[1:, :, 0])
                np.testing.assert_array_equal(deck[:-1, :, 2], deck[1:, :, 3])

    def test_chicane_inside_and_outside_gradients(self):
        vertices, strips = road("miami")
        deck = vertices.reshape(-1, 4, 3)
        normals = pavement_normals(vertices, strips).reshape(deck.shape)
        i = 3375
        # The inside edge climbs more than twice as fast at the chicane.
        self.assertGreater(normals[i, 0, 2], 2 * normals[i, 1, 2])
        for side in (0, 1):
            along = deck[i + 1, side] - deck[i - 1, side]
            across = deck[i, 1] - deck[i, 0]
            up = normals[i, side]
            self.assertAlmostEqual(float(up @ along), 0, places=6)
            self.assertAlmostEqual(float(up @ across), 0, places=6)

    def test_pit_ends_slope_independently(self):
        # Increasing station runs towards negative Z. The pit rises by 10%,
        # levels out, then falls by 20%. All three sections have a 5% camber.
        edges = np.array(
            [
                [[x, h + 0.05 * x, -i] for x in (0, 4)]
                for i, h in enumerate([0, 0.1, 0.1, -0.1])
            ]
        )
        points = np.concatenate((edges[:-1], edges[1:, ::-1]), axis=1).reshape(-1, 3)
        normals = pavement_normals(points, [3])
        for index, slope in ((0, 0.1), (-1, -0.2)):
            up = np.array([-0.05, 1, slope])
            np.testing.assert_allclose(normals[index], up / np.linalg.norm(up))

    def test_reject_broken_decks(self):
        for strips in ([], [0], [3, -3], [2, 4], [-3]):
            with self.subTest(strips=strips), self.assertRaises(ValueError):
                pavement_normals(np.zeros((12, 3)), strips)


if __name__ == "__main__":
    unittest.main()
