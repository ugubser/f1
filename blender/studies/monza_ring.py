"""Transverse geometry of the preserved high-speed circuit in Monza Park."""

# Horizontal offset and rise at each break in the 1954 concrete section.
# The 1 m coping beyond the fifth slab is level. These are horizontal
# distances, not distances along the curved surface.
SLABS = ((0, 0), (1.75, 0.21), (3.70, 0.77), (5.95, 1.81), (8.65, 3.51), (12, 6.20), (13, 6.20))
NORTH = (216, 292, 514, 604)
SOUTH = (1138, 1245, 1537, 1647)


def ramp(x):
    t = max(0.0, min(1.0, x))
    return t * t * (3 - 2 * t)


def profile(j):
    """Blend in both bankings, leaving the intervening straight flat."""
    for a, b, c, d in (NORTH, SOUTH):
        if a < j < d:
            return ramp(min((j - a) / (b - a), (d - j) / (d - c)))
    return 0.0
