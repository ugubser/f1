"""Continuous lighting on the surveyed road strips exported to Godot."""

import numpy as np


def pavement_normals(points, strips):
    """Return one normal per original quad vertex. Keep all UV and contact seams.

    At a rising hairpin the inside edge climbs faster than the outside. The
    two flat triangle normals alternate between those gradients. Differentiate
    along each edge and across the deck before splitting into render batches.
    """
    if not strips or not strips[0] or len(set(strips)) != 1:
        raise ValueError("Road strips must have the same length and direction")
    closed = strips[0] < 0
    n = abs(strips[0])
    faces = points.reshape(len(strips), n, 4, 3)
    # Each quad follows the road through corners L0, R0, R1, L1.
    left = np.concatenate((faces[:, :, 0], faces[:, -1:, 3]), axis=1)
    right = np.concatenate((faces[:, :, 1], faces[:, -1:, 2]), axis=1)
    grid = np.concatenate((left[:1], right), axis=0)
    if closed:
        grid = grid[:, :-1]
        along = np.roll(grid, -1, axis=1) - np.roll(grid, 1, axis=1)
    else:
        # Never average a pit entrance with the far end of the pit exit.
        along = np.gradient(grid, axis=1)
    across = np.gradient(grid, axis=0)
    up = np.cross(across, along)
    if not np.isfinite(up).all() or np.any(up[..., 1] <= 0):
        raise ValueError("Degenerate or inverted road cross section")
    up /= np.linalg.norm(up, axis=2, keepdims=True)
    after = np.roll(up, -1, axis=1)[:, :n]
    return np.stack((up[:-1, :n], up[1:, :n], after[1:], after[:-1]), axis=2).reshape(
        -1, 3
    )
