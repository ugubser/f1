"""Baku · the pit spur, the divided boulevard and the castle climb."""

import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.interpolate import PchipInterpolator
import shapely as shp

if __package__:
    from .margins import normals
    from .reference import service_road, match_merges
else:
    from margins import normals
    from reference import service_road, match_merges


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def pit_road(line, samples):
    """Extend both ends of the fast lane to the corresponding approach tangents."""
    if (
        len(line) != 5962
        or len(samples) != 326
        or np.linalg.norm(np.array(samples[13][:2]) - [-258.6, 92.5]) > 1.2
    ):
        raise ValueError("Check the Azadlıq Square pit registration")
    # The first link to the closest fix doubles back along the road.
    # Start the painted branch upstream and taper into the fast lane.
    r = normals(line)
    points = [
        line[k] - np.r_[r[k] * a, 0.0]
        for k, a in [
            (5625, 0.0),
            (5639, 0.14),
            (5654, 0.88),
            (5692, 7.74),
            (5748, 18.9),
            (5762, 20.35),
        ]
    ]
    points.extend(samples[13:])
    # The measured line leaves off four metres before the rejoin after T1.
    points.extend([line[477] - np.r_[r[477] * 1.52, 0.0], line[497]])
    road = np.asarray(service_road(points, line, pin_ends=True))
    return match_merges(
        line, road, np.r_[0:108, len(road) - 135 : len(road)], inner=7, outer=12
    )


# Approximate distances to the front of the concrete from the surveyed path.
# The short sightline at the bottom of the castle fixes one measured width.
WIDTHS = [
    (0, 6.35, 8.36),
    (165, 6.12, 7.82),
    (213, 7.1, 9.3),
    # The fast lane turns inside the concrete. Keep the upper mesh
    # clear of the rearward camera boom as the road changes direction.
    (243, 5.42, 8.8),
    (255, 3.94, 8.51),
    (261, 3.24, 8.39),
    (265, 3.28, 8.5),
    (282, 4.89, 10.64),
    (313, 7.9, 8.4),
    (394, 6.2, 7.56),
    (414, 5.6, 7.31),
    (473, 7.62, 7.3),
    (575, 8, 7.63),
    (610, 5.3, 8.2),
    (649, 7.56, 6.8),
    (986, 7.7, 7.64),
    (1418, 8.21, 7.47),
    (1474, 5.95, 8.26),
    (1504, 6.91, 7.5),
    (1663, 6.74, 7.04),
    (1699, 8.25, 5.39),
    (1733, 7.21, 7.25),
    (1991, 7.28, 7.42),
    (2035, 5.74, 8.3),
    (2067, 5.75, 6.36),
    (2093, 5.22, 5.27),
    (2110, 5.3, 6.52),
    (2145, 4.3, 5.94),
    (2430, 4.14, 6.02),
    (2465, 5.3, 5.22),
    (2480, 7.36, 5.28),
    (2508, 5.93, 6.2),
    (2615, 5.48, 5.55),
    (2658, 4.62, 4.82),
    (2678, 3.54, 4.65),
    (2694, 3.66, 3.94),
    (2705, 3.72, 3.88),
    (2716, 3.94, 4.14),
    (2736, 3.76, 4.43),
    (2758, 4.13, 4.76),
    (2782, 5.35, 4.35),
    (2814, 4.79, 5.3),
    (2839, 4.7, 6.62),
    (2875, 6.91, 6.72),
    (2970, 6.3, 6.46),
    (3200, 6.92, 7.03),
    (3242, 5.8, 7.12),
    (3290, 6.45, 6.76),
    (3470, 5.71, 7.34),
    (3520, 6.14, 6.6),
    (3640, 6.67, 6.28),
    (3693, 4.63, 7.21),
    (3732, 6.22, 6.76),
    (3920, 7.71, 7.03),
    (4015, 7.77, 9.5),
    (4053, 5.52, 10.86),
    (4094, 7.85, 8.2),
    (4211, 7.81, 8.43),
    (4393, 6.98, 7.32),
    (4481, 6.88, 6.61),
    (4548, 6.7, 6.64),
    (4628, 5.82, 6.54),
    (4662, 4.23, 5.53),
    (4840, 4.36, 5.8),
    (4950, 4.34, 5.82),
    (5000, 4.98, 6.54),
    (5050, 7.66, 7.83),
    (5475, 7.6, 8.26),
    (5680, 6.8, 7.89),
    (5728, 8.84, 8.25),
    (5793, 8.0, 8.35),
    (5830, 6.43, 8.22),
    (5962, 6.35, 8.36),
]


def margins(line, pit):
    if len(line) != WIDTHS[-1][0]:
        raise ValueError("Review the Baku wall survey")
    key = np.array(WIDTHS)
    left, right = PchipInterpolator(key[:, 0], key[:, 1:])(np.arange(len(line))).T
    # The two straights pass very close in opposite directions. Offset
    # both left walls from the same median. Leave a gap for the fence.
    for a, b, x, y in [(2070, 2495, 4500, 5140), (4620, 5040, 2050, 2495)]:
        width = cKDTree(line[x:y, :2]).query(line[a:b, :2])[0]
        left[a:b] = np.minimum(left[a:b], gaussian_filter1d(width, 2) * 0.5 - 0.35)
    # Check the entire pit-side face against the fast lane, not only
    # the first turn where a spur stays inboard of the left-hander.
    at = np.r_[5702:5962, 0:403]
    normal = normals(line)[at]
    strip = cKDTree(pit[:, :2])
    distance = strip.query(line[at, :2])[0]
    left[at] = np.minimum(left[at], distance - 3.18)
    for _ in range(2):
        clear = strip.query(line[at, :2] - normal * left[at, None])[0]
        left[at] -= np.maximum(0, 3.15 - clear)
    if left.min() < 3.15:
        raise ValueError("No room for the divider at the Baku pit lane")
    return np.c_[left, right].round(3)


def passing(wall):
    """Allow for the wheelbase and nose. Ease out before a tight section."""
    from scipy.ndimage import minimum_filter1d

    ceiling = np.minimum(4.6, minimum_filter1d(wall, 9, axis=0, mode="wrap") - 1.34)
    limit = ceiling.copy()
    # Work in both directions to avoid a lateral jump on entering or
    # leaving a gate. The maximum full stroke takes less than 40 m.
    for _ in range(42):
        limit = np.minimum(
            limit,
            np.minimum(np.roll(limit, 1, axis=0), np.roll(limit, -1, axis=0)) + 0.085,
        )
    return np.minimum(
        ceiling, gaussian_filter1d(limit, 2.5, axis=0, mode="wrap")
    ).round(3)


# Static set dressing. Coordinates give the stern, heading from east
# towards south and length. The largest beam is 0.235 times the length.
BERTHS = [
    (-228, 499, 66, 32),
    (-246, 550, 66, 30),
    (-205, 641, 66, 28),
    (-757, 629, 62, 23),
    (-741, 658, 62, 19),
    (-1157, 1240, 87, 38),
]


def moorings(piers, water):
    occupied = shp.union_all(piers)
    for x, y, h, length in BERTHS:
        t = np.radians(h)
        hull = shp.LineString(
            [(x, y), (x + length * np.cos(t), y + length * np.sin(t))]
        ).buffer(length * 0.12 + 0.54)
        if not water.contains(hull) or occupied.intersects(hull):
            raise ValueError(f"Check berthing at {x}, {y}")
        occupied = occupied.union(hull)
    return BERTHS


class Baku:
    radius = 38
    datum = -20.0

    def __init__(self, line, samples, terrain, city):
        # Select the continuous public promenade. Keep the commercial
        # port, offshore breakwater and enclosed ponds separate.
        shore = np.asarray(
            max(city["waters"], key=lambda ring: shp.Polygon(ring[0]).area)[0]
        )
        a, b = [
            np.linalg.norm(shore - p, axis=1).argmin()
            for p in ((273, 118), (-1341, 1164))
        ]
        if not a < b or b - a < 48:
            raise ValueError("Check the boulevard shoreline")
        self.seawall = shp.LineString(shore[a : b + 1])
        self.piers = [
            shp.orient_polygons(shp.Polygon(coords), exterior_cw=True)
            for _, coords in city["piers"]
        ]
        self.line = line
        self.pit = pit_road(line, samples)
        self.wall = margins(line, self.pit)
        # The mapped footprints predate the race installation. Preserve
        # the street fronts at T8 even where the kerb-to-kerb width falls
        # below the usual urban building filter.
        r = normals(line)
        a = line[:, :2] - r * self.wall[:, :1]
        b = line[:, :2] + r * self.wall[:, 1:]
        self.corridor = shp.union_all(
            [
                shp.Polygon(np.vstack([a, a[:1], b[:1], b[::-1]]))
                .buffer(0)
                .buffer(1.94, quad_segs=3),
                shp.LineString(self.pit[:, :2]).buffer(13.25, quad_segs=3),
            ]
        )
        shp.prepare(self.corridor)
        self.origin = np.array(terrain[:2])
        # The coarse elevation grid includes radar returns from roofs
        # and the Caspian seabed. Use the driving fixes for the streets.
        self.dem = np.clip(np.reshape(terrain[2:], (81, 81)) - self.datum, 0.6, 245.0)

    def setback(self, poly):
        if self.corridor.intersects(poly):
            poly = poly.difference(self.corridor).simplify(0.37)
            if poly.geom_type == "MultiPolygon":
                poly = max(poly.geoms, key=lambda part: part.area)
        return poly

    def elevation(self, xy):
        return map_coordinates(
            self.dem, (xy - self.origin).T[::-1] / 64, order=1, mode="nearest"
        )

    def terrain(self, xy, d, i):
        x, y = xy.T
        h = self.elevation(xy)
        # Neftçilər runs along a low level promenade past Azadlıq Square.
        promenade = ease((y + 0.43 * x - 10) / 95) * ease((x + 1715) / 265)
        h += (1.15 - h) * promenade
        flat = ease((245 - abs(x + 36)) / 55) * ease(
            (183 - abs(y + 0.43 * x + 82)) / 55
        )
        h += (0.65 - h) * flat
        top = self.line[i, 2] - 0.49
        grade = top + (h - top) * ease((d - 13.6) / 88)
        return np.minimum(grade, top + np.maximum(d - 13.6, 0) * 0.34)

    def infield(self, cover):
        # The plaza, car aprons, stone paths and boulevard share the same
        # terrain mesh. Keep the park on the inland side of the seawall.
        axis = shp.LineString(self.line[np.r_[4044:5962, 0:267], :2])
        cover.add("granite", axis.buffer(108, single_sided=True, quad_segs=3), 8)
        cover.add(
            "paving",
            shp.LineString(self.line[2450:4050, :2]).buffer(46, quad_segs=3),
            7,
        )
        cover.add(
            "apron", shp.Polygon([(-238, 89), (148, -82), (72, -252), (-289, -87)]), 8
        )
        cover.add(
            "runway", shp.LineString(self.pit[:, :2]).buffer(4.15, quad_segs=3), 7
        )
        old = shp.Polygon(
            [
                (-1340, 494),
                (-1408, 434),
                (-1484, 430),
                (-1649, 498),
                (-1752, 550),
                (-1790, 685),
                (-1765, 908),
                (-1593, 971),
                (-1340, 759),
                (-1305, 595),
            ]
        )
        cover.add("old_city", old.difference(cover.regions["street"]), 6.3)
        park = shp.union_all(
            [
                shp.Polygon([(-1697, 1140), (-1682, 804), (-1546, 1012)]),
                self.seawall.buffer(-97, single_sided=True, quad_segs=3),
            ]
        )
        cover.add("park", park.difference(cover.regions["street"]), 6)
        cover.add("quay", self.seawall.buffer(-13.5, single_sided=True, quad_segs=3), 5)
        cover.add(
            "paths",
            shp.union_all(
                [shp.offset_curve(self.seawall, -d).buffer(2.1) for d in (35, 64, 93)]
            ),
            7,
        )

    def populate(self, result, cover, coast):
        result["promenade"] = list(shp.segmentize(self.seawall, 3.6).coords)
        result["moorings"] = moorings(self.piers, coast)
        result["piers"] = [list(p.exterior.coords)[:-1] for p in self.piers]
        result["margins"] = {
            str(d): dict(wall=width.tolist()) for d, width in zip((-1, 1), self.wall.T)
        }
        result["passing_limits"] = passing(self.wall).ravel().tolist()
