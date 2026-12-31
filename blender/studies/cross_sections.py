"""Periodic cross sections shared by the Blender deck and Drive collision bake."""

from bisect import bisect_right


def interpolate(keys, n):
    """Continuous periodic profile, including across the start line."""
    xs = sorted(keys)
    ys = [keys[x] for x in xs]
    xs = [xs[-1] - n, *xs, xs[0] + n]
    ys = [ys[-1], *ys, ys[0]]
    result = []
    for i in range(n):
        k = bisect_right(xs, i)
        f = (i - xs[k - 1]) / (xs[k] - xs[k - 1])
        result.append(ys[k - 1] + (ys[k] - ys[k - 1]) * f)
    return result


def envelope(offsets, width):
    """Preserve usable lanes on both surveys, including passing and tyre overhang.

    A sliding maximum protects a wheelbase either side of the sample. Blend the
    boundary to keep the painted edge smooth as the lines cross one another.
    """
    n = len(offsets)
    result = {}
    for d in (-1, 1):
        edge = []
        for i, other in enumerate(offsets):
            extra = max(0, width[i] - 12.24 - abs(other)) * 0.5
            edge.append(6.12 + max(0, d * other) + extra)
        safe = [max(edge[(i + j) % n] for j in range(-5, 6)) for i in range(n)]
        result[d] = [
            sum(safe[(i + j) % n] for j in range(-5, 6)) / 11 for i in range(n)
        ]
    return result


def protect_edges(walls, edges):
    """Leave room for a full kerb between the paint and concrete."""
    for side in (-1, 1):
        for i, edge in enumerate(edges[side]):
            walls[side][i] = max(walls[side][i], edge + 1.75)
