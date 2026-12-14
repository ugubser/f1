"""Marina Bay 2024. Join the two pit forks and the reclaimed waterfront."""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import shapely as shp

if __package__:
    from .margins import normals, passing
    from .reference import service_road, match_merges
else:
    from margins import normals, passing
    from reference import service_road, match_merges


def pit_road(line, samples):
    """The first six fixes are a perpendicular connector, across the wall at T19."""
    if (
        len(line) != 4864
        or len(samples) != 324
        or np.linalg.norm(np.array(samples[8][:2]) - [10, 266]) > 2
    ):
        raise ValueError("Check the Marina Bay pit entry")
    r = normals(line)
    points = [
        line[k] - np.r_[r[k] * offset, 0]
        for k, offset in [
            (4522, 0),
            (4543, 0.56),
            (4560, 2.72),
            (4585, 8.7),
            (4602, 11.42),
            (4617, 12.06),
        ]
    ]
    points.extend(samples[8:])
    # Rejoin on the T2 exit, when the measured path is tangent again.
    points.extend([line[430] - np.r_[r[430] * 0.89, 0], line[446]])
    path = np.asarray(service_road(points, line, pin_ends=True))
    return match_merges(
        line, path, np.r_[0:133, len(path) - 115 : len(path)], inner=8, outer=12.2
    )


# From the driven path to the barrier fascia, looking along the lap.
# The wide paint to the right at Sheares is outside the white line.
WIDTHS = [
    (0, 6.84, 10.62),
    (68, 6.21, 10.46),
    (180, 6.37, 9.15),
    (247, 6.18, 9.72),
    (290, 6.0, 11.62),
    (315, 5.47, 14.63),
    (339, 4.86, 19.1),
    (358, 6.06, 16.38),
    (384, 7.43, 9.71),
    (405, 7.74, 9.5),
    (426, 13.2, 12.1),
    (452, 15.81, 10.08),
    (476, 6.8, 9.55),
    (506, 5.61, 8.72),
    (539, 6.47, 6.45),
    (653, 6.82, 6.05),
    (730, 6.72, 6.75),
    (789, 6.37, 7.4),
    (856, 5.72, 7.46),
    (893, 7.85, 5.77),
    (912, 6.52, 6.21),
    (960, 5.25, 6.9),
    (1080, 5.03, 6.34),
    (1238, 5.15, 6.29),
    (1317, 5.6, 5.83),
    (1414, 5.53, 5.75),
    (1483, 5.29, 5.8),
    (1652, 6.86, 5.93),
    (1691, 5.13, 8.92),
    (1717, 5.2, 7.71),
    (1788, 6.98, 6.1),
    (1893, 6.17, 6.4),
    (1919, 7.15, 5.7),
    (1950, 5.02, 5.27),
    (2025, 5.46, 5.76),
    (2077, 6.01, 5.68),
    (2108, 5.31, 7.15),
    (2143, 6.71, 5.32),
    (2201, 6.3, 5.38),
    (2435, 6.15, 5.45),
    (2496, 6.8, 5.69),
    (2529, 5.31, 7.92),
    (2560, 5.23, 6.92),
    (2617, 5.81, 5.21),
    (2672, 6.18, 5.32),
    (2691, 6.18, 4.73),
    (2712, 5.68, 5.32),
    (2743, 5.47, 5.31),
    (2772, 4.47, 5.71),
    (2795, 4.24, 4.73),
    (2823, 4.42, 4.43),
    (2850, 4.59, 4.55),
    (2882, 5.16, 5.06),
    (2925, 5.71, 6.71),
    (2940, 5.47, 7.68),
    (2959, 5.23, 7.52),
    (2988, 6.97, 6.01),
    (3086, 6.86, 5.73),
    (3254, 6.98, 5.93),
    (3361, 6.61, 5.91),
    (3435, 6.18, 6.33),
    (3485, 6.78, 6.14),
    (3502, 8.03, 5.01),
    (3529, 5.48, 6.07),
    (3623, 5.27, 6.71),
    (3718, 5.42, 7.33),
    (3803, 6.29, 6.35),
    (3969, 6.13, 5.97),
    (4141, 6.32, 5.65),
    (4189, 7.32, 5.29),
    (4208, 7.95, 5.6),
    (4254, 6.63, 5.95),
    (4282, 7.63, 6.87),
    (4310, 7.86, 5.87),
    (4374, 8.08, 6.15),
    (4502, 8.32, 6.07),
    (4550, 10.23, 7.4),
    (4584, 7.62, 11.2),
    (4619, 6.63, 12.8),
    (4662, 5.7, 15.08),
    (4716, 6.72, 16.33),
    (4767, 7.05, 15.96),
    (4839, 6.9, 10.97),
    (4864, 6.84, 10.62),
]


def margins(line, pit):
    keys = np.array(WIDTHS)
    widths = PchipInterpolator(keys[:, 0], keys[:, 1:])(np.arange(len(line)))
    # Keep both faces of the divider clear of the painted fast lane.
    stations = np.r_[4585:4864, 0:392]
    r = normals(line)[stations]
    tree = cKDTree(pit[:, :2])
    p = line[stations, :2]
    offset = np.minimum(widths[stations, 0], tree.query(p)[0] - 3.32)
    for _ in range(3):
        offset -= np.maximum(0, 3.22 - tree.query(p - r * offset[:, None])[0])
    if offset.min() < 3.6:
        raise ValueError("No room for the Marina Bay divider")
    widths[stations, 0] = offset
    return widths.round(3)


class Marina:
    radius = 41
    datum = 2.0

    def __init__(self, line, samples, city):
        self.line = line
        self.avenues = [points for width, points in city["roads"] if width >= 9]
        self.pit = pit_road(line, samples)
        self.wall = margins(line, self.pit)
        self.parks = [shp.Polygon(r).buffer(0) for k, r in city["land"] if k == "park"]
        self.water = shp.Polygon(city["waters"][0][0], city["waters"][0][1:])
        crossings = np.where(np.diff(shp.contains_xy(self.water, *line[:, :2].T)))[0]
        if not np.array_equal(crossings, [2794, 2848, 2992, 3213]):
            raise ValueError(
                "Check Anderson Bridge and Esplanade Drive against the quays"
            )
        self.crossings = crossings
        # Exclude retail overhangs which straddle the public street at ground
        # level on the map. The elevated parts are drawn as separate volumes.
        r = normals(line)
        a = line[:, :2] - r * self.wall[:, :1]
        b = line[:, :2] + r * self.wall[:, 1:]
        self.corridor = shp.union_all(
            [
                shp.Polygon(np.vstack([a, a[:1], b[:1], b[::-1]]))
                .buffer(0)
                .buffer(1.41, quad_segs=3),
                shp.LineString(self.pit[:, :2]).buffer(13.08, quad_segs=3),
            ]
        )
        shp.prepare(self.corridor)

    def setback(self, poly):
        if self.corridor.intersects(poly):
            poly = poly.difference(self.corridor).simplify(0.25)
            if poly.geom_type == "MultiPolygon":
                poly = max(poly.geoms, key=lambda part: part.area)
        return poly

    def terrain(self, xy, d, i):
        # The radar grid sees skyscraper roofs. Use the measured road
        # grades near the streets, tapering down at both river crossings.
        x, y = xy.T
        top = self.line[i, 2] - 0.49
        a = np.clip((d - 13.9) / 44, 0.0, 1.0)
        grade = top + (0.8 - top) * a**2 * (3.0 - 2.0 * a)
        grade = np.minimum(grade, top + np.maximum(d - 13.9, 0) * 0.33)
        deck = ((i > 2791) & (i < 2853)) | ((i > 2988) & (i < 3216))
        return np.where(deck, np.minimum(grade, 0.86), grade)

    def infield(self, cover):
        city = shp.box(-1780, -611, 286, 1248)
        edge = self.water.boundary.intersection(city)
        cover.add("paving", shp.LineString(self.line[:, :2]).buffer(26, quad_segs=3), 9)
        parks = shp.union_all(self.parks).intersection(city).simplify(0.7)
        roads = cover.regions["street"].union(cover.regions["path"])
        cover.add("park", parks.difference(roads), 13)
        cover.add("granite", edge.buffer(8, quad_segs=3).difference(roads), 6)
        cover.add(
            "apron",
            shp.Polygon(
                [(-118, -180), (-38, -180), (34, 198), (-54, 191), (-103, 122)]
            ),
            7,
        )
        cover.add("runway", shp.LineString(self.pit[:, :2]).buffer(4.1, quad_segs=3), 7)
        # The floating stand was being replaced in September 2024.
        cover.add(
            "works",
            shp.Polygon(
                [(-709, 251), (-440, 258), (-423, 313), (-530, 362), (-721, 341)]
            ),
            7,
        )

    def populate(self, result, cover, coast):
        result["avenues"] = self.avenues
        result["margins"] = {
            str(d): dict(wall=w.tolist()) for d, w in zip((-1, 1), self.wall.T)
        }
        result["passing_limits"] = passing(self.wall).ravel().tolist()
        result["crossings"] = self.crossings.tolist()
        district = shp.box(-1580, -205, 196, 1398)
        edge = coast.boundary.intersection(district)
        result["quays"] = [
            list(shp.segmentize(s, 5.4).coords)
            for s in shp.get_parts(edge)
            if s.length > 19
        ]
