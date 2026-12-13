"""Trim empty margins from a baked tree, keeping small isolated branches."""

import numpy as np


def occupied_rectangles(alpha, divisions=16):
    """Merge occupied tiles vertically, including a one-pixel filtering guard."""
    size = len(alpha)
    if size < divisions or size % divisions or alpha.shape != (size, size):
        raise ValueError("Tree slices need an evenly divisible square alpha mask")
    step = size // divisions
    mask = np.pad(alpha > 0, 1)
    solid = np.logical_or.reduce([mask[y : y + size, x : x + size] for x in range(3) for y in range(3)])
    tiles = solid.reshape(divisions, step, divisions, step).any(axis=(1, 3))
    pending = {}
    for row, occupied in enumerate(tiles):
        edges = np.flatnonzero(np.diff(np.pad(occupied, 1)))
        active = {}
        for left, right in edges.reshape((-1, 2)):
            pair = (left / divisions, right / divisions)
            active[pair] = pending.pop(pair, row / divisions)
        for (left, right), bottom in pending.items():
            yield left, bottom, right, row / divisions
        pending = active
    for (left, right), bottom in pending.items():
        yield left, bottom, right, 1.0
