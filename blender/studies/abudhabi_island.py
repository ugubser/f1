"""Surveyed Ferrari World plan with an inferred double-curved roof profile.

All data here are local plan coordinates, not the race survey's vertical datum.
"""

import numpy as np
import shapely as shp
from scipy.interpolate import PchipInterpolator

PARK = 139010069


def canopy(data):
    outer = shp.Polygon(next(p for i, _, p in data["buildings"] if i == PARK))
    opening = shp.Polygon(data["funnel"])
    center = np.asarray(opening.centroid.coords[0])
    if not outer.contains(opening) or abs(shp.area(opening) - np.pi * 50**2) > 80:
        raise ValueError("Recheck the 100 m funnel")
    # Subdivide before triangulation. A single fan could bridge the fork
    # at the end of a wing or introduce a flat face the length of the roof.
    shape = outer.difference(opening)
    x, y, X, Y = shape.bounds
    gx, gy = np.meshgrid(np.arange(x - 2, X, 10), np.arange(y - 2, Y, 10))
    cells = shp.box(gx.ravel(), gy.ravel(), gx.ravel() + 10, gy.ravel() + 10)
    mesh = shp.get_parts(shp.constrained_delaunay_triangles(shp.intersection(cells, shape)))
    if abs(shp.area(mesh).sum() - shape.area) > 0.01:
        raise ValueError("Incomplete canopy")
    triangles = shp.get_coordinates(mesh).reshape(-1, 4, 2)[:, :3]

    def lift(points):
        # The three bifurcated arms drop to ground level towards the end
        # of each white return. The central hall sits back from the eaves.
        radius = np.linalg.norm(points - center, axis=-1)
        edge = shp.distance(shp.points(points), outer.exterior)
        t = np.clip((radius - 88) / 353, 0, 1)
        h = 48 - 42 * t**1.59 - np.minimum(9, (radius - 50).clip(min=0) * 0.105) * np.exp(-edge / 17)
        return np.dstack((points, h.clip(min=3.4))).round(3).tolist()

    rim = shp.get_coordinates(shp.segmentize(outer.exterior, 7.0))[:-1]
    return dict(
        panels=lift(triangles),
        rim=lift(rim[None])[0],
        opening=shp.get_coordinates(opening.exterior)[:-1].tolist(),
        center=center.round(3).tolist(),
    )


def rides(data):
    # Map the actual rail alignment. The rise and fall between the
    # prominent lifts and crests is an artistic silhouette, not ride data.
    result = {}
    for name, origin, profile in (
        (
            "Flying Aces",
            (-56, -1509),
            [
                (0, 6),
                (12, 8),
                (55, 63),
                (71, 58),
                (122, 7),
                (172, 38),
                (212, 8),
                (245, 52),
                (289, 5),
                (348, 28),
                (430, 7),
                (512, 30),
                (571, 9),
                (630, 18),
                (777, 7),
                (863, 27),
                (936, 6),
                (1005, 24),
                (1100, 6),
            ],
        ),
        (
            "Formula Rossa",
            (391.57, -1580.82),
            [
                (0, 7),
                (206, 6),
                (306, 52),
                (416, 7),
                (553, 22),
                (671, 8),
                (806, 34),
                (923, 8),
                (1014, 21),
                (1168, 7),
                (1264, 23),
                (1383, 8),
                (1490, 30),
                (1597, 7),
                (1678, 18),
                (1737, 6),
                (1804, 13),
                (1862, 7),
            ],
        ),
    ):
        track = shp.line_merge(shp.MultiLineString(data["coasters"][name]))
        if track.geom_type != "LineString" or not track.is_closed:
            raise ValueError("Recheck " + name)
        start = track.project(shp.Point(origin))
        # line_merge may choose a different first point or winding.
        first = np.array(track.interpolate((start + 22) % track.length).coords[0])
        if (first[0] < origin[0]) != (name == "Flying Aces"):
            track = shp.reverse(track)
            start = track.project(shp.Point(origin))
        d, z = np.array(profile).T
        t = np.arange(0, d[-1] + 1, 3.0)
        xy = shp.get_coordinates(shp.line_interpolate_point(track, (start + t) % track.length))
        result[name] = np.c_[xy, PchipInterpolator(d, z)(t)].round(3).tolist()
    return result


def hill_mark():
    """A hand-drawn, single-line wordmark on the back of the grass bank."""
    strokes = [
        [
            (0, 0),
            (0.12, -0.07),
            (0.21, 0.07),
            (0.7, 1.05),
            (0.77, 1.1),
            (0.87, 1.02),
            (0.83, 0.95),
            (0.68, 0.89),
            (0.59, 0.08),
            (0.71, 0),
        ],
        [(0.16, 0.39), (0.8, 0.39)],
        [
            (1.23, 0.99),
            (1.02, 0.05),
            (1.19, 0),
            (1.52, 0.1),
            (1.65, 0.48),
            (1.56, 0.61),
            (1.35, 0.58),
            (1.14, 0.41),
        ],
        [
            (1.89, 0.6),
            (1.78, 0.17),
            (1.82, 0.02),
            (2.02, 0.02),
            (2.27, 0.25),
            (2.36, 0.61),
            (2.25, 0.08),
            (2.32, 0.0),
            (2.52, 0.05),
        ],
        [(3.01, 0.05), (3.22, 0.94)],
        [
            (2.9, 0.9),
            (3.35, 0.99),
            (3.69, 0.94),
            (3.82, 0.72),
            (3.75, 0.36),
            (3.48, 0.09),
            (3.15, 0),
            (2.86, 0.02),
        ],
        [
            (4.19, 1),
            (3.97, 0.01),
            (4.02, 0.26),
            (4.31, 0.58),
            (4.49, 0.56),
            (4.42, 0.08),
            (4.51, 0.01),
            (4.67, 0.09),
        ],
        [
            (5.36, 0.52),
            (5.21, 0.63),
            (4.99, 0.57),
            (4.82, 0.33),
            (4.8, 0.09),
            (4.96, 0),
            (5.23, 0.16),
            (5.41, 0.61),
            (5.3, 0.11),
            (5.34, 0.01),
            (5.5, 0.04),
        ],
        [
            (5.95, 0.99),
            (5.74, 0.05),
            (5.91, 0),
            (6.24, 0.1),
            (6.37, 0.48),
            (6.28, 0.61),
            (6.07, 0.58),
            (5.86, 0.41),
        ],
        [(6.63, 0.56), (6.51, 0.1), (6.59, 0.0), (6.78, 0.02)],
        [(6.69, 0.87), (6.67, 0.82)],
    ]
    lines = []
    for stroke in strokes:
        t, h = np.array(stroke).T
        offset = 14 * (t - 3.3) ** 2 / 11 - 6
        u, v = t * 20.7, h * 20.7 + offset
        xy = np.c_[-119 + u * 0.544 + v * 0.839, -417 + u * 0.839 - v * 0.544]
        lines.append(shp.LineString(xy))
    return shp.buffer(shp.MultiLineString(lines), 1.14, quad_segs=4)
