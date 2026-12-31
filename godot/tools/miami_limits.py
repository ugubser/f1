"""Bake Miami's apron widths, kerbs and the narrowing pit divider."""

import numpy as np
from street_limits import literal, write

from blender.studies.cross_sections import envelope, interpolate, protect_edges
from blender.studies.miami_survey import taper


def margins(line, _pit):
    size = len(line)
    edge = envelope([0.0] * size, interpolate(literal("miami.py", "WIDTH"), size))
    wall = {
        side: interpolate(profile, size)
        for side, profile in literal("miami.py", "WALL").items()
    }
    protect_edges(wall, edge)
    taper(edge, wall)
    return np.column_stack((wall[-1], wall[1]))


if __name__ == "__main__":
    write(
        "Miami",
        "miami",
        margins=margins,
        sizes=(5350, 730),
        strips=1,
        kerb_file="miami.py",
    )
