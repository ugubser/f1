"""Lateral clearance along the lap, measured from the driving line."""


def constrained(divider, length, index, signed):
    """Mirror the replay's pit divider limit when aiming or checking a camera."""
    if not divider or not 0 <= index < length:
        return signed
    side = divider[1]
    j = (index - int(divider[0])) % length
    if side * signed <= 0 or j + 2 >= len(divider):
        return signed
    return side * min(abs(signed), divider[j + 2])


def rise(section, lateral):
    """Height at an offset from the survey line. Level off beyond each shoulder."""
    r = min(8.2, max(-8.2, lateral))
    slope, curve = section
    return r * (slope + r * curve)


def elevation_delta(banking, index, lateral):
    """Read the compact [slope, curvature] pairs shared with Godot."""
    if not banking:
        return 0.0
    return rise((banking[2 * index], banking[2 * index + 1]), lateral)
